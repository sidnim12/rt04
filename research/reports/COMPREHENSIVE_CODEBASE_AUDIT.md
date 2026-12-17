# Comprehensive codebase audit: Zenith RT-04

**Audit type:** static, read-only review of the checked-out repository and its saved research artifacts. No source code was changed; no model was trained and no experiment was rerun. Metrics below are transcribed from committed/current CSV and Markdown artifacts, not freshly recomputed. Line references point to this checkout and may drift if files change.

## 1. Executive summary and interpretation

This repository is an independent research worktree for a cold-start, eight-week demand forecasting and initial-buy problem. It contains (a) the organizer-facing baseline and scorer, (b) a research pipeline that trains and evaluates point and distribution forecasts, (c) downstream purchasing, risk review, and regional allocation, and (d) generated evidence and notebooks. It is not yet a deployed application or a single clean production package.

The research reference is a 160-iteration depth-six CatBoost model trained on `log1p` weekly national units, with X3 relative trajectory calibration. Across four exposed rolling quarters (338 launches, 2,704 SKU-weeks), its saved result is primary score **0.685349**, WAPE **39.4392%**, 80% interval coverage **77.7737%**, scaled interval score **1.8949**. A separate later team screen selected an equal CatBoost/LightGBM blend: primary **0.702213**, WAPE **37.6228%**, coverage **78.1065%**. That is a challenger, not the current deployment reference: it improves pooled error, but is worse than CatBoost in each of the two 2026 folds. A frozen earlier CatBoost/XGBoost/feature challenger scored 0.715236, but was not promoted to the shared team's current path.

The most consequential weakness is not obvious training leakage in the intended chronology. It is the very small number of independent launch cohorts and strong temporal/category/volume heterogeneity. Hundreds of weekly rows do not mean hundreds of independent tests: evaluation has only four held-out launch blocks, and calibration uses one cohort. The worst residual pattern is systematic: the low-volume quartile is overforecast while the high-volume quartile is underforecast, and winterwear is both poorly covered and unstable across periods. Absolute high-volume misses dominate business exposure. All unseen-category claims remain weakly identified: nine incoming products have new material or colour levels, while natural rolling test folds had none.

**Implementation status distinction.** `research/src/reproduce.py` is the original experiment workflow and emits the X3 CatBoost reference. `research/src/accuracy_ensemble.py` is a later experiment/export path that emits the equal CatBoost/LightGBM challenge and buyer artifacts. The root `README.md` describes both historical research and a proposed separation of prototype/main from this Test branch. `decide.py` is only a CLI over precomputed demo scenario totals. Thus “current model” has two meanings in the repository: the validated reference architecture and the most recent team challenger. Treating them as one artifact would be inaccurate.

## 2. Repository structure and project map

```text
.
├── README.md                         project status and research summary
├── decide.py / purchase.py           CLI and empirical cost-sensitive order rule
├── evaluate.py                       organizer-style submission validator/scorer
├── export_scenarios.py                export helper for saved scenarios
├── baseline/baseline.py               supplied baseline recipe
├── data/                              organizer input CSVs; data/demo/ for CLI fixture
├── submission/                        saved candidate national/dev predictions and allocation
├── tests/test_purchase.py              purchase helper checks
└── research/
    ├── README.md, *protocol*.md        reproduction instructions and frozen protocols
    ├── src/                            ingestion, model, calibration, evaluation, decision code
    ├── reports/                        experiment decisions, audits, diagnostics, recommendations
    ├── outputs/                        saved model arrays, metrics, CSV forecasts and figures
    │   ├── accuracy/                   later boosting/feature/ensemble accuracy screen
    │   └── advanced/                   second-stage ablations and stress tests
    ├── tests/                          research protocol/accuracy/advanced checks
    ├── 01–22_*.ipynb                   executed EDA, ablations, audits and accuracy review
    └── experiment_results.csv          saved original method comparison
```

Key source files:

