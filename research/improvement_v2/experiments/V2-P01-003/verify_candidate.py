"""Stage and verify one fresh CatBoost/LightGBM candidate replay."""

import argparse
from contextlib import redirect_stdout
import importlib.metadata
import importlib.util
import io
import json
import os
from pathlib import Path
import platform
import runpy
import shutil
import sys
import threading
from time import perf_counter
from unittest.mock import patch


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
CONFIG = json.loads((HERE / "configuration.json").read_text(encoding="utf-8"))
BENCH = HERE.parent / "V2-P00-001"
spec = importlib.util.spec_from_file_location("rt04_archive_checks", BENCH / "verify.py")
archive = importlib.util.module_from_spec(spec)
spec.loader.exec_module(archive)
import numpy as np
import pandas as pd


KEY = archive.KEY
QUANTILES = archive.QUANTILES
TOL = CONFIG["tolerance"]
POLICIES = [(1, 3), (1, 1), (2, 1), (3, 1), (5, 1)]


def ensure(test, message):
    if not test:
        raise ValueError(message)


def fingerprints(expected, base):
    observed = {name: archive.sha256(base / name) for name in expected}
    ensure(observed == expected, "Pinned source or artifact fingerprint differs")
    return observed


def stage_checkout(run_dir, inputs):
    code = run_dir / "FULL_CODE"
    code.mkdir()
    for name in [*CONFIG["source_sha256"], *inputs]:
        target = code / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, target)
    shutil.copyfile(ROOT / CONFIG["input_manifest"], code / "inputs.sha256")
    shutil.copyfile(HERE / "generate_candidate.py", code / "generate_candidate.py")
    shutil.copyfile(HERE / "PREVIEW_README.md", run_dir / "README.md")
    (run_dir / ".gitignore").write_text("data/\nmodels/\n.env\n.venv/\nnode_modules/\n"
                                      "rehearsal/\n__pycache__/\n", encoding="utf-8")
    fingerprints(CONFIG["source_sha256"] | inputs, code)
    return code


def compare_legacy(generated, truth, evidence):
    import evaluate as scorer

    saved = ROOT / "research/outputs/accuracy"
    reference_score = {}
    metrics = ["wape", "primary", "coverage", "sis", "raw_wape", "total_wape",
               "cost_1_1", "cost_3_1", "cost_1_3"]
    for model in ["inner_blend", "price_correction"]:
        result = pd.read_csv(generated / f"{model}.csv")
        values = result.set_index(KEY).sort_index()
        ensure(values.index.equals(truth.index) and np.array_equal(values.actual, truth),
               f"{model} rolling keys or independently reconstructed actuals differ")
        proof = scorer.score(scorer.validate_submission(result.copy()),
                             truth.rename("actual_units").reset_index())
        expected = pd.read_csv(saved / f"{model}_metrics.csv").iloc[0]
        observed = pd.read_csv(generated / f"{model}_metrics.csv").iloc[0]
        np.testing.assert_allclose(observed[metrics].to_numpy(dtype=float),
                                   expected[metrics].to_numpy(dtype=float), **TOL)
        direct = archive.official_metrics(proof)
        np.testing.assert_allclose([direct[k] for k in ["primary", "wape", "coverage", "sis"]],
                                   expected[["primary", "wape", "coverage", "sis"]].to_numpy(dtype=float), **TOL)
        new_forecasts = scorer.validate_submission(pd.read_csv(generated / f"{model}_incoming.csv"))
        old_forecasts = pd.read_csv(saved / f"{model}_incoming.csv")
        pd.testing.assert_frame_equal(new_forecasts, old_forecasts, **TOL)
        ensure(len(new_forecasts) == 1200, "Incoming archive must contain 1,200 rows")
        reference_score[model] = direct

    archived = pd.read_csv(saved / "inner_blend.csv").set_index(KEY).sort_index()
    replayed = pd.read_csv(generated / "inner_blend.csv").set_index(KEY).sort_index()
    pd.testing.assert_frame_equal(replayed, archived, **TOL)
    for name in ["inner_blend_orders", "inner_blend_drivers", "inner_blend_review", "inner_blend_allocation"]:
        pd.testing.assert_frame_equal(pd.read_csv(generated / f"{name}.csv"),
                                       pd.read_csv(saved / f"{name}.csv"), **TOL)
    frozen = pd.read_csv(saved / "frozen_reference.csv").set_index(KEY).sort_index()
    ensure(frozen.index.equals(truth.index), "Frozen performance reference key mismatch")
    evidence["official_historical_metrics"] = reference_score
    evidence["frozen_performance_reference"] = archive.official_metrics(
        scorer.score(scorer.validate_submission(frozen.reset_index()), truth.rename("actual_units").reset_index()))
    ensure(evidence["frozen_performance_reference"]["primary"] == 0.715236,
           "Frozen performance archive score differs")
    evidence["legacy_parity"] = "passed"


