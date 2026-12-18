"""Run one RT-04 purchase decision from the verified research snapshot."""
import argparse
import csv
from dataclasses import asdict
import json
from pathlib import Path

from purchase import recommend

DATA = Path(__file__).parent / "release_snapshot"


def read_totals(sku_id):
    with (DATA / "scenario_totals.csv").open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            key = row.pop("sku_id")
            if key == sku_id:
                return [float(value) for value in row.values()]
    raise ValueError(f"Unknown SKU {sku_id!r}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sku_id")
    parser.add_argument("--shortage-cost", type=float, default=1)
    parser.add_argument("--leftover-cost", type=float, default=1)
    args = parser.parse_args()
    try:
        totals = read_totals(args.sku_id)
        order = recommend(totals, args.shortage_cost, args.leftover_cost)
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps({"sku_id": args.sku_id, "scenarios": len(totals), **asdict(order)}, indent=2))


if __name__ == "__main__":
    main()
