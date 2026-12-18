# Zenith RT-04 · New-product buying assistant

A retail buyer has to place an initial order before a new product has sold a single unit. We estimate the first eight weeks of national demand, show a plausible range and calculate how the order changes when a missed sale costs more than an unsold unit.

[RT-04 challenge brief](PROBLEM_STATEMENT.md) covers the organizer’s scope, inputs, required outputs, scoring and archive rules. [Judging requirements](JUDGING_REQUIREMENTS.md) tracks the solution evidence and release checks.

## How it works

1. **Check the product.** Inspect launch attributes and flag missing, invalid or unfamiliar values. The React buying desk shows 150 products and highlights the ten widest eight-week demand ranges. Select a row to see the reason.
2. **Estimate weekly sales.** CatBoost and LightGBM learn from completed historical launches, including how each subcategory sells in each weather season and the typical week-by-week sales curve learned from complete product lifetimes. We average their estimates in units.
3. **Show the uncertainty.** X3 applies eight-week patterns of historical forecast error to produce 123 possible demand paths. Sum each path to estimate total demand.
4. **Compare initial orders.** X9 uses the shortage and leftover costs supplied by the buyer to find the integer quantity with the lowest average simulated loss. Buyers can compare costs with the Python CLI. Interactive overrides and approval are planned.

## What we verified

Across 338 historical launches, the submitted forecast scored **0.712390** with the official evaluator. That is up from 0.710542 without the lifetime sales curve, 0.702213 without the season-by-subcategory signal and 0.685349 for CatBoost alone. Its total absolute weekly error amounted to **36.55% of actual units**. Its intended 80% weekly range contained actual sales **78.77%** of the time. Simulated purchase loss fell at all three tested cost ratios. The latest change improved three of four historical periods, including July 2025, the period most like the incoming launches. October 2025 scored slightly lower, and the paired 95% interval for the gain (−0.0026 to +0.0090) includes zero. Sale and festival lifts learned from full histories, a Tweedie objective and seed bagging were tested and not adopted. The organizer holds the hidden test results. [Latest results](research/improvement_v2/PHASE7_LIFT_RESULTS.md) · [Season-by-subcategory results](research/improvement_v2/PHASE6_METRIC_RESULTS.md)

## Try one product

Follow the [buying desk setup](research/improvement_v2/buyer_app/README.md). From the repository root, compare two purchase policies for the same kurta using the saved scenario totals:

~~~bash
python decide.py SKU-0LNJNANY --shortage-cost 1 --leftover-cost 1
python decide.py SKU-0LNJNANY --shortage-cost 3 --leftover-cost 1
~~~

The recommended national order moves from **2,516 to 3,374 units**. The demand scenarios stay fixed. The second policy puts more weight on avoiding shortages. The penalties are illustrative and the quantities cover all six store clusters.

[Model comparison and limitations](research/reports/ACCURACY_PHASE_DECISION.md) · [Research reproduction](research/accuracy_reproduction.md) · [Historical validation](research/reports/FINAL_VALIDATION_AUDIT.md)
