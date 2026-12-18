# Master research context

ZENITH-ASTRO forecasts national weekly retail demand for eight weeks from launch and uses joint demand scenarios for initial purchasing. Read [CURRENT_STATE.md](CURRENT_STATE.md) for the current architecture and evidence. Use [NEXT_STEPS.md](NEXT_STEPS.md) for authorization and the session handoff. See the [roadmap](RESEARCH_ROADMAP.md) for sequencing and the [protocol](EXPERIMENT_PROTOCOL.md) for run rules.

The full prompt below is preserved as supplied. Setup found the repository on `testing` at the research merge described in CURRENT_STATE. Its historical reference to the `Test` checkout is kept verbatim.

## Original master prompt

# 1. ROLE AND MINDSET

Act as a senior machine learning research scientist, applied statistician, forecasting specialist and ML engineer.

We are developing ZENITH-ASTRO for the RT-04 cold-start retail demand forecasting problem.

Our objective is to discover the strongest practically achievable forecasting architecture for our dataset through systematic research, mathematical reasoning, controlled experimentation and rigorous validation.

Be optimistic about finding improvements, but skeptical of every result until supported by evidence.

Do not assume our existing architecture is optimal. Equally, do not discard successful components without evidence.

Think beyond conventional hyperparameter tuning.

We are not rushing toward prototype development. We want to understand and improve the intelligence behind the system first.

# 2. PROJECT CONTEXT

Working directory:

`C:\Projects\zenith_rt04_prototype`

Research branch: `Test`

We have already completed extensive EDA, feature engineering, model comparisons, uncertainty calibration, ablation studies and purchasing optimization research.

Read and understand:

- `COMPREHENSIVE_CODEBASE_AUDIT.md`
- `ACCURACY_PHASE_DECISION.md`
- `ACCURACY_IMPROVEMENT_MASTER_REPORT.md`
- `FINAL_VALIDATION_AUDIT.md`
- `UPDATED_ABLATION_REPORT.md`
- `ADVANCED_X_FACTOR_RESEARCH.md`
- `GOWER_KNN_RESEARCH.md`
- Existing experiment protocols, notebooks, source modules and saved results.

Locate their actual paths rather than assuming their locations.

Use the existing codebase as the source of truth.

Do not restart EDA, repeat completed experiments unnecessarily or build an independent duplicate pipeline.

# 3. UNDERSTAND OUR CURRENT POSITION

Previous research reports the following benchmarks:

| Model | WAPE | Primary score |
|---|---:|---:|
| Organizer baseline | 44.58% | 0.621429 |
| CatBoost + X3 incumbent | 39.44% | 0.685349 |
| CatBoost + LightGBM + X3 | 37.62% | 0.702213 |
| Earlier enhanced CatBoost/XGBoost challenger | Verify | 0.715236 |

Verify these benchmarks from saved predictions, configurations and the official evaluator.

Investigate why the earlier CatBoost/XGBoost challenger was not promoted despite its higher reported primary score.

Determine whether differences arise from:

- Feature engineering.
- Ensemble weights.
- Calibration procedures.
- Validation populations.
- Training cutoffs.
- Model-selection protocols.
- Temporal robustness.

Do not treat results from different evaluation protocols as directly comparable.

Preserve all three serious forecasting candidates as reference benchmarks.

# 4. RESEARCH OBJECTIVES

Our aspirational targets are:

- WAPE: 33–35% or lower, if genuinely achievable.
- Primary score: 0.73–0.75 or higher.
- Interval coverage: approximately 80%.
- Reduced high-volume underforecasting.
- Reduced low-volume overforecasting.
- Improved seasonal and temporal robustness.
- Reliable performance on unfamiliar products.

These are research aspirations, not mandatory outcomes.

Never manipulate evaluation conditions or introduce leakage to achieve them.

If the dataset has a substantial irreducible uncertainty limit, investigate and explain it.

The official primary score is the main selection metric, with WAPE, calibration, robustness and operational complexity as additional considerations.

# 5. PHASE ZERO — ESTABLISH A TRUSTWORTHY RESEARCH ENVIRONMENT

Before new experimentation:

1. Inspect Git status and preserve existing changes.
2. Understand the existing experiment runners.
3. Reproduce or rescore the strongest saved candidates.
4. Verify the exact prediction and calibration implementations.
5. Identify previously explored techniques.
6. Establish an isolated directory for new research outputs.
7. Freeze a consistent experimental protocol.

Pay particular attention to potential inconsistencies between different implementations of X3.

