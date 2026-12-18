# Phase 41 checkpoint

Phase 41 preserves Phase 39 and verifies separate fitted inference. See [report](phase41/REPORT.md) for decisions and remaining source dependencies. Earlier checkpoints follow as historical records.

# Current research state

**Phase 40 closed and adopted (2026-12-18).** At the user's direction the Phase 39 leader is now the submitted and demo forecast (historical 0.737302, expect about 0.733). Incoming build, buyer snapshot, app hashes, tests and docs were regenerated. [Phase 40 results](PHASE40_RESULTS.md)

**Phase 12 closed.** Log-target Huber scored below the submitted 0.712390 with both leaf estimation methods. [Phase 12 results](PHASE12_LOG_HUBER_RESULTS.md)

**Phase 11 closed.** All four raw-unit Huber challengers scored below the submitted forecast of 0.712390. [Phase 11 results](PHASE11_HUBER_RESULTS.md)

**Phase 10 closed.** Direct weekly absolute-error training increased WAPE on all four challengers. The Phase 7 forecast remains submitted. [Phase 10 results](PHASE10_MAE_RESULTS.md)

**Phase 9 closed.** All six fixed-bound P50 adjustments raised WAPE. The Phase 7 forecast remains submitted. [Phase 9 results](PHASE9_P50_RESULTS.md)

**Phase 8 closed.** The point and interval calibration screen reproduced the Phase 7 score of 0.712390. All six challengers scored lower. [Phase 8 results](PHASE8_CALIBRATION_RESULTS.md)

**Current checkpoint · Phase 5 closed.** The working base is `29c1b42f084c3f827e8ea6adaad65fb9d80492d0` on the local `research/improvement-v2` branch. The original scientific forecast source is `58aa223686786f70393896c5878598f0a7b3046d`. Research checks use the organizer pack and evaluator listed in the [input manifest](../outputs/inputs.sha256).

## Architecture and benchmarks

Catalogue and calendar inputs produce eight weekly feature rows per SKU. The retained reference forecasts national weekly units using 160 depth-six CatBoost trees trained with RMSE on `log1p(units)`. X3 calibrates the curves with complete relative error trajectories from 123 launches. X9 uses empirical quantiles of the eight-week scenario totals to select an initial order under specified costs. The shared team challenger blends CatBoost and LightGBM equally in unit space and uses its own X3 ratios. The earlier enhanced CatBoost/XGBoost model is an archived comparison. See the [architecture decision](../reports/ACCURACY_PHASE_DECISION.md) and [implementation audit](../reports/COMPREHENSIVE_CODEBASE_AUDIT.md).

Phase 0B rescored saved forecasts on all 338 launches and 2,704 weekly rows of the previously inspected rolling benchmark. All available archived metric comparisons agreed within 0.000001 absolute. [Verification](BENCHMARK_VERIFICATION.md) · [Pooled and per-origin metrics](MODEL_COMPARISON.csv)

| Reference | WAPE | Official score | P10–P90 coverage | Provenance |
| --- | ---: | ---: | ---: | --- |
| Organizer baseline recipe with matched maturity | 44.5828% | 0.621429 | 71.7825% | Archive only. Rolling prediction rows were not found. [Baseline metrics](../outputs/accuracy/baseline.json) |
| CatBoost + X3 incumbent | 39.4392% | 0.685349 | 77.7737% | Fresh rescore and frozen primary paired reference. The local duplicate matches all tracked quantiles. [Rolling quantiles](../outputs/advanced/rolling_predictions.csv) |
| Equal CatBoost/LightGBM + X3 | 37.6228% | 0.702213 | 78.1065% | Fresh rescore. Metrics are tracked. Historical prediction rows are local and ignored by Git. [Archived metrics](../outputs/accuracy/inner_blend_metrics.csv) |
| Frozen enhanced CatBoost/XGBoost + X3 | 36.5673% | 0.715236 | 79.8817% | Phase 0B rescore and frozen performance reference. The exact training and selection record remains incomplete. [Frozen predictions](../outputs/accuracy/frozen_reference.csv) |

Phase 1A found 31 shared SKUs among the 34 highest-error launches for each reference. Underforecasting in the highest actual-volume quartile is already present in the raw curves. Absolute disagreement captured only 16.3% of severe performance-reference misses when flagging a quarter of launches per origin. The descriptive calendar association motivated the next ablation. [Diagnosis](ERROR_ANALYSIS.md) · [Ranked hypotheses](HYPOTHESIS_REGISTRY.md)

Phase 1B tested the single scheduled boundary offset. Control parity was exact. The calibrated official score fell from 0.685349 to 0.679851, and transition bias worsened. The run ended at the registered screen. The reference models remain CatBoost + X3 for scientific comparison and frozen CatBoost/XGBoost + X3 for performance. The available data still lacks a documented pre-launch store coverage plan by SKU. [Ablation](SEASON_BOUNDARY_ABLATION.md)

The existing 50/50 CatBoost/LightGBM pipeline is the approved working candidate. It passed an isolated seven-snapshot replay and buyer coherence checks. Its archived incoming forecasts and scenario totals match byte for byte. Its candidate buyer tables and live CLI use the same integer order rule. The original frozen performance run package is still needed for exact upstream recovery. Final release selection is pending. [Verification](TEAM_CANDIDATE_VERIFICATION.md)

