"""Run the registered season-boundary screen with a hard control-parity gate."""

import argparse
import importlib.metadata
import importlib.util
import json
import os
import platform
import sys
import threading
from pathlib import Path
from time import perf_counter


HERE = Path(__file__).resolve().parent
CONFIG = json.loads((HERE / "configuration.json").read_text(encoding="utf-8"))
DESIGN = Path(CONFIG["benchmark_config"])
BENCHMARK = json.loads(DESIGN.read_text(encoding="utf-8"))
spec = importlib.util.spec_from_file_location("rt04_benchmark_adapter", DESIGN.with_name("verify.py"))
benchmark = importlib.util.module_from_spec(spec)
spec.loader.exec_module(benchmark)
# The verification adapter sets the shared numerical library thread limit.
import numpy as np
import pandas as pd


KEY = benchmark.KEY
QUANTILES = benchmark.QUANTILES
FEATURE = CONFIG["feature"]["name"]


class ControlMismatch(ValueError):
    """A parity failure forbids treatment execution."""


class Run:
    def __init__(self, path):
        self.path = path
        self.path.mkdir(parents=True)
        self.start = perf_counter()
        self.fit_counts = {"control": 0, "treatment": 0}
        self.timing = []
        self.bytes_written = 0

    def checkpoint(self):
        if perf_counter() - self.start >= CONFIG["budgets"]["seconds"]:
            raise TimeoutError("Time budget exhausted")

    def write(self, name, contents):
        nbytes = len(contents.encode("utf-8"))
        if self.bytes_written + nbytes > CONFIG["budgets"]["bytes"]:
            raise ValueError("Artifact budget exhausted")
        with (self.path / name).open("x", encoding="utf-8", newline="") as output:
            output.write(contents)
        self.bytes_written += nbytes

    def predict(self, arm, origin, fit, features, labels, train_ids, target_ids):
        self.checkpoint()
        if sum(self.fit_counts.values()) >= CONFIG["budgets"]["fits"]:
            raise ValueError("Fit budget exhausted")
        self.fit_counts[arm] += 1
        started = perf_counter()
        print(f"Fitting {arm} {origin}, {len(train_ids)} train, {len(target_ids)} target", flush=True)
        _, estimate = fit(features.loc[train_ids], features.loc[target_ids],
                          np.log1p(labels.loc[train_ids].to_numpy().ravel()), iterations=160)
        self.timing.append({"arm": arm, "origin": origin, "fit_predict_seconds": perf_counter() - started})
        self.checkpoint()
        return np.expm1(estimate).clip(0).reshape(-1, BENCHMARK["horizon"])


def construct_features(data, catalogue, calendar):
    if not calendar.index.is_unique:
        raise ValueError("Duplicate calendar weeks")
    control = data.features(catalogue, calendar)
    horizon = BENCHMARK["horizon"]
    if control.columns.tolist() != CONFIG["forecast_columns"]:
        raise ValueError("Unexpected scientific control feature order")
    if (not control.index.equals(catalogue.index.repeat(horizon))
            or not np.array_equal(control["age"], np.tile(np.arange(1, horizon + 1), len(catalogue)))):
        raise ValueError("Unexpected launch-week ordering")
    weeks = np.arange(1, horizon + 1)
    seasons = control["imd_season"].to_numpy().reshape(-1, horizon)
    boundary = seasons[:, 1:] != seasons[:, :-1]
    has_transition = boundary.any(axis=1)
    first = 2 + boundary.argmax(axis=1)
    offset = np.where(has_transition[:, None], weeks - first[:, None], CONFIG["feature"]["stable_value"])
    treatment = control.assign(**{FEATURE: offset.ravel()})
    pd.testing.assert_frame_equal(control, treatment.iloc[:, :-1])
    return control, treatment, pd.Series(has_transition, index=catalogue.index), int((boundary.sum(1) > 1).sum())


