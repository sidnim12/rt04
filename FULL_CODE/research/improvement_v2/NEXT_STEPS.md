# Phase 41 checkpoint

Phase 41 preserves Phase 39 and verifies separate fitted inference. See [report](phase41/REPORT.md) for decisions and remaining source dependencies. Earlier checkpoints follow as historical records.

# Session handoff

**Phase 40 closed and adopted (2026-12-18).** At the user's direction the Phase 39 leader is now the submitted and demo forecast (historical 0.737302, expect about 0.733). Incoming build, buyer snapshot, app hashes, tests and docs were regenerated. [Phase 40 results](PHASE40_RESULTS.md)

**Phase 12 closed.** Log-target Huber scored below the submitted 0.712390 with both leaf estimation methods. [Phase 12 results](PHASE12_LOG_HUBER_RESULTS.md)

**Phase 11 closed.** All four raw-unit Huber challengers scored below the submitted forecast of 0.712390. [Phase 11 results](PHASE11_HUBER_RESULTS.md)

**Phase 10 closed.** Direct weekly absolute-error training increased WAPE on all four challengers. The Phase 7 forecast remains submitted. [Phase 10 results](PHASE10_MAE_RESULTS.md)

**Phase 9 closed.** All six fixed-bound P50 adjustments raised WAPE. The Phase 7 forecast remains submitted. [Phase 9 results](PHASE9_P50_RESULTS.md)

**Phase 8 closed.** The point and interval calibration screen reproduced the Phase 7 score of 0.712390. All six challengers scored lower. [Phase 8 results](PHASE8_CALIBRATION_RESULTS.md)

**Current checkpoint · Release forecast finalized 2026-12-18.** The user finalized the Phase 7 age-shape blend (`submission/R4_predictions.csv`, SHA-256 `c886428c…a6cc3c`). A clean-copy rehearsal passed the five release tests, both CLI examples, the evaluator `--check-only` with allocation, the desk build and the desk API (150 products). Further model changes need a new decision. Remaining release work: `teamID_R4.zip` packaging under `FULL_CODE/` and a live jury walkthrough.

**Phase 7 closed and adopted.** The season-by-subcategory blend plus a lifetime age-shape feature is the submitted and demo forecast (historical score 0.712390). Full-history calendar lifts, Tweedie and seed bagging did not improve the pooled score. Rebuild with [the Phase 7 builder](experiments/V2-P07-002/build_snapshot.py). [Phase 7 results](PHASE7_LIFT_RESULTS.md)

**Previous checkpoint · Phase 6 closed and adopted.** The six-arm screen ran, including the leaf-support proposal. The season-by-subcategory CatBoost/LightGBM + fixed X3 blend is now the submitted and demo forecast, adopted at the user's direction despite missing the paired-interval gate. Its snapshot is rebuilt by [build_snapshot.py](experiments/V2-P06-002/build_snapshot.py). CatBoost + fixed X3 remains the scientific reference and frozen CatBoost/XGBoost + X3 remains the performance reference. [Phase 6 results](PHASE6_METRIC_RESULTS.md)

**Open items.** Done 2026-12-18: LightGBM, scikit-learn, joblib and threadpoolctl are pinned, the desk's scenario hash is updated, and a clean-copy rehearsal of tests, CLI, desk build and API passed. Still open: `teamID_R4.zip` packaging under `FULL_CODE/`, a live jury walkthrough, and three legacy research tests that need absent study arrays. Do not rerun the closed Phase 6 arms on the same historical panel.

**Candidate handoff.** The bounded provenance recovery did not locate the original frozen producer, resolved configurations or ordered calibration input. The approved working candidate passed replay parity, buyer output checks and a staged CLI rehearsal. Obtain the listed owner package if exact frozen-reference recovery is still needed. Confirm the participant rules and clean-clone release layout before a separately approved release. [Outcome, owner checklist and candidate artifacts](TEAM_CANDIDATE_VERIFICATION.md)

**Feature shortlist.** Preserve the named-festive-holiday overlay and its incoming preview as archived evidence. It remains outside the current model and Phase 6 design. Any retraining or integration requires separate approval. [Holiday-only findings](HISTORICAL_SALES_REUSE.md#follow-up--named-holiday-weeks-only)

Start a fresh session with [AGENTS.md](../../AGENTS.md), this handoff and [CURRENT_STATE.md](CURRENT_STATE.md). For approved study design, open the [protocol](EXPERIMENT_PROTOCOL.md) and the relevant parts of the hypothesis registry. Consult the [roadmap](RESEARCH_ROADMAP.md) when phase scope changes.

## First steps after a new approval

1. **Phase 6 · Model optimization and ensembles.** If execution is approved, register the runner and command for the proposed `min_child_samples` grid of 20, 40 and 80. Lock the winner using the two 2024 inner cohorts, reserve January–April 2025 for X3, and compare one selected challenger after archived-control parity. Stop if the inner screen selects the control or if any execution requirement fails. [Design and gates](PHASE6_OPTIMIZATION_DESIGN.md)
2. Keep H2 conditional on dated SKU-level launch availability records. A new comparison needs a materially different hypothesis and prospective evidence when it becomes available.
3. If the next task is release verification, use the [judging checklist](../../JUDGING_REQUIREMENTS.md) and the verified working candidate snapshot. Release selection and submission edits require authorization.

