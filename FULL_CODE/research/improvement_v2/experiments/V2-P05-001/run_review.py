"""Run the registered fixed-forecast buyer review ranking comparison."""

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
FOUNDATION = Path(CONFIG["benchmark_config"])
BENCHMARK = json.loads(FOUNDATION.read_text(encoding="utf-8"))
spec = importlib.util.spec_from_file_location("benchmark", FOUNDATION.with_name("verify.py"))
benchmark = importlib.util.module_from_spec(spec)
spec.loader.exec_module(benchmark)
np, pd = benchmark.np, benchmark.pd
KEY, Q = benchmark.KEY, benchmark.QUANTILES
HORIZON = BENCHMARK["horizon"]
ARCHIVE = Path(CONFIG["phase4_control"])


class Run:
    def __init__(self, path):
        self.path = path
        path.mkdir(parents=True)
        self.start = perf_counter()
        self.bytes = 0

    def write(self, name, contents):
        size = len(contents.encode("utf-8"))
        if self.bytes + size > CONFIG["budget"]["bytes"]:
            raise ValueError("Artifact budget exhausted")
        with (self.path / name).open("x", encoding="utf-8", newline="") as output:
            output.write(contents)
        self.bytes += size


def restore_control(scorer, truth, cohorts, labels, bands, recommend):
    weekly = pd.read_csv(ARCHIVE / "control.csv", converters={col: float for col in [*Q, "raw", "actual"]})
    with np.load(ARCHIVE / "control_scenarios.npz", allow_pickle=False) as saved:
        ids = pd.Index(saved["sku_ids"], name="sku_id")
        totals, ratios = saved["totals"], saved["ratios"]
        calibration_ids = pd.Index(saved["calibration_sku_ids"])
    keys = pd.MultiIndex.from_product([ids, np.arange(1, HORIZON + 1)], names=KEY)
    actual = truth.groupby(KEY)["actual_units"].sum()
    vintages = truth[["sku_id", "origin"]].drop_duplicates().set_index("sku_id")["origin"].reindex(ids)
    if (not ids.is_unique or not keys.equals(pd.MultiIndex.from_frame(weekly[KEY]))
            or not keys.sort_values().equals(actual.index.sort_values())
            or not np.array_equal(actual.reindex(keys), weekly["actual"])
            or not np.array_equal(labels.loc[ids].to_numpy().ravel(), weekly["actual"])
            or vintages.isna().any()):
        raise ValueError("Phase 4 keys or organizer truth differ")
    npaths = CONFIG["paths_per_sku"]
    if (len(calibration_ids) != npaths or not calibration_ids.is_unique
            or not calibration_ids.intersection(ids).empty or ratios.shape != (npaths, HORIZON)
            or totals.shape != (len(ids), npaths)):
        raise ValueError("Phase 4 path populations differ")
    paths = weekly["raw"].to_numpy().reshape(-1, 1, HORIZON) * ratios
    quantiles = bands(paths).reshape(-1, len(Q))
    if (not np.isfinite(totals).all() or (totals < 0).any()
            or not np.array_equal(totals, paths.sum(2)) or not np.array_equal(weekly[Q], quantiles)):
        raise ValueError("Archived quantiles or total scenarios do not replay exactly")
    scorer.validate_submission(weekly[KEY + Q])
    purchase = pd.DataFrame(index=ids)
    purchase["origin"] = vintages
    purchase["actual_total"] = labels.loc[ids].sum(axis=1)
    u, o = CONFIG["purchase_costs"]
    purchase["order"] = [recommend(scenarios, u, o).units for scenarios in totals]
    purchase["shortage"] = (purchase["actual_total"] - purchase["order"]).clip(lower=0)
    purchase["excess"] = (purchase["order"] - purchase["actual_total"]).clip(lower=0)
    purchase["loss"] = u * purchase["shortage"] + o * purchase["excess"]
    low, high = np.quantile(totals, [.1, .9], axis=1)
    purchase["total_p10"], purchase["total_p90"], purchase["width"] = low, high, high - low
    historic = pd.read_csv(ARCHIVE / "metrics.csv").query('model == "control"').set_index("split")
    parity = []
    for origin in ["pooled", *CONFIG["origins"]]:
        picked = ids if origin == "pooled" else vintages.index[vintages.eq(origin)]
        rows = weekly.loc[weekly["sku_id"].isin(picked)]
        truth_rows = rows[KEY + ["actual"]].rename(columns={"actual": "actual_units"})
        official = benchmark.official_metrics(scorer.score(rows[KEY + Q], truth_rows))
        fields = ("primary", "wape", "coverage", "sis")
        mean_loss = purchase.loc[picked, "loss"].mean()
        if (any(official[k] != historic.at[origin, k] for k in fields)
                or abs(mean_loss - historic.at[origin, f"cost_{u}_{o}"]) > CONFIG["historical_costs_abs_tolerance"]
                or (origin != "pooled" and len(picked) != cohorts[origin]["target_skus"])):
            raise ValueError(f"Archived forecast or purchase parity failed at {origin}")
        parity.append(dict(origin=origin, skus=len(picked), sku_weeks=len(rows),
                           mean_loss=mean_loss, official=official))
    return purchase, parity


