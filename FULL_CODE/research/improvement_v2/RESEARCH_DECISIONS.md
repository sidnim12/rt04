# Phase 41 checkpoint

Phase 41 preserves Phase 39 and verifies separate fitted inference. See [report](phase41/REPORT.md) for decisions and remaining source dependencies. Earlier checkpoints follow as historical records.

# Research decisions

**Phase 40 closed and adopted (2026-12-18).** At the user's direction the Phase 39 leader is now the submitted and demo forecast (historical 0.737302, expect about 0.733). Incoming build, buyer snapshot, app hashes, tests and docs were regenerated. [Phase 40 results](PHASE40_RESULTS.md)

This index carries forward decisions from the earlier studies. See [CURRENT_STATE.md](CURRENT_STATE.md) for comparable benchmark values and provenance. Future entries should give the date, experiment ID, judgment, evidence and rationale, plus the condition that would justify reopening the decision.

| Approach | Carried-forward decision | Rationale or reopening condition |
| --- | --- | --- |
| CatBoost + X3; equal CatBoost/LightGBM blend | Keep the incumbent as scientific reference and the verified blend as the working candidate. | Pooled gains coexist with weaker 2026 WAPE. Require fresh chronological comparison for replacement. [Accuracy phase decision](../reports/ACCURACY_PHASE_DECISION.md) · [Candidate verification](TEAM_CANDIDATE_VERIFICATION.md) |
| Enhanced CatBoost/XGBoost | Keep as a frozen scored reference. | Archived score is stronger on the exposed common benchmark. Investigate configuration, selection, and temporal evidence before considering promotion. [Accuracy phase decision](../reports/ACCURACY_PHASE_DECISION.md) |
| X3 joint trajectories and X9 cost-sensitive order | Retain as reference components. | Relative joint paths improved the official score in the rolling ablation. X9 reduced simulated loss with the same scenarios under asymmetric costs. Its costs are illustrative. [Rolling ablations](../reports/UPDATED_ABLATION_REPORT.md) |
| Standalone KNN, X1 shift and X2 adaptive blend | Reject as default forecasting approaches. | Direct analogue forecasts trailed boosting and the learned gate selected equal near and far weights within its grid. Reopen for materially different residual, risk, or partial pooling hypotheses. [Gower study](../reports/GOWER_KNN_RESEARCH.md) · [Rolling ablations](../reports/UPDATED_ABLATION_REPORT.md) |
| X4 scale and shape, local calibration, recency weighting, and X10 portfolio cap | Reject the tested implementations as defaults. | Shape gains did not transfer to the overall score, local calibration and recency lacked stable benefit, and the cap showed no realized gain over its control. Reopen only with distinct mechanisms and a new rationale. [Advanced research](../reports/ADVANCED_X_FACTOR_RESEARCH.md) |
| Regional allocation and attribute compression | Keep subcategory allocation optional. Keep compression exploratory. | Allocation can improve regional realized loss at a fixed national buy. Artificial level exclusions supply limited evidence for compression under natural novelty. [Rolling ablations](../reports/UPDATED_ABLATION_REPORT.md) |
| Seasonal bounds, launch-week specialist and analogue volume correction | Keep as prior exploratory screens. | The tests had thin seasonal support or small and inconsistent week-one gains. A new variant needs a different mechanism and a stronger validation design. [Seasonal bounds](../reports/SEASONAL_CALIBRATION.md) · [First week](../reports/FIRST_WEEK_ACCURACY.md) · [Volume signals](../reports/LAUNCH_VOLUME_SIGNALS.md) |

## 2026-12-17 · Phase 0B · V2-P00-001

Freeze the tracked rolling CatBoost + X3 predictions as the reference for paired experiments. The direct score matched the historical record across the full cohort, with traceable features, cutoffs, and calibration code. Preserve the team blend and the stronger frozen CatBoost/XGBoost predictions as challengers. The frozen comparison has the lowest WAPE in every inspected cohort, but its generating configuration and selection record are incomplete. Keep the matched organizer baseline archive-only until exact rolling forecasts are recovered. Revisit promotion only after fresh chronological evidence. [Verification](BENCHMARK_VERIFICATION.md) · [Metrics](MODEL_COMPARISON.csv)

