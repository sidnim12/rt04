"""Re-export the frozen release files and derive the optional equal-cost buy plan."""

import argparse
import csv
from pathlib import Path
from tempfile import TemporaryDirectory

from launchiq.snapshot import CANDIDATE, ROOT, SUBMISSIONS, csv_fingerprint_matches, records


def export(output: Path):
    if output.exists():
        raise FileExistsError(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as temp:
        candidate = Path(temp) / "candidate"
        _write(candidate)
        candidate.rename(output)


def _write(output: Path):
    snapshot = ROOT / "release_snapshot"
    sources = {**SUBMISSIONS, "R4_buy_plan.csv": "inner_blend_orders.csv"}
    raw = {name: (snapshot / source).read_bytes() for name, source in sources.items()}
    for name, source in sources.items():
        if not csv_fingerprint_matches(raw[name], CANDIDATE[source]):
            raise ValueError(f"Release fingerprint mismatch for {source}")
    write_submission(output, raw)


def write_submission(output: Path, raw):
    buys = records(raw["R4_buy_plan.csv"])
    output.mkdir(parents=True, exist_ok=False)
    for name in SUBMISSIONS:
        (output / name).write_bytes(raw[name])
    with (output / "R4_buy_plan.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["sku_id", "buy_qty", "shortage_cost", "leftover_cost"])
        writer.writerows((row["sku_id"], int(row["buy_1_1"]), 1, 1) for row in buys)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    export(parser.parse_args().output)
