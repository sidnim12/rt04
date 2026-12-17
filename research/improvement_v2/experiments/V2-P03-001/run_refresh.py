"""Replay the scientific control and score the single registered X3 refresh."""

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
ARCHIVE = Path(CONFIG["control_run"])
spec = importlib.util.spec_from_file_location(
    "phase2_reporting", Path(CONFIG["quarter_power_experiment"]) / "run_ablation.py")
phase2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(phase2)
np, pd = phase2.np, phase2.pd
phase, benchmark = phase2.phase, phase2.benchmark
BENCHMARK, KEY, QUANTILES, HORIZON = phase2.BENCHMARK, phase2.KEY, phase2.QUANTILES, phase2.HORIZON
ORIGINS, PRIMARY = BENCHMARK["origins"], CONFIG["primary_origins"]
SIZE, MATURITY = CONFIG["library_size"], pd.Timedelta(days=CONFIG["label_maturity_days"])


class Run:
    def __init__(self, path):
        self.path = path
        path.mkdir(parents=True)
        self.start = perf_counter()
        self.bytes = 0

    def write(self, name, contents):
        size = len(contents.encode("utf-8"))
        if self.bytes + size > CONFIG["budgets"]["bytes"]:
            raise ValueError("Registered artifact budget exhausted")
        with (self.path / name).open("x", encoding="utf-8", newline="") as output:
            output.write(contents)
        self.bytes += size


def read_archive(name, extra):
    return pd.read_csv(ARCHIVE / name, converters={k: float for k in ["raw", "actual_units", *extra]})


def ordered_keys(panel):
    ids = panel["sku_id"].drop_duplicates()
    expected = pd.MultiIndex.from_product([ids, np.arange(1, HORIZON + 1)], names=KEY)
    numeric = panel[["raw", "actual_units"]].to_numpy()
    if (not expected.equals(pd.MultiIndex.from_frame(panel[KEY]))
            or not np.isfinite(numeric).all() or (numeric < 0).any()):
        raise ValueError("Unexpected keys, ordering or values in archived eight-week trajectories")
    return expected


def verify_lineage(cohorts, protected):
    evidence = json.loads((ARCHIVE / "evidence.json").read_text(encoding="utf-8"))
    old = Path(CONFIG["earlier_control_run"])
    names = ("control_predictions.csv", "control_calibration.csv")
    for name in names:
        same = benchmark.sha256(old / name) == protected[str(ARCHIVE / name)]
        if not same:
            raise ValueError(f"Independent archived control replay differs for {name}")
    source_origins = [cohorts["calibration"]["start"], *ORIGINS]
    fit_counts = [cohorts["calibration"]["eligible_train_skus"],
                  *[cohorts[origin]["eligible_train_skus"] for origin in ORIGINS]]
    timings = [item["origin"] for item in evidence["timing"] if item["arm"] == "control"]
    old_config = phase.CONFIG
    if (evidence["status"] != "completed" or evidence["source_revision"] != CONFIG["archived_model_source_revision"]
            or evidence["cohorts"] != cohorts or evidence["fits"]["control"] != len(source_origins)
            or timings != source_origins or fit_counts != [old_config["calibration_train_skus"],
                                                         *old_config["outer_train_skus"]]
            or not all(check["passed"] for check in evidence["parity"])):
        raise ValueError("Archived snapshot execution is inconsistent with verified cohort chronology")
    return dict(source_revision=evidence["source_revision"], archived_fits=timings,
                eligible_train_skus=fit_counts, earlier_byte_identical_archive=str(old))


