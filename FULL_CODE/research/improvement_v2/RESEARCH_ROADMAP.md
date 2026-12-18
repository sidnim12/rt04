# Phase 41 checkpoint

Phase 41 preserves Phase 39 and verifies separate fitted inference. See [report](phase41/REPORT.md) for decisions and remaining source dependencies. Earlier checkpoints follow as historical records.

# Research roadmap

The [master prompt](MASTER_CONTEXT.md) defines the research questions. This file records their order and progress. [NEXT_STEPS.md](NEXT_STEPS.md) records what can run in the current session.

| Phase | Question and first priority | Dependency and completion condition | Status |
| --- | --- | --- | --- |
| 0A · Environment | Establish persistent documentation, record provenance and isolate future work. | Setup files and static acceptance checks complete. | Complete |
| 0B · Benchmark provenance | Verify saved forecasts against common historical truth and the unchanged official scorer. Identify what is independently rescorable, archive-only or missing. | Three forecasts rescored and the fourth documented as archive-only. [Verification](BENCHMARK_VERIFICATION.md) | Complete |
| 1A · Comparative diagnosis | Compare matched concentration and complements, raw and P50 scale, and launch-visible signals across the reference forecasts. | Reports and ranked hypotheses complete. [Diagnosis](ERROR_ANALYSIS.md) · [Registry](HYPOTHESIS_REGISTRY.md) | Complete |
| 1B · Season boundary timing ablation | Audit calendar support and launch-availability data. Test one fixed numeric offset against the scientific reference with the same X3 procedure and arm-specific calibration. | Control parity passed exactly. The treatment missed the registered score, transition and coverage gates. [Results](SEASON_BOUNDARY_ABLATION.md) | Complete |
| Reproducibility checkpoint | Time-box recovery of the frozen performance recipe. Verify the existing team candidate if exact recovery fails. | Owner bundle remains outstanding. The team candidate passed archive parity and the buyer rehearsal checks in staged source. [Verification](TEAM_CANDIDATE_VERIFICATION.md) | Complete |
| 2 · Problem formulation and demand scale | Test one fixed quarter-power target against the scientific reference with capacity held fixed and model-specific X3. | Exact control parity. Raw Q4 bias improved, but the treatment failed six calibrated forecasting and uncertainty gates. No blend screen was triggered. [Results](QUARTER_POWER_ABLATION.md) | Complete |
| X3 diagnosis checkpoint | Review the Phase 1B and Phase 2 raw, calibrated and crossed results, prior experiments, and historical transfer of the scientific residuals. | The diagnosis motivated the controlled fixed-size refresh. [Diagnosis](CALIBRATION_ANALYSIS.md) | Complete |
| 3 · Calibration transfer before further objective screens | Compare the fixed X3 bank with the latest 123 mature out-of-time trajectories on the same archived raw forecasts. | Exact parity and chronology passed. The refresh missed four registered gates and did not qualify for candidate replay. [Results](X3_ROLLING_LIBRARY.md) | Complete |
| 4 · Historical sales reuse | Test a week-9+ holiday feature and separately test mature early weeks from recent launches. | The holiday feature improved festive WAPE but missed both score gates. The partial-history treatment increased WAPE and all tested purchase losses. [Results](HISTORICAL_SALES_REUSE.md) | Complete |
| 4 follow-up · Holiday-only demand | Route the older-SKU holiday forecast only to festive weeks that contain a named holiday, in backtesting and incoming prediction. | Ordinary-week parity and incoming format passed. The overlay improved holiday WAPE and missed the minimum pooled score gain. [Results](HISTORICAL_SALES_REUSE.md#follow-up--named-holiday-weeks-only) | Complete |
| 5 · Similarity | Test whether dispersion among 12 mature analogues helps the ten-SKU buyer review queue using fixed forecasts and orders. | The rank blend captured 9.34 percentage points less historical 3:1 loss and lost in all four origins. Retain the width ranking. [Results](BUYER_REVIEW_RANKING.md) | Complete |
| 6 · Optimization and ensembles | Screen one LightGBM leaf-support parameter inside the verified 50/50 CatBoost/LightGBM blend. | Select on two 2024 inner cohorts. Reserve January–April 2025 for X3 and score at most one selected challenger on the four historical outer origins. [Design](PHASE6_OPTIMIZATION_DESIGN.md) | Design complete. Execution awaits approval. |
| 7 · Probabilistic forecasts | Audit the empirical impact of X3 variants when required calibration artifacts exist, then test stronger trajectory libraries or regularized calibration. | Maintain model-specific out-of-time residuals, coherent totals, and a frozen calibration comparison. | Awaiting approval |
| 8 · Generalization | Evaluate temporal robustness, novelty, sparse segments and changing marketing conditions. | Separate fresh chronological evidence from historical comparisons and artificial stress tests. Produce the final recommendation once evidence permits. | Awaiting approval |

## Prioritization and revisions

1. Verify the baseline and challenger artifacts before relying on pooled differences.
2. Diagnose scale and launch-week errors before changing the learner. Treat retrospective demand groups as diagnostic. Compare raw and calibrated forecasts on the same keys.
3. Use one small screen per materially different hypothesis before expanding. Rank by relevance to the official score, evidence, novelty, implementation and compute cost, and overfitting risk. See [recorded decisions](RESEARCH_DECISIONS.md) for prior comparisons.

Benchmark comparison, error analysis, the hypothesis registry, the closed-screen record and the [calibration diagnosis](CALIBRATION_ANALYSIS.md) are available. Extend calibration evidence after an approved calibration experiment. Create `FINAL_RECOMMENDATION.md` when the approved generalization review supports it.

When evidence changes the order or scope, add a dated decision with supporting experiment IDs and update this table. New phase scope requires approval before it runs.

