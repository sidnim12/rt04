import csv
from collections import Counter
from pathlib import Path
import unittest

import numpy as np

from decide import read_totals
from purchase import recommend

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "release_snapshot"


class PurchaseTests(unittest.TestCase):
    def test_example_and_custom_costs(self):
        totals = read_totals("SKU-0LNJNANY")
        self.assertEqual(len(totals), 123)
        orders = [recommend(totals, u, 1) for u in (1, 1.7, 3)]
        self.assertEqual(orders[0].units, 2516)
        self.assertEqual(orders[-1].units, 3374)
        self.assertLess(orders[0].units, orders[1].units)
        self.assertLess(orders[1].units, orders[-1].units)

    def test_snapshot_and_saved_policies(self):
        with (DATA / "inner_blend_orders.csv").open(encoding="utf-8", newline="") as file:
            orders = list(csv.DictReader(file))
        self.assertEqual(len(orders), 150)
        for row in orders:
            totals = np.array(read_totals(row["sku_id"]))
            self.assertEqual(len(totals), 123)
            np.testing.assert_allclose(np.quantile(totals, [.1, .5, .9]),
                                       [float(row[key]) for key in ("low", "median", "high")],
                                       rtol=0, atol=1e-6)
            for u, o in [(1, 3), (1, 1), (2, 1), (3, 1), (5, 1)]:
                actual = recommend(totals, u, o)
                self.assertEqual(actual.units, int(row[f"buy_{u}_{o}"]))
                self.assertAlmostEqual(actual.expected_loss, float(row[f"expected_loss_{u}_{o}"]), delta=1e-6)

    def test_submission_matches_demo_snapshot(self):
        submission = ROOT.parent / "submission"
        self.assertEqual((submission / "R4_predictions.csv").read_bytes(),
                         (DATA / "inner_blend_incoming.csv").read_bytes())
        allocation = submission / "R4_cluster_allocation.csv"
        self.assertEqual(allocation.read_bytes(), (DATA / "inner_blend_allocation.csv").read_bytes())
        totals = Counter()
        with allocation.open(encoding="utf-8", newline="") as file:
            for row in csv.DictReader(file):
                totals[row["sku_id"]] += int(row["buy_qty"])
        with (DATA / "inner_blend_orders.csv").open(encoding="utf-8", newline="") as file:
            self.assertEqual(totals, {row["sku_id"]: int(row["buy_1_1"]) for row in csv.DictReader(file)})
        with (submission / "R4_buy_plan.csv").open(encoding="utf-8", newline="") as file:
            buys = list(csv.DictReader(file))
        self.assertEqual(len(buys), len(totals))
        self.assertEqual(totals, {row["sku_id"]: int(row["buy_qty"]) for row in buys})
        self.assertTrue(all(row["shortage_cost"] == row["leftover_cost"] == "1" for row in buys))

    def test_integer_optimum(self):
        rng = np.random.default_rng(41)
        for _ in range(50):
            totals = rng.uniform(0, 100, 15)
            for u, o in [(1, 1), (3, 1), (1.7, 2.4)]:
                grid = np.arange(101)[:, None]
                losses = (u * np.maximum(totals - grid, 0) + o * np.maximum(grid - totals, 0)).mean(axis=1)
                self.assertAlmostEqual(recommend(totals, u, o).expected_loss, losses.min())

    def test_invalid_values(self):
        for totals, u, o in [([], 1, 1), ([-1], 1, 1), ([np.nan], 1, 1), ([1], 0, 1), ([1], 1, np.inf)]:
            with self.assertRaises(ValueError):
                recommend(totals, u, o)
        with self.assertRaisesRegex(ValueError, "Unknown SKU"):
            read_totals("missing")