def verify_labels(control, cal, catalogue, truth, cohorts):
    outer_keys, cal_keys = ordered_keys(control), ordered_keys(cal)
    observed = control.set_index(KEY)
    national = truth.groupby(KEY)["actual_units"].sum()
    if (not outer_keys.sort_values().equals(national.index.sort_values())
            or not np.array_equal(national.reindex(outer_keys), observed["actual_units"])
            or not control["sku_id"].map(catalogue["launch_date"]).equals(control["launch_date"])):
        raise ValueError("Archived evaluation data disagree with independent truth")
    old = cohorts["calibration"]
    cal_ids = cal["sku_id"].drop_duplicates()
    expected = catalogue.loc[catalogue["launch_date"].between(old["start"], old["end_exclusive"],
                                                              inclusive="left")].index
    if (len(cal_ids) != SIZE or set(cal_ids) != set(expected)
            or set(cal_ids).intersection(control["sku_id"])):
        raise ValueError("Unexpected fixed library SKU population")
    sales = pd.read_csv("data/weekly_sales_history.csv",
                        usecols=["sku_id", "week_start", "units_sold"], parse_dates=["week_start"])
    sales = sales.loc[sales["sku_id"].isin(cal_ids)].copy()
    sales["week_number"] = (sales["week_start"] - sales["sku_id"].map(catalogue["launch_date"])).dt.days // 7 + 1
    national_cal = sales.groupby(KEY)["units_sold"].agg(["size", "sum"]).reindex(cal_keys)
    if (not national_cal["size"].eq(BENCHMARK["cluster_count"]).all()
            or not np.array_equal(national_cal["sum"], cal["actual_units"])
            or not np.array_equal(cal["ratio"], cal["actual_units"] / cal["raw"].clip(lower=1))):
        raise ValueError("Archived fixed-library labels or ratios fail identity checks")


def select_libraries(control, cal, catalogue, cohorts):
    donors = control[["sku_id", "origin", "launch_date"]].drop_duplicates().set_index("sku_id")
    fixed = catalogue.loc[cal["sku_id"].drop_duplicates(), ["launch_date"]].assign(
        origin=cohorts["calibration"]["start"])
    for pool in (donors, fixed):
        pool["mature_date"] = pool["launch_date"] + MATURITY
        if not pool.index.is_unique or not (pd.to_datetime(pool["origin"]) <= pool["launch_date"]).all():
            raise ValueError("Donor history was not forecast at or before launch")
    ratio = control.assign(ratio=control["actual_units"] / control["raw"].clip(lower=1)).pivot(
        index="sku_id", columns="week_number", values="ratio")
    libraries, selected, trace = {}, [], {}
    for origin in ORIGINS:
        end = cohorts[origin]["end_exclusive"]
        target = donors.loc[donors["origin"].eq(origin)]
        if (len(target) != cohorts[origin]["target_skus"]
                or not target["launch_date"].between(origin, end, inclusive="left").all()):
            raise ValueError(f"Archived target boundary mismatch at {origin}")
        eligible = donors.loc[donors["origin"].lt(origin) & donors["mature_date"].le(origin)]
        refresh = len(eligible) >= SIZE
        bank = (eligible.sort_values(["launch_date", "sku_id"], ascending=[False, True]).head(SIZE)
                if refresh else fixed)
        audit = dict(eligible=len(eligible), mondays=bank["launch_date"].nunique(),
                     source_origins=bank["origin"].value_counts().to_dict())
        if (audit != CONFIG["donors"][origin] or refresh != (origin in PRIMARY)
                or not bank["mature_date"].le(origin).all() or not target.index.intersection(bank.index).empty):
            raise ValueError(f"Donor eligibility or support mismatch at {origin}")
        libraries[origin] = (ratio.loc[bank.index].to_numpy() if refresh
                             else cal["ratio"].to_numpy().reshape(-1, HORIZON))
        if libraries[origin].shape != (SIZE, HORIZON) or not np.isfinite(libraries[origin]).all():
            raise ValueError(f"Incomplete ratio trajectories at {origin}")
        selected.append(bank.rename_axis("sku_id").reset_index().rename(columns={"origin": "source_origin"})
                        .assign(target_origin=origin, selection_index=np.arange(1, SIZE + 1), refreshed=refresh))
        trace[origin] = dict(**audit, first_launch=bank["launch_date"].min().date().isoformat(),
                             last_launch=bank["launch_date"].max().date().isoformat(),
                             latest_maturity=bank["mature_date"].max().date().isoformat())
    return libraries, pd.concat(selected, ignore_index=True), trace


def apply_libraries(control, libraries, bands):
    forecasts, totals = [], []
    for origin in ORIGINS:
        rows = control.loc[control["origin"].eq(origin)]
        paths = rows["raw"].to_numpy().reshape(-1, 1, HORIZON) * libraries[origin]
        quantiles = bands(paths).reshape(-1, 3)
        forecasts.append(rows.assign(**dict(zip(QUANTILES, quantiles.T, strict=True))))
        totals.append(paths.sum(axis=2))
    forecasts = pd.concat(forecasts, ignore_index=True)
    if not control[KEY].equals(forecasts[KEY]):
        raise ValueError("Forecast keys changed during library application")
    return forecasts, np.concatenate(totals)