Phase 2 compared a fixed quarter-power target against the exact-parity scientific control. Raw highest-volume bias improved from −29.57% to −25.74%, but calibrated bias worsened from −23.01% to −23.60%. Pooled WAPE improved from 39.4392% to 39.2487%, the official score fell from 0.685349 to 0.682713, and coverage fell from 77.7737% to 76.7012%. Realized 3:1 purchase loss increased 0.42%. The treatment missed six gates and the screen closed. [Results](QUARTER_POWER_ABLATION.md)

The X3 diagnosis found smaller median residual multipliers for both treatments, a model–library interaction in the Phase 2 crosses, and changing residuals by origin at similar raw forecast sizes. Hard local and scale-specific pools lack consistent historical support. [Calibration diagnosis](CALIBRATION_ANALYSIS.md)

Phase 3 tested the latest-123 mature out-of-time library on the frozen scientific raw forecasts. Control parity was exact. On the primary 2026 panel, WAPE moved from 36.7858% to 36.6925% while score fell from 0.709678 to 0.707166. The official score improved in January and fell in April. Pooled 3:1 and 1:3 purchase losses rose 0.4980% and 2.8346%, respectively. Four gates failed. Keep the fixed X3 library, both research references and the verified CatBoost/LightGBM working candidate. [Phase 3 results](X3_ROLLING_LIBRARY.md)

Phase 4 replayed the team control byte for byte. The week-9+ holiday treatment improved festive-week WAPE from 35.97% to 33.38%, but its official score was 0.701773 versus 0.702213 and the paired interval crossed zero. Adding mature partial launch histories reduced the score to 0.687496, increased January WAPE from 37.61% to 43.01%, and raised all tested purchase losses. Both screens closed. [Phase 4 results](HISTORICAL_SALES_REUSE.md)

The holiday-only follow-up routed the alternative scenarios to 75 named festive holiday rows and matched the control elsewhere. Holiday WAPE improved from 35.06% to 32.06%, and the pooled score moved to 0.703022. The gain missed the registered +0.005 gate. Preserve the treatment as a shortlisted feature candidate, with a format-checked preview covering 110 incoming Dussehra and Diwali SKU-weeks. [Follow-up results](HISTORICAL_SALES_REUSE.md#follow-up--named-holiday-weeks-only)

Phase 5 reused the verified Phase 4 control forecasts and orders to test analogue dispersion as a buyer review signal. The fixed width-plus-dispersion ranking captured 27.06% of realized 3:1 purchase loss, versus 36.39% for width alone, and captured less in all four historical origins. Both registered gates failed. Keep the width-based review queue and the current candidate. [Phase 5 results](BUYER_REVIEW_RANKING.md)

Phase 6 screened six changes on the 2024 inner cohorts: LightGBM leaf support, volume-weighted training, six-cluster labels, season-by-subcategory with or without relative price, brand and gender parsed from `sku_name`, and log-scale recalibration of totals. Only season-by-subcategory qualified. On the outer panel it raised the official score from 0.702213 to 0.710542, WAPE fell from 37.62% to 37.13%, coverage rose to 79.44% and purchase loss fell at all three cost ratios. It missed the paired-interval gate (−0.00204 to +0.01559), and both 2026 origins scored slightly lower. **At the user's direction to optimize the jury rubric, the season-by-subcategory blend is now the submitted and demo forecast.** [Phase 6 results and adoption record](PHASE6_METRIC_RESULTS.md)

Phase 7 learned calendar lifts and an age-decay curve from every complete national week before each origin, including the 73% of units sold after launch week 8. The age-shape feature raised the official score from 0.710542 to 0.712390 and lowered WAPE from 37.13% to 36.55%. It improved July 2025 from 0.7294 to 0.7370 and January 2026 from 0.6907 to 0.6974, lowered October 2025 from 0.6929 to 0.6896 and left April 2026 unchanged. The calendar lift, Tweedie objective and seed bagging did not raise the pooled score. **The age-shape blend is now the submitted and demo forecast.** [Phase 7 results](PHASE7_LIFT_RESULTS.md)

## Open limitations

- The four July 2025 through April 2026 origins are previously inspected. The pack provides no known untouched labeled cohort, and incoming competition truth is unavailable. The shared challenger improved the pooled result but had worse WAPE in both 2026 blocks.
- The incumbent has opposite signed bias at the low and high ends of realized demand. Week one and winterwear are known weak slices. Nine incoming SKUs have unseen material or colour levels, for which ordinary rolling cohorts provide no natural evaluation.
- The rolling incumbent and the team blend both use `y / max(p, 1)` for calibration actual `y` and prediction `p`. The original helper uses `1 + (y - p) / max(p, 1)` with nonnegative scenario clipping. The formulas agree for `p >= 1`. Every saved Phase 1B and Phase 2 raw prediction was at least one unit, so the floor does not explain those results. [Rolling implementation](../src/advanced.py#L68) · [Original helper](../src/uncertainty.py#L8) · [Calibration diagnosis](CALIBRATION_ANALYSIS.md)
- Some intermediate NPZ files are absent. The existing focused validation report records incomplete legacy checks and the absence of original scenario arrays for independent confirmation of those older cost metrics. The Phase 3 run checked the archived scientific control purchases against the replayed paths. [Prior validation](../reports/FOCUSED_MODEL_VALIDATION.md) · [Phase 3 results](X3_ROLLING_LIBRARY.md)

Active status and next authorization are recorded in [NEXT_STEPS.md](NEXT_STEPS.md).

