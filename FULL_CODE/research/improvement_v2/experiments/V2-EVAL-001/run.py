"""Run the frozen-reference audit in an isolated Phase 7 source copy."""
import argparse
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import zipfile
from importlib.metadata import version
from pathlib import Path
from time import perf_counter

HERE = Path(__file__).resolve().parent
CONFIG = json.loads((HERE / "configuration.json").read_text())
DATA = Path("research/outputs/inputs.sha256")
SNAPSHOT = Path("data/demo")
EXPERIMENTS = Path("research/improvement_v2/experiments")
SUBMISSION = Path("submission")
KEYS = ["sku_id", "week_number"]
QUANTILES = ["p10", "p50", "p90"]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git_blob(revision, path):
    return subprocess.check_output(["git", "show", f"{revision}:{path.as_posix()}"])


def write_json(path, obj):
    path.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")


def prepare(output):
    output.mkdir(parents=True, exist_ok=False)
    source = output / "source"
    archived = output / "phase39"
    revision = CONFIG["requested_benchmark"]
    assert subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip() == CONFIG["research_revision"]
    assert platform.python_version() == CONFIG["python"]
    assert {key: version(key) for key in CONFIG["dependencies"]} == CONFIG["dependencies"]
    manifest = git_blob(revision, DATA)
    assert manifest.splitlines() == DATA.read_bytes().splitlines()
    archive = output / "source.zip"
    paths = ["research/src", str(EXPERIMENTS / "V2-P06-001"), str(EXPERIMENTS / "V2-P06-002"),
             str(EXPERIMENTS / "V2-P07-001"), str(EXPERIMENTS / "V2-P07-002"),
             DATA.as_posix(), "purchase.py", "data/demo", "submission"]
    subprocess.run(["git", "archive", "--format=zip", f"--output={archive}", revision,
                    *[Path(path).as_posix() for path in paths]], check=True)
    with zipfile.ZipFile(archive) as stream:
        stream.extractall(source)
    for line in manifest.decode().splitlines():
        digest, name = line.split(maxsplit=1)
        path = Path(name)
        assert sha(path) == digest, name
        target = source / path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
    files = [SUBMISSION / "R4_predictions.csv", SUBMISSION / "R4_cluster_allocation.csv"]
    files += [path.relative_to(source) for path in (source / SNAPSHOT).glob("*.csv")]
    files.append(Path("launchiq/snapshot.py"))
    for path in files:
        destination = archived / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(git_blob(CONFIG["release_reference"], path))
    shutil.copyfile(HERE / "run.py", output / "registered_run.py")
    shutil.copyfile(HERE / "configuration.json", output / "configuration.json")
    env = {**os.environ, "PYTHONPATH": str(source), "OPENBLAS_NUM_THREADS": "4",
           "MKL_NUM_THREADS": "4", "OMP_NUM_THREADS": "4"}
    with (output / "worker.log").open("w", encoding="utf-8") as log:
        subprocess.run([sys.executable, "-B", "-X", "utf8", str(HERE / "run.py"), str(output), "--worker"],
                       cwd=source, env=env, stdout=log, stderr=subprocess.STDOUT,
                       timeout=CONFIG["maximum_seconds"], check=True)
    assert sum(path.stat().st_size for path in output.rglob("*") if path.is_file()) <= CONFIG["maximum_output_bytes"]


def forecast_table(path):
    import evaluate
    import pandas as pd

    return evaluate.validate_submission(pd.read_csv(path)).set_index(KEYS).sort_index()


