# Phase 7 · Full-history lifts, Tweedie, bagging and age shape

**2026-12-18 · V2-P07-001 and V2-P07-002.** The user asked the team to learn demand surges from the 73% of historical units sold after launch week 8, to keep October-quarter launches on the previous model, and to test a Tweedie objective, seed bagging and an age-decay shape learned from full product lifetimes. **The age-shape feature raised the historical official score from 0.710542 to 0.712390 and is now the submitted and demo forecast.** The calendar-lift feature, Tweedie and bagging did not improve the pooled score. [Registration](experiments/V2-P07-001/README.md) · [Run](results/runs/V2-P07-001/20261218-screen-01/)

## Why the earlier holiday feature lost in October

The Phase 4 week-9+ holiday feature gained 0.011 in the July 2025 period and lost 0.010 in October 2025. In the adopted forecast, the October cohort has only 41 festive-sale weeks because its launches mostly fall after Diwali. Those festive weeks were already overforecast (+7.6% P50 bias). Its 580 ordinary weeks were underforecast (−16.0%), mostly in the November–December wedding season. An explicit festive lift moves volume toward festive weeks and lowers the baseline for ordinary weeks. That pushes October's overforecast festive weeks higher and its underforecast ordinary weeks lower. Phase 4 recorded the same mechanism: non-festive bias worsened from −9.83% to −13.56%. July launches run into Navratri and Diwali, where the feature helps.

## Inner screen

Raw weekly WAPE on the 2024 inner cohorts selected `lift`, `shape` and `lift_shape`. Tweedie (41.28%) and bagging (40.12%) missed the 0.0025 minimum gain against the control's 40.27%.

| Arm | April 2024 | July 2024 | Pooled |
| --- | ---: | ---: | ---: |
| Control | 42.74% | 39.09% | 40.27% |
| Calendar lift | 43.81% | 37.98% | 39.86% |
| Age shape | 42.31% | 38.59% | 39.79% |
| Lift + shape | 43.92% | 37.57% | 39.62% |
| Tweedie | 45.93% | 39.08% | 41.28% |
| Five-seed bagging | 43.61% | 38.47% | 40.12% |

## Historical outer comparison

The runner reproduced the control's 2,704 historical rows and the 1,200-row submission before scoring any arm. Each arm used its own January–April 2025 X3 ratios.

| Arm | Official score | Paired 95% interval | WAPE | Coverage | July 2025 | October 2025 | January 2026 | April 2026 |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Control | 0.710542 | — | 37.13% | 79.44% | 0.7294 | 0.6929 | 0.6907 | 0.7135 |
| **Age shape (adopted)** | **0.712390** | −0.0026 to +0.0090 | **36.55%** | 78.77% | **0.7370** | 0.6896 | **0.6974** | 0.7134 |
| Calendar lift | 0.710187 | −0.0059 to +0.0071 | 36.98% | 78.99% | 0.7282 | 0.6957 | 0.6920 | 0.6980 |
| Lift + shape | 0.709881 | −0.0120 to +0.0118 | 36.77% | 78.33% | 0.7296 | 0.6898 | 0.7008 | 0.6980 |
| Tweedie | 0.709250 | −0.0102 to +0.0072 | 37.31% | 79.96% | 0.7268 | 0.6828 | 0.6911 | 0.7206 |
| Five-seed bagging | 0.710941 | −0.0048 to +0.0057 | 36.89% | 79.14% | 0.7331 | 0.6928 | 0.6887 | 0.7137 |

- **Age shape.** Three of four periods improved, with the largest gain in July 2025, the period most like the July–September 2026 incoming launches. Simulated purchase loss fell at 1:1 (851.9 to 834.2), 3:1 (1,565.3 to 1,564.6) and 1:3 (1,188.8 to 1,183.3). Highest-volume bias moved from −21.07% to −20.85%. Coverage moved 0.67 points further below 80%.
- **Calendar lift.** It helped October 2025 and lost 0.0155 in April 2026, a period with no festive or sale weeks in which the lift mainly shifted seasonal levels. Combined with age shape, it cut highest-volume bias to −14.76% but lowered the pooled score.
- **Tweedie.** It improved April 2026 and coverage but lost in the other three periods.
- **Bagging.** It was nearly neutral.

**Launch-quarter routing.** The registered routed variant applied the lift-plus-shape union outside October–December and scored 0.710724. Applying the same rule to the age-shape arm after the run scored 0.713339 (WAPE 36.52%, coverage 78.92%). That rule was chosen after seeing the results, and all 150 incoming SKUs launch from July to September, so it does not change the submission.

## Adoption

[build_snapshot.py](experiments/V2-P07-002/build_snapshot.py) reuses the V2-P06-002 table logic. Built for the control, it reproduced all six demo files byte for byte. The age-shape forecast matches the screen's incoming output. The unchanged evaluator `--check-only` accepted all 1,200 keys with the allocation. All 750 saved buys match `purchase.recommend`, the cluster allocation conserves every 1:1 buy, the five release tests pass and the desk's scenario hash pin is updated.

- **Buyer effect.** The total 1:1 buy falls 2.89%, from 354,591 to 344,346 units. For SKU-0LNJNANY the CLI recommends 2,516 units at 1:1 and 3,374 at 3:1, previously 2,560 and 3,486.
- **Explanations.** The new `age_shape` feature is the strongest driver on 103 CatBoost and 117 LightGBM incoming rows of 1,200.
- **Responsibility.** The gain's paired interval includes zero. October 2025 scored 0.0033 lower and April 2026 was unchanged. The outer cohorts were previously inspected. Hidden July–September 2026 outcomes remain with the organizers.

| Adopted file | SHA-256 |
| --- | --- |
| `submission/R4_predictions.csv` = `data/demo/inner_blend_incoming.csv` | `c886428c97c42ba9c11b145844acd02db251221fb43129718c9ca80671a6cc3c` |
| `submission/R4_cluster_allocation.csv` = `data/demo/inner_blend_allocation.csv` | `b8489f0588a7170f0f0185759ada4f0e124d5ddc1852ea1a2a91cb6450015921` |
| `data/demo/scenario_totals.csv` | `09ebc26e87d2e084475be19c7c3164402edf9396d701f8a70a407fcd08b0e872` |
| `data/demo/inner_blend_orders.csv` | `6357564767cc8d3953cba7ee57b458f9b41724ad690a79cdd58651b7f31922ae` |
| `data/demo/inner_blend_review.csv` | `35bd2d2ae957344c2939807c4de8f60f7559e627972118caa237b0f8e88cd7d5` |
| `data/demo/inner_blend_drivers.csv` | `81fcad7d41f7c6dbca94f3a21cbbe8bdb9a0fe29c0727bbf3d10fe1647d778c0` |