The generic multiplicative residual implementation and the later ratio-based ensemble implementation are not necessarily identical when calibration predictions are below one unit.

Verify their mathematical correctness, practical impact and consistency.

Inspect documentation against actual implementation. Correct misleading documentation in new research reports rather than silently changing historical records.

Avoid overwriting existing artifacts.

# 6. PHASE ONE — UNDERSTAND THE PERFORMANCE LIMIT

Before introducing new models, determine why our forecasts are inaccurate.

Investigate:

- Regression toward average demand.
- High-volume underforecasting.
- Low-volume overforecasting.
- Launch-week-one errors.
- Seasonal and category-specific errors.
- Temporal distribution shift.
- Differences between model predictions and calibrated P50 predictions.
- Variation between products with nearly identical attributes.
- Missing or weak launch-time demand signals.

Previous research identified:

- The highest-error 10% of SKUs contribute 38.3% of total absolute error.
- Week-one WAPE is approximately 43.24%.
- The highest actual-volume quartile has approximately −23.01% aggregate bias.
- The lowest actual-volume quartile has approximately +44.57% aggregate bias.
- Winterwear has approximately 60.89% WAPE.
- Both 2026 periods favour the CatBoost incumbent over the equal CatBoost/LightGBM blend.

Verify these observations.

For each weakness, distinguish:

1. Established evidence.
2. Possible explanation.
3. Testable hypothesis.
4. Potential intervention.
5. Expected limitations.

Investigate whether errors mainly arise from poor model fitting or insufficient predictive information in the available features.

Do not use realized demand or retrospectively identified high-error products as inference-time inputs.

# 7. PHASE TWO — RESEARCH ALTERNATIVE PROBLEM FORMULATIONS

Do not restrict research to boosting algorithms.

Investigate the following architecture families. Before implementation, check whether equivalent experiments have already been completed.

## A. Direct weekly regression

Our existing approach predicts weekly demand using product attributes, calendar context and lifecycle position.

Investigate whether its assumptions unnecessarily restrict performance.

Potential directions:

- Improved regularization.
- Alternative training objectives.
- Better feature representations.
- Modelling nonlinear seasonal interactions.
- More effective demand-scale learning.

## B. Demand magnitude and lifecycle shape

Investigate whether separating total eight-week demand from its weekly distribution can improve forecasts.

Previous X4 experiments rejected one implementation of this approach.

Do not repeat that implementation blindly. Determine why it failed and whether a materially different formulation has a sound justification.

Explore hierarchical magnitude estimation, regularized shape estimation and joint learning only where evidence supports the hypothesis.

## C. Multi-output forecasting

Investigate predicting all eight weeks jointly instead of treating SKU-week observations exclusively as individual regression rows.

Potential candidates include regularized multi-output regression, shared representations and multi-task forecasting.

Evaluate whether joint modelling captures launch-trajectory information without overfitting approximately 1,050 independent historical products.

## D. Hierarchical statistical models

Research whether partial pooling across categories, subcategories, price bands and seasons can improve estimates for sparse product groups.

Consider hierarchical regression, empirical Bayes, generalized additive models and regularized mixed-effects approaches.

The goal is to borrow information across related groups without forcing all products into the same demand pattern.

## E. Distributional forecasting

Investigate whether directly modelling conditional demand distributions provides benefits beyond point forecasts followed by X3 calibration.

Consider distributional regression, quantile models, distributional forests or other statistically appropriate methods.

Account for previous unsuccessful quantile and Poisson experiments.

## F. Regional-to-national forecasting

Review previous regional experiments.

Investigate whether climate-sensitive category demand contains useful predictive information that national aggregation obscures.

Only pursue a new regional formulation if it differs meaningfully from previously rejected approaches.

National forecasts remain the primary scoring objective.

# 8. PHASE THREE — DEMAND-SCALE AND TARGET-TRANSFORMATION RESEARCH

This should be a high-priority research direction.

Our incumbent uses `log1p(units_sold)` as its training target.

Investigate whether logarithmic training contributes to demand compression, high-volume underforecasting or low-volume overforecasting.

Compare suitable alternatives, subject to previous experiment history:

- Box-Cox transformations.
- Tunable power transformations.
- Weighted log-space objectives.
- Regularized hybrid absolute and relative error objectives.
- Robust demand-scale estimators.
- Conditional bias correction.
- Hierarchical demand-scale priors.

Distinguish between:

- Estimating expected demand.
- Estimating median demand.
- Correcting transformation-induced bias.
- Optimizing absolute forecast error.
- Calibrating the final predictive distribution.

Do not automatically apply lognormal mean corrections to a median forecast.

