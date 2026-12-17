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
| X3 diagnosis checkpoint | Review the Phase 1B and Phase 2 raw, calibrated and crossed results, prior experiments, and historical transfer of the scientific residuals. | Saved residuals support a fixed-size refresh as the next question. The comparison itself awaits approval. [Diagnosis](CALIBRATION_ANALYSIS.md) | Complete |
| 3 · Calibration transfer before further objective screens | If approved, compare the fixed X3 bank with a fixed-size refresh of mature out-of-time trajectories on the same archived raw forecasts. | Register exact parity, historical 2026 comparison, forecast and purchase gates, and a zero-fit budget. Defer additional objective screens until the calibration question is addressed. [Proposed design](CALIBRATION_ANALYSIS.md#recommended-controlled-experiment-for-approval) | Awaiting approval |
| 4 · Feature intelligence | Test small families of as-of price, season, title, campaign and historical signals supported by the available inputs. | Record feature availability and compare controlled ablations against the frozen reference. | Awaiting approval |
| 5 · Similarity | Investigate analogue dispersion, residual behaviour or scale priors for sparse groups. | Establish a distinct hypothesis from prior KNN work and build any target-derived features out of time. | Awaiting approval |
| 6 · Optimization and ensembles | Compare bounded searches and complementary error patterns for supported candidates. | Freeze the search and choose parameters and weights on inner chronology. | Awaiting approval |
| 7 · Probabilistic forecasts | Audit the empirical impact of X3 variants when required calibration artifacts exist, then test stronger trajectory libraries or regularized calibration. | Maintain model-specific out-of-time residuals, coherent totals, and a frozen calibration comparison. | Awaiting approval |
| 8 · Generalization | Evaluate temporal robustness, novelty, sparse segments and changing marketing conditions. | Separate fresh chronological evidence from historical comparisons and artificial stress tests. Produce the final recommendation once evidence permits. | Awaiting approval |

## Prioritization and revisions

1. Verify the baseline and challenger artifacts before relying on pooled differences.
2. Diagnose scale and launch-week errors before changing the learner. Treat retrospective demand groups as diagnostic. Compare raw and calibrated forecasts on the same keys.
3. Use one small screen per materially different hypothesis before expanding. Rank by relevance to the official score, evidence, novelty, implementation and compute cost, and overfitting risk. See [recorded decisions](RESEARCH_DECISIONS.md) for prior comparisons.

Benchmark comparison, error analysis, the hypothesis registry, the closed-screen record and the [calibration diagnosis](CALIBRATION_ANALYSIS.md) are available. Extend calibration evidence after an approved calibration experiment. Create `FINAL_RECOMMENDATION.md` when the approved generalization review supports it.

When evidence changes the order or scope, add a dated decision with supporting experiment IDs and update this table. New phase scope requires approval before it runs.
