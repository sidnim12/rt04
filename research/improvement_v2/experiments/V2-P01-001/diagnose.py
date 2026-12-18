"""Describe error differences across frozen launch forecasts without generating forecasts."""

import argparse
import importlib.util
import json
import sys
from pathlib import Path
from time import perf_counter


HERE = Path(__file__).resolve().parent
CONFIG = json.loads((HERE / "configuration.json").read_text(encoding="utf-8"))
BENCHMARK_CONFIG = Path(CONFIG["benchmark_config"])
BENCHMARK = json.loads(BENCHMARK_CONFIG.read_text(encoding="utf-8"))
ADAPTER = BENCHMARK_CONFIG.with_name("verify.py")
spec = importlib.util.spec_from_file_location("rt04_benchmark_verification", ADAPTER)
archive = importlib.util.module_from_spec(spec)
spec.loader.exec_module(archive)
# The Phase 0B adapter sets single-thread library limits before these imports.
import numpy as np
import pandas as pd


KEY = archive.KEY
MODELS = list(CONFIG["references"])
SCI = "scientific"
PERF = "performance"


def require_hash(path, expected):
    if archive.sha256(path) != expected:
        raise ValueError(f"Artifact differs from the Phase 0B reference: {path}")


def load_panel():
    hashes = archive.verify_inputs(BENCHMARK["input_manifest"])
    require_hash(ADAPTER, CONFIG["benchmark_adapter_sha256"])
    scorer = archive.load_evaluator(BENCHMARK["scorer"])
    truth, cohorts = archive.build_truth(BENCHMARK)
    national = truth.groupby(KEY)["actual_units"].sum().sort_index()
    frame = national.rename("actual").to_frame()
    raw_available = {}
    for name, ref in CONFIG["references"].items():
        path = ref["p50"]
        require_hash(path, ref["p50_sha256"])
        pred, audit = archive.validate_predictions(Path(path), national, scorer)
        if pred is None:
            raise ValueError(f"Invalid saved reference: {audit}")
        pred = pred.set_index(KEY).sort_index()
        raw_path = ref.get("raw", path)
        if Path(raw_path).is_file():
            require_hash(raw_path, ref.get("raw_sha256", ref["p50_sha256"]))
            raw_pred, raw_audit = archive.validate_predictions(Path(raw_path), national, scorer)
            if raw_pred is None or not raw_pred.set_index(KEY).sort_index().equals(pred):
                raise ValueError(f"Raw archive has mismatched keys or quantiles: {raw_audit}")
            raw = pd.read_csv(raw_path).set_index(KEY).sort_index()["raw"]
            if not np.isfinite(raw).all() or raw.lt(0).any():
                raise ValueError(f"Invalid raw predictions: {raw_path}")
            frame[f"{name}_raw"] = raw
            raw_available[name] = True
        else:
            raw_available[name] = False
        frame[f"{name}_p50"] = pred["p50"]
        frame[f"{name}_width"] = pred["p90"] - pred["p10"]

    attrs = pd.read_csv("data/sku_attributes_history.csv", parse_dates=["launch_date"])
    attrs = attrs.set_index("sku_id")
    calendar = pd.read_csv("data/holiday_calendar.csv", parse_dates=["week_start"])
    season = calendar.set_index("week_start")["imd_season"]
    launch = attrs["launch_date"].reindex(frame.index.get_level_values("sku_id"))
    date = launch + pd.to_timedelta((frame.index.get_level_values("week_number") - 1) * 7, unit="D")
    weekly_season = pd.Series(season.reindex(date).to_numpy(), index=frame.index)
    if weekly_season.isna().any():
        raise ValueError("Missing known calendar season")
    truth_origin = truth.groupby(KEY)["origin"].first()
    frame["origin"] = truth_origin
    weeks = frame.reset_index()
    skus = weeks.groupby("sku_id")[list(frame.select_dtypes("number").columns)].sum()
    skus = skus.join(attrs[["sub_category", "price_band", "marketing_spend_flag", "launch_date"]])
    skus["origin"] = weeks.groupby("sku_id")["origin"].first()
    skus["season_transition"] = weekly_season.groupby(level="sku_id").nunique().gt(1)
    return weeks, skus, cohorts, hashes, raw_available


