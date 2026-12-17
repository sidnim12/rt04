"""Replay the existing team blend and export one coherent buyer snapshot."""

import argparse
from contextlib import ExitStack
import hashlib
import json
import os
from pathlib import Path
import runpy
from unittest.mock import patch


for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                 "BLIS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
import pandas as pd


def confirm_inputs():
    lines = Path("inputs.sha256").read_text(encoding="utf-8").splitlines()
    if len(lines) != 8:
        raise ValueError("Expected eight pinned files from the organizer pack")
    for line in lines:
        expected, name = line.split("  ", 1)
        with Path(name).open("rb") as file:
            actual = hashlib.file_digest(file, "sha256").hexdigest()
        if actual != expected:
            raise ValueError(f"Input fingerprint mismatch: {name}")


def generate(output, *, checkpoint=lambda: None, progress=None):
    from catboost import CatBoostRegressor
    from lightgbm import LGBMRegressor
    from xgboost import XGBRegressor
    from research.src import accuracy_buyers, data
    from research.src.folds import DATES, ENDS
    from purchase import recommend

    confirm_inputs()
    output = Path(output).resolve()
    output.mkdir()
    replay = output / "legacy_replay"
    candidate = output / "candidate"
    candidate.mkdir()

    attrs, labels, *_ = data.read()
    history = attrs.loc[labels.index]
    splits = []
    previous = None
    expected = [(295, 151), (499, 123), (672, 107), (752, 97),
                (869, 91), (960, 43), (1050, 150)]
    for i, (date, end) in enumerate(zip(DATES, ENDS, strict=True)):
        train = history.loc[data.eligible(history, date)]
        target = attrs.loc[attrs["launch_date"].between(date, end, inclusive="left")]
        if ((len(train), len(target)) != expected[i] or not train.index.intersection(target.index).empty
                or not data.eligible(train, date).all()):
            raise ValueError(f"Chronology mismatch at {date}")
        if i == 2 and not data.eligible(previous, date).all():
            raise ValueError("The calibration cohort is not mature at the first scoring origin")
        splits.append({"origin": date, "train_skus": len(train), "target_skus": len(target),
                       "last_eligible_launch": train["launch_date"].max().date().isoformat()})
        previous = target

    counts = dict(CatBoostRegressor=0, XGBRegressor=0, LGBMRegressor=0)
    if progress is not None:
        progress["fits"] = counts
        progress["splits"] = splits
    original_export = accuracy_buyers.export
    incoming = {}

    def capture(out, products, train, draws, raw, drivers, regions, clusters):
        original_export(out, products, train, draws, raw, drivers.copy(), regions, clusters)
        if incoming:
            raise ValueError("Expected one incoming prediction snapshot")
        incoming.update(products=products, train=train, draws=draws, raw=raw,
                        drivers=drivers, regions=regions, clusters=clusters)

    def count_fits(cls, thread_parameter):
        original = cls.fit

        def fit(model, *args, **kwargs):
            checkpoint()
            if sum(counts.values()) >= 21 or model.get_params().get(thread_parameter) != 4:
                raise ValueError("Registered fit or thread limit exceeded")
            counts[cls.__name__] += 1
            return original(model, *args, **kwargs)

        return fit

    with ExitStack() as stack:
        stack.enter_context(patch.object(data, "OUT", replay))
        stack.enter_context(patch.object(accuracy_buyers, "export", capture))
        for cls, threads in ((CatBoostRegressor, "thread_count"), (XGBRegressor, "n_jobs"),
                             (LGBMRegressor, "n_jobs")):
            stack.enter_context(patch.object(cls, "fit", count_fits(cls, threads)))
        context = runpy.run_module("research.src.accuracy_ensemble", run_name="__main__")
    checkpoint()
    if set(counts.values()) != {7} or tuple(context["weights"]) != (0.5, 0, 0.5) or not incoming:
        raise ValueError("Unexpected fit count, blend selection, or missing incoming snapshot")

    # Preserve the research-policy comparison. The isolated buyer export uses the
    # same expected-loss integer rule as the live purchase CLI.
    def integer_buy(totals, shortage_cost, leftover_cost):
        return np.array([recommend(row, shortage_cost, leftover_cost).units for row in totals], dtype=int)

    with patch.object(accuracy_buyers, "buy", integer_buy):
        original_export(candidate, incoming["products"], incoming["train"], incoming["draws"],
                        incoming["raw"], incoming["drivers"], incoming["regions"], incoming["clusters"])

    predictions = replay / "accuracy" / "inner_blend_incoming.csv"
    (candidate / "forecasts.csv").write_bytes(predictions.read_bytes())
    ids = incoming["products"].index.to_numpy(dtype=str)
    draws = incoming["draws"]
    pd.DataFrame(draws.sum(axis=2), index=ids, columns=[f"scenario_{i + 1}" for i in range(draws.shape[1])]
                 ).to_csv(candidate / "scenario_totals.csv", index_label="sku_id")
    np.savez_compressed(candidate / "weekly_scenarios.npz", sku_ids=ids, draws=draws)
    calibration = attrs.loc[attrs["launch_date"].between(DATES[1], ENDS[1], inclusive="left")]
    ratios = context["ratios"]["inner_blend"]
    pd.DataFrame(ratios, index=calibration.index, columns=[f"week_{i}" for i in range(1, 9)]
                 ).to_csv(candidate / "calibration_ratios.csv", index_label="sku_id")
    metadata = {"weights": list(context["weights"]), "fits": counts, "splits": splits,
                "policies": [{"shortage_cost": u, "leftover_cost": o}
                             for u, o in [(1, 3), (1, 1), (2, 1), (3, 1), (5, 1)]],
                "cost_unit": "illustrative cost units per unit of shortage or leftover",
                "allocation_policy": "equal costs, mature subcategory volume shares",
                "explanations": "component log-scale associations before trajectory calibration",
                "historical_evidence": "four previously inspected rolling cohorts"}
    (candidate / "snapshot.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    return metadata


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    if Path.cwd() != Path(__file__).resolve().parent:
        parser.error("Run from the staged FULL_CODE directory with the pinned pack in place")
    print(json.dumps(generate(args.output_dir), indent=2))