def verify_buyer(candidate, legacy, evidence):
    import decide
    import evaluate as scorer
    from purchase import recommend

    sku = pd.read_csv("data/new_skus.csv").set_index("sku_id")
    clusters = pd.read_csv("data/store_clusters.csv")["cluster_id"]
    expected = pd.MultiIndex.from_product([sku.index, range(1, 9)], names=KEY).sort_values()
    forecast = scorer.validate_submission(pd.read_csv(candidate / "forecasts.csv")).set_index(KEY).sort_index()
    ensure(forecast.index.equals(expected), "Forecasts must cover the exact incoming SKU-week lattice")
    paths = np.load(candidate / "weekly_scenarios.npz", allow_pickle=False)
    with paths:
        ids, draws = paths["sku_ids"], paths["draws"]
    ensure(draws.shape == (150, 123, 8) and np.isfinite(draws).all() and (draws >= 0).all()
           and set(ids) == set(sku.index), "Invalid weekly scenario snapshot")
    draw_keys = pd.MultiIndex.from_product([ids, range(1, 9)], names=KEY)
    np.testing.assert_allclose(forecast.loc[draw_keys], np.quantile(draws, [0.1, 0.5, 0.9], axis=1)
                               .transpose(1, 2, 0).reshape(-1, 3), **TOL)
    totals = pd.read_csv(candidate / "scenario_totals.csv", index_col="sku_id").loc[ids]
    np.testing.assert_allclose(totals, draws.sum(axis=2), **TOL)
    earlier_totals = pd.read_csv(ROOT / "data/demo/scenario_totals.csv", index_col="sku_id").loc[ids]
    np.testing.assert_allclose(totals, earlier_totals, **TOL)
    ratios = pd.read_csv(candidate / "calibration_ratios.csv", index_col="sku_id")
    ensure(ratios.shape == (123, 8) and ratios.index.is_unique, "Expected 123 ordered calibration paths")
    drivers = pd.read_csv(candidate / "inner_blend_drivers.csv").set_index(KEY).sort_index()
    ensure(drivers.index.equals(expected), "Missing driver rows")
    np.testing.assert_allclose(drivers.p50, forecast.p50, **TOL)
    np.testing.assert_allclose(drivers.before_calibration,
                               0.5 * drivers.catboost_units + 0.5 * drivers.lightgbm_units, **TOL)
    raw = drivers.loc[draw_keys, "before_calibration"].to_numpy().reshape(150, 8)
    np.testing.assert_allclose(draws, raw[:, None, :] * ratios.to_numpy()[None, :, :], **TOL)

    orders = pd.read_csv(candidate / "inner_blend_orders.csv").set_index("sku_id")
    ensure(orders.index.is_unique and set(orders.index) == set(ids), "Invalid buy table keys")
    old_orders = pd.read_csv(legacy / "inner_blend_orders.csv").set_index("sku_id").loc[ids]
    differences = {}
    for u, o in POLICIES:
        policies = [recommend(row, u, o) for row in totals.to_numpy()]
        current = orders.loc[ids, f"buy_{u}_{o}"].to_numpy()
        ensure(np.array_equal(current, [p.units for p in policies]), f"Order rule mismatch at {u}:{o}")
        np.testing.assert_allclose(orders.loc[ids, f"expected_loss_{u}_{o}"],
                                   [p.expected_loss for p in policies], atol=1e-6, rtol=0)
        differences[f"{u}:{o}"] = int(np.count_nonzero(current != old_orders[f"buy_{u}_{o}"].to_numpy()))
    review = pd.read_csv(candidate / "inner_blend_review.csv").set_index("sku_id")
    ensure(review.index.equals(orders.nlargest(10, "width").index)
           and review.name.equals(sku.loc[review.index, "sku_name"])
           and review["reason"].str.strip().ne("").all()
           and review.buy_1_1.equals(orders.loc[review.index, "buy_1_1"]), "Review list incoherent")
    allocation = pd.read_csv(candidate / "inner_blend_allocation.csv")
    alloc_key = pd.MultiIndex.from_frame(allocation[["sku_id", "cluster_id"]]).sort_values()
    ensure(alloc_key.equals(pd.MultiIndex.from_product([sku.index, clusters]).sort_values())
           and allocation.buy_qty.ge(0).all() and allocation.buy_qty.mod(1).eq(0).all()
           and allocation.groupby("sku_id").buy_qty.sum().sort_index().equals(orders.buy_1_1.sort_index()),
           "Allocation lattice or national buy conservation differs")

    demo = []
    with patch.object(decide, "DATA", candidate):
        for cost in (1, 1.7, 3):
            stream = io.StringIO()
            with patch.object(sys, "argv", ["decide.py", "SKU-0LNJNANY", "--shortage-cost", str(cost)]), redirect_stdout(stream):
                decide.main()
            result = json.loads(stream.getvalue())
            ensure(result["scenarios"] == 123, "CLI used the wrong snapshot")
            if cost in (1, 3):
                ensure(result["units"] == orders.at["SKU-0LNJNANY", f"buy_{cost}_1"], "CLI/exported order mismatch")
            demo.append(dict(shortage_cost=cost, leftover_cost=1, units=result["units"]))
        for name, flags in [("unknown_sku", ["MISSING-SKU"]), ("zero_cost", ["SKU-0LNJNANY", "--shortage-cost", "0"])]:
            with patch.object(sys, "argv", ["decide.py", *flags]), patch("sys.stderr", new_callable=io.StringIO) as stderr:
                try:
                    decide.main()
                except SystemExit as error:
                    ensure(error.code == 2 and "error:" in stderr.getvalue(), f"Bad CLI rejection for {name}")
                else:
                    raise ValueError(f"CLI should reject {name}")
    evidence["candidate_verification"] = {
        "incoming_skus": len(sku), "forecast_and_driver_rows": len(forecast),
        "calibration_paths": len(ratios), "order_rows": len(orders),
        "review_rows": len(review), "allocation_rows": len(allocation),
        "order_reconciliation_counts": differences, "cli_examples": demo,
        "invalid_cli_inputs_rejected": ["unknown_sku", "zero_cost"],
    }


