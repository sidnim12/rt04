"""One pinned set of inputs. Publish only after all cross-file checks pass."""

import csv
import hashlib
import io
from datetime import date, timedelta
from pathlib import Path

import numpy as np

from purchase import recommend

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "d20858080ed3ce2bda867a272d8ee5206e550d2c"
# Adopted Phase 39 snapshot, built by research/improvement_v2/experiments/V2-P40-001 on the
# research/launch-models branch. The research report records these release hashes.
CANDIDATE = {
    "inner_blend_incoming.csv": "8a95d90457f5705d46cef9ba48d005415ac5fc2d1fc3e936a6015d7a2089c022",
    "inner_blend_allocation.csv": "855e76a146e84036b16c0703715e10a5039b4820ff2bc22d387839fae1b6644f",
    "inner_blend_drivers.csv": "f8bd5e238d27db8d359767a06a00fb09fd979c8385b17e6c3187049fd683582d",
    "scenario_totals.csv": "37872c2d2a743c9f243cd59525c410b946a1c4dda09fc4fbdbcef5b30a359fd1",
    "inner_blend_orders.csv": "77725f6267f63678dcaaef1adc69c01d33752d4a567c3c0765f4dc273e6e7c99",
    "inner_blend_review.csv": "f641fcd46656384a27e5b8a035257dc0de8b6f71d268014d27229dc3d8dc797d",
}
# 123 calibration error paths, each also applied one week earlier and one week later.
SCENARIOS = 369
SUBMISSIONS = {
    "R4_predictions.csv": "inner_blend_incoming.csv",
    "R4_cluster_allocation.csv": "inner_blend_allocation.csv",
}
COSTS = [(1, 3), (1, 1), (2, 1), (3, 1), (5, 1)]
HISTORICAL = {"score": 0.737302, "wape": 0.3388, "coverage": 0.7992, "launches": 338}


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def records(raw):
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))


def keyed(rows, *keys):
    result = {tuple(row[k] for k in keys): row for row in rows}
    check(len(result) == len(rows), "Duplicate record")
    return result


def csv_fingerprint_matches(raw, expected):
    lf = raw.replace(b"\r\n", b"\n")
    return any(hashlib.sha256(candidate).hexdigest() == expected
               for candidate in (raw, lf, lf.replace(b"\n", b"\r\n")))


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
        raw = (root / "release_snapshot" / name).read_bytes()
        check(
            csv_fingerprint_matches(raw, digest), "Restore release file " + name
        )
        hashes["release_snapshot/" + name] = digest
        inputs[Path(name).stem] = records(raw)
    for output, source in SUBMISSIONS.items():
        raw = (root.parent / "submission" / output).read_bytes()
        check(csv_fingerprint_matches(raw, CANDIDATE[source]), "Submission and demo differ: " + output)
        hashes["submission/" + output] = CANDIDATE[source]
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
    orders = keyed(inputs["inner_blend_orders"], "sku_id")
    check(orders.keys() == {(sku,) for sku in ids}, "Order SKU mismatch")
    allocation = keyed(inputs["inner_blend_allocation"], "sku_id", "cluster_id")
    cluster_ids = [row["cluster_id"] for row in inputs["store_clusters"]]
    check(allocation.keys() == {(sku, cluster) for sku in ids for cluster in cluster_ids},
          "Allocation key mismatch")
    weekly = {}
    totals = {}
    for product, row in zip(products, scenarios, strict=True):
        sku = product["sku_id"]
        check(
            list(row) == ["sku_id"] + ["scenario_" + str(i) for i in range(1, SCENARIOS + 1)],
            "Scenario schema",
        )
        values = np.array(list(row.values())[1:], float)
        check(
            np.isfinite(values).all() and values.min() >= 0, "Invalid scenario totals"
        )
        totals[sku] = values
        low, mid, high = np.quantile(values, [0.1, 0.5, 0.9]).tolist()
        saved = orders[(sku,)]
        check(np.allclose([low, mid, high], [float(saved[k]) for k in ("low", "median", "high")],
                          rtol=0, atol=1e-6), "Saved total range mismatch")
        buy = {}
        for under, over in COSTS:
            rec = recommend(values, under, over)
            suffix = f"{under}_{over}"
            check(rec.units == int(saved["buy_" + suffix]) and
                  abs(rec.expected_loss - float(saved["expected_loss_" + suffix])) <= 1e-6,
                  "Saved purchase policy mismatch")
            buy[under, over] = rec.units
        allocated = [int(allocation[(sku, cluster)]["buy_qty"]) for cluster in cluster_ids]
        check(min(allocated) >= 0 and sum(allocated) == buy[1, 1], "Allocation total mismatch")
        product.update(
            low=low,
            median=mid,
            high=high,
            width=high - low,
            buy=buy[1, 1],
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
        product["lowBuy"] = buy[1, 3]
        product["highBuy"] = buy[3, 1]
        product["curve"] = [r["p50"] for r in weeks]
    queue = sorted(products, key=lambda p: -p["width"])[:10]
    archived = inputs["inner_blend_review"]
    check(
        [(p["sku_id"], p["sku_name"]) for p in queue]
        == [(r["sku_id"], r["name"]) for r in archived],
        "Review mismatch",
    )
    for i, p in enumerate(queue, 1):
        p["rank"] = i
    sid = "X3-" + hashlib.sha256("".join(hashes.values()).encode()).hexdigest()[:10]
    public = {
        "snapshot": sid,
        "revision": SOURCE,
        "hashes": hashes,
        "model": "CatBoost + LightGBM base with regional, launch-level and weekly-profile adjustments",
        "role": "Final submission snapshot",
        "products": products,
        **HISTORICAL,
        "weeks": len(weekly[ids[0]]),
        "scenarios": len(totals[ids[0]]),
        "inference": False,
    }
    return {"public": public, "weekly": weekly, "totals": totals}