def stages(weeks, skus):
    value = skus["actual"]
    skus["observed_volume"] = pd.qcut(value, 4, labels=["Q1", "Q2", "Q3", "Q4"])
    stages = []
    for model in MODELS:
        for stage in ("raw", "p50"):
            estimate = f"{model}_{stage}"
            if estimate not in weeks:
                continue
            stages.append((model, stage))
            error = weeks[estimate] - weeks["actual"]
            weeks[f"{estimate}_error"] = error
            skus[f"{estimate}_loss"] = error.abs().groupby(weeks["sku_id"]).sum()
    return stages


def describe(weeks, skus, model_stages):
    records = []
    attributes = ["origin", "observed_volume", "price_band", "sub_category",
                  "marketing_spend_flag", "season_transition"]
    sku_scopes = [("pooled", "all", skus)]
    for field in attributes:
        sku_scopes += [(field, str(key), group) for key, group in skus.groupby(field, observed=True)]
    for model, stage in model_stages:
        estimate = f"{model}_{stage}"
        pooled_loss = skus[f"{estimate}_loss"].sum()
        for field, key, group in sku_scopes:
            actual, predicted = group["actual"], group[estimate]
            loss = group[f"{estimate}_loss"].sum()
            actual_total = actual.sum()
            signed = (predicted - actual).sum()
            abs_total_error = (predicted - actual).abs().sum()
            observed_spread = np.log1p(actual).std()
            records.append(dict(model=model, stage=stage, field=field, group=key, skus=len(group),
                actual=actual_total, predicted=predicted.sum(), absolute_weekly_loss=loss,
                loss_share=loss / pooled_loss, wape=loss / actual_total, bias=signed / actual_total,
                total_absolute_error=abs_total_error, within_sku_cancellation=1 - abs_total_error / loss,
                log_scale_dispersion_ratio=np.log1p(predicted).std() / observed_spread
                if observed_spread > 0 else np.nan))
        for week, group in weeks.groupby("week_number"):
            actual = group["actual"].sum()
            err = group[f"{estimate}_error"]
            records.append(dict(model=model, stage=stage, field="week_number", group=week, skus=len(group),
                actual=actual, predicted=group[estimate].sum(), absolute_weekly_loss=err.abs().sum(),
                loss_share=err.abs().sum() / pooled_loss, wape=err.abs().sum() / actual, bias=err.sum() / actual))
    return pd.DataFrame(records)


def top_ids(group, column, fraction):
    size = int(np.ceil(len(group) * fraction))
    return group[column].sort_values(ascending=False, kind="stable").head(size).index


