"""Refit the Phase 7 release from organizer data and verify the regenerated artifacts."""

import argparse
import hashlib
import json
import platform
import shutil
import subprocess
import sys
from importlib import import_module
from importlib.metadata import version
from pathlib import Path
from uuid import uuid4

from export_submission import write_submission
from launchiq.provision import verify_inputs
from launchiq.snapshot import CANDIDATE, ROOT, SOURCE, SUBMISSIONS, csv_fingerprint_matches


BUILDER = "research.improvement_v2.experiments.V2-P07-002.build_snapshot"


def historical_results(p7, arm):
    from research.src.score import evaluate
    from research.src.uncertainty import bands

    study = p7.Study()
    parts = {arm: p7.components(study, p7.ARMS[arm])}
    result = p7.assemble(study, parts, lambda _: arm)
    ids = result["ids"]
    actuals = study.ctx.truth.loc[ids].to_numpy()
    draws = result["draws"]
    quantiles = bands(draws)
    audit = json.loads((ROOT / "launchiq/audit.json").read_text(encoding="utf-8"))
    published = {row["scope"]: row for row in audit["rows"] if row["role"] == "Final submission"}
    metrics = ("primary", "wape", "coverage", "sis")
    scores = []
    for scope in ("pooled", *(start for start, _ in p7.OUTER)):
        mask = ids.notna() if scope == "pooled" else result["origins"] == scope
        skus = ids[mask]
        scored = evaluate(scope, arm, skus, quantiles[mask], actuals[mask], draws[mask])
        record = {"scope": scope, "launches": len(skus), "sku_weeks": int(actuals[mask].size),
                  **{metric: scored[metric] for metric in metrics}}
        if any(record[key] != published[scope][key] for key in ("launches", *metrics)):
            raise ValueError(f"Phase 7 historical metrics differ from the published {scope} audit")
        scores.append(record)
    return scores


def rebuild(output: Path, backtest: bool = False):
    output = output.resolve()
    if output.exists():
        raise FileExistsError(output)
    inputs = verify_inputs()
    output.parent.mkdir(parents=True, exist_ok=True)
    staged = output.parent / f".phase7-build-{uuid4().hex}"
    staged.mkdir()
    try:
        result = staged / "candidate"
        snapshot = result / "release_snapshot"
        builder = import_module(BUILDER)
        arm = "shape"
        builder.build(arm, snapshot)

        files = {name: (snapshot / name).read_bytes() for name in CANDIDATE}
        for name, expected in CANDIDATE.items():
            if not csv_fingerprint_matches(files[name], expected):
                raise ValueError(f"Phase 7 rebuild differs from the archived {name}")

        submission = result / "submission"
        sources = {**SUBMISSIONS, "R4_buy_plan.csv": "inner_blend_orders.csv"}
        write_submission(submission, {name: files[source] for name, source in sources.items()})
        subprocess.run(
            [sys.executable, str(ROOT / "evaluate.py"), "--check-only",
             "--submission", str(submission / "R4_predictions.csv"),
             "--allocation", str(submission / "R4_cluster_allocation.csv")],
            cwd=ROOT,
            check=True,
        )

        manifest = {
            "model": "Phase 7 season-by-subcategory ensemble with lifetime sales shape",
            "reference_revision": SOURCE,
            "builder": BUILDER,
            "arm": arm,
            "python": platform.python_version(),
            "dependencies": {name: version(name) for name in builder.P7.CONFIG["dependencies"]},
            "organizer_inputs_sha256": inputs,
            "output_sha256": {
                path.relative_to(result).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
                for path in sorted([*snapshot.iterdir(), *submission.iterdir()])
            },
        }
        if backtest:
            manifest["historical_backtest"] = historical_results(builder.P7, arm)
        (result / "training_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        result.rename(output)
    finally:
        shutil.rmtree(staged)
    print(f"Verified Phase 7 training artifacts in {output}")
    if backtest:
        print(f"Verified Phase 7 historical score: {manifest['historical_backtest'][0]['primary']:.6f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New directory for verified artifacts")
    parser.add_argument("--backtest", action="store_true", help="Refit and rescore the four historical cohorts")
    args = parser.parse_args()
    rebuild(args.output, args.backtest)