def rank_review(catalogue, labels, control, data, gower):
    ledger, rankings, support = [], [], []
    history = catalogue.loc[labels.index].sort_index()
    n = CONFIG["neighbors"]
    settings = CONFIG["gower"]
    actual_settings = {"fields": gower.FIELDS, "weights": gower.IMPORTANCE}
    if any(settings[k] != v for k, v in actual_settings.items()):
        raise ValueError("Gower field or weight configuration differs")
    for origin, n_targets, n_bank in zip(CONFIG["origins"], CONFIG["target_skus"], CONFIG["bank_skus"], strict=True):
        target = control.loc[control["origin"].eq(origin), ["origin", "width", "total_p10", "total_p90", "order"]].copy()
        descriptors = catalogue.loc[target.index]
        bank = history.loc[data.eligible(history, origin)]
        max_maturity = bank["launch_date"] + pd.Timedelta(days=CONFIG["maturity_days"])
        if (len(target) != n_targets or len(bank) != n_bank or not max_maturity.le(origin).all()
                or not descriptors["launch_date"].ge(origin).all() or not target.index.intersection(bank.index).empty):
            raise ValueError(f"Target or donor chronology failed at {origin}")
        distance, overlap, _ = gower.gower(descriptors, bank, weighted=settings["weighted"], cycle=settings["cycle"])
        nearest, _ = gower.nearest(distance, n)
        distances = np.take_along_axis(distance, nearest, axis=1)
        overlaps = np.take_along_axis(overlap, nearest, axis=1)
        if (nearest.shape != (n_targets, n) or not np.isfinite(distances).all()
                or (overlaps < settings["minimum_coverage"]).any()
                or (np.diff(np.sort(nearest, axis=1), axis=1) == 0).any()):
            raise ValueError(f"Insufficient unique mature analogues at {origin}")
        analogues = labels.loc[bank.index].sum(axis=1).to_numpy()[nearest]
        bottom, top = np.quantile(np.log1p(analogues), [.25, .75], axis=1)
        target["dispersion"] = top - bottom
        target["analogue_low"], target["analogue_high"] = np.expm1(bottom), np.expm1(top)
        percentiles = (target[["width", "dispersion"]].rank(method="average") - 1) / (len(target) - 1)
        target[["width_percentile", "dispersion_percentile"]] = percentiles.to_numpy()
        target["rank_blend"] = percentiles.to_numpy() @ np.asarray(CONFIG["rank_weights"])
        for arm, feature in (("control", "width"), ("blend", "rank_blend")):
            ordered = target.sort_values([feature, "sku_id"], ascending=[False, True]).index
            position = pd.Series(np.arange(1, len(target) + 1), index=ordered)
            target[f"{arm}_rank"] = position.reindex(target.index)
            target[f"{arm}_review"] = target[f"{arm}_rank"].le(CONFIG["review_slots"])
        target = target.join(descriptors[["sku_name", "launch_date", "category"]], validate="one_to_one")
        rankings.append(target)
        ix = nearest.ravel()
        ledger.append(pd.DataFrame(dict(
            origin=origin, sku_id=np.repeat(target.index, n), analogue_id=bank.index.to_numpy()[ix],
            analogue_launch=bank["launch_date"].to_numpy()[ix], analogue_maturity=max_maturity.to_numpy()[ix],
            neighbour_rank=np.tile(np.arange(1, n + 1), n_targets), distance=distances.ravel(),
            coverage=overlaps.ravel(), observed_eight_week_units=analogues.ravel())))
        support.append(dict(origin=origin, targets=len(target), eligible_bank=len(bank), analogues_per_target=n,
                            latest_bank_maturity=max_maturity.max().date().isoformat()))
    return pd.concat(rankings), pd.concat(ledger, ignore_index=True), support