def check_snapshot(root, n_scenarios):
    import numpy as np
    import pandas as pd
    from purchase import recommend

    demo = root / SNAPSHOT
    submission = root / SUBMISSION / "R4_predictions.csv"
    allocation = root / SUBMISSION / "R4_cluster_allocation.csv"
    subprocess.run([sys.executable, "-B", "evaluate.py", "--submission", str(submission),
                    "--allocation", str(allocation), "--check-only"], check=True)
    assert sha(submission) == sha(demo / "inner_blend_incoming.csv")
    assert sha(allocation) == sha(demo / "inner_blend_allocation.csv")
    if n_scenarios == 369:
        source = (root / "launchiq/snapshot.py").read_text(encoding="utf-8")
        for path in demo.glob("*.csv"):
            raw = path.read_bytes()
            lf = raw.replace(b"\r\n", b"\n")
            fingerprints = [hashlib.sha256(data).hexdigest() for data in (raw, lf, lf.replace(b"\n", b"\r\n"))]
            assert any(f'"{path.name}": "{digest}"' in source for digest in fingerprints), path.name
    catalog = pd.read_csv("data/new_skus.csv").set_index("sku_id").sort_index()
    ids = catalog.index
    forecast = forecast_table(submission)
    assert forecast.index.equals(pd.MultiIndex.from_product([ids, range(1, 9)], names=KEYS))
    scenarios = pd.read_csv(demo / "scenario_totals.csv", index_col="sku_id").sort_index()
    values = scenarios.to_numpy()
    assert scenarios.index.equals(ids) and values.shape == (150, n_scenarios)
    assert scenarios.columns.tolist() == [f"scenario_{i}" for i in range(1, n_scenarios + 1)]
    assert np.isfinite(values).all() and (values >= 0).all()
    orders = pd.read_csv(demo / "inner_blend_orders.csv", index_col="sku_id").sort_index()
    assert orders.index.equals(ids) and orders.name.equals(catalog.sku_name.rename("name"))
    low, median, high = np.quantile(values, [.1, .5, .9], axis=1)
    np.testing.assert_allclose(orders[["low", "median", "high", "width", "relative_width"]],
                               np.column_stack([low, median, high, high - low, (high - low) / median.clip(1)]),
                               rtol=0, atol=5.1e-7)
    for under, over in CONFIG["cost_pairs"]:
        decisions = [recommend(row, under, over) for row in values]
        np.testing.assert_array_equal(orders[f"buy_{under}_{over}"], [d.units for d in decisions])
        np.testing.assert_allclose(orders[f"expected_loss_{under}_{over}"],
                                   [d.expected_loss for d in decisions], rtol=0, atol=5.1e-7)
    cluster_ids = pd.read_csv("data/store_clusters.csv").cluster_id.sort_values()
    clusters = pd.read_csv(allocation).set_index(["sku_id", "cluster_id"]).sort_index()
    assert clusters.index.equals(pd.MultiIndex.from_product([ids, cluster_ids]))
    assert clusters.buy_qty.ge(0).all() and clusters.buy_qty.mod(1).eq(0).all()
    np.testing.assert_array_equal(clusters.buy_qty.groupby("sku_id").sum(), orders.buy_1_1)
    drivers = pd.read_csv(demo / "inner_blend_drivers.csv").set_index(KEYS).sort_index()
    assert drivers.index.equals(forecast.index)
    np.testing.assert_allclose(drivers.p50, forecast.p50, rtol=0, atol=5.1e-9)
    review = pd.read_csv(demo / "inner_blend_review.csv", index_col="sku_id")
    assert review.index.equals(orders.nlargest(10, "width").index)
    assert review.name.equals(orders.loc[review.index, "name"])
    return {"forecast_rows": len(forecast), "scenario_columns": n_scenarios,
            "buy_checks": len(orders) * len(CONFIG["cost_pairs"]), "equal_cost_units": int(orders.buy_1_1.sum()),
            "cluster_rows": len(clusters), "width_p50_correlation": float(np.corrcoef(high - low, median)[0, 1]),
            "relative_width_min": float(orders.relative_width.min()),
            "relative_width_mean": float(orders.relative_width.mean()),
            "relative_width_max": float(orders.relative_width.max()),
            "unseen": int(orders.unseen.sum()), "unseen_in_width_review": int(orders.loc[review.index].unseen.sum()),
            "sha256": {path.name: sha(path) for path in demo.glob("*.csv")}}


def compare_snapshot(output, rebuilt):
    import pandas as pd

    parity = {}
    for original in sorted(SNAPSHOT.glob("*.csv")):
        path = rebuilt / original.name
        expected = pd.read_csv(original)
        actual = pd.read_csv(path)
        pd.testing.assert_frame_equal(actual, expected, check_exact=False,
                                      atol=CONFIG["absolute_forecast_tolerance"],
                                      rtol=CONFIG["relative_forecast_tolerance"])
        parity[path.name] = {"byte_equal": sha(path) == sha(original), "archived_sha256": sha(original),
                             "rebuilt_sha256": sha(path)}
    write_json(output / "phase7_rebuild_parity.json", parity)


def independent_metrics(forecast, truth):
    import evaluate

    assert forecast.set_index(KEYS).index.is_unique and truth.set_index(KEYS).index.is_unique
    assert forecast.set_index(KEYS).index.sort_values().equals(truth.set_index(KEYS).index.sort_values())
    report = evaluate.score(forecast, truth)
    return {"primary_score": report["primary_score"], **report["components"], **report["diagnostics"]}


def check_metrics(report, expected):
    for name, value in expected.items():
        assert abs(report[name] - value) <= CONFIG["metric_tolerance"], (name, report[name], value)