def complementarity(weeks, skus):
    records = []
    groups = [("pooled", skus), *skus.groupby("origin")]
    for origin, scope in groups:
        weekly = weeks.loc[weeks["sku_id"].isin(scope.index)]
        s = scope[f"{SCI}_p50_loss"]
        top_s = top_ids(scope, f"{SCI}_p50_loss", CONFIG["top_error_fraction"])
        v = scope["actual"].sum()
        for candidate in (PERF, "team"):
            p = scope[f"{candidate}_p50_loss"]
            top_p = top_ids(scope, f"{candidate}_p50_loss", CONFIG["top_error_fraction"])
            gain = s - p
            re, ce = weekly[f"{SCI}_p50_error"], weekly[f"{candidate}_p50_error"]
            shared_under = (re < 0) & (ce < 0)
            shared_over = (re > 0) & (ce > 0)
            average_loss = (re.abs() + ce.abs()) / 2
            records.append(dict(origin=origin, comparator=candidate, skus=len(scope),
                actual=v, top_n=len(top_s), scientific_top_share=s.loc[top_s].sum() / s.sum(),
                comparator_top_share=p.loc[top_p].sum() / p.sum(),
                comparator_loss_on_scientific_top_share=p.loc[top_s].sum() / p.sum(),
                top_overlap=len(top_s.intersection(top_p)),
                candidate_wins=int((gain > CONFIG["tolerance"]).sum()),
                scientific_wins=int((gain < -CONFIG["tolerance"]).sum()),
                ties=int(gain.abs().le(CONFIG["tolerance"]).sum()),
                wape_gain=gain.sum() / v, gross_gain=gain.clip(lower=0).sum(),
                gross_loss=-gain.clip(upper=0).sum(), gain_on_scientific_top=gain.loc[top_s].sum(),
                paired_sku_loss_pearson=s.corr(p), weekly_signed_pearson=re.corr(ce),
                shared_under_week_share=shared_under.mean(), shared_over_week_share=shared_over.mean(),
                opposite_direction_week_share=((re * ce) < 0).mean(),
                shared_under_average_loss_share=average_loss.loc[shared_under].sum() / average_loss.sum(),
                shared_over_average_loss_share=average_loss.loc[shared_over].sum() / average_loss.sum(),
                hindsight_sku_choice_wape=np.minimum(s, p).sum() / v,
                gain_outside_three_largest_scientific=gain.drop(s.nlargest(3).index).sum()))
    return pd.DataFrame(records)


def bootstrap(skus, columns, metric):
    rng = np.random.default_rng(CONFIG["bootstrap_seed"])
    n = CONFIG["bootstrap_draws"]
    total = np.zeros((n, len(columns)))
    for _, fold in skus.groupby("origin"):
        mondays = fold.groupby("launch_date")[columns].sum().to_numpy()
        ix = rng.integers(0, len(mondays), size=(n, len(mondays)))
        total += mondays[ix].sum(axis=1)
    return np.quantile(metric(total), [0.025, 0.975]).tolist()


def launch_signals(skus):
    flaggable = skus.copy()
    a, b = flaggable[f"{SCI}_p50"], flaggable[f"{PERF}_p50"]
    gap = b - a
    scale = (a + b).div(2).clip(lower=1)
    signals = {
        "performance_forecast_scale": b,
        "relative_absolute_disagreement": gap.abs() / scale,
        "performance_forecast_above_scientific": gap / scale,
        "performance_relative_marginal_width": flaggable[f"{PERF}_width"] / b.clip(lower=1),
    }
    flaggable["performance_loss"] = flaggable[f"{PERF}_p50_loss"]
    flaggable["performance_signed"] = b - flaggable["actual"]
    flaggable["severe"] = False
    for _, cohort in flaggable.groupby("origin"):
        top = top_ids(cohort, "performance_loss", CONFIG["flag_fraction"])
        flaggable.loc[top, "severe"] = True
    shares = []
    ranges = {}
    for name, signal in signals.items():
        flaggable["signal"] = signal
        flaggable["flagged"] = False
        for _, cohort in flaggable.groupby("origin"):
            top = top_ids(cohort, "signal", CONFIG["flag_fraction"])
            flaggable.loc[top, "flagged"] = True
        for origin, cohort in [("pooled", flaggable), *flaggable.groupby("origin")]:
            for status, group in cohort.groupby("flagged"):
                total_actual = group["actual"].sum()
                improved = group[f"{SCI}_p50_loss"] - group["performance_loss"]
                shares.append(dict(signal=name, origin=origin, flagged=bool(status), skus=len(group),
                    demand_share=total_actual / cohort["actual"].sum(),
                    performance_loss_share=group["performance_loss"].sum() / cohort["performance_loss"].sum(),
                    severe_precision=group["severe"].mean(),
                    severe_capture=group["severe"].sum() / cohort["severe"].sum(),
                    performance_bias=group["performance_signed"].sum() / total_actual,
                    performance_wape=group["performance_loss"].sum() / total_actual,
                    performance_gain_vs_scientific=improved.sum() / total_actual))

        diffs = flaggable[["origin", "launch_date"]].copy()
        for index, field in enumerate(("actual", "performance_loss", "performance_signed")):
            diffs[f"flag_{index}"] = flaggable[field].where(flaggable["flagged"], 0)
            diffs[f"rest_{index}"] = flaggable[field].where(~flaggable["flagged"], 0)
        ranges[name] = {
            "flag_minus_rest_wape_95": bootstrap(diffs, ["flag_0", "flag_1", "rest_0", "rest_1"],
                                                lambda z: z[:, 1] / z[:, 0] - z[:, 3] / z[:, 2]),
            "flag_minus_rest_bias_95": bootstrap(diffs, ["flag_0", "flag_2", "rest_0", "rest_2"],
                                                lambda z: z[:, 1] / z[:, 0] - z[:, 3] / z[:, 2]),
        }
    return pd.DataFrame(shares), ranges


