# Second-stage validation audit

This audit supersedes any description of the January 2026 cohort as untouched. Read [the frozen design](../advanced_protocol.md), [recomputed scores](../outputs/advanced/verified.csv) and [official requirements](REQUIREMENTS_TRACEABILITY.md).

| Status | Question | Evidence |
|---|---|---|
| RESOLVED | Was historical practice truth duplicated? | All 5,136 rows join exactly to sales. Exclude labels through maturity masks. Every retrieved historical launch ends before its snapshot |
| RESOLVED | What was available at launch? | Catalogue, price, campaign plan and known calendar only. Fixed normalization, unknown material marker, no discontinuation predictors. Categorical target statistics are internal to each training fit. Historical group means use an as-of join on launch plus 56 days even for training rows |
| RESOLVED | Are tuning, calibration and forecasting ordered? | Tuning July–October 2024, calibration January–April 2025, rolling July and October 2025, January and April 2026. Fixed inner blocks reused at each outer date. Each held-out quarter is disjoint. Prior mature outcomes can enter later fits |
| RESOLVED | Can previous results be reproduced? | All 44 saved model and period combinations rescored via unchanged evaluate.py. Original practice baseline .625677, incumbent .703230, WAPE 44.55% to 37.74%, coverage 78.62%. Inspected historical scores .703194 incumbent, .687735 log, .626214 weighted, .647658 X1, .678717 adaptive |
| ACCEPTABLE LIMITATION | Selection bias | There is no new independent final test. Rolling evaluation includes previously reviewed examples. Paired Monday resampling respects within-launch dependence but cannot remove adjacent-week correlation, selection bias or multiple testing |
| RESOLVED | Do explanations match predictions? | Weekly SHAP plus intercept equals log1p of the raw tree estimate within 0.00002 for practice, inspected test and new products. Apply expm1 to the whole sum. Scenario quantiles and purchases are separate transformations. Effects are associative |
| UNRESOLVED | New materials and colours | Nine incoming products have unseen levels. None in ordinary rolling cohorts. Artificial leave-level-out tests do not identify natural novelty performance |
| UNRESOLVED | Seasonal reliability and extreme misses | See below. No category multipliers fitted |
| ACCEPTABLE LIMITATION | Scenario support | 123 complete trajectories from one period. Reusing them increases numerical resolution only |
| RESOLVED | Official outputs | Eight national weeks per new product, p10/p50/p90. Primary weights 60/25/15 for capped WAPE skill, proximity to 80% coverage and capped scaled interval skill. State shortage and excess costs, buy, attribute explanations and ten named uncertain products. Six-cluster allocation is optional and reported separately |
| NOT VERIFIED | Other restrictions | The local guide and prototype PDF support modularity and live extension. No separate Participant Coding Guidelines, complete Rule 12 text, blanket AI authorization, external-data permission or dependency whitelist independently established. No external predictive data used. Hidden score and on-site requirements unavailable |

## Seasonal and extreme failures

[Dates and seasons](../outputs/advanced/season.csv) give each distinct launch Monday and counts. The intervals below resample entire products within each small subgroup. Treat them as descriptive.

| Period | Group | Products | Bias | Width in units | Pinball | Coverage and 95% range |
|---|---|---:|---:|---:|---:|---|
| Practice | Winterwear | 9 | +67.3% | 221 | 32.03 | 37.5% [18.1, 59.7] |
| Practice | Rainwear | 8 | +9.2% | 491 | 47.11 | 76.6% [51.6, 95.3] |
| Inspected | Winterwear | 5 | −39.7% | 198 | 66.70 | 40.0% [10, 70] |
| Inspected | Rainwear | 12 | +6.8% | 358 | 35.42 | 65.6% [44.8, 83.3] |

Eight of nine practice winterwear launches were in monsoon. Four of five later launches were in winter. Eleven of twelve later rainwear launches were pre-monsoon. Opposing winterwear biases suggest a changing product and season mix. Broad residual pooling may miss these conditional tails. The samples cannot establish a causal explanation.

SKU-HDTLM9ZI was a white cotton private-label value kurta priced at INR 499, launched 30 March 2026 before monsoon without a campaign. Observed 14,482 units versus scenario mean 6,253, central range 3,491–9,692, median 5,588 and equal-cost buy 5,588. The 8,894-unit miss exceeds even the upper scenario bound in demand terms. A low-price high-volume tail is plausible. No product-specific correction or unsupported stockout claim follows.

## Stability and attribution

[Five-seed stress](../outputs/advanced/sensitivity.csv) on the inspected test gave primary .6690–.7028 at 25 trajectories, .6824–.7061 at 60 and .6981–.7040 at 100. All 123 yield .703194 regardless of permutation. Sampling 2,000 with replacement yields .7023–.7072. Clipping relative errors at the first and 99th percentiles left primary unchanged. Using only high-scale errors scored .6924 versus .7030 for low-scale. Prefer enumerating all paths. This does not establish tail sufficiency.

[Controlled cost comparison](../outputs/advanced/attribution.csv) holds the realized 3-to-1 penalty fixed. Within the same calibrated distribution, changing the median buy to the 75th percentile cut loss from 1,898.45 to 1,592.30, or 16.13%. The central estimator and calibration were identical. At the same 75th percentile, switching additive paths to calibrated relative paths reduced loss from 1,710.68 to 1,592.30 and switching older relative paths reduced it from 1,700.66. These contrasts overlap and cannot be added.

Absolute width, relative width, expected loss, distance and cost sensitivity are reported separately. The ten widest products per fold averaged 2,806 units of absolute regret versus 880 for the average fold. The ten most distant averaged 499 units but 84% relative error versus 41% overall. Neither signal is a probability.