def total_diagnostics(values, scenarios):
    rows = values[["sku_id", "origin", "launch_date"]].drop_duplicates().reset_index(drop=True)
    rows["actual_total"] = values["actual_units"].to_numpy().reshape(-1, HORIZON).sum(axis=1)
    rows[["total_p10", "total_p50", "total_p90"]] = np.quantile(scenarios, [.1, .5, .9], axis=1).T
    rows["below_total_p10"] = rows["actual_total"] < rows["total_p10"]
    rows["above_total_p90"] = rows["actual_total"] > rows["total_p90"]
    rows["total_covered"] = ~(rows["below_total_p10"] | rows["above_total_p90"])
    return rows.assign(total_width=rows["total_p90"] - rows["total_p10"])


def decide(scorer, metrics, purchase, interval):
    gates, checks = CONFIG["gates"], {}

    def check(label, value, gate, operator="<="):
        value, threshold = round(float(value), 12), gates[gate]
        passed = {"<=": value <= threshold, ">=": value >= threshold, ">": value > threshold}[operator]
        checks[label] = dict(value=value, comparison=operator, threshold=threshold, passed=passed)

    c, t = [metrics[arm].loc[("primary_2026", "all")] for arm in ("control", "refresh")]
    check("official_gain", t.primary - c.primary, "primary_gain_min", ">=")
    check("official_ci_lower", interval[0], "primary_ci_lower_exclusive", ">")
    check("pooled_wape", t.wape - c.wape, "primary_wape_increase_max")
    check("coverage_gap", abs(t.coverage - scorer.TARGET_COVERAGE) - abs(c.coverage - scorer.TARGET_COVERAGE),
          "coverage_gap_increase_max")
    check("scaled_interval_score", t.sis - c.sis, "sis_increase_max")
    for origin in PRIMARY:
        effect = metrics["refresh"].at[("origin", origin), "wape"] - metrics["control"].at[("origin", origin), "wape"]
        check(f"wape_{origin}", effect, "each_2026_wape_increase_max")
        loss = purchase.at[(origin, 3, 1), "relative_loss_change"]
        check(f"purchase_3to1_{origin}", loss, "each_2026_3to1_loss_relative_increase_max")
    for u, o in CONFIG["purchase_costs"]:
        gate = "pooled_3to1_loss_relative_increase_max" if (u, o) == (3, 1) else "pooled_other_loss_relative_increase_max"
        check(f"purchase_{u}to{o}_primary", purchase.at[("primary_2026", u, o), "relative_loss_change"], gate)
    return dict(checks=checks, official_gain_95=interval, all_passed=all(x["passed"] for x in checks.values()))