def run(target):
    start = perf_counter()
    if target.exists():
        raise FileExistsError("Use a new output directory")
    versions = {"python": archive.platform.python_version(), "pandas": pd.__version__, "numpy": np.__version__}
    if versions != BENCHMARK["scoring_dependencies"]:
        raise ValueError(f"Dependencies do not match the registered environment: {versions}")
    weeks, skus, cohorts, hashes, raw_available = load_panel()
    model_stages = stages(weeks, skus)
    slices = describe(weeks, skus, model_stages)
    pairs = complementarity(weeks, skus)
    signals, signal_intervals = launch_signals(skus)
    paired_intervals = {name: bootstrap(skus, ["actual", f"{SCI}_p50_loss", f"{name}_p50_loss"],
                                       lambda sums: (sums[:, 1] - sums[:, 2]) / sums[:, 0])
                        for name in (PERF, "team")}
    metadata = {
        "command": [sys.executable, "-B", *sys.argv],
        "working_directory": str(Path.cwd()),
        "source_revision": CONFIG["source_revision"],
        "platform": archive.platform.platform(),
        "dependencies": versions,
        "input_hashes": hashes,
        "phase_0b_config_sha256": archive.sha256(BENCHMARK_CONFIG),
        "reference_artifacts": CONFIG["references"],
        "source_hashes": {p.name: archive.sha256(p) for p in HERE.iterdir() if p.is_file()},
        "cohorts": cohorts, "skus": len(skus), "sku_weeks": len(weeks),
        "raw_available": raw_available, "bootstrap_draws": CONFIG["bootstrap_draws"],
        "bootstrap_seed": CONFIG["bootstrap_seed"], "paired_wape_gain_95": paired_intervals,
        "signal_differences_95": signal_intervals, "model_fits": 0, "numeric_threads": 1,
        "elapsed_seconds": round(perf_counter() - start, 3),
    }
    outputs = {"slices.csv": slices.to_csv(index=False), "paired.csv": pairs.to_csv(index=False),
               "launch_signals.csv": signals.to_csv(index=False), "evidence.json": json.dumps(metadata, indent=2) + "\n"}
    if (perf_counter() - start >= CONFIG["max_phase_seconds"]
            or sum(len(s.encode()) for s in outputs.values()) > CONFIG["max_artifact_bytes"]):
        raise ValueError("Registered budget exceeded")
    target.mkdir(parents=True)
    for name, contents in outputs.items():
        with (target / name).open("x", encoding="utf-8", newline="") as file:
            file.write(contents)
    print(f"Summarized {len(skus)} SKUs and {len(weeks)} rows in {target}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", required=True, type=Path)
    run(parser.parse_args().output_dir)