def execute(run_dir, evidence, checkpoint):
    ensure(Path.cwd().resolve() == ROOT.resolve(), "Run this verification from the repository root")
    deps = {"python": platform.python_version(), **{key: importlib.metadata.version(key)
            for key in CONFIG["dependencies"] if key != "python"}}
    ensure(deps == CONFIG["dependencies"], f"Environment mismatch: {deps}")
    evidence["dependencies"] = deps
    benchmark_prefix = "research/improvement_v2/experiments/V2-P00-001/"
    fingerprints({CONFIG["input_manifest"]: CONFIG["input_manifest_sha256"],
                  benchmark_prefix + "verify.py": CONFIG["benchmark_adapter_sha256"],
                  benchmark_prefix + "configuration.json": CONFIG["benchmark_configuration_sha256"]}, ROOT)
    evidence["inputs"] = archive.verify_inputs(CONFIG["input_manifest"])
    fingerprints(CONFIG["source_sha256"] | CONFIG["reference_sha256"], ROOT)
    submissions = {p.name: archive.sha256(p) for p in Path("submission").iterdir() if p.is_file()}
    evidence["submission_before"] = submissions
    bench_config = json.loads((BENCH / "configuration.json").read_text(encoding="utf-8"))
    rolling, _ = archive.build_truth(bench_config)
    truth = rolling.groupby(KEY)["actual_units"].sum().sort_index()

    code = stage_checkout(run_dir, evidence["inputs"])
    sys.path.insert(0, str(code))
    os.chdir(code)
    try:
        namespace = runpy.run_path(str(code / "generate_candidate.py"))
        bundle = run_dir / "rehearsal"
        namespace["generate"](bundle, checkpoint=checkpoint, progress=evidence)
        import research.src.accuracy_buyers as buyers
        import evaluate as scorer
        ensure(Path(buyers.__file__).is_relative_to(code) and Path(scorer.__file__).parent == code,
               "Generator resolved code outside the clean staging area")
        legacy = bundle / "legacy_replay" / "accuracy"
        compare_legacy(legacy, truth, evidence)
        verify_buyer(bundle / "candidate", legacy, evidence)
    finally:
        os.chdir(ROOT)
        sys.path.remove(str(code))
        fingerprints(CONFIG["source_sha256"] | CONFIG["reference_sha256"] | evidence["inputs"], ROOT)
        ensure({p.name: archive.sha256(p) for p in Path("submission").iterdir() if p.is_file()} == submissions,
               "Submission files changed")
        evidence["protected_inputs_and_submissions_preserved"] = True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", type=Path, required=True)
    args = parser.parse_args()
    run_dir = args.run_dir.resolve()
    ensure(run_dir.parent == (ROOT / "research/improvement_v2/results/runs/V2-P01-003").resolve(),
           "Run directory must stay in the experiment area")
    run_dir.mkdir(parents=True)
    started = perf_counter()
    evidence = {"command": [sys.executable, "-B", *sys.argv], "base_revision": CONFIG["base_revision"],
                "source_hashes": {p.name: archive.sha256(p) for p in HERE.iterdir() if p.is_file()},
                "platform": platform.platform(), "status": "started"}

    def checkpoint():
        ensure(perf_counter() - started < CONFIG["budgets"]["seconds"], "Replay duration limit exceeded")
        ensure(sum(p.stat().st_size for p in run_dir.rglob("*") if p.is_file()) < CONFIG["budgets"]["bytes"],
               "Replay output size limit exceeded")

    def timeout():
        print("Stopping at the registered replay limit.", file=sys.stderr, flush=True)
        os._exit(124)

    timer = threading.Timer(CONFIG["budgets"]["seconds"], timeout)
    timer.daemon = True
    timer.start()
    try:
        execute(run_dir, evidence, checkpoint)
        checkpoint()
        evidence["status"] = "verified"
    except Exception as error:
        evidence["status"] = "blocked"
        evidence["failure"] = f"{type(error).__name__}: {error}"
        raise
    finally:
        timer.cancel()
        evidence["elapsed_seconds"] = round(perf_counter() - started, 3)
        evidence["bytes_before_evidence"] = sum(p.stat().st_size for p in run_dir.rglob("*") if p.is_file())
        (run_dir / "verification.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