## 2026-12-17 · Phase 1A · V2-P01-001

Maintain the reproducible CatBoost + X3 scientific reference and the frozen CatBoost/XGBoost + X3 performance reference. Shared tail errors and compression in raw forecasts argue against an automatic disagreement selector or a blanket upward scale change. Predicted size can prioritize review by absolute exposure. Prioritize the calendar-boundary timing hypothesis for the next design review, with planned launch distribution data as a separate high-value opportunity if available. The transition association has no demonstrated WAPE benefit and confounding remains. [Diagnosis](ERROR_ANALYSIS.md) · [Ranked hypotheses](HYPOTHESIS_REGISTRY.md)

## 2026-12-17 · Phase 1B · V2-P01-002

Close the tested boundary-offset representation. The five control fits reproduced the saved quantiles and scorer metrics exactly. The treatment missed the registered official score, transition bias, transition WAPE, and coverage gates. Its raw WAPE gain remains exploratory and did not survive the full calibrated comparison. Keep both reference roles. The store coverage hypothesis remains blocked by lack of dated SKU-level launch plans in the pack. [Results](SEASON_BOUNDARY_ABLATION.md)

## 2026-12-17 · Candidate reproducibility · V2-P01-003

Retain the original CatBoost scientific reference and the frozen 75/25 performance archive. No original producer or calibration cache was recovered from available records. The team blend is the verified end-to-end candidate for review. It matched the earlier forecast and scoring outputs, and its staged buyer artifacts use one integer expected-loss rule. This resolves candidate-level consistency and preserves the archived research exports and current submission. Selection and release remain separate. [Replay outcome](TEAM_CANDIDATE_VERIFICATION.md)

## 2026-12-17 · Phase 2 · V2-P02-001

Close the fixed 0.25 power screen after exact CatBoost + X3 control parity. The treatment improved raw Q4 absolute bias by 3.8245 percentage points, while recalibrated Q4 bias and WAPE worsened. Pooled official score fell 0.002636 and the paired interval included zero. Costs passed the 3:1 guardrail, with 0.42% more realized loss and more units short. No blend investigation was triggered. Retain both references and the approved CatBoost/LightGBM working candidate. The crossed X3 results support a calibration-transfer hypothesis for a distinct design if later approved. They do not establish superiority of either crossed model. [Results and judging implications](QUARTER_POWER_ABLATION.md)

## X3 calibration diagnosis checkpoint

Retain global relative trajectories and model-specific calibration as the control. Prioritize a fixed-size refresh of newly eligible out-of-time trajectories over another objective screen. Changes in residual distributions within fixed forecast-size bands and over lifecycle weeks motivate the proposal. Prior local, scale-split, within-bank recency and bounds-only variants provide limited support for repeating those comparisons. The proposed test is calibration-only, with an explicit shortage-heavy cost guardrail. The existing references and verified working candidate retain their roles. [Diagnosis and recommended comparison](CALIBRATION_ANALYSIS.md)

## 2026-12-17 · Phase 3 · V2-P03-001

Close the latest-123 rolling library screen after exact control parity and verified donor chronology. On the affected panel, the official score fell 0.002512 and the paired interval included zero. Pooled 3:1 and 1:3 realized losses rose 0.4980% and 2.8346%, respectively. Both per-origin 3:1 caps passed. The full-panel increase incorporates unchanged fallback origins and does not meet the registered decision rule. Keep the fixed scientific and performance references and the CatBoost/LightGBM working candidate. Revisit calibration only through a distinct approved mechanism and new chronological evidence when available. [Results and judging implications](X3_ROLLING_LIBRARY.md)

## Phase 4 · V2-P04-001 and V2-P04-002

Close both historical sales reuse screens after byte-for-byte control parity. The holiday feature improved festive-week WAPE by 2.59 percentage points but missed both score gates. The partial launch history treatment lowered the official score by 0.014717 and raised 3:1 realized loss by 5.59%, with eight missed gates overall. Keep the verified working candidate and both research references. The buyer CLI example used the tested scenario totals, and neither treatment qualified for candidate integration. [Results and judging implications](HISTORICAL_SALES_REUSE.md)