def rolling_splits(data, catalogue, labels, truth_panel, transition):
    history = catalogue.loc[labels.index]
    origins = BENCHMARK["origins"]
    ends = origins[1:] + [BENCHMARK["last_end_exclusive"]]
    snapshots = [(CONFIG["calibration_origin"], CONFIG["calibration_end_exclusive"],
                  CONFIG["calibration_train_skus"], CONFIG["calibration_target_skus"])]
    snapshots.extend(zip(origins, ends, CONFIG["outer_train_skus"],
                         BENCHMARK["expected_skus_by_origin"], strict=True))
    splits = []
    for i, (origin, end, train_count, test_count) in enumerate(snapshots):
        h = history.loc[data.eligible(history, origin)].index
        t = catalogue.loc[catalogue["launch_date"].between(origin, end, inclusive="left")].index
        if len(h) != train_count or len(t) != test_count or not h.intersection(t).empty:
            raise ValueError(f"Cohort or training maturity mismatch at {origin}")
        expected = pd.MultiIndex.from_product([t, labels.columns], names=KEY)
        if i == 0:
            if not data.eligible(catalogue.loc[t], origins[0]).all():
                raise ValueError("Calibration labels are not mature by first evaluation")
        else:
            truth = truth_panel.loc[truth_panel["origin"].eq(origin)].groupby(KEY)["actual_units"].sum()
            if (not expected.sort_values().equals(truth.index.sort_values())
                    or not np.array_equal(truth.reindex(expected), labels.loc[t].to_numpy().ravel())
                    or int(transition.loc[t].sum()) != CONFIG["outer_transitions"][i - 1]):
                raise ValueError(f"Independent truth or transition-count mismatch at {origin}")
        splits.append((origin, h, t))
    return splits


def archive_for_parity():
    saved = pd.read_csv(BENCHMARK["references"]["incumbent_catboost_x3"]).set_index(KEY)
    metrics = pd.read_csv("research/improvement_v2/MODEL_COMPARISON.csv")
    metrics = metrics.loc[metrics["model"].eq("incumbent_catboost_x3")].set_index("origin")
    return saved, metrics[benchmark.METRICS]


def parity_report(scorer, observed, saved, historical_metrics, scope):
    pred = observed.set_index(KEY)[QUANTILES]
    target = saved.loc[pred.index, QUANTILES]
    actual = observed[KEY + ["actual_units"]]
    result = scorer.score(observed[KEY + QUANTILES], actual)
    metrics = benchmark.official_metrics(result)
    limits = CONFIG["parity"]
    errors = (pred - target).abs()
    failed = errors > (limits["quantile_atol"] + limits["quantile_rtol"] * target.abs())
    metric_deltas = {k: round(metrics[k] - historical_metrics.at[scope, k], 12) for k in metrics}
    return {"scope": scope, "rows": len(pred), "mismatched_quantile_values": int(failed.to_numpy().sum()),
            "mismatched_rows": int(failed.any(axis=1).sum()), "max_error": errors.max().to_dict(),
            "metric_deltas": metric_deltas, "metrics": metrics,
            "passed": not failed.to_numpy().any()
            and not result["n_missing_sku_weeks"]
            and all(abs(d) <= limits["metric_atol"] for d in metric_deltas.values())}


