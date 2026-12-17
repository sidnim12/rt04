# Current research state

**Current checkpoint · X3 diagnosis complete.** Phase 2 remains closed. The working base is `58aa223686786f70393896c5878598f0a7b3046d` on the local `research/improvement-v2` branch. Research checks use the organizer pack and evaluator listed in the [input manifest](../outputs/inputs.sha256).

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

The subsequent X3 diagnosis found smaller median residual multipliers for both treatments, a model–library interaction in the Phase 2 crosses, and changing residuals by origin at similar raw forecast sizes. Hard local and scale-specific pools lack consistent historical support. A fixed-size refresh of mature out-of-time trajectories is the recommended calibration-only comparison awaiting approval. [Calibration diagnosis and proposed gates](CALIBRATION_ANALYSIS.md)

## Open limitations

- The four July 2025 through April 2026 origins are previously inspected. The pack provides no known untouched labeled cohort, and incoming competition truth is unavailable. The shared challenger improved the pooled result but had worse WAPE in both 2026 blocks.
- The incumbent has opposite signed bias at the low and high ends of realized demand. Week one and winterwear are known weak slices. Nine incoming SKUs have unseen material or colour levels, for which ordinary rolling cohorts provide no natural evaluation.
- The rolling incumbent and the team blend both use `y / max(p, 1)` for calibration actual `y` and prediction `p`. The original helper uses `1 + (y - p) / max(p, 1)` with nonnegative scenario clipping. The formulas agree for `p >= 1`. Every saved Phase 1B and Phase 2 raw prediction was at least one unit, so the floor does not explain those results. [Rolling implementation](../src/advanced.py#L68) · [Original helper](../src/uncertainty.py#L8) · [Calibration diagnosis](CALIBRATION_ANALYSIS.md)
- Some intermediate NPZ files are absent. The existing focused validation report records incomplete legacy checks and the absence of original scenario arrays for independent confirmation of cost metrics. The audit and focused validation report were already untracked at setup and may be unavailable in another checkout. [Prior validation](../reports/FOCUSED_MODEL_VALIDATION.md)

Active status and next authorization are recorded in [NEXT_STEPS.md](NEXT_STEPS.md).