def evaluate_queue(rankings, orders):
    rows = rankings.join(orders[["actual_total", "shortage", "excess", "loss"]], validate="one_to_one")
    for arm in ("control", "blend"):
        rows[f"{arm}_captured"] = rows["loss"].where(rows[f"{arm}_review"], 0)
    results = []
    groups = [("pooled", rows), *rows.groupby("origin", sort=False)]
    for origin, part in groups:
        total_loss = part["loss"].sum()
        c, t = (part[f"{arm}_captured"].sum() for arm in ("control", "blend"))
        n = CONFIG["review_slots"] * (len(CONFIG["origins"]) if origin == "pooled" else 1)
        if total_loss <= 0 or any(part[f"{arm}_review"].sum() != n for arm in ("control", "blend")):
            raise ValueError("Non-comparable review capacity or loss denominator")
        results.append(dict(origin=origin, skus=len(part), review_slots=n, launch_mondays=part["launch_date"].nunique(),
                            reviewed_by_both=int((part["control_review"] & part["blend_review"]).sum()),
                            total_loss=total_loss, control_captured_loss=c, blend_captured_loss=t,
                            control_share=c / total_loss, blend_share=t / total_loss, share_gain=(t - c) / total_loss))
    results = pd.DataFrame(results).set_index("origin")
    bootstrap = CONFIG["bootstrap"]
    rng = np.random.default_rng(bootstrap["seed"])
    draws = bootstrap["draws"]
    paired = np.zeros((draws, 3))
    for _, part in rows.groupby("origin", sort=True):
        days = part.groupby("launch_date")[["loss", "control_captured", "blend_captured"]].sum().to_numpy()
        paired += days[rng.integers(len(days), size=(draws, len(days)))].sum(axis=1)
    if (paired[:, 0] <= 0).any():
        raise ValueError("Zero-loss resample cannot support loss shares")
    limits = np.quantile((paired[:, 2] - paired[:, 1]) / paired[:, 0], [.025, .975]).tolist()
    observed_gain = float(results.at["pooled", "share_gain"])
    wins = int((results.loc[CONFIG["origins"], "share_gain"] > 0).sum())
    gates = CONFIG["gates"]
    checks = dict(pooled_gain_passed=observed_gain >= gates["pooled_loss_share_gain"],
                  origin_count_passed=wins >= gates["origins_with_strict_gain"])
    return rows, results, dict(pooled_share_gain=observed_gain, origins_with_strict_gain=wins,
                               paired_historical_95=limits, checks=checks, all_passed=all(checks.values()))


