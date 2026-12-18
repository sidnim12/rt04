# Focused model validation

## Recommendation

Retain CatBoost plus X3 as the reference and carry the equal CatBoost–LightGBM blend as a challenger until genuinely new labeled launches are available. The blend improved pooled historical WAPE and the official score, but its WAPE worsened in both 2026 windows. The reported paired intervals do not correct for previous inspection or multiple comparisons. No untouched labeled cohort is available in this pack.

## Data and chronology

All eight local input files match the SHA-256 hashes in `research/outputs/inputs.sha256`. The official data reader confirms 1,050 complete historical launch curves and 150 distinct incoming SKUs. All saved incumbent and challenger SKU-week keys and actuals agree with one another and with the original historical sales. Both forecasts were rescored with the unchanged official evaluator across 338 SKUs and 2,704 national weekly rows.

The implementation in `research/src/accuracy_ensemble.py` fits each snapshot only on launches satisfying launch date plus eight weeks <= snapshot date. It selects blend weights on the July–October 2024 cohort and fits model-specific X3 ratios on January–April 2025 predictions. Four later cohorts begin July 2025, October 2025, January 2026 and April 2026. The forecast features use product attributes, scheduled campaign flags and the supplied calendar; the latter must be available at the forecast snapshot. LightGBM's one-hot feature columns are fitted on the snapshot's training rows. Evaluation SKU outcomes do not enter the corresponding snapshot training or calibration. Previously matured earlier evaluation products can enter later snapshot training. Fixed calendar and categorical normalization are not fitted to sales. This code inspection supports temporal separation, but it is not a complete independent retraining audit.

The earlier validation audit documents that these four cohorts have already been examined. The 150 incoming products have hidden labels. Consequently no prospective score or natural unseen-attribute accuracy can be estimated here.

## Reproduced comparison

| Metric | CatBoost + X3 | 50/50 blend + X3 |
|---|---:|---:|
| WAPE | 39.4392% | 37.6228% |
| Official score | 0.685349 | 0.702213 |
| P10–P90 coverage | 77.7737% | 78.1065% |
| Scaled interval score | 1.894894 | 1.763543 |
| Mean interval width, units | 413.69 | 398.53 |
| Week-one WAPE | 43.24% | 41.22% |

The previously calculated paired launch-Monday bootstrap interval for WAPE gain is 0.57–3.01 percentage points. This is descriptive after selection and multiple experiments. The four period WAPEs for incumbent versus blend are 37.74% vs 35.73%, 44.65% vs 40.16%, 37.46% vs 37.61%, and 35.28% vs 36.24% respectively.

## Forecast weaknesses and X3

The largest incumbent absolute weekly-error sums are SKU-XJ2UMHEH, 16,559 units; SKU-70N1EQ2T, 10,723; and SKU-HDTLM9ZI, 8,897. The corresponding blend errors are 12,750, 9,424 and 8,726. The incumbent underforecast the retrospective top actual-volume quartile by 23.0% in aggregate and overforecast the lowest by 44.6%. Actual-volume grouping is diagnostic and unavailable at forecast time.

Blend WAPE is 34.52% for mid, 38.28% for premium and 39.27% for value products. Winterwear has the worst subcategory WAPE at 58.60% across 27 products, with 51.85% interval coverage. Rainwear coverage is 71.02% across 22 products. Blend coverage in week six is 68.64%. Overall coverage near 80% therefore conceals substantial subgroup and week variation; small subgroup sample sizes and correlated weeks limit precision. The saved predictions are ordered and the official evaluator accepted them.

## X9 and unfamiliar attributes

Previously saved mean cost per SKU for incumbent versus blend is 905.66 vs 873.93 with equal costs, 1,651.28 vs 1,592.28 with shortage:overstock 3:1, and 1,300.77 vs 1,239.89 at 1:3. The code constructs joint scenario totals and chooses the corresponding empirical critical fractile. These saved results favor the challenger on these assumptions, but the original scenario arrays are absent and these costs were not independently rerun in this audit. The earlier incumbent-only attribution reports 1,898.45 at the median and 1,592.30 at the 75th percentile under a 3:1 realized penalty; this is distinct from the blend comparison.

Nine incoming SKUs contain an unseen material or colour. Ordinary rolling cohorts did not provide natural examples of unseen levels. Earlier leave-level-out tests provide controlled stress evidence for the incumbent, including 44.34% WAPE and 72.78% coverage on the 45-product cotton exclusion, but they do not establish the blend's performance on natural novelty. Unknown one-hot categories are dropped by the training-column reindexing; their predictive consequences remain unverified.

## Verification and next experiments

The current full test run produced 13 passes and two failures because `research/outputs/tune.npz` and `research/outputs/new.npz` are absent. The missing artifacts prevent the existing training-boundary and SHAP reconstruction tests from completing. The official evaluator independently reproduced the saved scores, and the incoming challenger file was previously checked for 1,200 rows.

1. Freeze the existing challenger and obtain genuinely future labeled launches for a single prospective comparison, including season and novelty slices.
2. Regenerate the original intermediate trajectory artifacts in an isolated research workspace, then independently recompute X9 costs, interval coverage and the two incomplete legacy tests.
3. Evaluate blend performance and coverage under controlled leave-material/colour-out conditions with chronological splits, and audit the all-zero encoding of unseen LightGBM categories.
4. Investigate week-six and winterwear calibration using earlier cohorts only, with a separate subsequent cohort for evaluation. Do not tune against the already inspected periods.
