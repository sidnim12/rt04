# Season boundary timing ablation

**V2-P01-002 · Completed 2026-12-17 IST · End the registered screen.** The run tested one numeric feature, forecast week minus the first scheduled season-change week, with a sentinel of 8 when the season stays unchanged. The CatBoost architecture and global X3 procedure were fixed. Each arm built its own 123-trajectory calibration library. [Registered design](experiments/V2-P01-002/README.md) · [Run manifest](results/manifests/V2-P01-002/20261216T192000Z-01.md)

## Parity and execution

The control was checked before any treatment fit. On each origin and pooled, all 2,704 P10, P50 and P90 rows matched the archive exactly at loaded precision. The five archived official metrics also matched exactly at scorer precision. This exceeded the registered parity requirement without changing the reference or tolerances. The pinned input hashes matched, and the two arms and archived performance reference used identical evaluation keys and labels. One process used four CatBoost threads, five fits per arm, 31.0 seconds, and 1,056,689 bytes of run artifacts, within the 10-fit, 20-minute and 20 MiB limits.

## Results

| Reference or treatment | Official score | WAPE | P10–P90 coverage | Scaled interval score | Aggregate P50 bias |
| --- | ---: | ---: | ---: | ---: | ---: |
| CatBoost + X3 scientific control | 0.685349 | 39.4392% | 77.7737% | 1.894894 | −10.1018% |
| CatBoost + boundary offset + X3 | 0.679851 | 39.4790% | 76.1834% | 1.902621 | −15.6292% |
| Frozen CatBoost/XGBoost + X3 performance reference | 0.715236 | 36.5673% | 79.8817% | 1.733084 | −9.2267% |

The score fell **0.005498**. The exploratory paired 95% interval for the score change was **−0.015459 to +0.004554**, using 3,000 resamples of whole launch Mondays within each origin. The interval includes zero and its upper endpoint falls below the registered +0.005 effect threshold. Weekly WAPE was effectively flat overall, while coverage fell 1.5903 percentage points and signed bias moved further below zero.

| Origin | SKUs | Official score change | Raw WAPE, control → treatment | P50 WAPE, control → treatment |
| --- | ---: | ---: | ---: | ---: |
| July 2025 | 107 | +0.008256 | 37.7290% → 36.1095% | 37.7436% → 36.5289% |
| October 2025 | 97 | −0.011897 | 45.9650% → 45.5558% | 44.6490% → 45.2394% |
| January 2026 | 91 | −0.009159 | 36.8761% → 37.6015% | 37.4625% → 37.9842% |
| April 2026 | 43 | +0.002622 | 35.9411% → 35.9408% | 35.2765% → 36.1118% |

On 199 launches that crossed a season boundary, raw WAPE improved from 39.8092% to 39.2020% and raw bias moved from −21.9335% to −19.5244%. With the registered model-specific X3 libraries, the direction reversed for the reported medians. Transition P50 WAPE rose from 38.8605% to 39.3980%, and signed bias worsened from −14.4231% to −18.2604%. Relative to its own raw curve, the P50 reduced transition underforecasting by 7.51 points for the control and 1.26 points for the treatment. This is descriptive evidence about the two fitted pipelines. No calibration swaps or alternative treatments were run.

Among 139 launches without a transition, P50 WAPE improved by 0.7757 points from 40.3874% to 39.6117%, alongside a larger underforecast (−3.0218% to −11.3182%). Week-one WAPE rose from 43.2389% to 44.0031%. The metrics artifact includes the full launch-week and subgroup breakdown, raw bias, pinball loss, interval width, and both miss rates. The April stable subgroup contains eight launches from one Monday, below the registered subgroup support threshold.

## Registered decision

| Gate | Observed | Outcome |
| --- | ---: | --- |
| Primary gain at least +0.005 and paired lower endpoint above 0 | −0.005498 and −0.015459 | Fail both |
| Transition absolute bias reduction at least 2 points | −3.8373 points | Fail |
| Transition WAPE increase at most 0 | +0.5375 points | Fail |
| Pooled, stable, January 2026 and April 2026 WAPE increases each at most 1 point | +0.0398, −0.7757, +0.5217 and +0.8353 points | Pass |
| Increase in pooled distance from 80% coverage at most 1 point | +1.5903 points | Fail |
| Scaled interval score increase at most 0.05 | +0.007727 | Pass |

Keep CatBoost + X3 as the scientific reference and frozen CatBoost/XGBoost + X3 as the performance reference. The tested offset is closed under this registration. The modest raw gains and July improvement remain exploratory because the four historical cohorts were already inspected. Calendar regime and release timing are linked, and stable/transition overlap by month and subcategory is thin. The result does not settle whether a genuinely different seasonal representation would help. Any such question requires its own design and approval. The organizer pack still has no verified pre-launch SKU-level store coverage.
