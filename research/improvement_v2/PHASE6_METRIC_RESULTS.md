# Phase 6 · Forecast accuracy screen

The season-by-subcategory feature raised the historical official score from **0.702213** to **0.710542**. Its paired 95% interval for the gain was **−0.00204 to +0.01559**, so it missed the registered reliability gate. **On 2026-12-18 the user directed the team to optimize for the jury rubric rather than the internal reliability gate, and the season-by-subcategory blend was adopted for the submission and buyer demo.** It has the highest expected historical score of any reproducible candidate and lower simulated purchase loss at all three cost ratios. The gate miss and the weaker 2026 periods are disclosed. The earlier blend scored **0.702213**, and the CatBoost + X3 forecast originally under `submission/` scored **0.685349**. [Adoption record](#adoption-of-the-season-by-subcategory-blend) [Historical comparison](MODEL_COMPARISON.csv) · [Run manifest](results/manifests/V2-P06-001/20261218-metric-screen-02.md)

## Inner screening

Only the supplied 2024 launch cohorts were used to choose challengers. The season-by-subcategory feature lowered pooled raw weekly WAPE from 40.69% to 40.27% and improved both cohorts. Relative price lowered pooled WAPE to 39.70% but worsened April WAPE from 43.18% to 43.65%. The strongest volume-weighted fit lowered pooled WAPE to 40.36% but worsened April to 45.11%. Higher leaf support, cluster models, brand and gender parsed from names, and the mature-donor scale adjustment each failed to improve pooled WAPE by the registered minimum. [Registered arms and gates](experiments/V2-P06-001/README.md)

## Historical outer comparison

The unchanged organizer evaluator scored 338 launches and 2,704 SKU-weeks across four previously inspected origins. The control reproduced the archived pooled and per-origin metrics, and its incoming CSV matched the verified demo forecast byte for byte. Each arm used its own January–April 2025 X3 ratios. Hidden test outcomes remain with the organizers.

| Metric | Verified blend | Season × subcategory |
| --- | ---: | ---: |
| Official pooled score | 0.702213 | 0.710542 |
| Weekly WAPE | 37.62% | 37.13% |
| P10–P90 coverage | 78.11% | 79.44% |
| Scaled interval score | 1.7635 | 1.7315 |
| January 2026 WAPE | 37.61% | 38.33% |
| April 2026 WAPE | 36.24% | 36.31% |
| Highest-volume quartile signed bias | −21.10% | −21.07% |
| Mean realized purchase loss at 3:1 illustrative costs | 1,592.22 | 1,565.27 |

The challenger passed nine of ten outer gates. Both 2026 official scores fell despite the pooled improvement, and high-volume WAPE rose from 36.32% to 36.80%. The 3:1 simulated purchase loss fell 1.69% and the 1:1 and 1:3 safeguards passed. Keep the feature as a challenger for later chronological evidence. [Registered decision rule](experiments/V2-P06-001/README.md#execution-registration)

## Submission and buyer evidence

- **Problem framing and technical soundness.** The selected blend uses launch-time inputs, models eight national launch weeks and derives initial buys from coherent eight-week scenario totals. The study separates inner selection, January–April 2025 calibration and historical evaluation.
- **Forecast scoring.** The unchanged evaluator accepted all 1,200 required incoming keys for both the control blend and the season-by-subcategory forecast. The latter is now the submission (see the adoption record below). [Selected forecast](../../submission/R4_predictions.csv)
- **Buyer usability and responsibility.** The demo and submission share one forecast. All 750 saved buy quantities match the CLI across five illustrative cost pairs. The 900 cluster allocations conserve the equal-cost national buys. The forecast still carries material high-volume underprediction risk. [Buy quantities](../../data/demo/inner_blend_orders.csv) · [Review queue](../../data/demo/inner_blend_review.csv)
- **Demo.** The existing attribute explanations and scenarios belong to the selected blend. The purchase and snapshot regression tests passed locally. A clean-copy rehearsal on 2026-12-18 passed the five release tests, both CLI examples, the desk build and the desk API after the scenario hash pin in `buyer_app/api.py` was updated. Archive packaging and live judging rehearsal remain. [Demo documentation](buyer_app/README.md)

## Adoption of the season-by-subcategory blend

**Superseded 2026-12-18 by V2-P07-002**, which adds the lifetime age-shape feature to this blend. The hashes below record the Phase 6 snapshot. [Phase 7 results](PHASE7_LIFT_RESULTS.md)

**2026-12-18 · V2-P06-002.** The user directed the team to optimize for the jury rubric and organizer guidelines rather than the internal reliability gate. The season-by-subcategory blend replaced the control blend in `submission/` and `data/demo/`.

- **Snapshot builder.** [build_snapshot.py](experiments/V2-P06-002/build_snapshot.py) refits both learners at the July 2026 origin, applies the arm's own January–April 2025 X3 ratios and writes the forecast, 123 scenario totals, 150 orders at five cost pairs, the ten-item review queue, 1,200 component driver rows and 900 cluster allocations. Built for the control arm, it reproduced all six previous demo files and both submission files byte for byte. The season-by-subcategory forecast matches the V2-P06-001 screen output and Codex's independent run (SHA-256 `29457cf1…216db`).
- **Checks.** The unchanged evaluator `--check-only` accepted all 1,200 keys with the allocation. All 750 saved buys and expected losses match `purchase.recommend`. The six-cluster allocations conserve each 1:1 national buy. All five repository tests pass after updating the worked example.
- **Buyer effect.** The total 1:1 buy across the 150 incoming SKUs falls 3.23%, from 366,421 to 354,591 units. For SKU-0LNJNANY the CLI recommends 2,560 units at 1:1 and 3,486 at 3:1, previously 2,739 and 3,759.
- **Responsibility.** The historical gain comes from the July and October 2025 origins. Both 2026 origins scored slightly lower (−0.0049 and −0.0006), the paired interval spans zero and the outer cohorts were previously inspected. Highest-volume underforecasting (−21% P50 bias) is unchanged. The hidden July–September 2026 launches are the most recent cohort, so the realized gain may be smaller than the pooled estimate.

| Adopted file | SHA-256 |
| --- | --- |
| `submission/R4_predictions.csv` = `data/demo/inner_blend_incoming.csv` | `29457cf177fdc0adcdc6fb81f5658bfb782a73b55ed64ffef8e8491eb68216db` |
| `submission/R4_cluster_allocation.csv` = `data/demo/inner_blend_allocation.csv` | `90a66d380804b1daf715ac5347c4d8c4c75c08075abd2aa871ecf0ccdddf76ae` |
| `data/demo/scenario_totals.csv` | `1a769649944bfefe053333af38a5143b3019355eb29554dd22a6d122dc78c799` |
| `data/demo/inner_blend_orders.csv` | `d5cf51c64e45d82be13df429079c0103dd80f20289a57dbfa06296f7845b6351` |
| `data/demo/inner_blend_review.csv` | `f283ce9c59eec104d37439257debecdd42d506a4f71d0a50a756b80f5f4d38fc` |
| `data/demo/inner_blend_drivers.csv` | `b32818fe043c1290ed633aeff1aa6e2c8eafbde95aa58a8dd9f9530344f4f9f6` |