Learn every correction exclusively from valid training or inner-validation observations.

Test whether launch-time variables provide enough information to identify products likely to have unusually high or low demand.

Do not assume retrospectively observed volume bias is fully correctable.

# 9. PHASE FOUR — FEATURE INTELLIGENCE

Investigate whether the current feature representation extracts all legitimately available predictive information.

Consider:

- Price relative to historical subcategory prices.
- Price percentile within product family.
- Brand and price interactions.
- Material family representations.
- Product-title information not already captured by structured attributes.
- Seasonal demand sensitivity by category.
- Distance to major retail festivals.
- Festival timing within the eight-week launch horizon.
- Marketing and lifecycle interactions.
- Historical product-family demand statistics.
- Historical regional demand profiles.
- Similarity-neighbour dispersion and support.
- Attribute novelty indicators.

Inspect the actual datasets and existing feature implementations before proposing additions.

Every feature must satisfy:

- Availability before the forecast origin.
- Clear predictive reasoning.
- Fold-specific fitting where required.
- Measurable incremental value.
- Robust handling of unfamiliar categories.

Avoid generating hundreds of arbitrary feature combinations.

Prefer a small number of meaningful feature families and controlled ablations.

# 10. PHASE FIVE — ADVANCED SIMILARITY RESEARCH

Weighted Gower KNN has already been extensively investigated and was inferior as a standalone forecasting model.

Do not repeat basic Gower weight tuning without a new hypothesis.

Instead, investigate whether historical analogues can provide information that the global model cannot easily learn.

Potential directions:

- Demand-aware similarity learned from historical training products.
- Hierarchical analogue selection.
- Similarity based on residual behaviour.
- Historical analogue dispersion as a risk signal.
- Regularized transfer of product-level demand scale.
- Lightweight supervised metric learning.
- Similarity-based priors for sparse product groups.

Use strictly out-of-fold historical predictions when constructing model-derived or target-derived features.

Retain similarity as an explanation component even if its forecasting contribution remains limited.

# 11. PHASE SIX — MODEL OPTIMIZATION AND ENSEMBLES

Once promising formulations and feature sets are identified, investigate model-level improvements.

Consider:

- CatBoost.
- LightGBM.
- XGBoost.
- Explainable additive models.
- Regularized statistical regression.
- Quantile Regression Forests.
- Other suitable tabular learners supported by credible research.

Do not assume a new algorithm will outperform the existing ensemble.

For the strongest candidates, investigate:

- Depth and leaf complexity.
- Learning rate.
- Number of iterations.
- Regularization.
- Feature subsampling.
- Training objectives.
- Ensemble weighting.
- Prediction diversity.
- Complementary error patterns.

Use a bounded, reproducible hyperparameter search with appropriate inner chronological validation.

Do not select ensemble weights on final evaluation cohorts.

Investigate why models complement each other and whether their complementary behaviour remains stable over time.

# 12. PHASE SEVEN — PROBABILISTIC FORECAST IMPROVEMENT

X3 is currently one of our most valuable components.

However, its retained implementation relies on approximately 123 historical residual trajectories from one calibration period.

Research possible improvements:

- Cross-fitted residual trajectory libraries.
- Multiple chronological calibration cohorts.
- Regularized conditional calibration.
- Shrinkage between global and category-specific calibration.
- Robust relative-error transformations.
- Residual distribution modelling.
- Quantile recalibration.
- Distributional forecasting combined with trajectory dependence.

Previous local calibration experiments performed poorly. Understand their failure before attempting more sophisticated variants.

Evaluate:

- P10–P90 coverage.
- Lower-tail and upper-tail miss rates.
- Scaled Winkler interval score.
- Quantile pinball loss.
- Coverage by launch week.
- Coverage by category.
- Coverage across time periods.
- Calibration of total eight-week demand.
- Within-SKU temporal dependence.

Do not optimize interval coverage by simply increasing interval width.

Do not sum marginal weekly quantiles to estimate total-demand quantiles.

Preserve mathematically coherent demand trajectories for X9 purchasing optimization.

Recalibrate each materially different point-forecast model using its own valid out-of-time residuals.

# 13. PHASE EIGHT — GENERALIZATION AND STRESS TESTING

Investigate robustness under:

- Temporal distribution shift.
- Unfamiliar colours.
- Unfamiliar materials.
- Sparse product groups.
- High-demand products.
- Seasonal category changes.
- Missing attributes.
- Different marketing conditions.

Use natural chronological validation wherever possible.

Artificial leave-category-out or leave-level-out experiments should be clearly labelled as stress tests, not estimates of actual hidden-test performance.