def arm_predictions(run, arm, features, catalogue, labels, transition, splits, library):
    origin, train, ids = splits[0]
    prior = run.predict(arm, origin, library["fit"], features, labels, train, ids)
    # Matches the global rolling incumbent formula in advanced.scenarios.
    calibration_ratio = labels.loc[ids].to_numpy() / prior.clip(1)
    if calibration_ratio.shape != (CONFIG["calibration_target_skus"], BENCHMARK["horizon"]):
        raise ValueError("Unexpected X3 library shape")
    calibration = pd.DataFrame({"sku_id": np.repeat(ids, BENCHMARK["horizon"]),
                                "week_number": np.tile(labels.columns, len(ids)),
                                "actual_units": labels.loc[ids].to_numpy().ravel(),
                                "raw": prior.ravel(), "ratio": calibration_ratio.ravel()})
    run.write(f"{arm}_calibration.csv", calibration.to_csv(index=False))

    batches = []
    for origin, train, ids in splits[1:]:
        raw = run.predict(arm, origin, library["fit"], features, labels, train, ids)
        scenarios = raw[:, None, :] * calibration_ratio
        quantiles = library["bands"](scenarios)
        frame = library["frame"](ids, quantiles).assign(
            origin=origin, launch_date=np.repeat(catalogue.loc[ids, "launch_date"].to_numpy(), BENCHMARK["horizon"]),
            transition=np.repeat(transition.loc[ids].to_numpy(), BENCHMARK["horizon"]),
            actual_units=labels.loc[ids].to_numpy().ravel(), raw=raw.ravel())
        if arm == "control":
            check = parity_report(library["scorer"], frame, library["saved"], library["archived"], origin)
            library["parity"].append(check)
            if not check["passed"]:
                run.write("control_parity_failure.csv", frame.to_csv(index=False))
                raise ControlMismatch(f"Control parity failed for {origin}")
        batches.append(frame)
    return pd.concat(batches, ignore_index=True)


def summarize(scorer, frame):
    scopes = [("pooled", "all", frame)]
    for field in ["origin", "week_number", "transition"]:
        scopes.extend((field, str(value), part) for value, part in frame.groupby(field))
    for (origin, status), part in frame.groupby(["origin", "transition"]):
        scopes.append(("origin_transition", f"{origin}/{status}", part))
    rows = []
    for field, value, part in scopes:
        y = part["actual_units"].to_numpy()
        lo, mid, hi = part[QUANTILES].to_numpy().T
        result = scorer.score(part[KEY + QUANTILES], part[KEY + ["actual_units"]])
        residuals = y[:, None] - part[QUANTILES].to_numpy()
        levels = np.array([0.1, 0.5, 0.9])
        pinball = np.maximum(levels * residuals, (levels - 1) * residuals).mean()
        raw = part["raw"] - part["actual_units"] if "raw" in part else None
        rows.append(dict(
            scope=field, group=value, skus=result["n_scored_skus"],
            sku_weeks=result["n_scored_sku_weeks"], launch_mondays=part["launch_date"].nunique(),
            pinball=float(pinball), mean_width=float((hi - lo).mean()),
            below_p10=float((y < lo).mean()), above_p90=float((y > hi).mean()),
            raw_wape=float(raw.abs().sum() / y.sum()) if raw is not None else None,
            raw_bias=float(raw.sum() / y.sum()) if raw is not None else None,
            **benchmark.official_metrics(result)))
    return pd.DataFrame(rows).set_index(["scope", "group"])


def bootstrap(scorer, control, treatment):
    rng = np.random.default_rng(CONFIG["bootstrap"]["seed"])
    n = CONFIG["bootstrap"]["draws"]
    sample = np.zeros((n, 8))
    weekly = control[KEY + ["origin", "launch_date", "actual_units"]].copy()
    y = weekly["actual_units"].to_numpy()
    for name, frame in [("control", control), ("treatment", treatment)]:
        if not frame[KEY].equals(weekly[KEY]):
            raise ValueError("Bootstrap requires the same ordered SKU-week keys")
        low, mid, high = frame[QUANTILES].to_numpy().T
        weekly[f"{name}_error"] = abs(y - mid)
        weekly[f"{name}_covered"] = (low <= y) & (y <= high)
        weekly[f"{name}_interval"] = scorer.interval_score(low, high, y)
    weekly["n"] = 1
    for _, fold in weekly.groupby("origin"):
        fields = ["actual_units", "n", "control_error", "control_covered", "control_interval",
                  "treatment_error", "treatment_covered", "treatment_interval"]
        days = fold.groupby("launch_date")[fields].sum().to_numpy()
        sample += days[rng.integers(len(days), size=(n, len(days)))].sum(axis=1)
    units, counts = sample[:, :2].T
    def score_at(index):
        err, covered, interval = sample[:, index:index + 3].T
        return (scorer.W_WAPE * (1 - np.minimum(err / units, 1))
                + scorer.W_COVERAGE * np.maximum(1 - abs(covered / counts - scorer.TARGET_COVERAGE)
                                               / scorer.TARGET_COVERAGE, 0)
                + scorer.W_INTERVAL * (1 - np.minimum(interval / units / scorer.K_INTERVAL, 1)))
    return np.quantile(score_at(5) - score_at(2), [0.025, 0.975]).tolist()


