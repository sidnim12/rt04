"""Execute the single quarter-power target screen after scientific control parity."""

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
PRIOR = Path(CONFIG["control_experiment"])
spec = importlib.util.spec_from_file_location("phase1_control", PRIOR / "run_ablation.py")
phase = importlib.util.module_from_spec(spec)
spec.loader.exec_module(phase)

np, pd = phase.np, phase.pd
benchmark = phase.benchmark
BENCHMARK, KEY, QUANTILES = phase.BENCHMARK, phase.KEY, phase.QUANTILES
HORIZON = BENCHMARK["horizon"]
POWER = CONFIG["power"]
QUARTILES = ["Q1", "Q2", "Q3", "Q4"]


class Run(phase.Run):
    def predict(self, arm, origin, fit, features, labels, train_ids, target_ids):
        self.checkpoint()
        if arm == "control":
            return super().predict(arm, origin, fit, features, labels, train_ids, target_ids)
        if sum(self.fit_counts.values()) >= CONFIG["budgets"]["fits"]:
            raise ValueError("Fit budget exhausted")
        self.fit_counts[arm] += 1
        started = perf_counter()
        print(f"Fitting {arm} {origin}, {len(train_ids)} train, {len(target_ids)} target", flush=True)
        y = labels.loc[train_ids].to_numpy().ravel()
        target = (np.power(1 + y, POWER) - 1) / POWER
        _, estimate = fit(features.loc[train_ids], features.loc[target_ids], target, iterations=160)
        raw = np.power(1 + POWER * estimate.clip(0), 1 / POWER) - 1
        if not np.isfinite(raw).all():
            raise ValueError("Nonfinite inverse-transformed forecast")
        self.timing.append({"arm": arm, "origin": origin, "fit_predict_seconds": perf_counter() - started})
        self.checkpoint()
        return raw.reshape(-1, HORIZON)