def execute(run, evidence, protected):
    versions = {"python": platform.python_version()}
    versions.update({name: importlib.metadata.version(name) for name in ("pandas", "numpy")})
    evidence["dependencies"] = versions
    if (versions != CONFIG["dependencies"] or CONFIG["bootstrap"] != phase.CONFIG["bootstrap"]
            or CONFIG["purchase_costs"] != phase2.CONFIG["purchase_costs"]
            or CONFIG["label_maturity_days"] != BENCHMARK["min_age_days"]):
        raise ValueError("Dependencies or inherited policy differ from registration")
    protected.update(benchmark.verify_inputs(BENCHMARK["input_manifest"]))
    pins = phase.CONFIG["pinned_sha256"] | phase2.CONFIG["additional_pinned_sha256"] | CONFIG["pinned_sha256"]
    pins.update({str(ARCHIVE / name): h for name, h in CONFIG["pinned_run_files"].items()})
    if {path: benchmark.sha256(path) for path in pins} != pins:
        raise ValueError("Source or archived evidence fingerprint mismatch")
    protected.update(pins)
    scorer = benchmark.load_evaluator(BENCHMARK["scorer"])
    sys.path.insert(0, str(Path.cwd()))
    from purchase import recommend
    from research.src.uncertainty import bands

    truth, cohorts = benchmark.build_truth(BENCHMARK)
    evidence["cohorts"] = cohorts
    evidence["lineage"] = verify_lineage(cohorts, protected)
    catalogue = pd.read_csv("data/sku_attributes_history.csv", parse_dates=["launch_date"]).set_index("sku_id")
    control = read_archive("control_predictions.csv", QUANTILES)
    control["launch_date"] = pd.to_datetime(control["launch_date"])
    cal = read_archive("control_calibration.csv", ["ratio"])
    verify_labels(control, cal, catalogue, truth, cohorts)
    primary = control["origin"].isin(PRIMARY)
    primary_rows = control.loc[primary]
    if (len(primary_rows) != CONFIG["primary_skus"] * HORIZON
            or primary_rows["launch_date"].nunique() != CONFIG["primary_mondays"]):
        raise ValueError("Primary evaluation support differs from registration")
    libraries, donors, evidence["donor_support"] = select_libraries(control, cal, catalogue, cohorts)
    fixed = {origin: cal["ratio"].to_numpy().reshape(SIZE, HORIZON) for origin in ORIGINS}
    replay, control_totals = apply_libraries(control, fixed, bands)
    saved, historical = phase.archive_for_parity()
    if not saved.index.is_unique or not saved.index.sort_values().equals(ordered_keys(control).sort_values()):
        raise phase.ControlMismatch("Official control archive keys differ")
    checks = [phase.parity_report(scorer, replay.loc[replay["origin"].eq(origin)], saved, historical, origin)
              for origin in ORIGINS] + [phase.parity_report(scorer, replay, saved, historical, "pooled")]
    evidence["parity"] = checks
    if (not replay[QUANTILES].equals(control[QUANTILES])
            or not all(row["passed"] and not any(row["max_error"].values()) and not any(row["metric_deltas"].values())
                       for row in checks)):
        raise phase.ControlMismatch("Exact parity failed against archived control quantiles or official metrics")
    run.write("parity.json", json.dumps(checks, indent=2) + "\n")
    baseline_orders = phase2.run_purchase(replay, control_totals, recommend)
    historical_orders = pd.read_csv(ARCHIVE / "purchase_orders.csv")
    order_cols = ["sku_id", "origin", "shortage_cost", "excess_cost", "quantity", "loss"]
    if not np.array_equal(baseline_orders[order_cols], historical_orders.loc[
            historical_orders["arm"].eq("control"), order_cols]):
        raise phase.ControlMismatch("Control purchase quantities or realized costs differ")
    evidence["purchase_parity_rows"] = len(baseline_orders)
    print("Exact weekly, metric and purchase parity passed. Applying the single registered refresh.", flush=True)

    refresh, refresh_totals = apply_libraries(control, libraries, bands)
    if (not refresh.loc[~primary, QUANTILES].equals(replay.loc[~primary, QUANTILES])
            or not np.array_equal(refresh_totals[~primary.to_numpy()[::HORIZON]],
                                  control_totals[~primary.to_numpy()[::HORIZON]])):
        raise ValueError("Fallback changed an unaffected origin")
    scorer.validate_submission(refresh[KEY + QUANTILES])
    arms = {"control": replay, "refresh": refresh}
    groups = phase2.assign_groups(control, catalogue)
    cuts = cal.groupby("sku_id")["raw"].sum().quantile([.25, .5, .75]).tolist()
    groups["predicted_quartile"] = pd.cut(control.groupby("sku_id")["raw"].sum(), [-np.inf, *cuts, np.inf],
                                          labels=phase2.QUARTILES)
    evidence["predicted_volume_cuts"] = cuts
    metrics = {}
    for arm, values in arms.items():
        full = phase2.evaluate(scorer, values, groups).reset_index()
        part = phase2.evaluate(scorer, values.loc[primary], groups).reset_index()
        part = part.loc[part["scope"].ne("origin")].copy()
        part["scope"] = ("primary_2026_" + part["scope"]).replace("primary_2026_pooled", "primary_2026")
        full["panel"] = "full_historical"
        part["panel"] = "primary_2026"
        metrics[arm] = pd.concat([full, part]).set_index(["scope", "group"])
    orders = pd.concat([baseline_orders.assign(arm="control"),
                       phase2.run_purchase(refresh, refresh_totals, recommend).assign(arm="refresh")], ignore_index=True)
    cost = phase2.summarize_purchase(orders)
    primary_cost = phase2.summarize_purchase(orders.loc[orders["origin"].isin(PRIMARY)]).xs("pooled", level="origin")
    cost = pd.concat([cost.reset_index(), primary_cost.reset_index().assign(origin="primary_2026")]).set_index(
        ["arm", "origin", "shortage_cost", "excess_cost"])
    deltas = cost.loc["refresh"].add_prefix("refresh_").join(cost.loc["control"].add_prefix("control_"))
    deltas["mean_loss_change"] = deltas["refresh_mean_loss"] - deltas["control_mean_loss"]
    deltas["relative_loss_change"] = deltas["mean_loss_change"] / deltas["control_mean_loss"]
    totals = pd.concat([total_diagnostics(replay, control_totals).assign(arm="control"),
                       total_diagnostics(refresh, refresh_totals).assign(arm="refresh")], ignore_index=True)
    diagnostics = pd.concat([totals, totals.assign(origin="pooled"),
                             totals.loc[totals["origin"].isin(PRIMARY)].assign(origin="primary_2026")])
    summary = diagnostics.groupby(["arm", "origin"]).agg(
        skus=("sku_id", "size"), coverage=("total_covered", "mean"), below_p10=("below_total_p10", "mean"),
        above_p90=("above_total_p90", "mean"), mean_width=("total_width", "mean"))
    interval = phase.bootstrap(scorer, primary_rows.reset_index(drop=True), refresh.loc[primary].reset_index(drop=True))
    evidence["decision"] = decide(scorer, metrics, deltas, interval)
    outputs = {
        "donors.csv": donors.to_csv(index=False),
        "forecast_metrics.csv": pd.concat(metrics, names=["arm"]).reset_index().to_csv(index=False),
        "refresh_predictions.csv": refresh.to_csv(index=False),
        "purchase_metrics.csv": deltas.reset_index().to_csv(index=False),
        "purchase_orders.csv": orders.to_csv(index=False),
        "total_demand_metrics.csv": summary.reset_index().to_csv(index=False),
        "sku_total_quantiles.csv": totals.to_csv(index=False),
    }
    for name, content in outputs.items():
        run.write(name, content)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    path = parser.parse_args().output_dir
    if path.resolve().parent != (Path("research/improvement_v2/results/runs") / CONFIG["experiment_id"]).resolve():
        parser.error("Use a fresh run directory under this experiment's results directory")
    run = Run(path)
    evidence = dict(command=[sys.executable, "-B", *sys.argv], source_revision=CONFIG["source_revision"],
                    working_directory=str(Path.cwd()), system=platform.platform(), processor=platform.processor(),
                    budgets=CONFIG["budgets"], model_fits=0)

    def timeout():
        print("Stopping at the registered runtime limit.", file=sys.stderr, flush=True)
        os._exit(124)

    timer = threading.Timer(CONFIG["budgets"]["seconds"], timeout)
    timer.daemon = True
    timer.start()
    protected = {}
    try:
        for folder in ("submission", CONFIG["working_candidate_snapshot"]):
            base = Path(folder)
            if not base.is_dir():
                raise ValueError(f"Missing protected snapshot {folder}")
            protected.update({str(p): benchmark.sha256(p) for p in base.rglob("*") if p.is_file()})
        for name in ("README.md", "configuration.json", "run_refresh.py"):
            run.write(name, (HERE / name).read_text(encoding="utf-8"))
        evidence["source_snapshot_sha256"] = {name: benchmark.sha256(path / name)
                                             for name in ("README.md", "configuration.json", "run_refresh.py")}
        execute(run, evidence, protected)
        evidence["status"] = "completed"
    except Exception as error:
        evidence["status"] = "control_parity_failure" if isinstance(error, phase.ControlMismatch) else "blocked"
        evidence["failure"] = f"{type(error).__name__}: {error}"
        raise
    finally:
        evidence["protected_sha256"] = protected
        evidence["protected_unchanged"] = all(benchmark.sha256(name) == digest for name, digest in protected.items())
        evidence["elapsed_seconds"] = round(perf_counter() - run.start, 3)
        evidence["artifact_bytes_before_evidence"] = run.bytes
        run.write("evidence.json", json.dumps(evidence, indent=2) + "\n")
        timer.cancel()


if __name__ == "__main__":
    main()
