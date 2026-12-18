# Zenith RT-04 · New-product buying assistant

A retail buyer has to place an initial order before a new product has sold a single unit. We estimate the first eight weeks of national demand, show a plausible range and calculate how the order changes when a missed sale costs more than an unsold unit.

## How it works

1. **Check the product.** Inspect launch attributes and flag missing, invalid or unfamiliar values. The React buying desk shows 150 products and highlights the ten widest eight-week demand ranges. Select a row to see the reason.
2. **Estimate weekly sales.** CatBoost and LightGBM learn from completed historical launches. We average their estimates in units.
3. **Show the uncertainty.** X3 applies eight-week patterns of historical forecast error to produce 123 possible demand paths. Sum each path to estimate total demand.
4. **Compare initial orders.** X9 uses the shortage and leftover costs supplied by the buyer to find the integer quantity with the lowest average simulated loss. Buyers can compare costs with the Python CLI. Interactive overrides and approval are planned.

## What we verified

Across 338 historical launches, the working blend scored **0.702213** with the official evaluator. Its total absolute weekly error amounted to **37.62% of actual units**. Its intended 80% weekly range contained actual sales **78.11%** of the time. The blend improved pooled error over CatBoost alone, although CatBoost did better in both 2026 periods. The organizer holds the hidden test results.

## Try one product

Follow the [buying desk setup](research/improvement_v2/buyer_app/README.md). From the repository root, compare two purchase policies for the same kurta using the saved scenario totals:

~~~bash
python decide.py SKU-0LNJNANY --shortage-cost 1 --leftover-cost 1
python decide.py SKU-0LNJNANY --shortage-cost 3 --leftover-cost 1
~~~

The recommended national order moves from **2,739 to 3,759 units**. The demand scenarios stay fixed. The second policy puts more weight on avoiding shortages. The penalties are illustrative and the quantities cover all six store clusters.

[Model comparison and limitations](research/reports/ACCURACY_PHASE_DECISION.md) · [Research reproduction](research/accuracy_reproduction.md) · [Historical validation](research/reports/FINAL_VALIDATION_AUDIT.md) · [Judging requirements](JUDGING_REQUIREMENTS.md)