def assign_groups(control, catalogue):
    totals = control.groupby(["origin", "sku_id"], as_index=False)[["raw", "actual_units"]].sum()
    totals["actual_quartile"] = pd.qcut(totals["actual_units"], 4, labels=QUARTILES)
    totals = totals.sort_values(["origin", "raw", "sku_id"])
    rank = totals.groupby("origin").cumcount()
    size = totals.groupby("origin")["sku_id"].transform("size")
    totals["predicted_quartile"] = np.asarray(QUARTILES)[(4 * rank // size).to_numpy()]
    groups = totals.set_index("sku_id")[["actual_quartile", "predicted_quartile"]]
    groups["category"] = catalogue.loc[groups.index, "category"]
    return groups


def evaluate(scorer, values, groups):
    data = values.join(groups, on="sku_id", validate="many_to_one")
    subsets = [("pooled", "all", data)]
    for field in ["origin", "week_number", "actual_quartile", "predicted_quartile", "category"]:
        subsets.extend((field, str(value), part) for value, part in data.groupby(field, observed=True))
    rows = []
    for scope, group, part in subsets:
        y = part["actual_units"].to_numpy()
        low, mid, high = part[QUANTILES].to_numpy().T
        assessed = scorer.score(part[KEY + QUANTILES], part[KEY + ["actual_units"]])
        if assessed["n_missing_sku_weeks"] or assessed["n_scored_sku_weeks"] != len(part):
            raise ValueError(f"Scored population differs for {scope}/{group}")
        errors = y[:, None] - part[QUANTILES].to_numpy()
        levels = np.array([0.1, 0.5, 0.9])
        totals = part.groupby("sku_id")[["actual_units", "p50", "raw"]].sum(min_count=1)
        dispersion = np.log1p(totals).std() / np.log1p(totals["actual_units"]).std()
        raw_error = part["raw"] - part["actual_units"]
        raw_present = part["raw"].notna().all()
        rows.append(dict(scope=scope, group=group, skus=assessed["n_scored_skus"],
                         sku_weeks=len(part), actual_units=int(y.sum()), launch_mondays=part["launch_date"].nunique(),
                         raw_wape=raw_error.abs().sum() / y.sum() if raw_present else None,
                         raw_bias=raw_error.sum() / y.sum() if raw_present else None,
                         raw_total_dispersion=dispersion["raw"], p50_sum_dispersion=dispersion["p50"],
                         pinball=np.maximum(levels * errors, (levels - 1) * errors).mean(),
                         mean_width=(high - low).mean(), below_p10=(y < low).mean(), above_p90=(y > high).mean(),
                         **benchmark.official_metrics(assessed)))
    return pd.DataFrame(rows).set_index(["scope", "group"])


def run_purchase(values, scenario_totals, recommend):
    launches = values[["sku_id", "origin"]].drop_duplicates().reset_index(drop=True)
    launches["demand"] = values["actual_units"].to_numpy().reshape(-1, HORIZON).sum(axis=1)
    tables = []
    for short_cost, excess_cost in CONFIG["purchase_costs"]:
        decisions = [recommend(totals, short_cost, excess_cost) for totals in scenario_totals]
        quantity = np.array([decision.units for decision in decisions])
        shortage = (launches["demand"] - quantity).clip(lower=0)
        excess = (quantity - launches["demand"]).clip(lower=0)
        orders = launches.assign(
            shortage_cost=short_cost, excess_cost=excess_cost, quantity=quantity, shortage=shortage, excess=excess,
            loss=short_cost * shortage + excess_cost * excess,
            expected_loss=[decision.expected_loss for decision in decisions])
        tables.append(orders)
    return pd.concat(tables, ignore_index=True)


def summarize_purchase(orders):
    pooled = orders.assign(origin="pooled")
    fields = ["arm", "origin", "shortage_cost", "excess_cost"]
    return pd.concat([pooled, orders]).groupby(fields).agg(
        skus=("sku_id", "size"), mean_order=("quantity", "mean"),
        mean_shortage=("shortage", "mean"), mean_excess=("excess", "mean"),
        mean_expected_loss=("expected_loss", "mean"), mean_loss=("loss", "mean"))


def decide(scorer, control, treatment, uncertainty, purchase):
    limits, checks = CONFIG["gates"], {}

    def check(name, value, comparison):
        value, limit = round(float(value), 12), limits[name]
        passed = {"<=": value <= limit, ">=": value >= limit, ">": value > limit}[comparison]
        checks[name] = dict(observed=value, threshold=limit, comparison=comparison, passed=passed)

    c, t = control.loc[("pooled", "all")], treatment.loc[("pooled", "all")]
    c1, t1 = control.loc[("actual_quartile", "Q1")], treatment.loc[("actual_quartile", "Q1")]
    c4, t4 = control.loc[("actual_quartile", "Q4")], treatment.loc[("actual_quartile", "Q4")]
    check("primary_gain_min", t.primary - c.primary, ">=")
    check("primary_lower_bound_min_exclusive", uncertainty[0], ">")
    check("raw_q4_absolute_bias_reduction_min", abs(c4.raw_bias) - abs(t4.raw_bias), ">=")
    check("p50_q4_absolute_bias_reduction_min", abs(c4.bias) - abs(t4.bias), ">=")
    check("p50_q4_wape_increase_max", t4.wape - c4.wape, "<=")
    check("pooled_wape_increase_max", t.wape - c.wape, "<=")
    check("p50_q1_wape_increase_max", t1.wape - c1.wape, "<=")
    check("p50_q1_positive_bias_increase_max", max(0, t1.bias) - max(0, c1.bias), "<=")
    late = [("origin", origin) for origin in BENCHMARK["origins"][2:]]
    deltas = treatment.loc[late, "wape"] - control.loc[late, "wape"]
    check("each_2026_origin_wape_increase_max", deltas.max(), "<=")
    check("pooled_coverage_gap_increase_max",
          abs(t.coverage - scorer.TARGET_COVERAGE) - abs(c.coverage - scorer.TARGET_COVERAGE), "<=")
    check("pooled_sis_increase_max", t.sis - c.sis, "<=")
    loss_control = purchase.at[("control", "pooled", 3, 1), "mean_loss"]
    loss_treatment = purchase.at[("treatment", "pooled", 3, 1), "mean_loss"]
    check("purchase_3_to_1_relative_loss_increase_max", loss_treatment / loss_control - 1, "<=")
    return dict(decision="eligible_for_separately_approved_blend_screen" if all(x["passed"] for x in checks.values())
                else "end_registered_screen", checks=checks, official_primary_gain_95=uncertainty,
                wape_increase_2026=dict(zip(BENCHMARK["origins"][2:], deltas.tolist(), strict=True)))


def execute(run, evidence):
    if any(CONFIG[field] != phase.CONFIG[field] for field in ["budgets", "bootstrap", "source_revision"]):
        raise ValueError("Inherited control settings differ from registration")
    versions = {"python": platform.python_version()}
    versions.update({name: importlib.metadata.version(name) for name in ("catboost", "numpy", "pandas")})
    evidence["dependencies"] = versions
    if versions != phase.CONFIG["dependencies"]:
        raise ValueError(f"Registered dependency mismatch: {versions}")
    evidence["inputs"] = benchmark.verify_inputs(BENCHMARK["input_manifest"])
    paths = phase.CONFIG["pinned_sha256"] | CONFIG["additional_pinned_sha256"]
    evidence["sources_and_references"] = {name: benchmark.sha256(name) for name in paths}
    if evidence["sources_and_references"] != paths:
        raise ValueError("Reference fingerprint mismatch")
    scorer = benchmark.load_evaluator(BENCHMARK["scorer"])
    truth, evidence["cohorts"] = benchmark.build_truth(BENCHMARK)
    if not Path("research/outputs/advanced").is_dir():
        raise ValueError("Missing archived output directory")
    sys.path.insert(0, str(Path.cwd()))
    from purchase import recommend
    from research.src import data, folds
    from research.src.config import TREE
    from research.src.score import frame
    from research.src.uncertainty import bands

    if TREE != phase.CONFIG["tree"] or folds.DATES[2:6] != BENCHMARK["origins"]:
        raise ValueError("Scientific fit configuration or outer origins differ")
    catalogue, labels, _, calendar, *_ = data.read()
    features = data.features(catalogue, calendar)
    if (not calendar.index.is_unique or features.columns.tolist() != phase.CONFIG["forecast_columns"]
            or not features.index.equals(catalogue.index.repeat(HORIZON))
            or not np.array_equal(features["age"], np.tile(np.arange(1, HORIZON + 1), len(catalogue)))):
        raise ValueError("Unexpected scientific features or ordering")
    seasons = features["imd_season"].to_numpy().reshape(-1, HORIZON)
    transitions = pd.Series((seasons[:, 1:] != seasons[:, :-1]).any(axis=1), index=catalogue.index)
    splits = phase.rolling_splits(data, catalogue, labels, truth, transitions)
    saved, historical = phase.archive_for_parity()
    library = dict(fit=folds.fit, scorer=scorer, frame=frame, bands=bands, saved=saved,
                   archived=historical, parity=evidence["parity"])
    control = phase.arm_predictions(run, "control", features, catalogue, labels, transitions, splits, library)
    keys = pd.MultiIndex.from_frame(control[KEY])
    if not keys.is_unique or not keys.sort_values().equals(saved.index.sort_values()):
        raise phase.ControlMismatch("Pooled control keys differ from archive")
    pooled = phase.parity_report(scorer, control, saved, historical, "pooled")
    evidence["parity"].append(pooled)
    run.write("parity.json", json.dumps(evidence["parity"], indent=2) + "\n")
    run.write("control_predictions.csv", control.to_csv(index=False))
    if not pooled["passed"]:
        raise phase.ControlMismatch("Pooled control parity failed")
    print("Control parity passed for all four origins and pooled. Starting treatment.", flush=True)

    treatment = phase.arm_predictions(run, "treatment", features, catalogue, labels, transitions, splits, library)
    if not control[KEY + ["actual_units"]].equals(treatment[KEY + ["actual_units"]]):
        raise ValueError("Treatment evaluation keys or outcomes differ")
    run.write("treatment_predictions.csv", treatment.to_csv(index=False))
    native = {"control": control, "treatment": treatment}
    ratios = {name: pd.read_csv(run.path / f"{name}_calibration.csv", float_precision="round_trip")["ratio"]
              .to_numpy().reshape(-1, HORIZON) for name in native}
    groups = assign_groups(control, catalogue)
    run.write("diagnostic_groups.csv", groups.to_csv())
    tables, orders = {}, []
    for raw_arm, values in native.items():
        raw = values["raw"].to_numpy().reshape(-1, HORIZON)
        for library_arm, ratio in ratios.items():
            run.checkpoint()
            draws = raw[:, None, :] * ratio
            own = raw_arm == library_arm
            name = raw_arm if own else f"{raw_arm}_raw_{library_arm}_x3"
            quantiles = bands(draws).reshape(-1, len(QUANTILES))
            if own and not np.array_equal(values[QUANTILES], quantiles):
                raise ValueError("Replayed scenario library does not match native forecasts")
            if own:
                orders.append(run_purchase(values, draws.sum(axis=2), recommend).assign(arm=name))
            tables[name] = evaluate(scorer, values.assign(**dict(zip(QUANTILES, quantiles.T, strict=True))), groups)
    for name in ["team_catboost_lightgbm_x3", "frozen_catboost_xgboost_x3"]:
        saved_frame = pd.read_csv(BENCHMARK["references"][name]).set_index(KEY)
        if not saved_frame.index.is_unique or not keys.sort_values().equals(saved_frame.index.sort_values()):
            raise ValueError(f"{name} evaluation keys differ")
        archived = control.drop(columns=QUANTILES + ["raw"]).join(
            saved_frame.reindex(columns=QUANTILES + ["raw"]), on=KEY, validate="one_to_one")
        tables[name] = evaluate(scorer, archived, groups)
    results = pd.concat(orders, ignore_index=True)
    purchase = summarize_purchase(results)
    uncertainty = phase.bootstrap(scorer, control, treatment)
    evidence["result"] = decide(scorer, tables["control"], tables["treatment"], uncertainty, purchase)
    run.write("metrics.csv", pd.concat(tables, names=["arm"]).reset_index().to_csv(index=False))
    run.write("purchase.csv", purchase.reset_index().to_csv(index=False))
    run.write("purchase_orders.csv", results.to_csv(index=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", required=True, type=Path)
    options = parser.parse_args()
    allowed = Path("research/improvement_v2/results/runs") / CONFIG["experiment_id"]
    if options.output_dir.resolve().parent != allowed.resolve():
        parser.error(f"Use a fresh run directory under {allowed}")
    run = Run(options.output_dir)
    evidence = {"command": [sys.executable, "-B", *sys.argv], "source_revision": CONFIG["source_revision"],
                "working_directory": str(Path.cwd()), "system": platform.platform(),
                "processor": platform.processor(), "logical_cpus": os.cpu_count(), "parity": []}
    submission = {str(p): benchmark.sha256(p) for p in Path("submission").rglob("*") if p.is_file()}

    def timeout():
        print("Stopping at the registered wall-time limit.", file=sys.stderr, flush=True)
        os._exit(124)

    timer = threading.Timer(CONFIG["budgets"]["seconds"], timeout)
    timer.daemon = True
    timer.start()
    try:
        for name in ["run_ablation.py", "configuration.json", "README.md"]:
            run.write(name, (HERE / name).read_text(encoding="utf-8"))
        evidence["source_snapshot_sha256"] = {name: benchmark.sha256(run.path / name)
                                             for name in ["run_ablation.py", "configuration.json", "README.md"]}
        execute(run, evidence)
        evidence["status"] = "completed"
    except Exception as error:
        evidence["status"] = "control_parity_failure" if isinstance(error, phase.ControlMismatch) else "blocked"
        evidence["failure"] = f"{type(error).__name__}: {error}"
        raise
    finally:
        evidence["fits"] = run.fit_counts
        evidence["timing"] = run.timing
        evidence["submission_sha256"] = submission
        evidence["submission_unchanged"] = submission == {
            str(p): benchmark.sha256(p) for p in Path("submission").rglob("*") if p.is_file()}
        evidence["pinned_sources_unchanged"] = all(benchmark.sha256(name) == digest
            for name, digest in (phase.CONFIG["pinned_sha256"] | CONFIG["additional_pinned_sha256"]).items())
        evidence["elapsed_seconds"] = round(perf_counter() - run.start, 3)
        evidence["artifact_bytes_before_evidence"] = run.bytes_written
        run.write("evidence.json", json.dumps(evidence, indent=2) + "\n")
        timer.cancel()


if __name__ == "__main__":
    main()
