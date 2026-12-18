# Phase 3 · Rolling X3 library

**V2-P03-001 is closed. Keep the fixed X3 library in the verified CatBoost/LightGBM working candidate.** Replacing the 123 original paths with the 123 newest eligible paths slightly improved WAPE in both affected origins. The official score and shortage-heavy purchase loss moved in opposite directions across the two origins. Four of twelve registered checks failed on the primary 2026 panel. [Registration](experiments/V2-P03-001/README.md) · [Run manifest](results/manifests/V2-P03-001/20261217T103956Z-01.md)

## Chronology, provenance and parity

Both arms used the same saved raw log1p CatBoost forecasts and actuals. The donor raw forecasts came from the historical source snapshot at or before each donor's launch. Phase 1B and Phase 2 reproduce identical control prediction and calibration files byte for byte. The historical fit records place the calibration and outer models at the registered origins with 499, 672, 752, 869 and 960 prior mature training SKUs. We matched the archived target keys and outcomes to national totals rebuilt from organizer cluster sales and confirmed the original 123 calibration labels and ratios. All selected donors had eight complete weeks mature by the target origin, and no target SKU entered its own library. This verifies the archive's chronology and provenance without retraining. [Evidence and hashes](results/runs/V2-P03-001/20261217T103956Z-01/evidence.json)

| Target origin | Eligible newer paths | Selected library, 123 trajectories each | Launch range | Latest maturity |
| --- | ---: | --- | --- | --- |
| 2025-07-07 | 0 | Original bank, 17 Mondays | Jan 6–Apr 28, 2025 | 2025-06-23 |
| 2025-10-06 | 40 | Original bank, 17 Mondays | Jan 6–Apr 28, 2025 | 2025-06-23 |
| 2026-01-05 | 157 | 73 July-origin and 50 October-origin paths, 14 Mondays | Aug 11–Nov 10, 2025 | 2026-01-05 |
| 2026-04-06 | 248 | 79 October-origin and 44 January-origin paths, 17 Mondays | Oct 20, 2025–Feb 9, 2026 | 2026-04-06 |

The fixed-library control reproduced all P10, P50 and P90 predictions for **2,704 SKU-week rows** and all five official metrics exactly at each origin and pooled. It also reproduced quantities and realized losses for **1,014 historical purchase decisions**. The single treatment started after these checks. July and October 2025 took the registered fallback and retained exact weekly quantiles and eight-week scenario totals. The run recorded **zero fits**, one process with numerical libraries set to one thread, 2.381 seconds, and **703,231 bytes** of run artifacts. The references, working candidate and submission hashes matched. [Donor ledger](results/runs/V2-P03-001/20261217T103956Z-01/donors.csv) · [Exact parity](results/runs/V2-P03-001/20261217T103956Z-01/parity.json)

## Forecasting outcomes

| Panel | SKUs / SKU-weeks | Official score, fixed → rolling | WAPE, fixed → rolling | P10–P90 coverage, fixed → rolling | Scaled interval score, fixed → rolling |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Primary 2026 panel** | **134 / 1,072** | **0.709678 → 0.707166** | **36.7858% → 36.6925%** | **79.4776% → 81.4366%** | **1.812653 → 1.818399** |
| January 2026 | 91 / 728 | 0.697437 → 0.703498 | 37.4625% → 37.3672% | 77.7473% → 79.5330% | 1.886611 → 1.889058 |
| April 2026 | 43 / 344 | 0.716742 → 0.709517 | 35.2765% → 35.1874% | 83.1395% → 85.4651% | 1.647678 → 1.660783 |
| July 2025 fallback | 107 / 856 | 0.703230 → 0.703230 | 37.7436% → 37.7436% | 78.6215% → 78.6215% | 1.760022 → 1.760022 |
| October 2025 fallback | 97 / 776 | 0.634549 → 0.634549 | 44.6490% → 44.6490% | 74.4845% → 74.4845% | 2.141887 → 2.141887 |
| Full four-origin policy | 338 / 2,704 | 0.685349 → 0.687910 | 39.4392% → 39.4029% | 77.7737% → 78.5503% | 1.894894 → 1.897131 |

The primary score difference was **−0.002512** with a paired 95% interval of **[−0.009296, +0.014131]**. The 3,000 resamples kept SKUs together by launch Monday and were stratified by origin with seed 42. There were 19 affected launch Mondays. The interval is conditional on the chosen libraries. The higher full-panel score reflects coverage moving closer to 80% when the two fallback origins are included. That aggregate does not change the registered primary comparison.

On the primary panel, average weekly interval width increased from 415.74 to 431.11 units. Lower-tail misses fell from 11.29% to 8.96%, and upper-tail misses rose from 9.24% to 9.61%. Pooled P50 bias worsened from −8.17% to −11.30%. Week-one WAPE improved from 40.31% to 40.22% and week-one bias moved from −24.69% to −21.70%. The highest launch-visible forecast-size bin (40 SKUs) moved from −7.82% to −10.83% bias and 34.78% to 34.91% WAPE. The highest retrospective actual-volume quartile (35 SKUs) had a similar deterioration, from −17.08% to −19.54% bias and 35.54% to 36.14% WAPE. The bins and categories are descriptive. All cohorts were previously inspected. [Weekly and subgroup metrics](results/runs/V2-P03-001/20261217T103956Z-01/forecast_metrics.csv)

