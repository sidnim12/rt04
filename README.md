# Zenith RT-04 · New-product buying assistant

A retail buyer has to place an initial order before a new product has sold a single unit. We estimate the first eight weeks of national demand, show a plausible range and calculate how the order changes when a missed sale costs more than an unsold unit.

[RT-04 challenge brief](PROBLEM_STATEMENT.md) covers the organizer’s scope, inputs, required outputs, scoring and archive rules. [Judging requirements](JUDGING_REQUIREMENTS.md) tracks the solution evidence and release checks.

## How it works

1. **Check the product.** Inspect launch attributes and flag missing, invalid or unfamiliar values. The LaunchIQ app shows all 150 incoming products and a ten-product review list, with the reasons each one needs a second look.
2. **Estimate weekly sales.** CatBoost and LightGBM learn from completed historical launches, including how each subcategory sells in each weather season and the typical week-by-week sales curve learned from complete product lifetimes. A regional model and four adjustments refine their blend: recent launch surprises, expected category-month volume, signals for likely breakout and novel products, and an event-adjusted weekly sales profile.
3. **Show the uncertainty.** X3 applies eight-week patterns of historical forecast error from 123 past launches, each also shifted one week earlier and later and adjusted for price, brand tier and campaign, to produce 369 possible demand paths. Sum each path to estimate total demand.
4. **Compare initial orders.** X9 uses the shortage and leftover costs supplied by the buyer to find the integer quantity with the lowest average simulated loss. In LaunchIQ the buyer sets both costs, sees the expected units short and left over, can override and approve the quantity, and gets a split across the six store clusters. The same rule runs in the Python CLI.

## What we verified

Across 338 historical launches, the submitted forecast scored **0.737302** with the official evaluator. That is up from 0.712390 for the previous CatBoost/LightGBM submission, 0.702213 without the season-by-subcategory signal and 0.685349 for CatBoost alone. Its total absolute weekly error amounted to **33.88% of actual units**. Its intended 80% weekly range contained actual sales **79.92%** of the time. It improved all four historical periods, but it was chosen from 738 variants scored on the same launches, so expect about 0.733 on new data. [Phase 39 results](research/improvement_v2/PHASE39_RESULTS.md) · [Incoming build](research/improvement_v2/PHASE40_RESULTS.md) Simulated purchase loss fell at all three tested cost ratios. The latest change improved three of four historical periods, including July 2025, the period most like the incoming launches. October 2025 scored slightly lower, and the paired 95% interval for the gain (−0.0026 to +0.0090) includes zero. Sale and festival lifts learned from full histories, a Tweedie objective and seed bagging were tested and not adopted. The organizer holds the hidden test results. [Latest results](research/improvement_v2/PHASE7_LIFT_RESULTS.md) · [Season-by-subcategory results](research/improvement_v2/PHASE6_METRIC_RESULTS.md)

## Run the app

Follow the [LaunchIQ setup](ui/README.md): install `launchiq/requirements.txt`, build `ui/`, then start `uvicorn launchiq.api:app` and open http://127.0.0.1:8041/. The sidebar follows the buyer's workflow: launch overview, catalogue, one product's weekly forecast and reasons, the order under costs, similar past launches, the ten to review, the order plan for all 150, and accuracy and limits. The app refuses to start if any forecast, scenario or order file differs from the submitted snapshot.

## Try one product

From the repository root, compare two purchase policies for the same kurta using the saved scenario totals:

~~~bash
python decide.py SKU-0LNJNANY --shortage-cost 1 --leftover-cost 1
python decide.py SKU-0LNJNANY --shortage-cost 3 --leftover-cost 1
~~~

The recommended national order moves from **2,368 to 3,189 units**. The demand scenarios stay fixed. The second policy puts more weight on avoiding shortages. The penalties are illustrative and the quantities cover all six store clusters.

[Model comparison and limitations](research/reports/ACCURACY_PHASE_DECISION.md) · [Research reproduction](research/accuracy_reproduction.md) · [Historical validation](research/reports/FINAL_VALIDATION_AUDIT.md)