| File | Role |
|---|---|
| [`research/src/data.py`](../src/data.py#L1) | CSV loading, data integrity assertions, maturity eligibility, weekly national target construction, categorical cleanup and feature generation. |
| [`research/src/config.py`](../src/config.py#L1) | snapshot dates, CatBoost configuration, KNN grids, mixed-distance weights, quantile levels and hypothetical costs. |
| [`research/src/models.py`](../src/models.py#L1) | original model suite: baseline, group means, KNN, CatBoost objectives, X1 comparable-condition shift and X2 blends. |
| [`research/src/reproduce.py`](../src/reproduce.py#L1) | original sequential reproducibility workflow and saved forecast arrays. |
| [`research/src/uncertainty.py`](../src/uncertainty.py#L1) | additive/multiplicative path construction and quantile extraction used for X3 comparisons. |
| [`research/src/folds.py`](../src/folds.py#L1) | advanced rolling-origin fits, aggregate/family features and X1–X10 candidate generation. |
| [`research/src/advanced.py`](../src/advanced.py#L1), [`research/src/combine.py`](../src/combine.py#L1) | score saved candidate paths, perform paired comparisons and construct decision outputs. |
| [`research/src/accuracy_ensemble.py`](../src/accuracy_ensemble.py#L1) | later CatBoost/XGBoost/LightGBM screen, OOT blend-weight selection, X3 calibration and buyer export. |
| [`research/src/score.py`](../src/score.py#L1), [`evaluate.py`](../../evaluate.py#L1) | project metric wrapper/resampling and public-format scoring contract. |
| [`research/src/decisions.py`](../src/decisions.py#L1), [`purchase.py`](../../purchase.py#L1) | portfolio study purchasing helpers and standalone purchase quantile rule. |
| [`research/src/audit2.py`](../src/audit2.py), [`research/src/verify_accuracy.py`](../src/verify_accuracy.py) | label/maturity checks and replay checks for saved accuracy outputs. |

Inputs in `data/` are `sku_attributes_history.csv`, `new_skus.csv`, `weekly_sales_history.csv`, `holiday_calendar.csv`, `store_clusters.csv`, and `dev_truth.csv`. `baseline/baseline.py` and root `evaluate.py` are supplied/organizer-facing code. Saved outputs are essential to reconstruct experiment conclusions; they are not merely caches. `research/README.md` says the full reproduction command overwrites generated outputs, notebooks and submission CSVs, so it should not be run for a read-only review.

## 3. Data flow: source CSVs to predictions and decisions

### 3.1 Ingest and target construction

`data.read()` reads the six CSVs listed above. It checks unique/non-null keys, cross-file SKU/cluster/calendar references, finite nonnegative integer sales, launch dates on Mondays, launch month agreement, positive price, binary campaign flag, no overlap between historical and incoming SKU IDs, and exact agreement between the development truth and matching sales rows. See [`data.py` lines 24–46](../src/data.py#L24).

Attribute strings are stripped/lowercased and a fixed alias map normalizes eight colour spellings. Null categorical values become `?`. Week number is derived as whole weeks since launch; all dates must align to launch-week Mondays. The target is restricted to weeks 1–8 and pivoted by SKU × week × six clusters. A product is retained only if all 48 week/cluster cells exist; observed zeros are retained. Cluster units are summed to national weekly units, giving an `N × 8` target `y`; regional values remain in a separate `N × 8 × 6` array. Sales after a product's recorded discontinuation date are asserted absent. The raw/derived pipeline is [`data.py` lines 47–77](../src/data.py#L47).

Maturity is as-of-date eligibility: `launch_date + 8 weeks <= forecast origin` (`eligible`, `data.py` lines 21–22). This is the primary label-availability control. The advanced audit additionally documents historical grouped aggregates as-of `launch_date + 56 days` for each training record.

### 3.2 Feature construction

`features()` creates eight rows per SKU, one for each lifecycle week. The code-defined feature set is:

| Feature(s) | Construction and intended use |
|---|---|
| `category`, `sub_category`, `price_band`, `brand_tier`, `material`, `colour` | Cleaned catalogue categories; capture product family and cold-start similarity. Treated as categorical by CatBoost. Missing becomes `?`. |
| `price_inr` | Numeric launch price; distinguish demand scale/positioning. |
| `launch_month` | Product launch month, categorical/numeric input; seasonal launch context. |
| `marketing_spend_flag` | Planned campaign indicator. |
| `trend` | Years elapsed since 2023-07-03; allow secular changes. |
| `age` | Lifecycle week 1–8, tiled per SKU; model launch curve. |
| Calendar flags | Actual calendar flags: `navratri_durga_puja_flag`, `diwali_week_flag`, `festive_sale_flag`, `eoss_sale_flag`, `wedding_season_flag`; plus `has_national_holiday` and `imd_season`, joined using exact target week start. Encodes holiday/festival/retail events and monsoon/season context. `holidays_in_week` and `holiday_scopes` are present in the CSV but not included by `features()` because they do not end `_flag` and are not in the explicit allowlist. |
| `calendar_week` | ISO week of the target date; annual calendar timing. |
| `campaign` | `marketing_spend_flag × 1(age <= 4)`; campaign effect limited to first four lifecycle weeks. |

These are explicit in [`data.py` lines 66–77](../src/data.py#L66). CatBoost categorical columns are the six catalogue fields plus `imd_season` in the original fit ([`models.py` lines 92–103](../src/models.py#L92)); the baseline has a separate feature recipe. `calendar`, `marketing`, `interaction`, `momentum`, and later group-aggregate/family experiments are alternative feature variants, not all fields in the recommended incumbent. No test-fold actual sales, in-market results, discontinuation predictors, external data or pretrained weights are used as predictive features.

### 3.3 Fit, calibration and outputs

For each snapshot, the code selects mature historical SKUs, trains candidate models on their 8 × N weekly rows, predicts the target cohort, stores arrays in `research/outputs/{tune,cal,dev,test,new}.npz`, and stores timings/selected settings. `research/src/study.py` and `research/src/decisions.py` use the saved arrays to calibrate, score, explain and create buys/review/allocation outputs. The accuracy challenger is a separate sequence: three model fits per snapshot, blend, Jan–Apr 2025 relative calibration ratios, then quantiles, official score, output CSV and buyer artifacts. National submission rows are SKU-week `p10,p50,p90`; optional cluster allocation is in a separate file. The CLI `decide.py` only reads a precomputed `data/demo/scenario_totals.csv` and calls `purchase.recommend()`; it does not train or infer a model.

## 4. Models, objectives and hyperparameters

### 4.1 Reference model

`config.TREE` is CatBoostRegressor with `iterations=160`, `depth=6`, `learning_rate=0.08`, `random_seed=42`, `thread_count=4`, `verbose=False`, `allow_writing_files=False` ([`config.py`](../src/config.py)). The incumbent fits **one pooled weekly regressor** to all historical SKU-week rows, target `log1p(units_sold)`, CatBoost `RMSE`, categoricals listed above. It predicts each of 8 weeks; predictions are inverse transformed with `expm1` and clipped at zero. The purpose of the log target is to reduce skew/large-scale domination and favor multiplicative error behavior. Original comparison code for raw RMSE, direct `MultiQuantile(0.1,0.5,0.9)` and log RMSE is [`models.py` lines 95–103](../src/models.py#L95).

The advanced rolling study uses this same incumbent for score comparability. Its `folds.fit()` also defaults to 60 trees for auxiliary models; tests of the incumbent keep 160. Hyperparameters were deliberately bounded rather than globally optimized. Depth 4 underperformed; depth-6 was retained. A feature-only calendar challenger was useful, but not adopted into the reference.

### 4.2 Alternatives screened

* Official supplied baseline (`baseline/baseline.py`): retained as a matched benchmark; separate pipeline and quantile recipe.
* Raw-target CatBoost RMSE, MAE, median quantile, Huber, Poisson, direct multi-quantile: objective comparisons, each calibrated with its own historical errors. Log RMSE won as the core point estimator. Direct quantiles undercovered.
* XGBoost: `n_estimators=160`, `max_depth=4`, `learning_rate=.08`, `n_jobs=4`, seed 42.
* LightGBM: `n_estimators=160`, `num_leaves=15`, `learning_rate=.08`, `n_jobs=4`, seed 42, verbosity -1.
* XGB/LGB use one-hot columns generated on training data; target is the same `log1p` weekly units; inverse transform and clip at zero. Exact alternative and blend setup: [`accuracy_ensemble.py` lines 23–36](../src/accuracy_ensemble.py#L23).
* KNN / groups / mixed-feature similarity, direct region, total-plus-shape, recency decay, mature aggregate features, family compression and calibration alternatives are experiments rather than the incumbent.

### 4.3 Original KNN/group comparator definitions

`models.distance()` weights ten fields (`category=2`, `sub_category=6`, `price_band=2`, `brand_tier=1`, `material=.6`, `colour=.3`, `season=2`, campaign flag=1, numeric price=2, launch month=1). Categorical mismatch is 0/1 (unknown costs .5); price distance is capped `abs(log(price ratio))/log(4)`; month distance is cyclic and scaled to [0,1]. Divide weighted sum by total field weight. For each target take nearest K; weights are proportional to `1/(.04+d)^2` and normalized. Tuning K∈{5,12,25} selected 12. Recency alternative multiplies by `2^(-age_gap)`; it lost in the later window. `group()` compares category, subcategory, exact six catalogue fields, and subcategory × price band pooled toward subcategory with eight pseudo-products ([`models.py` lines 11–42](../src/models.py#L11)).

## 5. X3, X9, and ensemble implementation

### X3: joint, multiplicative trajectory calibration

The incumbent's calibration origin is January 2025. Let `p[j,w]` be the model's eight-week prediction for calibration product `j`, and `y[j,w]` observed national units. For each calibration product, construct the **whole vector** `r[j,w] = y[j,w] / max(p[j,w], 1)`. For a new forecast vector `p_new[w]`, its scenario for calibration product `j` is `s[j,w] = max(0, p_new[w] * (1 + r[j,w]))`. Thus the same historical product supplies an eight-dimensional relative-error pattern, preserving its empirical within-launch cross-week shape/dependence. No random draw is needed: the finite calibration cohort itself is enumerated. P10/P50/P90 are empirical 10th/50th/90th percentiles across scenario rows, column by column.

The exact generic branch is [`uncertainty.paths()` lines 8–13](../src/uncertainty.py#L8), with `scaled=True`: `e = (truth - prior) / max(prior,1)` elementwise, then `scenario = max(0, forecast * (1 + e))`. The denominator floor means this is not exactly `truth/prior` whenever a calibration prior is below one unit. Quantile extraction is [`bands()` lines 16–17](../src/uncertainty.py#L16). The original study calls the scaled form for its retained `scaled` path in [`forecasts()` lines 36–40](../src/uncertainty.py#L36). The team blend has a distinct implementation in [`accuracy_ensemble.py` lines 53–59](../src/accuracy_ensemble.py#L53): `ratio = calibration_actual / max(calibration_raw,1)` and `scenario = raw_new * ratio`. For priors at least one, this equals the generic multiplicative correction; below one, it does not equal the generic `1+e` multiplier. The incumbent reference uses all **123** calibration launches. Each product's complete trajectory is used; there are not millions of independent error draws.

The additive control is `max(0, pred_new + (truth - prior))`; square-root-scaled, local, conditional, direct quantile and conformal-style bands are also saved comparisons. In the later 134-product test, X3 improved the primary score from **0.687735** (log CatBoost with additive errors) to **0.703194**; WAPE slightly worsened **37.19% → 37.36%**, while SIS improved **2.2010 → 1.8397** and pinball **45.36 → 41.42**. It is retained mainly for distributional/primary-score and coherent total scenarios, not because it reduces WAPE. Relative calibration is empirical and does not confer a finite-sample future coverage guarantee under temporal shift.

### X9: cost-sensitive initial order from total scenarios

First sum each path across the eight weeks: `D_j = Σ_w s[j,w]`. Given shortage cost `c_s > 0` and leftover cost `c_o > 0`, choose the empirical quantile at `τ = c_s/(c_s+c_o)`. This minimizes expected linear one-period loss `c_s max(D-q,0) + c_o max(q-D,0)` over the empirical scenario distribution. The project helper computes index `ceil(n*c_s/(c_s+c_o))-1`, selects with `partition`, rounds to neighboring integers and chooses the integer with lower empirical expected loss ([`purchase.py` lines 16–40](../../purchase.py#L16)). Research vectorized counterpart is [`decisions.buy()` lines 11–18](../src/decisions.py#L11). This is X9: it changes the purchase decision without changing forecast scores.

The stored scenarios use cost ratios 1:1 (median), 3:1 (75th percentile), and 1:3 (25th percentile), with illustrative penalty units. On the later test, average realized one-shot loss for 3:1 falls from **2,075.96** for the median order to **1,651.28** for the 75th-percentile order (20.46% reduction; paired interval for savings 167.54–705.30). At 1:1, median loss is 834.70. These are synthetic historical backtests, not profit claims or calibrated real procurement costs. There is no replenishment, capacity, return, lead-time, cash, discount or stockout substitution model.

### Ensemble variants and selection

Two distinct blends exist. First-stage advanced ablation blends incumbent log CatBoost with KNN forecasts using weights selected on the July–October 2024 tuning cohort from `{0,.1,.25,.5,.75,1}`; “adaptive” separately selects near/far weights split at median nearest-neighbor distance. Both select .25 neighbor share, so adaptive equals fixed, adding no value. This is X2, not the later boosting ensemble.

The later team ensemble fits CatBoost, XGBoost and LightGBM at each of seven dates. On the first OOT block (July–Oct 2024), it grid-searches component weights with CatBoost weight `1-x-l`, XGB `x`, LGB `l`, where `x,l ∈ {0,.25,.5}` and `x+l <= .75`, minimizing total absolute unit error. Saved selection is equal CatBoost/LightGBM (0.5 each, XGB 0). The same weights are then fixed for all later periods; no outer-fold weight tuning. Candidate has about **36.70 s** cumulative fit/prediction time across the seven snapshot batches in the recorded run, versus the single-CatBoost reference's about 25.23 s across four outer batches (timings not directly equivalent).

For each split, component predictions are averaged **after `expm1`**, in unit space. The selected blend uses its own calibration paths from the following Jan–Apr 2025 OOT block; then the four disjoint 2025–26 rolling blocks are scored. Pooled rolling results from `ACCURACY_PHASE_DECISION.md`: incumbent 39.44% WAPE / .685349 primary / 77.77% coverage; team equal blend 37.62% / .702213 / 78.11%. However, folds July 2025 and October 2025 favor blend by 2.01 and 4.49 WAPE points; January 2026 and April 2026 favor incumbent by .15 and .96 points. The aggregate paired 95% interval for WAPE gain is +0.570 to +3.008 points, unadjusted for model selection/multiple comparisons. Hence advance as a challenger; keep incumbent reference pending a fresh prospective cohort. Current blend explanation exports include model-level contributions but not a demonstrated additive explanation of the final blended/calibrated median.

## 6. Validation chronology, scorer and leakage controls

### Chronology

`config.DATES`: tuning 2024-07-01, calibration 2025-01-06, development 2025-07-07, inspected test 2026-01-05, incoming forecast 2026-07-06. The original study has 295 mature launches / 151 tuning launches, then 499 mature / 123 calibration launches, 672 mature / 107 dev launches, 869 mature / 134 test launches, and 1,050 mature / 150 incoming products. The later advanced evaluation splits the exposed 338 historical launches into disjoint 107 / 97 / 91 / 43 launch cohorts beginning July 2025, October 2025, January 2026 and April 2026; pooled 2,704 SKU-week observations. Origins and dates are documented in [`config.py`](../src/config.py), [`folds.py`](../src/folds.py#L11), and [`research/README.md`](../README.md#L22).

For each snapshot, training labels are limited to products with all eight weeks mature before origin. Target SKU keys must not intersect training keys. Outer evaluation cohorts are chronologically after their origin. The second-stage protocol fixes inner tuning to July–October 2024 and calibration to Jan–April 2025; prior completed labels may enter subsequent rolling fits, but later outcomes do not enter earlier fits. Leave-level-out stress removes each of the two most frequent training materials and colours for model fit and inner tuning, then scores only the omitted level later ([`advanced_protocol.md`](../advanced_protocol.md)).

### Metrics

`evaluate.py` aggregates cluster truth to national SKU-week totals, scores weekly p50 WAPE, central 80% coverage and scaled interval score, combining them with official weights 0.60 / 0.25 / 0.15. Submission format requires one SKU-week row and ordered nonnegative p10≤p50≤p90. Project `score.resample()` mirrors these score constants and verifies saved scorer results. Paired bootstrap samples whole launch-date cohorts (3,000 draws, seed 42), maintaining dependence among products launched together. It does **not** account for dependence across adjacent trading weeks or correct selection/multiplicity.

Leakage controls verified/documented: label maturity, no training/target SKU overlap, no target sales as features, calendar-known future signals only, input hashes, label equality and saved-output replay. The second-stage audit reports all 5,136 development truth rows match sales, as-of joins for historical launch means, target category handling without target-derived statistics, all 44 saved model/period metrics rescored, and exact SHAP identity checks. Remaining limits: no truly untouched final cohort; rolling examples have been repeatedly inspected; synthetic data; no hidden-test truth; temporal independence and exchangeability assumptions do not hold by construction. This distinction is important: “no identified direct leakage in the frozen design” is supported, while “unbiased final generalization estimate” is not.

## 7. Performance and error profile

### By validation period (incumbent; WAPE)

| Period | Launches | Primary | WAPE | 80% coverage |
|---|---:|---:|---:|---:|
| July–Oct 2025 | 107 | .703230 | 37.74% | 78.62% |
| Oct 2025–Jan 2026 | 97 | .634549 | 44.65% | 74.48% |
| Jan–Apr 2026 | 91 | .697437 | 37.46% | 77.75% |
| Apr–Jul 2026 | 43 | .716742 | 35.28% | 83.14% |
| Pooled | 338 | .685349 | 39.44% | 77.77% |

These are the advanced saved rolling results (`outputs/advanced/scores0.csv`, `origins0.csv`). The middle, weakest period is materially worse; the newest has only 43 launches. It is not evidence that future performance is improving.

### By lifecycle week (incumbent; saved advanced pooled rows)

The accuracy report identifies week 1 as worst at **43.24% WAPE**. The checked-in segment table `outputs/advanced/segments0.csv` does not include lifecycle-week rows, despite a helper capable of generating them; I therefore do not invent week 2–8 values. No lifecycle week is independently fitted as its own model.

### By season / category / volume

| Slice (incumbent) | N products | WAPE | 80% coverage | Readout |
|---|---:|---:|---:|---|
| Winterwear | 27 | 60.89% | 52.31% | Severe tail/season weakness. |
| Rainwear | 22 | 41.53% | 73.30% | Under target coverage. |
| Sarees | 24 | 43.96% | 73.96% | Low coverage. |
| Bedsheets | 25 | 42.19% | 75.50% | Elevated error. |
| Kurtas | 35 | 40.02% | 82.50% | Better coverage, moderate WAPE. |
| Post-monsoon launches | 102 | 45.37% | 74.14% | Worst season-level WAPE. |
| Monsoon | 98 | 36.05% | 80.10% | Better. |
| Pre-monsoon | 80 | 37.73% | 77.97% | Moderate. |
| Winter | 58 | 36.81% | 79.96% | Aggregate hides winterwear subgroup. |
| No marketing flag | 265 | 38.75% | 79.01% | — |
| Marketing flag | 73 | 42.03% | 73.29% | Higher error, small subgroup. |

Source is `outputs/advanced/segments0.csv` (note category values there are subcategories). Performance is not uniform across folds; winterwear coverage flips from 37.5% in the 2025 practice cohort with positive bias +67.3% to 40.0% in the 2026 inspected block with negative bias −39.7%, each with tiny samples (9 and 5). Rainwear is 76.6% coverage (8 launches) in the first and 65.6% (12) in the latter. Different seasonal compositions plausibly matter, but the reports appropriately do not claim causal attribution.

Retrospective volume quartiles from the incumbent diagnostic show:

| Actual-volume quartile | WAPE | Aggregate signed bias / actual |
|---|---:|---:|
| Lowest | 63.28% | +44.57% overforecast |
| Medium-low | 41.56% | +14.42% overforecast |
| Medium-high | 37.69% | −5.85% underforecast |
| Highest | 37.27% | −23.01% underforecast |

These quartiles use realized demand and are diagnostic only; they cannot select a launch-time estimator. Highest-error 10% of SKUs contribute 38.3% of absolute error. Top absolute errors include value-band products. The worst later named item had actual eight-week demand 14,482 against scenario mean 6,253; the analysis notes no substantiated stockout explanation.

### Team blend by period

The team ensemble metrics report two better early quarters and weaker results in both 2026 windows. The fold values for the original CatBoost vs alternate “combo” in `segments0/origins0` also show this reversal. This temporal inconsistency is the main practical reason the pooled blend result should remain challenger evidence.

## 8. Previous experiments and decisions

This section consolidates `EXPERIMENT_LOG.md`, `ABLATION_REPORT.md`, `UPDATED_ABLATION_REPORT.md`, `ACCURACY_PHASE_DECISION.md`, and saved outputs. The complete outputs and notebooks hold the full tables.

### Original model/feature screen

| Experiment | Saved result / finding | Decision and reason |
|---|---|---|
| Supplied official baseline | 338 launches: primary .621429, WAPE 44.58%, coverage 71.78% (matched-cutoff refit); strict baseline later test .645727 / 42.12% / 73.23%. | Benchmark retained; matched maturity cutoff required for fair comparison. |
| Broad category/subcategory/exact means | Test primary about .5025 / .5253 / .4786. | Reject; weak cold-start means. |
| Pooled fine price cell | 8 pseudo-product shrinkage to subcategory: .6270 on test; still below strict model. | Reject as model core. |
| KNN K=5/12/25 | Tuning WAPE 46.43/44.14/45.58%; later test weighted K=12 primary .626214, WAPE 43.23%. | K=12 useful comparator/explanations only; inferior to tree. |
| KNN recency | One-year half-life test primary .608700; annual decay gave no stable benefit. | Reject recency weighting. |
| X1 context shift | Campaign-conditioned transfer improved KNN .6236→.6477 in one comparison, but was worse than log tree; later ablation small uncertain lift vs Gower, still far below incumbent. | Reject as production forecast. |
| X2 adaptive gate | Grid on near/far KNN/Log weights chose 25% neighbor for both; test equals fixed and no improvement. | Reject; gating adds no value. |
| Point objective | Test: raw RMSE .643698 / WAPE 41.82%; log RMSE .687735 / 37.19%; direct multi-quantile .665516 / 38.22%, 69.31% coverage; MAE/median/Huber/Poisson also worse on primary. | Retain log RMSE for points; direct quantile intervals too narrow. |
| X3 calibration | Relative full-vector calibration raises test primary .687735→.703194, improves SIS/pinball and interval behavior, WAPE +.17 points. | Retain for scenarios; coverage is not guaranteed under drift. |
| X1 with same relative scenarios | Test .703194→.666371. | Reject. |
| X2 fixed/adaptive blend | .678717 both. | Reject. |
| Price correction | Weighted-median price-band multiplicative correction; worsens WAPE and primary vs incumbent (.6837 vs .6853). | Reject. |
| Depth 4 | Test .675411 vs incumbent .685349; faster but worse. | Keep depth 6. |
| Calendar feature subset | .696184, WAPE 38.47%, coverage 78.51%. | Useful feature challenger, but no promotion in final reference. |
| Marketing, interactions, momentum | Primary .681166, .684507, .670051. | Reject; no consistent improvement. |
| XGB, LGB, blend | XGB .688903; LGB .698219; fixed CatBoost/XGB .692778; later inner CatBoost/LGB .702213. | LGB complementary; equal CatBoost/LGB is challenger. |
| Highest-error concentration | Top decile = 38.3% absolute errors; week 1 worst. | Keep review/monitoring queue, not automatic corrections. |

Objective screen also included raw MAE and raw median (same score .66817), raw RMSE (.66126), Huber (.66815), Poisson (.65264). Training-time/objective tradeoffs and full metric columns are in `outputs/accuracy/leaderboard.csv` / `comparison.csv`.

### Advanced X1–X10 study

| Factor | Outcome | Decision |
|---|---|---|
| X1 shift comparable conditions | Advanced base Gower .56121 → .56628, +.00507 primary; interval −.00504 to .01763. CatBoost analogue shifts were much worse (final report gives .6477 vs .7032 model). | Reject; fragile/weak and inferior to direct model. |
| X2 adaptive KNN mix | Fixed and adaptive .68099; equal near/far weights. | Reject. |
| X3 relative vs additive paths | .66031 → .68535; +.02504 primary, CI .01094–.03907. Versus sqrt scaling, relative wins. | Retain. Same 123 trajectory library across eight weeks. |
| X4 separate total magnitude and lifecycle curve shape | Overall .68535 → .67653; shape errors slightly better, total WAPE worse. | Reject added complexity. |
| X5 local calibration | Global .68535 vs local residual variants around .6397–.6832, generally weaker/unstable due to sparse subgroup support. | Reject locality. |
| X6 family compression/novel levels | Artificial leave-level-out stress: family mapping helped some held levels; cotton-blend comparison CI excluded zero, other intervals did not. Ordinary score .6844 vs .6853. | Modify/research only; natural novelty unmeasured and token rules may collapse distinct attributes. |
| X7 temporal decay | One-year decay .68380 vs .68535; equal-cost loss reduction only 1.71%, below 2% gate; results vary by period. | Reject. |
| X8 regional allocation | Using subcategory historical shares improved fill from 75.01% to 76.10% vs global/stores in one study; current report gives optional +0.80 pp in another evaluation. Regional coverage remains poor. | Optional downstream allocation, not national forecast. |
| X9 cost-specific fractile | 3:1 loss 2,075.96→1,651.28 under same scenarios. | Retain as transparent policy. |
| X10 constrained portfolio | Hypothetical 80%-budget plan has expected benefit but historical realized loss +.22/product vs proportional; no real budget contract. | Reject default policy. |

Other advanced comparisons included no-trend (score .6906 pooled in ablation but changed bias and seasonal behavior; interaction conclusions conflict with other fold summaries), historical group aggregates, category-family parsing, direct regional models, pooled/local residuals, conditional high/low-volume residuals, conformal-style expansion and five-seed/path-count calibration stress. The audit reports seed/path sensitivity but no evidence of tail sufficiency. Read `research/reports/UPDATED_ABLATION_REPORT.md` and `ADVANCED_X_FACTOR_RESEARCH.md` before relying on individual advanced candidate numbers; several use different candidate snapshots/calibration definitions.

## 9. Weaknesses, limitations and opportunities

### Verified limitations

1. **Few independent cohorts.** Four exposed outer launch blocks and 338 launches; launch cohort bootstrap intervals are unadjusted for model selection and cannot address adjacent temporal dependence.
2. **Calibration support and shift.** X3 uses 123 vectors from one Jan–Apr 2025 calibration block. Enumerating all vectors removes Monte Carlo noise but does not create new independent evidence. Overall coverage near target does not imply conditional or joint coverage.
3. **Season/category tails.** Winterwear in particular has very low coverage and opposite-sign period biases. Post-monsoon is weaker overall. Sparse groups prevent dependable local corrections.
4. **Scale-dependent bias.** Low-volume overprediction and high-volume underprediction show regression toward the center. High actual volume is hindsight and cannot be used directly to make launch-time rules.
5. **Novelty.** Nine incoming products include unseen colour/material levels, but no naturally unseen values occur in ordinary rolling cohorts. Synthetic level holdouts are a stress test, not a representative novelty distribution.
6. **Single static launch forecast.** No online updating, sell-through feedback, censored-demand/stockout model, inventory replenishment, returns, price response or lead-time constraints.
7. **Decision inputs are hypothetical.** Costs are ratios in illustrative units; no unit economics, capacity, order minimums or official budget were supplied.
8. **Operational mismatch.** The repo contains scripts and saved CSVs, not a production inference service; research functions use root-relative paths and some import-time work. Reproduction overwrites outputs.
9. **Ensemble explainability.** SHAP consistency was verified for component models in the earlier pipeline. The final blend/calibration/purchase transformations are not a single additive explanation. Component explanations should not be misrepresented as causal or as an exact decomposition of calibrated median/order.
10. **Scorer / missing rows.** Official scorer treats missing SKU-weeks as zero forecasts; inputs have format checks, but business pipeline should keep assertions and explicit cohort coverage checks around exports.

### Independent hypotheses and opportunities (not established by these experiments)

* The largest likely accuracy limiter is the absence of reliable product-level launch scale information beyond catalogue, price and campaign/season. The observed quartile bias and large product-specific miss support this as a hypothesis; the current files cannot identify which missing signal would resolve it.
* Another untouched chronological cohort should be used to compare incumbent, equal blend, and a simple scale-bias correction using only features observable at launch. Pre-register one candidate and one metric/gate, freeze calibration, and retain subgroup minimum sample sizes.
* Test a robust hierarchical scale model or distributional shrinkage with uncertainty and out-of-time validation; avoid rules that use realized volume. A launch-time proxy (price band, category, campaign, exact analogue support) could be tested with nested/chronological selection.
* Improve uncertainty diagnostics using cohort-level reliability intervals, PIT/quantile diagnostics, coverage by week and category with confidence intervals, and sensitivity to alternative calibration windows. Distinguish marginal weekly calibration from the distribution of the eight-week sum.
* If prospective sales arrive, evaluate censoring/stockout indicators and online recalibration. Until then, avoid treating observed sales as unconstrained demand.
* Prospective costs and constraints could turn X9 into a realistic decision optimizer; at present its algebra is sound for a one-period linear underage/overage objective, while its inputs and operating assumptions are illustrative.
* For deployment readiness, package a deterministic model artifact and schema/version manifest, separate data preparation/inference from notebook research, make paths/config explicit, and produce a clean reproducible environment lock. This is engineering work, not a model-performance finding.

## 10. Independent assessment: what is limiting performance

The best-supported diagnosis is **heterogeneous and shifting demand scale, amplified by small cold-start sample sizes and thin tail/season support**. The model fits a common mapping from product attributes, calendar and lifecycle week to log demand. It performs reasonably on aggregate, but shrinks extremes: the bottom demand quartile is overestimated and top quartile underestimated. A single relative-error library then calibrates uncertainty globally, so it cannot reliably widen the right subgroup's tails when the product/season mix changes. Winterwear bias reversal between validation blocks is concrete evidence that one stationary global correction is inadequate, though it does not identify the causal driver.

The second-order limiter is **evaluation and model selection uncertainty**. The blend's pooled improvement is statistically favorable in the saved paired launch bootstrap, but it reverses in the two 2026 windows and has already been selected after an extensive search across the same exposed historical periods. That warrants challenger status, not a confident production replacement. The apparently stronger earlier CatBoost/XGBoost frozen reference likewise lacks fresh untouched evidence.

There is no strong evidence that KNN, more elaborate feature engineering, local calibration, recency weighting, or greater tree depth is currently the answer: most such changes were neutral or harmful in these saved tests. The highest-value next evidence is a truly untouched chronological cohort, richer launch-time scale signals if legitimately available, and per-segment uncertainty evaluation. For current decisions, preserve the incumbent forecast path as reference, use X3 scenario spread to communicate risk with its limitations, and apply X9 only after stakeholders provide realistic shortage/leftover costs.

## 11. Evidence map for independent reproduction/review

* Project description/status: [`README.md`](../../README.md), [`research/README.md`](../README.md).
* Data checks/features: [`data.py`](../src/data.py), [`DATA_PREPROCESSING_REPORT.md`](DATA_PREPROCESSING_REPORT.md).
* Frozen original/advanced protocols: [`protocol.md`](../protocol.md), [`accuracy_protocol.md`](../accuracy_protocol.md), [`advanced_protocol.md`](../advanced_protocol.md).
* Original implementation: [`config.py`](../src/config.py), [`models.py`](../src/models.py), [`reproduce.py`](../src/reproduce.py), [`uncertainty.py`](../src/uncertainty.py).
* Later ensemble: [`accuracy_ensemble.py`](../src/accuracy_ensemble.py), [`ACCURACY_PHASE_DECISION.md`](ACCURACY_PHASE_DECISION.md), [`ACCURACY_IMPROVEMENT_MASTER_REPORT.md`](ACCURACY_IMPROVEMENT_MASTER_REPORT.md).
* Advanced factors and limits: [`UPDATED_ABLATION_REPORT.md`](UPDATED_ABLATION_REPORT.md), [`ADVANCED_X_FACTOR_RESEARCH.md`](ADVANCED_X_FACTOR_RESEARCH.md), [`FINAL_VALIDATION_AUDIT.md`](FINAL_VALIDATION_AUDIT.md), [`RESEARCH_LIMITATIONS.md`](RESEARCH_LIMITATIONS.md).
* Saved metrics: `research/outputs/advanced/scores0.csv`, `origins0.csv`, `segments0.csv`, `pairs.csv`, `levels.csv`; `research/outputs/accuracy/leaderboard.csv`, `period_wape.csv`, `comparison.csv`, `diagnostic_volume_quartile.csv`, `diagnostic_price_band.csv`; `research/experiment_results.csv`.
* Official scoring/purchase: [`evaluate.py`](../../evaluate.py), [`purchase.py`](../../purchase.py), [`decisions.py`](../src/decisions.py).

The above is a static audit of the checked-out tree. Where the reports disagree in naming or scope, this document labels the original CatBoost/X3 reference, later team CatBoost/LightGBM challenger, and frozen earlier comparator separately rather than assuming one replaces the others.