## Phase 4 follow-up · V2-P04-003

Close the named-festive-holiday overlay screen at its original gate. It preserved ordinary-week forecasts and improved holiday WAPE by 3.00 percentage points. The pooled official score gain of +0.000809 was below the registered +0.005 gate and 3:1 purchase loss increased 0.12%. Shortlist the feature and retain its format-checked incoming preview because the incoming calendar has 110 in-scope Dussehra and Diwali rows. Historical evidence covers one Diwali week. Keep the verified candidate as the working model. [Follow-up results](HISTORICAL_SALES_REUSE.md#follow-up--named-holiday-weeks-only)

## Phase 5 · V2-P05-001

Close the single analogue-dispersion review screen. Eligibility, forecast parity and purchase parity passed. At ten slots per origin, the fixed rank blend captured 27.06% of realized 3:1 loss versus 36.39% for width alone and lost in all four origins. Keep the width-based review queue and the verified working candidate. The screen does not estimate human review outcomes. Phase 6 is the next pending approval. [Results and judging implications](BUYER_REVIEW_RANKING.md)

## 2026-12-18 · Phase 6 · V2-P06-001 and V2-P06-002

Close leaf support, volume weighting, cluster-label training, relative price, name-derived brand and gender, and log-scale total recalibration at inner selection. None improved pooled 2024 raw WAPE by 0.25 points without worsening a cohort. Season-by-subcategory improved both inner cohorts and the pooled outer score (0.702213 to 0.710542), with lower WAPE, coverage closer to 80% and lower purchase loss at every tested cost ratio. It missed the paired-interval gate, and both 2026 origins scored slightly lower. The user directed the team to optimize for the jury rubric, so V2-P06-002 adopted it for the submission and buyer demo. The control snapshot was reproduced byte for byte before the swap. Reopen if fresh labeled 2026 launches show the 2026 shortfall persists. [Results and adoption](PHASE6_METRIC_RESULTS.md)

## 2026-12-18 · Phase 7 · V2-P07-001 and V2-P07-002

Adopt the lifetime age-shape feature at the user's direction to optimize the jury rubric. It raised the historical score from 0.710542 to 0.712390 and improved three of four periods, including July 2025, with the paired interval spanning zero. Close the full-history calendar-lift feature (0.710187), its union with age shape (0.709881), Tweedie (0.709250) and five-seed bagging (0.710941). The earlier holiday feature lost in October because most October-quarter launches miss the festive weeks, so a festive lift mainly lowered their already underforecast ordinary weeks. Routing October–December launches to the previous model does not affect the July–September 2026 catalogue. [Phase 7 results](PHASE7_LIFT_RESULTS.md)

## 2026-12-18 · Phase 8 · V2-P08-001

Retain the submitted Phase 7 forecast. Forecast-volume uplift lowered WAPE in the actual top quarter but increased pooled WAPE. All six challengers reduced the official score. [Phase 8 results](PHASE8_CALIBRATION_RESULTS.md)

## Phase 9 · V2-P09-001

Retain the submitted P50. All six alternative medians raised pooled WAPE at identical coverage and interval score. [Phase 9 results](PHASE9_P50_RESULTS.md)

## Phase 10 · V2-P10-001

Retain Phase 7. Direct absolute-error training at existing learner settings raised WAPE for both learners and both blends. [Phase 10 results](PHASE10_MAE_RESULTS.md)

## Phase 11 · V2-P11-001

Retain Phase 7. Both raw-unit Huber thresholds and both blends raised WAPE and scaled interval score. [Phase 11 results](PHASE11_HUBER_RESULTS.md)

## Phase 12 · V2-P12-001

Retain Phase 7. Gradient leaf estimation stabilized log-target Huber forecasts relative to the default fit. Every variant still scored below the submitted forecast. [Phase 12 results](PHASE12_LOG_HUBER_RESULTS.md)