def decision(scorer, control, treatment, interval):
    c, t = control.loc[("pooled", "all")], treatment.loc[("pooled", "all")]
    trans_c, trans_t = control.loc[("transition", "True")], treatment.loc[("transition", "True")]
    gates = CONFIG["gates"]
    checks = {}

    def check(name, observed, threshold, minimum=False, strict=False):
        observed = round(float(observed), 12)
        passed = observed > threshold if strict else (observed >= threshold if minimum else observed <= threshold)
        checks[name] = {"observed": observed, "threshold": threshold,
                        "comparison": ">" if strict else (">=" if minimum else "<="), "passed": passed}

    check("official_primary_gain", t.primary - c.primary, gates["primary_gain"], minimum=True)
    check("official_primary_gain_95_lower", interval[0], 0, strict=True)
    check("transition_absolute_bias_reduction", abs(trans_c.bias) - abs(trans_t.bias),
          gates["transition_abs_bias_gain"], minimum=True)
    check("transition_wape_increase", trans_t.wape - trans_c.wape, 0)
    check("pooled_wape_increase", t.wape - c.wape, gates["maximum_wape_increase"])
    for scope, group in [("transition", "False"), *[("origin", d) for d in BENCHMARK["origins"][2:]]]:
        check(f"{scope}_{group}_wape_increase", treatment.loc[(scope, group), "wape"] - control.loc[(scope, group), "wape"],
              gates["maximum_wape_increase"])
    check("coverage_distance_increase", abs(t.coverage - scorer.TARGET_COVERAGE) - abs(c.coverage - scorer.TARGET_COVERAGE),
          gates["maximum_coverage_gap_increase"])
    check("sis_increase", t.sis - c.sis, gates["maximum_sis_increase"])
    return {"decision": "prospective_check_only" if all(x["passed"] for x in checks.values()) else "end_registered_screen",
            "official_primary_gain_95": interval, "checks": checks}