## Purchase outcomes

The same integer purchase rule computed orders from total demand after summing each complete weekly scenario. Loss values are illustrative cost units per SKU, calculated from realized eight-week shortage and excess. [Purchase policy](../../purchase.py#L16) · [Pooled and per-origin costs](results/runs/V2-P03-001/20261217T103956Z-01/purchase_metrics.csv)

| Panel and shortage:excess cost | Mean order, fixed → rolling | Mean shortage, fixed → rolling | Mean excess, fixed → rolling | Mean realized loss, fixed → rolling | Relative loss change |
| --- | ---: | ---: | ---: | ---: | ---: |
| Primary 2026, 1:1 | 2,474.25 → 2,442.44 | 506.49 → 517.02 | 299.40 → 278.13 | 805.89 → 795.16 | −1.3316% |
| Primary 2026, 1:3 | 1,938.05 → 1,764.22 | 841.33 → 979.75 | 98.05 → 62.64 | 1,135.49 → 1,167.67 | +2.8346% |
| Primary 2026, 3:1 | 3,455.22 → 3,284.78 | 184.57 → 229.06 | 958.46 → 832.51 | 1,512.16 → 1,519.69 | +0.4980% |
| January 2026, 3:1 | 3,562.37 → 3,272.52 | 208.36 → 276.87 | 1,044.55 → 823.20 | 1,669.64 → 1,653.80 | −0.9484% |
| April 2026, 3:1 | 3,228.47 → 3,310.74 | 134.21 → 127.88 | 776.28 → 852.23 | 1,178.91 → 1,235.88 | +4.8330% |

Both per-origin 3:1 changes passed the +5% guardrail, with April 0.167 percentage points below the cap. The pooled 3:1 loss exceeded its no-increase cap and 1:3 exceeded its +2% cap. Equal-cost loss fell in both affected origins. The result at 3:1 came from different tradeoffs across origins. January ordered less and saved more in excess than it lost to shortage, while April ordered more and its excess cost outweighed the shortage reduction. Scenario-expected 3:1 loss on the primary panel rose from 1,540.04 to 1,684.58. Eight-week total coverage moved from 79.85% to 83.58%, as lower misses fell from 11.19% to 7.46% and upper misses held at 8.96%. Greater total coverage therefore coexisted with higher shortage-heavy loss. [Purchase totals and tail diagnostics](results/runs/V2-P03-001/20261217T103956Z-01/total_demand_metrics.csv)

## Predefined decision

| Check | Required | Observed | Outcome |
| --- | ---: | ---: | --- |
| Primary official gain | ≥ 0.005 | −0.002512 | Fail |
| Lower bound of paired 95% interval | > 0 | −0.009296 | Fail |
| Primary WAPE increase | ≤ 0 pp | −0.0933 pp | Pass |
| January / April WAPE increase | Each ≤ 1 pp | −0.0953 / −0.0891 pp | Pass both |
| Primary distance from 80% coverage increase | ≤ 1 pp | +0.9142 pp | Pass |
| Primary scaled interval score increase | ≤ 0.05 | +0.005746 | Pass |
| January / April realized 3:1 loss increase | Each ≤ 5% | −0.9484% / +4.8330% | Pass both |
| Primary realized 3:1 loss increase | ≤ 0% | +0.4980% | Fail |
| Primary realized 1:1 loss increase | ≤ 2% | −1.3316% | Pass |
| Primary realized 1:3 loss increase | ≤ 2% | +2.8346% | Fail |

The evidence supports keeping the existing calibration in the working candidate. Newer, mature residuals changed tail coverage and buying behavior, and neither the official score nor shortage-heavy loss improved consistently across origins. This comparison isolates the membership rule. It cannot distinguish age from product mix and donor model vintage, and it supplies no fresh chronological evidence. No blend replay, library-size search or submission change was part of this experiment. [Machine-readable gates](results/runs/V2-P03-001/20261217T103956Z-01/evidence.json)

## Judging implications

| Criterion | Evidence and remaining gap |
| --- | --- |
| Problem framing · 20% | The initial-buy tradeoff changes by cost ratio and origin. The tested penalties remain illustrative. |
| Technical soundness · 25% | Exact parity and audited chronological donors isolate calibration membership. Performance on later launches is unknown. |
| Hidden split · 20% | The controlled comparison used the official evaluator on historical cohorts. The organizer's hidden outcomes remain unavailable. |
| Real-world usability · 15% | Forecasts and orders use the same joint paths. The 1:3 and 3:1 pooled loss failures weigh against replacing the working snapshot. |
| Responsibility · 15% | Documented small groups, candidate-specific provenance, and distinct weekly and total coverage. The raw model's feature explanations do not describe the change in calibration. |
| Demo · 5% | The comparison documents a concrete cost-sensitivity example. Clean-clone packaging and live rehearsal remain separate release tasks. |

[Judging checklist](../../JUDGING_REQUIREMENTS.md) · [Verified working candidate](TEAM_CANDIDATE_VERIFICATION.md)