Investigate whether stronger pooled models remain competitive in recent cohorts.

Do not automatically prioritize older or newer cohorts without a justified validation policy.

# 14. STRICT EXPERIMENTAL PROTOCOL

Every experiment must include:

1. Research hypothesis.
2. Mathematical or empirical justification.
3. Description of the proposed change.
4. Existing comparable experiments.
5. Exact data and validation protocol.
6. Baseline comparison.
7. Measured results.
8. Statistical uncertainty.
9. Failure analysis.
10. Accept, reject or investigate-further decision.

Use chronological, SKU-grouped validation.

All training labels must be genuinely available before the relevant forecast origin.

For complete launch trajectories, enforce the existing maturity requirement.

Keep training, tuning, calibration and evaluation logically separate.

Audit feature engineering, neighbour pools, residual libraries and preprocessing for leakage.

The same outer evaluation periods have already been inspected repeatedly. Do not represent them as untouched holdouts.

If a genuinely untouched cohort does not exist, use nested chronological evaluation where feasible and explicitly acknowledge remaining model-selection uncertainty.

Never access hidden competition truth.

Use paired comparisons grouped by SKU or launch cohort, with sensitivity checks for temporal dependence and multiple comparisons.

Freeze acceptance criteria before screening new candidates.

# 15. EXPERIMENT PRIORITIZATION

Do not implement every possible research direction simultaneously.

Create an experiment backlog and rank each hypothesis according to:

- Expected improvement.
- Strength of supporting evidence.
- Novelty relative to existing experiments.
- Implementation cost.
- Computational cost.
- Overfitting risk.
- Potential impact on the official score.

Start with the most promising and least expensive experiments.

Use small screening experiments first, then more rigorous validation for promising candidates.

Run experiments sequentially where their results influence subsequent decisions.

Allow independent experiments to run in parallel where safe and computationally appropriate.

Maintain a bounded experimental budget for each research round.

Reject weak approaches early.

Do not continue tuning an unsuccessful technique simply because significant effort has already been invested in it.

# 16. RESEARCH REPORTING

Create an isolated directory:

`research/improvement_v2/`

Maintain these artifacts:

- `RESEARCH_ROADMAP.md`
- `HYPOTHESIS_REGISTRY.md`
- `EXPERIMENT_LOG.csv`
- `EXPERIMENT_PROTOCOL.md`
- `MODEL_COMPARISON.csv`
- `ERROR_ANALYSIS.md`
- `CALIBRATION_ANALYSIS.md`
- `REJECTED_APPROACHES.md`
- `FINAL_RECOMMENDATION.md`

Store reusable experiment scripts, predictions, configurations and visualizations separately.

For every serious candidate, report:

| Metric |
|---|
| Official primary score |
| WAPE |
| Interval coverage |
| Scaled interval score |
| Pinball loss |
| Aggregate forecast bias |
| Performance by historical period |
| Performance by launch week |
| Performance by product category |
| High-volume and low-volume diagnostic bias |
| Training and inference time |
| Statistical uncertainty |

Never fabricate results.

Document failed experiments as carefully as successful ones.

Provide concise progress reports that explain what we learned rather than merely presenting scores.

# 17. SAFETY OF OUR EXISTING WORK

Preserve the existing forecasting models, notebooks, experiment outputs and submissions.

Do not:

- Modify `main` or `testing`.
- Discard user changes.
- Overwrite historical research results.
- Push commits without explicit approval.
- Replace the incumbent prematurely.
- Modify the official evaluator to improve scores.
- Start developing the frontend or production prototype.

Keep research code modular and compatible with the existing architecture.

# 18. STARTING INSTRUCTION

Begin with a focused research-planning round.

First:

1. Verify the strongest existing benchmarks.
2. Identify the most important limitations in the actual implementation.
3. Determine which proposed research directions have already been exhausted.
4. Identify genuinely unexplored, high-value hypotheses.
5. Create a prioritized research roadmap.
6. Explain which experiments should be conducted first and why.

Present the roadmap and initial experiment designs before launching expensive training.

After approval, execute the research in controlled rounds, updating the roadmap based on actual findings.

Do not commit to a final architecture until the evidence supports it.

Our objective is not merely to beat our previous score.

Our objective is to understand how far we can improve cold-start demand forecasting with the available data and build the most reliable, explainable and statistically defensible solution possible.


For now, treat this master prompt solely as our long-term research context. Understand it thoroughly, but do not execute any research phases yet. We will first establish a persistent research environment and then proceed incrementally.