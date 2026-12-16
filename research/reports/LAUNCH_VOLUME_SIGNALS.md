# Identifying high-volume launches

Run from the RT-04 Test worktree with the research environment using python -m research.src.launch_volume. The script verifies the supplied organizer data against inputs.sha256 and reads the saved price-and-calendar CatBoost–XGBoost point predictions. The official evaluator scores 2,704 national SKU-week rows for 338 products across four previously inspected chronological snapshots. The newest observed sales week is June 29, 2026. Incoming launches start July 6.

## Design

Flag the top quarter in each snapshot using one of four signals. Compare the forecast rank, a comparable-sales rank, their equally weighted ranks, and the gap between comparable sales and the forecast. Comparable sales use complete historical launches that share subcategory, campaign status and season, with prices within 25% on a multiplicative scale. Shrink their median first-week sales toward the broader subcategory median. Determine each flag before looking at actual sales for that target.

Scale week-one scenarios for the flagged products using a weighted median learned from prior flagged products whose eight-week windows have matured. Require twelve examples and shrink the estimated change toward zero. Keep weeks two through eight fixed. For this exploratory screen, prefer a week-one WAPE improvement of at least half a percentage point with no reduction in the official score. Require fresh evidence for any production change.

| Signal used for correction | Precision among flags | Week-one WAPE | Overall WAPE | Official score | Loss at 3:1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| No correction | — | 40.08% | 36.57% | 0.71524 | 1,570.34 |
| Existing forecast | 75.58% | 40.05% | 36.56% | 0.71526 | 1,570.24 |
| Comparable sales | 60.47% | 40.05% | 36.57% | 0.71538 | 1,569.46 |
| Combined rank | 70.93% | 40.08% | 36.57% | 0.71516 | 1,569.64 |
| Comparable minus forecast | 13.95% | 40.29% | 36.59% | 0.71481 | 1,573.20 |

Both the actual and forecast top groups contain 86 products in total. The original forecast ranking identifies 65 of them, versus 52 for comparable sales and 61 for the combined rank. Precision measures who sold the most. It does not establish who will be underforecast.

Comparable-based scaling reduces aggregate week-one underforecasting from 20.79% to 18.26%, but saves only 0.03 percentage points of WAPE. Its paired 95% WAPE gain interval is −0.73 to +0.65 points using whole launch Mondays. At three times the shortage penalty, mean simulated loss improves by less than one cost unit. Overall central interval coverage remains 79.88%.

Keep the frozen forecast and original intervals. Historical comparables may help a buyer review a forecast. They did not improve the model enough to justify an automatic correction. A genuinely new planned distribution signal, such as stores carrying a product at launch, could support a future test if it is available before launch.

[Metrics by period](../outputs/accuracy/launch_volume_metrics.csv) · [Signal precision](../outputs/accuracy/launch_volume_signals.csv) · [Correction factors](../outputs/accuracy/launch_volume_factors.csv)
