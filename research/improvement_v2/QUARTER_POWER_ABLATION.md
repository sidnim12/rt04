# Phase 2 · Quarter-power target ablation

**V2-P02-001 closed after the registered screen.** The fixed quarter-power target made the raw high-demand forecasts less biased. That gain did not carry through its own X3 library. The calibrated official score declined by 0.002636, and six of twelve gates failed. Keep CatBoost + X3 as the scientific reference, frozen CatBoost/XGBoost + X3 as the performance reference, and verified CatBoost/LightGBM + X3 as the working candidate. [Registration](experiments/V2-P02-001/README.md) · [Run manifest](results/manifests/V2-P02-001/20261216T200700Z-01.md)

## What ran

The scientific control fit CatBoost with RMSE on `log1p(units)`. The treatment fit the same regressor with RMSE on `4 * ((1 + units)^0.25 - 1)`, then inverted the transformed prediction after clipping it at zero. Both arms used the same 20 launch-time features, categorical columns, 160 depth-six trees, learning rate 0.08, and seed 42. Each arm used its own X3 library from the January 6, 2025 snapshot: 499 mature training launches and 123 calibration launches through April 30. Each of the 123 complete relative error trajectories was `actual / max(raw_forecast, 1)`. Forecasts multiply the weekly raw estimates by each trajectory, yielding 123 complete eight-week scenarios per SKU. [Fit](../src/folds.py#L17) · [Treatment inverse](experiments/V2-P02-001/run_ablation.py#L33) · [X3 construction](experiments/V2-P01-002/run_ablation.py#L145)

The outer fits used 672, 752, 869 and 960 complete training launches, respectively, with `launch + 56 days <= origin`. The two arms covered the same 338 SKUs and 2,704 unique SKU-week keys, matched to independently reconstructed organizer truth. The five control fits reproduced the archived quantiles and official metrics exactly at every origin and pooled. The five treatment fits started after all parity checks passed. The run used one process, four CatBoost threads, 30.923 seconds, and 1,039,930 bytes of run artifacts. Input, evaluator, protected reference and submission hashes matched. [Parity, input hashes and dependency evidence](results/runs/V2-P02-001/20261216T200700Z-01/evidence.json)

## Forecasting and calibration

| Pooled comparison | Official score | WAPE | P10–P90 coverage | Scaled interval score | P50 bias |
| --- | ---: | ---: | ---: | ---: | ---: |
| Log1p CatBoost + own X3 | 0.685349 | 39.4392% | 77.7737% | 1.894894 | −10.1018% |
| Quarter-power CatBoost + own X3 | 0.682713 | 39.2487% | 76.7012% | 1.906282 | −11.6771% |
| Working CatBoost/LightGBM + X3, saved | 0.702213 | 37.6228% | 78.1065% | 1.763543 | −9.5413% |
| Frozen CatBoost/XGBoost + X3, saved | 0.715236 | 36.5673% | 79.8817% | 1.733084 | −9.2267% |

The paired 95% interval for the official score difference was [−0.010462, +0.005357], using 3,000 launch-Monday resamples stratified by origin with seed 42. Pooled mean interval width fell from 413.69 to 390.72 units, lower misses shifted from 12.65% to 12.20%, and upper misses rose from 9.58% to 11.09%. Mean pinball loss over weekly P10, P50 and P90 moved from 44.00 to 44.02.

| Origin | SKUs / weeks | Official score, control → treatment | WAPE, control → treatment | Coverage, control → treatment |
| --- | ---: | ---: | ---: | ---: |
| 2025-07-07 | 107 / 856 | 0.703230 → 0.710036 | 37.7436% → 36.8851% | 78.6215% → 78.7383% |
| 2025-10-06 | 97 / 776 | 0.634549 → 0.632801 | 44.6490% → 43.9038% | 74.4845% → 73.1959% |
| 2026-01-05 | 91 / 728 | 0.697437 → 0.691853 | 37.4625% → 38.0543% | 77.7473% → 76.7857% |
| 2026-04-06 | 43 / 344 | 0.716742 → 0.713952 | 35.2765% → 36.4448% | 83.1395% → 79.3605% |

| Demand group | SKUs | Raw signed bias, control → treatment | Calibrated signed bias, control → treatment | Calibrated WAPE, control → treatment |
| --- | ---: | ---: | ---: | ---: |
| Pooled | 338 | −17.94% → −14.38% | −10.10% → −11.68% | 39.44% → 39.25% |
| Actual-volume Q1 | 85 | +31.58% → +40.09% | +44.57% → +45.02% | 63.28% → 63.08% |
| Actual-volume Q2 | 84 | +4.05% → +4.59% | +14.42% → +8.32% | 41.56% → 38.03% |
| Actual-volume Q3 | 84 | −14.10% → −10.10% | −5.85% → −7.73% | 37.69% → 36.95% |
| Actual-volume Q4 | 85 | −29.57% → −25.74% | −23.01% → −23.60% | 37.27% → 38.09% |
| Control-predicted volume Q4, ranked within origin | 82 | −18.02% → −14.28% | −10.39% → −11.82% | 39.41% → 39.65% |

Raw pooled WAPE improved from 39.7513% to 39.3040%. The raw forecast-to-actual ratio of standard deviations of log1p eight-week totals moved from 0.836 to 0.822. The corresponding ratio from sums of weekly P50 moved from 0.834 to 0.820. The raw bias improvements therefore did not coincide with broader cross-SKU dispersion on this measure. Actual-volume groups use hindsight, and the calibrated bias compares sums of weekly P50 to actual totals. Weekly medians do not establish a total-demand median. The full table includes raw WAPE and bias, dispersion, interval diagnostics, and counts for each origin, launch week, category and both quartile definitions. [Forecast metrics and diagnostic crosses](results/runs/V2-P02-001/20261216T200700Z-01/metrics.csv) · [SKU group assignments](results/runs/V2-P02-001/20261216T200700Z-01/diagnostic_groups.csv)

### What X3 changed

| Raw model / X3 library | Pooled official score | Pooled coverage | Calibrated actual-volume Q4 bias | Q4 WAPE |
| --- | ---: | ---: | ---: | ---: |
| Log1p / log1p | 0.685349 | 77.77% | −23.01% | 37.27% |
| Quarter-power / log1p | 0.684325 | 77.44% | −18.93% | 37.09% |
| Log1p / quarter-power | 0.679832 | 76.63% | −27.45% | 38.65% |
| Quarter-power / quarter-power | 0.682713 | 76.70% | −23.60% | 38.09% |

The median January–April calibration ratio declined from 1.0885 to 1.0350. The crossed comparisons show that substituting the smaller-ratio library attenuated P50 scale and reduced coverage on this historical panel. They are diagnostics with mismatched forecast and calibration models. Each deployable comparison uses the matching out-of-time library. The evidence is consistent with part of the raw scale shift being absorbed by relative-error calibration. It cannot establish whether launch features, CatBoost capacity, or calibration transfer across periods account for the remaining bias. [Calibration trajectories and metrics](results/manifests/V2-P02-001/20261216T200700Z-01.md)

## Purchase outcomes

Sum each full eight-week scenario before calling the common integer purchase policy in `purchase.recommend`. It uses the empirical critical fractile and evaluates neighboring integers by expected loss. Apply each chosen quantity to the same realized eight-week SKU totals. Costs are illustrative units per unit of shortage or excess. Results below are means per SKU across all 338 launches. [Policy](../../purchase.py#L16) · [Pooled and per-origin costs](results/runs/V2-P02-001/20261216T200700Z-01/purchase.csv)

| Shortage : excess cost | Mean realized loss, control → treatment | Relative loss change | Units short, control → treatment | Units excess, control → treatment |
| --- | ---: | ---: | ---: | ---: |
| 1:1 | 905.66 → 889.98 | −1.73% | 585.15 → 619.61 | 320.51 → 270.37 |
| 1:3 | 1,300.78 → 1,263.84 | −2.84% | 923.06 → 883.85 | 125.91 → 126.66 |
| 3:1 | 1,651.20 → 1,658.13 | +0.42% | 235.61 → 265.21 | 944.37 → 862.50 |

The 3:1 loss guardrail passed its +2% cap. The treatment ordered about 111 fewer units per SKU at 3:1, with about 30 more units short. The 1:1 and 1:3 cases were descriptive. Weekly forecast artifacts alone do not specify the joint paths needed for a corresponding purchase comparison with the frozen performance reference or the working candidate in this run.

## Registered decision

| Gate | Required | Observed | Pass |
| --- | ---: | ---: | --- |
| Pooled official gain | ≥ 0.005 | −0.002636 | No |
| Paired 95% lower bound | > 0 | −0.010462 | No |
| Raw Q4 absolute signed-bias reduction | ≥ 1 pp | +3.8245 pp | Yes |
| Calibrated Q4 absolute signed-bias reduction | ≥ 2 pp | −0.5946 pp | No |
| Calibrated Q4 WAPE increase | ≤ 0 pp | +0.8161 pp | No |
| Calibrated pooled WAPE increase | ≤ 0 pp | −0.1905 pp | Yes |
| Calibrated Q1 WAPE increase | ≤ 2 pp | −0.1973 pp | Yes |
| Calibrated Q1 positive-bias increase | ≤ 2 pp | +0.4526 pp | Yes |
| Calibrated WAPE increase in each 2026 origin | ≤ 1 pp | +0.5918 / +1.1683 pp | No |
| Pooled distance from 80% coverage increase | ≤ 1 pp | +1.0725 pp | No |
| Pooled scaled interval score increase | ≤ 0.05 | +0.011388 | Yes |
| Realized 3:1 loss increase | ≤ 2% relative | +0.4198% | Yes |

The experiment closes at the fixed 0.25 power. The four evaluation cohorts were previously inspected. The bootstrap quantifies variability across launch dates on that historical panel and supplies no independent validation. The study does not rule out other target formulations or provide a reason to select one using these outer outcomes. [Machine-readable decisions](results/runs/V2-P02-001/20261216T200700Z-01/evidence.json)

## Judging implications

| Criterion | Evidence and remaining gap |
| --- | --- |
| Problem framing | The three cost settings show how reductions in excess stock can raise shortage exposure under the same ordering policy. True penalty values remain unknown. |
| Technical soundness | Control parity, isolated target change and arm-specific calibration were verified. The treatment failed the registered comparison. |
| Hidden split | The working candidate retains its verified forecast snapshot. There is no untouched labeled cohort or hidden score for the treatment. |
| Real-world usability | Historical buyer loss improved at two cost ratios and worsened at the shortage-heavy ratio. Candidate-level explanations, review flags and allocations were outside this screen. |
| Responsibility | The results disclose the lowest- and highest-volume bias and separate illustrative purchasing losses from deployment outcomes. |
| Demo | The ablation gives a documented example of the cost trade-off. Release packaging and the live jury rehearsal are still open. |

The [judging requirements](../../JUDGING_REQUIREMENTS.md) and verified [working candidate](TEAM_CANDIDATE_VERIFICATION.md) remain the release handoff. Blend integration was not run.