def replay(output, p7):
    import evaluate
    import numpy as np
    import pandas as pd
    from research.src.data import eligible
    from research.src.uncertainty import bands

    study = p7.Study()
    arm = p7.ARMS["shape"]
    scopes = [("calibration", p7.CALIBRATION), *[(start, (start, end)) for start, end in p7.OUTER],
              ("incoming", p7.INCOMING)]
    predictions, draws_by_origin, reports = [], {}, {}
    library = None
    sales = pd.read_csv("data/weekly_sales_history.csv", usecols=["sku_id", "week_start", "units_sold"])
    for name, (start, end) in scopes:
        print(f"Replaying {name}", flush=True)
        train, target = study.ctx.cohort(start, end)
        assert eligible(study.ctx.history.loc[train], start).all()
        assert train.intersection(target).empty and target.is_unique
        assert study.index.rows.loc[study.index.rows.week_start + p7.WEEK <= pd.Timestamp(start),
                                    "week_start"].max() + p7.WEEK <= pd.Timestamp(start)
        ids, raw = study.raw(arm, start, end)
        assert ids.equals(target)
        if name == "calibration":
            assert len(ids) == 123
            assert eligible(study.ctx.history.loc[ids], p7.OUTER[0][0]).all()
            library = study.ctx.truth.loc[ids].to_numpy() / raw.clip(1)
            np.savez_compressed(output / "calibration.npz", ids=ids.to_numpy(dtype=str), raw=raw, ratios=library)
        else:
            draws = raw[:, None, :] * library[None, :, :]
            draws_by_origin[name] = draws
            row = p7.frame(ids, bands(draws)).assign(raw=raw.ravel(), origin=name)
            if name == "incoming":
                saved = pd.read_csv(output / "rebuilt/scenario_totals.csv").set_index("sku_id")
                np.testing.assert_allclose(draws.sum(axis=2), saved.loc[ids], rtol=1e-12, atol=1e-8)
                np.savez_compressed(output / "incoming_paths.npz", ids=ids.to_numpy(dtype=str), paths=draws)
            else:
                truth = sales.loc[sales.sku_id.isin(ids)].copy()
                launch_dates = truth.sku_id.map(study.ctx.catalogue.launch_date)
                truth["week_number"] = (pd.to_datetime(truth.week_start) - launch_dates).dt.days // 7 + 1
                truth = (truth.loc[truth.week_number.between(1, 8)].groupby(KEYS).units_sold
                         .sum().rename("actual_units").reset_index())
                reports[name] = independent_metrics(row[KEYS + QUANTILES], truth)
                predictions.append(row.merge(truth, on=KEYS, validate="1:1"))
        cohorts_path = output / "fold_inventory"
        cohorts_path.mkdir(exist_ok=True)
        training = pd.DataFrame({"sku_id": train, "role": "train"})
        held_out = pd.DataFrame({"sku_id": ids, "role": name})
        pd.concat([training, held_out]).to_csv(cohorts_path / f"{name}.csv", index=False)
    historical = pd.concat(predictions, ignore_index=True)
    assert len(historical) == 2704 and historical.sku_id.nunique() == 338
    reports["pooled"] = independent_metrics(historical[KEYS + QUANTILES], historical[KEYS + ["actual_units"]])
    check_metrics(reports["pooled"], CONFIG["phase7_pooled"])
    dev = pd.read_csv(SUBMISSION / "R4_dev_predictions.csv")
    dev_truth = evaluate.load_truth("data/dev_truth.csv").groupby(KEYS, as_index=False).actual_units.sum()
    reports["archived_dev"] = independent_metrics(dev, dev_truth)
    reports["dev_and_historical_july_keys_equal"] = (
        dev_truth.set_index(KEYS).index.sort_values().equals(predictions[0].set_index(KEYS).index.sort_values())
    )
    reports["reported_dev_matches_archived_dev"] = all(
        abs(reports["archived_dev"][k] - v) <= CONFIG["metric_tolerance"] for k, v in CONFIG["phase7_dev"].items()
    )
    check_metrics(reports[p7.OUTER[0][0]], CONFIG["phase7_dev"])
    historical.to_csv(output / "historical_shape.csv", index=False)
    np.savez_compressed(output / "historical_paths.npz", **draws_by_origin)
    write_json(output / "phase7_metrics.json", reports)


def worker(output):
    from functools import wraps

    sys.path.insert(0, str(Path.cwd()))
    for label, root, paths in [("phase7", Path.cwd(), 123), ("phase39", output / "phase39", 369)]:
        write_json(output / f"{label}_snapshot.json", check_snapshot(root, paths))
    builder_path = EXPERIMENTS / "V2-P07-002" / "build_snapshot.py"
    import importlib.util

    spec = importlib.util.spec_from_file_location("phase7_builder", builder_path)
    builder = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(builder)
    original = builder.P7.fit_predict
    monitor = {"model_fits": 0, "training_and_prediction_seconds": 0.0}

    @wraps(original)
    def counted(arm, *args, **kwargs):
        monitor["model_fits"] += 2 * arm["bag"]
        assert monitor["model_fits"] <= CONFIG["maximum_fits"]
        began = perf_counter()
        trained = original(arm, *args, **kwargs)
        monitor["training_and_prediction_seconds"] += perf_counter() - began
        return trained

    builder.P7.fit_predict = counted
    began = perf_counter()
    rebuilt = output / "rebuilt"
    builder.build("shape", rebuilt)
    compare_snapshot(output, rebuilt)
    replay(output, builder.P7)
    write_json(output / "execution.json", {
        "platform": platform.platform(), "python": platform.python_version(), "logical_cpus": os.cpu_count(),
        "elapsed_seconds": perf_counter() - began, **monitor,
        "dependencies": {key: version(key) for key in CONFIG["dependencies"]},
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    (worker if args.worker else prepare)(args.output.resolve())
