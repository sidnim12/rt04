"""Describe the calendar transition association within the frozen rolling origins."""

import argparse
import json
from pathlib import Path
import sys

import diagnose as d


def standardized(g, fields):
    rng = d.np.random.default_rng(d.CONFIG["bootstrap_seed"])
    n = d.CONFIG["bootstrap_draws"]
    weights = g.groupby("origin")["actual"].sum() / g["actual"].sum()
    point = d.np.zeros(2)
    samples = d.np.zeros((n, 2))
    for origin, fold in g.groupby("origin"):
        days = fold.groupby("launch_date")[fields].sum().to_numpy()
        counts = days.sum(axis=0)
        # Same origin demand weights for both groups. Empty bootstrap cells stay missing.
        vals = days[rng.integers(len(days), size=(n, len(days)))].sum(axis=1)
        for column in range(2):
            t = column + 1
            a = vals[:, t] / d.np.where(vals[:, 0] > 0, vals[:, 0], d.np.nan)
            b = vals[:, t + 3] / d.np.where(vals[:, 3] > 0, vals[:, 3], d.np.nan)
            samples[:, column] += weights[origin] * (a - b)
            point[column] += weights[origin] * (counts[t] / counts[0] - counts[t + 3] / counts[3])
    return {"point": point.tolist(), "interval_95": d.np.nanquantile(samples, [0.025, 0.975], axis=0).T.tolist(),
            "usable_draws": int(d.np.isfinite(samples).all(axis=1).sum())}


def run(output):
    if output.exists():
        raise FileExistsError("Choose a new run directory")
    weeks, skus, _, _, _ = d.load_panel()
    cols = ["actual", "signed", "loss"]
    records, contrasts = [], {}
    for model in (d.SCI, d.PERF):
        comparison = skus[["origin", "launch_date", "actual", "season_transition"]].copy()
        comparison["signed"] = skus[f"{model}_p50"] - skus["actual"]
        # Add the sum of absolute weekly residuals, retaining within-SKU cancellations in signed bias only.
        err = weeks[f"{model}_p50"] - weeks["actual"]
        comparison["loss"] = err.abs().groupby(weeks["sku_id"]).sum()
        for (origin, flag), group in comparison.groupby(["origin", "season_transition"]):
            actual, signed, loss = group[cols].sum()
            records.append(dict(model=model, origin=origin, transition=bool(flag), skus=len(group),
                                actual=actual, bias=signed / actual, wape=loss / actual))
        for flag, label in [(True, "transition"), (False, "stable")]:
            for field in cols:
                comparison[f"{label}_{field}"] = comparison[field].where(comparison["season_transition"] == flag, 0)
        fields = [f"{label}_{field}" for label in ("transition", "stable") for field in cols]
        contrasts[model] = standardized(comparison, fields)
    result = {
        "contrast_order": ["signed_bias", "wape"],
        "contrast_direction": "transition_minus_no_transition",
        "command": [sys.executable, "-B", *sys.argv],
        "source_sha256": d.archive.sha256(__file__),
        "diagnose_sha256": d.archive.sha256(d.__file__),
        "contrasts": contrasts,
    }
    output.mkdir(parents=True)
    with (output / "transition_by_origin.csv").open("x", encoding="utf-8", newline="") as stream:
        d.pd.DataFrame(records).to_csv(stream, index=False)
    with (output / "transition_evidence.json").open("x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2)
    print(f"Wrote calendar transition contrasts to {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    run(args.output_dir)
