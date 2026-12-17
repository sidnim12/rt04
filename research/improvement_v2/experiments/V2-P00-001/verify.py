"""Rescore archived RT-04 forecasts on complete independently reconstructed keys."""

import argparse
import hashlib
import importlib.util
import json
import os
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter

# The scoring run needs one process and one numerical thread.
for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                 "BLIS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
import pandas as pd


KEY = ["sku_id", "week_number"]
QUANTILES = ["p10", "p50", "p90"]
METRICS = ["primary", "wape", "coverage", "sis", "bias"]
HERE = Path(__file__).resolve().parent


def sha256(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify_inputs(path):
    fingerprints = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        expected, name = line.split("  ", 1)
        observed = sha256(name)
        if observed != expected:
            raise ValueError(f"Input fingerprint mismatch for {name}")
        fingerprints[name] = observed
    if len(fingerprints) != 8 or "evaluate.py" not in fingerprints:
        raise ValueError("Expected the eight organizer pack fingerprints")
    return fingerprints


def load_evaluator(path):
    spec = importlib.util.spec_from_file_location("official_rt04_evaluator", path)
    scorer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(scorer)
    return scorer


def build_truth(config):
    attrs = pd.read_csv("data/sku_attributes_history.csv",
                        usecols=["sku_id", "launch_date"], parse_dates=["launch_date"])
    sales = pd.read_csv("data/weekly_sales_history.csv", parse_dates=["week_start"])
    clusters = pd.read_csv("data/store_clusters.csv")["cluster_id"]
    sales_key = ["sku_id", "week_start", "cluster_id"]
    if (attrs["sku_id"].duplicated().any() or attrs.isna().any().any()
            or not attrs["launch_date"].dt.dayofweek.eq(0).all()):
        raise ValueError("Historical catalogue has invalid keys or launch dates")
    if (clusters.nunique() != config["cluster_count"] or not clusters.is_unique
            or sales[sales_key].isna().any().any()
            or sales.duplicated(sales_key).any()
            or not sales["sku_id"].isin(attrs["sku_id"]).all()
            or not sales["cluster_id"].isin(clusters).all()):
        raise ValueError("Invalid sales keys or cluster universe")
    if (not np.isfinite(sales["units_sold"]).all() or (sales["units_sold"] < 0).any()
            or not sales["units_sold"].mod(1).eq(0).all()):
        raise ValueError("Sales labels must be finite nonnegative counts")

    rows = sales.merge(attrs, on="sku_id", validate="many_to_one")
    elapsed = (rows["week_start"] - rows["launch_date"]).dt.days
    if not (elapsed.ge(0) & elapsed.mod(7).eq(0)).all():
        raise ValueError("Weekly sales dates misaligned with catalogue launches")
    rows["week_number"] = elapsed // 7 + 1
    rows = rows.loc[rows["week_number"].between(1, config["horizon"])]
    expected_rows = config["cluster_count"] * config["horizon"]
    counts = rows.groupby("sku_id").size()
    complete_ids = counts.index[counts == expected_rows]
    complete = attrs.set_index("sku_id").loc[complete_ids, "launch_date"]
    if len(complete) != 1050:
        raise ValueError("Historical complete-launch population differs from frozen pack")
    origins = config["origins"]
    ends = origins[1:] + [config["last_end_exclusive"]]
    cohort = {}
    truth_parts = []
    for start, end, expected in zip(origins, ends, config["expected_skus_by_origin"], strict=True):
        target = complete[complete.between(start, end, inclusive="left")]
        train = complete[complete.add(pd.Timedelta(days=config["min_age_days"])) <= start]
        if len(target) != expected or len(target.index.intersection(train.index)):
            raise ValueError(f"Unexpected target population or maturity overlap at {start}")
        target_rows = rows.loc[rows["sku_id"].isin(target.index)]
        # Pass cluster truth to the official scorer. It performs the national sum.
        truth_parts.append(target_rows[KEY + ["week_start", "cluster_id", "units_sold"]]
                           .rename(columns={"units_sold": "actual_units"})
                           .assign(origin=start))
        cohort[start] = {
            "end_exclusive": end,
            "target_skus": len(target),
            "sku_weeks": len(target) * config["horizon"],
            "cluster_label_rows": len(target_rows),
            "eligible_train_skus": len(train),
            "latest_eligible_launch": train.max().date().isoformat(),
        }

    dev = pd.read_csv("data/dev_truth.csv", parse_dates=["week_start"])
    first = truth_parts[0].set_index(sales_key).sort_index()
    supplied = dev.set_index(sales_key).sort_index()
    if (not first.index.equals(supplied.index)
            or not np.array_equal(first["actual_units"], supplied["actual_units"])
            or not np.array_equal(first["week_number"], supplied["week_number"])):
        raise ValueError("First historical cohort does not match organizer dev truth")

    for name, start, end in [("inner_tune", "2024-07-01", "2024-11-01"),
                              ("calibration", "2025-01-06", "2025-05-01")]:
        target = complete[complete.between(start, end, inclusive="left")]
        train = complete[complete.add(pd.Timedelta(days=config["min_age_days"])) <= start]
        cohort[name] = {
            "start": start, "end_exclusive": end,
            "target_skus": len(target), "eligible_train_skus": len(train),
            "latest_eligible_launch": train.max().date().isoformat(),
            "all_targets_mature_by": (target.max() + pd.Timedelta(days=config["min_age_days"])).date().isoformat(),
        }
    return pd.concat(truth_parts, ignore_index=True), cohort


def official_metrics(score):
    components = score["components"]
    return {
        "primary": score["primary_score"], "wape": components["wape"],
        "coverage": components["coverage_p10_p90"], "sis": components["scaled_interval_score"],
        "bias": score["diagnostics"]["bias_p50_vs_actual"],
    }


def archive_metrics(config):
    paths = config["archive_sources"]
    advanced_pooled = pd.read_csv(paths["advanced_pooled"]).set_index("model")
    advanced_periods = pd.read_csv(paths["advanced_periods"]).set_index(["model", "fold"])
    blend = pd.read_csv(paths["blend_pooled"]).iloc[0]
    blend_periods = pd.read_csv(paths["blend_periods"]).set_index("model").loc["inner_blend"]
    frozen = pd.read_csv(paths["frozen_pooled"]).query("group == 'all' and method == 'base'").iloc[0]
    frozen_periods = (pd.read_csv(paths["frozen_periods"])
                      .query("group == 'all' and method == 'base'").set_index("origin"))
    baseline = json.loads(Path(paths["baseline_json"]).read_text(encoding="utf-8"))
    results = {
        "organizer_matched": {"pooled": (official_metrics(baseline), paths["baseline_json"])},
        "incumbent_catboost_x3": {"pooled": (advanced_pooled.loc["cb", METRICS].to_dict(),
                                             paths["advanced_pooled"])},
        "team_catboost_lightgbm_x3": {"pooled": (blend[METRICS].to_dict(), paths["blend_pooled"])},
        "frozen_catboost_xgboost_x3": {"pooled": (_seasonal_fields(frozen), paths["frozen_pooled"])},
    }
    for fold, origin in enumerate(config["origins"], start=2):
        for name, key in [("organizer_matched", "base"), ("incumbent_catboost_x3", "cb")]:
            row = advanced_periods.loc[(key, fold), METRICS].to_dict()
            results[name][origin] = (row, paths["advanced_periods"])
        results["team_catboost_lightgbm_x3"][origin] = ({"wape": blend_periods[origin]},
                                                       paths["blend_periods"])
        results["frozen_catboost_xgboost_x3"][origin] = (
            _seasonal_fields(frozen_periods.loc[origin]), paths["frozen_periods"])
    return results


def _seasonal_fields(row):
    return {"primary": row["score"], **{metric: row[metric] for metric in ["wape", "coverage", "sis"]}}


def validate_predictions(path, national, scorer):
    raw = pd.read_csv(path, dtype={"sku_id": str})
    audit = {"path": str(path), "sha256": sha256(path), "rows": len(raw)}
    if not set(KEY + QUANTILES).issubset(raw.columns):
        return None, audit | {"status": "invalid_columns"}
    audit["duplicate_rows"] = int(raw.duplicated(KEY, keep=False).sum())
    audit["skus"] = int(raw["sku_id"].nunique())
    try:
        predictions = scorer.validate_submission(raw[KEY + QUANTILES].copy())
    except SystemExit:
        return None, audit | {"status": "invalid_format"}
    keys = pd.MultiIndex.from_frame(predictions[KEY])
    audit["missing_keys"] = len(national.index.difference(keys))
    audit["extra_keys"] = len(keys.difference(national.index))
    if audit["missing_keys"] or audit["extra_keys"]:
        return None, audit | {"status": "cohort_mismatch"}
    if "actual" in raw:
        audit["embedded_actual_mismatches"] = int(
            np.count_nonzero(raw["actual"].to_numpy() != national.reindex(keys).to_numpy()))
        if audit["embedded_actual_mismatches"]:
            return None, audit | {"status": "embedded_truth_mismatch"}
    return predictions, audit | {"status": "keys_verified"}


def comparison_row(model, origin, audit, archived, archive_path, truth, result, tolerance):
    is_fresh = result is not None
    row = {
        "model": model, "origin": origin,
        "population": "preinspected_full_rolling",
        "evidence_status": "fresh_rescore" if is_fresh else "archived_only",
        "reference_status": audit["status"],
        "prediction_path": audit.get("path"), "prediction_sha256": audit.get("sha256"),
        "archive_path": archive_path, "cohort_skus": truth["sku_id"].nunique(),
        "cohort_sku_weeks": len(truth[KEY].drop_duplicates()),
        "evaluated_skus": result["n_scored_skus"] if is_fresh else None,
        "evaluated_sku_weeks": result["n_scored_sku_weeks"] if is_fresh else None,
        "missing_predictions": result["n_missing_sku_weeks"] if is_fresh else None,
    }
    observed = official_metrics(result) if is_fresh else {}
    discrepancies = []
    for metric in METRICS:
        fresh, previous = observed.get(metric), archived.get(metric)
        delta = round(float(fresh - previous), 12) if fresh is not None and previous is not None else None
        row[metric] = fresh
        row[f"archived_{metric}"] = previous
        row[f"delta_{metric}"] = delta
        if delta is not None and abs(delta) > tolerance:
            discrepancies.append(metric)
    row["discrepancies"] = ",".join(discrepancies)
    return row


def run(config, target):
    started = perf_counter()
    if target.exists():
        raise FileExistsError(f"Choose a new run directory: {target}")
    if len(config["references"]) > config["max_reference_models"]:
        raise ValueError("Reference budget exceeded")
    versions = {"python": platform.python_version(), "pandas": pd.__version__, "numpy": np.__version__}
    if versions != config["scoring_dependencies"]:
        raise ValueError(f"Scoring dependencies differ from the recorded environment: {versions}")
    fingerprints = verify_inputs(config["input_manifest"])
    scorer = load_evaluator(config["scorer"])
    truth, cohorts = build_truth(config)
    national = truth.groupby(KEY)["actual_units"].sum()
    archived = archive_metrics(config)
    inventory, decisions = {}, []
    scopes = {"pooled": truth}
    scopes.update({origin: truth.loc[truth["origin"].eq(origin)] for origin in config["origins"]})

    for model, name in config["references"].items():
        if perf_counter() - started >= config["max_phase_seconds"]:
            raise TimeoutError("Scoring time limit reached")
        path = Path(name) if name else None
        if path and path.is_file():
            values, audit = validate_predictions(path, national, scorer)
        else:
            values, audit = None, {"path": name, "status": "prediction_artifact_missing"}
        inventory[model] = audit
        for origin, observed_truth in scopes.items():
            result = None
            if values is not None:
                keys = observed_truth[KEY].drop_duplicates()
                subset = keys.merge(values, on=KEY, validate="one_to_one")
                result = scorer.score(subset, observed_truth)
                if result["n_missing_sku_weeks"] or result["n_scored_sku_weeks"] != len(keys):
                    raise ValueError(f"Scorer population differs for {model} / {origin}")
            previous, archive_path = archived[model][origin]
            decisions.append(comparison_row(model, origin, audit, previous, archive_path,
                                            observed_truth, result, config["absolute_tolerance"]))

    duplicate = Path(config["incumbent_local_duplicate"])
    duplicate_info = None
    if duplicate.is_file():
        local, duplicate_info = validate_predictions(duplicate, national, scorer)
        tracked = pd.read_csv(config["references"]["incumbent_catboost_x3"])
        duplicate_info["quantiles_equal_tracked"] = bool(
            local is not None
            and local.set_index(KEY).sort_index().equals(tracked.set_index(KEY).sort_index()))
    evidence = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "source_revision": config["source_revision"],
        "command": [sys.executable, "-B", *sys.argv],
        "working_directory": str(Path.cwd()),
        "dependencies": versions,
        "platform": platform.platform(),
        "processor": platform.processor(),
        "seed": None,
        "restricted_comparison": False,
        "model_fits": 0,
        "numeric_threads": config["max_numeric_threads"],
        "input_sha256": fingerprints,
        "archive_sha256": {p: sha256(p) for p in config["archive_sources"].values()},
        "experiment_source_sha256": {p.name: sha256(p) for p in HERE.iterdir() if p.is_file()},
        "cohorts": cohorts,
        "cohort_skus": int(truth["sku_id"].nunique()),
        "cohort_sku_weeks": len(national),
        "cluster_truth_rows": len(truth),
        "dev_truth_matches_first_origin": True,
        "inventory": inventory,
        "incumbent_local_duplicate": duplicate_info,
        "scoring_seconds": round(perf_counter() - started, 3),
    }
    outputs = {
        "comparison.csv": pd.DataFrame(decisions).to_csv(index=False),
        "verification.json": json.dumps(evidence, indent=2) + "\n",
    }
    if sum(len(output.encode("utf-8")) for output in outputs.values()) > config["max_artifact_bytes"]:
        raise ValueError("Artifact budget exceeded")
    target.mkdir(parents=True)
    for name, content in outputs.items():
        with (target / name).open("x", encoding="utf-8", newline="") as file:
            file.write(content)
    print(f"Wrote {len(decisions)} rows and run evidence to {target}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args()
    settings = json.loads((HERE / "configuration.json").read_text(encoding="utf-8"))
    run(settings, args.output_dir)