def execute(run, evidence):
    versions = {"python": platform.python_version()}
    versions.update({name: importlib.metadata.version(name) for name in ("catboost", "numpy", "pandas")})
    evidence["dependencies"] = versions
    if versions != CONFIG["dependencies"]:
        raise ValueError(f"Registered dependency mismatch: {versions}")
    evidence["inputs"] = benchmark.verify_inputs(BENCHMARK["input_manifest"])
    evidence["sources_and_references"] = {name: benchmark.sha256(name) for name in CONFIG["pinned_sha256"]}
    if evidence["sources_and_references"] != CONFIG["pinned_sha256"]:
        raise ValueError("Reference fingerprint mismatch")
    scorer = benchmark.load_evaluator(BENCHMARK["scorer"])
    truth, cohorts = benchmark.build_truth(BENCHMARK)
    # Guard import-time mkdir(exist_ok=True) in legacy modules from creating archive paths.
    if not Path("research/outputs/advanced").is_dir():
        raise ValueError("Missing archived output directory")
    sys.path.insert(0, str(Path.cwd()))
    from research.src import data, folds
    from research.src.config import TREE
    from research.src.score import frame
    from research.src.uncertainty import bands
    if TREE != CONFIG["tree"] or folds.DATES[2:6] != BENCHMARK["origins"]:
        raise ValueError("Scientific fit configuration or outer origins differ")
    catalogue, labels, _, calendar, *_ = data.read()
    control_x, treatment_x, transition, multiple = construct_features(data, catalogue, calendar)
    evidence["cohorts"] = cohorts
    evidence["multiple_calendar_transitions_in_catalogue"] = multiple
    splits = rolling_splits(data, catalogue, labels, truth, transition)
    saved, historical = archive_for_parity()
    library = dict(fit=folds.fit, scorer=scorer, frame=frame, bands=bands, saved=saved,
                   archived=historical, parity=evidence["parity"])
    control = arm_predictions(run, "control", control_x, catalogue, labels, transition, splits, library)
    if (control.duplicated(KEY).any()
            or not pd.MultiIndex.from_frame(control[KEY]).sort_values().equals(saved.index.sort_values())):
        raise ControlMismatch("Pooled control keys differ from archive")
    pooled = parity_report(scorer, control, saved, historical, "pooled")
    evidence["parity"].append(pooled)
    if not pooled["passed"]:
        run.write("control_parity_failure.csv", control.to_csv(index=False))
        raise ControlMismatch("Pooled control parity failed")
    run.write("parity.json", json.dumps(evidence["parity"], indent=2) + "\n")
    print("Control parity passed for all four origins and pooled. Starting treatment.", flush=True)

    treatment = arm_predictions(run, "treatment", treatment_x, catalogue, labels, transition, splits, library)
    frozen = pd.read_csv(BENCHMARK["references"]["frozen_catboost_xgboost_x3"]).set_index(KEY)
    keys = pd.MultiIndex.from_frame(control[KEY])
    if not keys.sort_values().equals(frozen.index.sort_values()):
        raise ValueError("Performance reference keys differ")
    frozen = control.drop(columns=QUANTILES + ["raw"]).join(frozen, on=KEY, validate="one_to_one")
    frames = {"control": control, "treatment": treatment, "performance_reference": frozen}
    tables = {name: summarize(scorer, values) for name, values in frames.items()}
    evidence["result"] = decision(scorer, tables["control"], tables["treatment"],
                                  bootstrap(scorer, control, treatment))
    run.write("metrics.csv", pd.concat(tables, names=["arm"]).reset_index().to_csv(index=False))
    for name, values in frames.items():
        run.write(f"{name}_predictions.csv", values.to_csv(index=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", required=True, type=Path)
    options = parser.parse_args()
    run = Run(options.output_dir)
    evidence = {"command": [sys.executable, "-B", *sys.argv], "source_revision": CONFIG["source_revision"],
                "working_directory": str(Path.cwd()), "system": platform.platform(),
                "sources": {p.name: benchmark.sha256(p) for p in HERE.iterdir() if p.is_file()},
                "parity": [], "status": "started"}
    def timeout():
        print("Stopping at the registered wall-time limit.", file=sys.stderr, flush=True)
        os._exit(124)
    timer = threading.Timer(CONFIG["budgets"]["seconds"], timeout)
    timer.daemon = True
    timer.start()
    try:
        execute(run, evidence)
        evidence["status"] = "completed"
    except Exception as error:
        evidence["status"] = "control_parity_failure" if isinstance(error, ControlMismatch) else "blocked"
        evidence["failure"] = f"{type(error).__name__}: {error}"
        raise
    finally:
        timer.cancel()
        evidence["fits"] = run.fit_counts
        evidence["timing"] = run.timing
        evidence["elapsed_seconds"] = round(perf_counter() - run.start, 3)
        evidence["artifact_bytes_before_evidence"] = run.bytes_written
        run.write("evidence.json", json.dumps(evidence, indent=2) + "\n")


if __name__ == "__main__":
    main()
