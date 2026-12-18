"""Audit baseline chronology and diagnose Phase 7 scale errors on matched historical keys."""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from time import perf_counter

for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[name] = "4"
sys.path.insert(0, str(Path.cwd()))

import numpy as np
import pandas as pd

import evaluate
from baseline.baseline import fit_predict, launch_curves
from research.src.data import eligible, read
from research.src.folds import DATES, ENDS

KEYS = ["sku_id", "week_number"]
VOLUME = ["actual_units", "raw", "p50"]


def organizer_dev(attrs, sales, output):
    targets = evaluate.load_truth("data/dev_truth.csv")
    dev = attrs[attrs.sku_id.isin(targets.sku_id)]
    origin = dev.launch_date.min()
    curves = launch_curves(attrs.assign(launch_date=attrs.launch_date.dt.strftime("%Y-%m-%d")), sales)
    before = attrs[attrs.launch_date.lt(origin) & attrs.sku_id.isin(curves.sku_id)]
    mature = before[eligible(before, origin)]
    expected = json.loads(Path("research/outputs/baseline.json").read_text())
    reports = {}
    for label, train in [("original", before), ("maturity_matched", mature)]:
        assert set(train.sku_id).isdisjoint(dev.sku_id)
        pred = evaluate.validate_submission(fit_predict(train, curves, dev))
        assert pred.set_index(KEYS).index.sort_values().equals(
            targets.groupby(KEYS).size().index.sort_values()
        )
        result = evaluate.score(pred, targets)
        result["train_skus"] = len(train)
        reports[label] = result
        pred.to_csv(output / f"organizer_dev_{label}.csv", index=False)
    original = reports["original"]
    assert abs(original["primary_score"] - expected["primary_score"]) <= 1e-6
    for metric, value in expected["components"].items():
        assert abs(original["components"][metric] - value) <= 1e-6, metric
    return {"origin": str(origin.date()), "same_window_excluded_for_label_maturity": len(before) - len(mature),
            **reports}


def audit_cohorts(parent, catalog, truth, incoming):
    records = []
    for origin, end in zip(DATES[1:], ENDS[1:], strict=True):
        role = "calibration" if origin == DATES[1] else "incoming" if origin == DATES[-1] else origin
        recorded = pd.read_csv(parent / "fold_inventory" / f"{role}.csv")
        train = catalog.loc[truth.index]
        expected_train = train.index[eligible(train, origin)]
        expected_target = catalog.index[catalog.launch_date.between(origin, end, inclusive="left")]
        assert recorded.sku_id.is_unique
        assert set(recorded.loc[recorded.role.eq("train"), "sku_id"]) == set(expected_train)
        assert set(recorded.loc[recorded.role.eq(role), "sku_id"]) == set(expected_target)
        assert set(expected_target).issubset(incoming if role == "incoming" else truth.index)
        records.append({"role": role, "origin": origin, "exclusive_end": end, "train": len(expected_train),
                        "target": len(expected_target)})
    latest_launch = catalog.loc[truth.index].launch_date.max()
    return records, latest_launch


def diagnostic_table(weekly, catalog):
    totals = weekly.groupby("sku_id")[VOLUME].sum()
    assert len(totals) == 338 and weekly.groupby("sku_id").size().eq(8).all()
    totals["origin"] = weekly.groupby("sku_id").origin.first()
    totals["launch_date"] = catalog.loc[totals.index, "launch_date"]
    totals["subcategory"] = catalog.loc[totals.index, "sub_category"]
    totals["actual_volume_quartile"] = pd.qcut(totals.actual_units, 4, labels=[1, 2, 3, 4])
    totals["forecast_volume_quartile"] = pd.qcut(totals.raw, 4, labels=[1, 2, 3, 4])
    labeled = weekly.join(totals[["actual_volume_quartile", "forecast_volume_quartile", "subcategory"]],
                          on="sku_id", validate="m:1")
    rows = []
    for dimension in ["origin", "actual_volume_quartile", "forecast_volume_quartile",
                      "subcategory", "week_number"]:
        for value, group in labeled.groupby(dimension, observed=True):
            actual = group.actual_units
            for model in ["raw", "p50"]:
                residual = group[model] - actual
                rows.append({"dimension": dimension, "value": value, "estimate": model,
                             "skus": group.sku_id.nunique(), "sku_weeks": len(group),
                             "actual_units": actual.sum(), "bias": residual.sum() / actual.sum(),
                             "wape": residual.abs().sum() / actual.sum()})
    slices = pd.DataFrame(rows)
    high = slices.loc[slices.dimension.eq("actual_volume_quartile") & slices.value.eq(4)].set_index("estimate")
    low = slices.loc[slices.dimension.eq("actual_volume_quartile") & slices.value.eq(1)].set_index("estimate")
    weekly_q4 = labeled.loc[labeled.actual_volume_quartile.eq(4)].copy()
    weekly_q4["launch_monday"] = weekly_q4.sku_id.map(totals.launch_date)
    assert weekly_q4.groupby("launch_monday").origin.nunique().eq(1).all()
    assert weekly_q4.launch_monday.dt.day_of_week.eq(0).all()
    grouped = weekly_q4.groupby("launch_monday")[VOLUME].sum().to_numpy()
    rng = np.random.default_rng(42)
    resamples = rng.integers(len(grouped), size=(3000, len(grouped)))
    actual, raw, median = grouped[resamples].sum(axis=1).T
    ci = np.quantile((median - raw) / actual, [.025, .975])
    return slices, {"hypothesis_passed": bool(high.bias.lt(low.bias).all()),
                    "q4_mondays": len(grouped), "q4_p50_minus_raw_bias_ci": ci.tolist()}


def main(parent, output):
    started = perf_counter()
    parent = parent.resolve()
    output.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(__file__, output / "registered_run.py")
    assert (parent / "execution.json").exists()
    weekly_path = parent / "historical_shape.csv"
    catalog, truth, _, _, _, _, incoming = read()
    folds, latest_launch = audit_cohorts(parent, catalog, truth, incoming)
    attrs = pd.read_csv("data/sku_attributes_history.csv", parse_dates=["launch_date"])
    sales = pd.read_csv("data/weekly_sales_history.csv")
    baseline = organizer_dev(attrs, sales, output)
    weekly = pd.read_csv(weekly_path)
    expected = truth.loc[weekly.sku_id.drop_duplicates()].stack().rename("expected").rename_axis(KEYS)
    np.testing.assert_array_equal(weekly.set_index(KEYS).actual_units.sort_index(), expected.sort_index())
    slices, scale = diagnostic_table(weekly, catalog)
    slices.to_csv(output / "phase7_slices.csv", index=False)
    report = {"source_revision": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
              "parent_forecast_sha256": hashlib.sha256(weekly_path.read_bytes()).hexdigest(),
              "latest_complete_launch": str(latest_launch.date()), "latest_sales_week": sales.week_start.max(),
              "complete_skus": len(truth), "later_labeled_skus": int(catalog.loc[truth.index].launch_date.ge(DATES[-1]).sum()),
              "folds": folds, "baseline": baseline, "scale": scale, "elapsed_seconds": perf_counter() - started}
    assert report["elapsed_seconds"] <= 120
    (output / "audit.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    assert sum(path.stat().st_size for path in output.glob("*")) <= 32 * 1024 * 1024


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parent", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    main(args.parent, args.output)