def execute(run, evidence, protected):
    versions = {"python": platform.python_version()}
    versions.update({name: importlib.metadata.version(name) for name in ("numpy", "pandas")})
    evidence["dependencies"] = versions
    if (versions != CONFIG["dependencies"] or BENCHMARK["origins"] != CONFIG["origins"]
            or BENCHMARK["min_age_days"] != CONFIG["maturity_days"]):
        raise ValueError("Dependencies or split settings differ from registration")
    pins = CONFIG["pinned_sha256"] | {str(ARCHIVE / file): sha for file, sha in CONFIG["phase4_pinned_sha256"].items()}
    if {name: benchmark.sha256(name) for name in pins} != pins:
        raise ValueError("Protected archived source or forecast hash differs")
    protected.update(pins)
    inputs = benchmark.verify_inputs(BENCHMARK["input_manifest"])
    protected.update(inputs)
    metadata = json.loads((ARCHIVE / "metadata.json").read_text(encoding="utf-8"))
    if (metadata["revision"] != CONFIG["source_revision"] or metadata["inputs"] != inputs
            or metadata["archive_sha256"] != pins[str(ARCHIVE / "control.csv")]
            or metadata["source_sha256"] != pins["research/improvement_v2/experiments/phase4_sales/run_screen.py"]):
        raise ValueError("Phase 4 control provenance mismatch")
    if not Path("research/outputs").is_dir():
        raise ValueError("Historical output directory is missing")
    sys.path.insert(0, str(Path.cwd()))
    from purchase import recommend
    from research.src import data, gower
    from research.src.uncertainty import bands

    scorer = benchmark.load_evaluator(BENCHMARK["scorer"])
    truth, cohorts = benchmark.build_truth(BENCHMARK)
    catalogue, labels, *_ = data.read()
    control, evidence["snapshot_parity"] = restore_control(scorer, truth, cohorts, labels, bands, recommend)
    rankings, donors, evidence["analogue_support"] = rank_review(catalogue, labels, control, data, gower)
    if not rankings.index.equals(control.index):
        raise ValueError("Review comparison changed the evaluation population")
    print("Phase 4 forecast and purchase parity plus chronological analogue checks passed.", flush=True)
    comparisons, result, evidence["decision"] = evaluate_queue(rankings, control)
    for name, frame in {"purchase_reference.csv": control, "rankings.csv": comparisons,
                        "analogue_ledger.csv": donors.set_index("sku_id"), "review_metrics.csv": result}.items():
        run.write(name, frame.to_csv())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    output = parser.parse_args().output_dir
    if output.resolve().parent != (Path("research/improvement_v2/results/runs") / CONFIG["experiment_id"]).resolve():
        parser.error("Use a fresh run directory under this experiment's results directory")
    run = Run(output)
    evidence = dict(command=[sys.executable, "-B", *sys.argv], source_revision=CONFIG["source_revision"],
                    environment=platform.platform(), processor=platform.processor(), working_directory=str(Path.cwd()),
                    budget=CONFIG["budget"], model_fits=0)
    timer = threading.Timer(CONFIG["budget"]["seconds"], lambda: os._exit(124))
    timer.daemon = True
    timer.start()
    protected = {}
    try:
        for folder in ("submission", CONFIG["candidate_snapshot"]):
            path = Path(folder)
            if not path.is_dir():
                raise ValueError(f"Missing protected snapshot {folder}")
            protected.update({str(file): benchmark.sha256(file) for file in path.rglob("*") if file.is_file()})
        for file in ("README.md", "configuration.json", "run_review.py"):
            run.write(file, (HERE / file).read_text(encoding="utf-8"))
        evidence["source_sha256"] = {file.name: benchmark.sha256(file) for file in output.iterdir()}
        execute(run, evidence, protected)
        evidence["status"] = "completed"
    except Exception as error:
        evidence["status"] = "blocked"
        evidence["failure"] = f"{type(error).__name__}: {error}"
        raise
    finally:
        evidence["protected_sha256"] = protected
        evidence["protected_unchanged"] = all(benchmark.sha256(path) == h for path, h in protected.items())
        evidence["elapsed_seconds"] = round(perf_counter() - run.start, 3)
        evidence["bytes_before_evidence"] = run.bytes
        run.write("evidence.json", json.dumps(evidence, indent=2) + "\n")
        timer.cancel()


if __name__ == "__main__":
    main()
