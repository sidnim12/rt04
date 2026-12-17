"""One pinned set of inputs. Publish only after all cross-file checks pass."""

import csv
import hashlib
import io
from datetime import date, timedelta
from pathlib import Path

import numpy as np

from purchase import recommend

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "58aa223686786f70393896c5878598f0a7b3046d"
# V2-P01-003 manifest (Windows CSV serialization)
CANDIDATE = {
    "inner_blend_incoming.csv": "331b14d054f4ac304c1e9e55e5c23d8a37d8b1e86a9d595cb2e91cd7f4d4b8b0",
    "inner_blend_drivers.csv": "676702ab9c3ec5bee8aad3d47d64bdf868e520cbd518be57a730cd9f81eed2f2",
    "scenario_totals.csv": "0911591b0ad435c0d72ce9c8057ab18cbe60b5dd8e3f6e229a5c75f605c7abc6",
}


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def records(raw):
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))


def keyed(rows, *keys):
    result = {tuple(row[k] for k in keys): row for row in rows}
    check(len(result) == len(rows), "Duplicate record")
    return result


def load(root=ROOT):
    hashes = {}
    inputs = {}
    for line in (root / "research/outputs/inputs.sha256").read_text(encoding="utf-8").splitlines():
        digest, name = line.split()
        raw = (root / name).read_bytes()
        check(
            hashlib.sha256(raw).hexdigest() == digest, "Restore organizer file " + name
        )
        hashes[name] = digest
        if name in (
            "data/new_skus.csv",
            "data/holiday_calendar.csv",
            "data/store_clusters.csv",
        ):
            inputs[Path(name).stem] = records(raw)
    for name, digest in CANDIDATE.items():
        raw = (
            (root / "data/demo" / name)
            .read_bytes()
            .replace(b"\r\n", b"\n")
            .replace(b"\n", b"\r\n")
        )
        check(
            hashlib.sha256(raw).hexdigest() == digest, "Restore candidate file " + name
        )
        hashes["data/demo/" + name] = digest
        inputs[Path(name).stem] = records(raw)
    calendar = {r["week_start"]: r for r in inputs["holiday_calendar"]}
    products = inputs["new_skus"]
    ids = [r["sku_id"] for r in products]
    check(len(set(ids)) == len(ids) == 150, "Expected 150 unique SKUs")
    keys = {(sku, str(w)) for sku in ids for w in range(1, 9)}
    forecasts = keyed(inputs["inner_blend_incoming"], "sku_id", "week_number")
    drivers = keyed(inputs["inner_blend_drivers"], "sku_id", "week_number")
    check(forecasts.keys() == drivers.keys() == keys, "Mismatched weekly keys")
    scenarios = inputs["scenario_totals"]
    check([s["sku_id"] for s in scenarios] == ids, "Scenario SKU order mismatch")
    weekly = {}
    totals = {}
    for product, row in zip(products, scenarios, strict=True):
        sku = product["sku_id"]
        check(
            list(row) == ["sku_id"] + ["scenario_" + str(i) for i in range(1, 124)],
            "Scenario schema",
        )
        values = np.array(list(row.values())[1:], float)
        check(
            np.isfinite(values).all() and values.min() >= 0, "Invalid scenario totals"
        )
        totals[sku] = values
        low, mid, high = np.quantile(values, [0.1, 0.5, 0.9]).tolist()
        product.update(
            low=low,
            median=mid,
            high=high,
            width=high - low,
            buy=recommend(values, 1, 1).units,
            price_inr=int(product["price_inr"]),
            season=calendar[product["launch_date"]]["imd_season"],
        )
        weeks = []
        for w in range(1, 9):
            key = (sku, str(w))
            start = (
                date.fromisoformat(product["launch_date"]) + timedelta(weeks=w - 1)
            ).isoformat()
            q = [float(forecasts[key][k]) for k in ("p10", "p50", "p90")]
            check(
                np.isfinite(q).all() and 0 <= q[0] <= q[1] <= q[2], "Invalid quantiles"
            )
            d = drivers[key]
            raw = float(d["before_calibration"])
            components = []
            for model in ("catboost", "lightgbm"):
                units = float(d[model + "_units"])
                effect = float(d[model + "_log_effect"])
                check(
                    float(d[model + "_weight"]) == 0.5
                    and np.isfinite([units, effect]).all(),
                    "Invalid driver",
                )
                components.append(
                    {
                        "model": model,
                        "field": d[model + "_top_field"],
                        "effect": effect,
                        "units": units,
                    }
                )
            check(
                abs(raw - sum(c["units"] for c in components) / 2) < 1e-6
                and abs(q[1] - float(d["p50"])) < 1e-6,
                "Driver mismatch",
            )
            cal_row = calendar[start]
            events = []
            if cal_row["festive_sale_flag"] == "1":
                events.append("Festive sale")
            if cal_row["eoss_sale_flag"] == "1":
                events.append("EOSS sale")
            if cal_row["wedding_season_flag"] == "1":
                events.append("Wedding season")
            weeks.append(
                {
                    "week": w,
                    "start": start,
                    "holiday": cal_row["holidays_in_week"],
                    "events": events,
                    "p10": q[0],
                    "p50": q[1],
                    "p90": q[2],
                    "band": [q[0], q[2]],
                    "raw": raw,
                    "components": components,
                }
            )
        weekly[sku] = weeks
        product["lowBuy"] = recommend(values, 1, 3).units
        product["highBuy"] = recommend(values, 3, 1).units
        product["curve"] = [r["p50"] for r in weeks]
    queue = sorted(products, key=lambda p: -p["width"])[:10]
    archived = records((root / "data/demo/inner_blend_review.csv").read_bytes())
    check(
        [(p["sku_id"], p["sku_name"]) for p in queue]
        == [(r["sku_id"], r["name"]) for r in archived],
        "Review mismatch",
    )
    for i, p in enumerate(queue, 1):
        p["rank"] = i
    score = records(
        (root / "research/outputs/accuracy/inner_blend_metrics.csv").read_bytes()
    )[0]
    sid = "X3-" + hashlib.sha256("".join(hashes.values()).encode()).hexdigest()[:10]
    public = {
        "snapshot": sid,
        "revision": SOURCE,
        "hashes": hashes,
        "model": "CatBoost + LightGBM",
        "role": "Verified working candidate",
        "products": products,
        "score": float(score["primary"]),
        "coverage": float(score["coverage"]),
        "weeks": len(weekly[ids[0]]),
        "scenarios": len(totals[ids[0]]),
        "inference": False,
    }
    return {"public": public, "weekly": weekly, "totals": totals}
