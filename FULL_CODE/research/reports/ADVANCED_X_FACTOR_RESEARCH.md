# Second-stage experiments

## Sources and transfer limits

These are adaptations from accessible documentation, abstracts and article excerpts. No benchmark improvement is imported. No full-text reproduction is claimed.

| Source | Evidence and relevant idea | Transfer boundary |
|---|---|---|
| [Gower 1971](https://doi.org/10.2307/2528823) and [R implementation notes](https://search.r-project.org/CRAN/refmans/gower/html/gower_dist.html) | A bounded coefficient combines evidence from mixed attributes, illustrated by pairwise distance examples | We implement available-weight normalization. Circular month, support safeguards and weighting are custom. Similarity alone provides no forecasting guarantee |
| [Lei et al.](https://doi.org/10.1111/poms.13892) | Bayesian functional regression for promotion-sensitive launch curves, with three empirical datasets and updating after launch | X4 borrows the curve perspective. Eight points and binary campaigns support a simpler factorization. No posterior updates or future observations |
| [Dynamic dual-phase forecasting](https://www.mdpi.com/2227-7390/13/10/1613) | Combines initial prediction with statistical monitoring in five semiconductor tray cases | We test pre-launch analogues only. No retail outcomes exist yet for post-launch monitoring |
| [Gibbs and Candès](https://jmlr.org/papers/v25/22-1218.html) | Online conformal prediction adapts the step size under changing distributions, with sequential coverage analysis | We audit temporal stability. No online feedback at forecast time, so no transfer of coverage guarantees |
| [Ma and Fildes](https://doi.org/10.1016/j.ijforecast.2021.09.002) | M5 rankings for bottom-up methods varied by test period | We use rolling blocks. Mature store-item series differ from short new-product launches |
| [Oliveira and Ramos](https://www.mdpi.com/1099-4300/21/4/436) | Compares coherent and independent hierarchy forecasts with Portuguese retail data | We enforce additivity path by path. Six clusters and a single buy do not replicate their hierarchy or time-series models |
| [Theodorou et al.](https://doi.org/10.1016/j.ejor.2024.12.033) | M5 simulations relate costs and forecast quality under order-up-to policies. The relationship changes with penalty structure | Separate scoring and buying under five hypothetical ratios. Our one-shot setting lacks replenishment, ordering fees and observed procurement costs |

## X4 · Forecast scale and lifecycle separately

Fit log total with launch-day attributes and predict eight nonnegative proportions from global, subcategory or Gower averages or a regression using weekly context. Normalize each vector, with uniform fallback for zero totals. No predicted magnitude enters downstream features. Scores .6328, .6724, .6765 and .6748 respectively. The best shape variant has lower shape MAE (.0276 vs .0292) and peak error (1.30 vs 1.36 weeks) but worse total WAPE (34.53% vs 33.14%). Context-shape proportion errors were .0296 for marketed vs .0276 otherwise and .0284 with festive weeks vs .0278 without. Post-monsoon .0297 was worse than pre-monsoon .0268. These are descriptive. Reject added complexity.

## X5 · Calibration locality

Use the same raw CatBoost estimate with complete additive, square-root-scaled or multiplicative residual vectors. The latter divides by predictions floored at one. All paths are nonnegative. See [Gower](GOWER_KNN_RESEARCH.md). Local additive, square-root and relative scores were .6466, .6535 and .6605. Subcategory .6397, season .6823, recent local .6604 and local shrinkage .6832 all trail global .6853. Global weekly coverage 77.77% and total coverage 76.63% have distinct meanings. Neither implies simultaneous coverage. Locality is fragile with small support.

## X6 · Hierarchy and novelty

Exact matches and broad means are weak. Subcategory and band scored .6371. Pooling toward subcategory with eight pseudo-products scored .6325. Giving the model mature historical averages scored .6790. Learned categorical statistics stay within training. Family representation extracts literal material and colour tokens (see folds.py) and uses unknown for unmatched words. This compresses related terms but risks collapsing distinct materials. No manual demand multipliers.

| Entire level omitted | Later products | Original | Family | Mature aggregates | Gower |
|---|---:|---:|---:|---:|---:|
| Cotton | 45 | .6303 | .6727 | .6428 | .5785 |
| Cotton blend | 13 | .5186 | .6032 | .5496 | .4906 |
| White | 32 | .6625 | .6840 | .6815 | .5939 |
| Black | 41 | .6316 | .6425 | .6343 | .6023 |

These are artificial stress tests and overlapping cases. Family mapping helps all four primary comparisons but only the cotton-blend paired interval excludes zero before multiple-comparison adjustment. Its ordinary .6844 misses .6853. The inner WAPE fallback chose fine group, family, aggregate and aggregate respectively. Further evaluate a selective fallback before adoption.

## X7 · Drift

Inner WAPE favored one-year CatBoost decay and half-year Gower decay from two half-lives. Do not stack decay with local or direct reweighting in the final model. Scores for uniform, six-month, yearly, latest year, and removing elapsed years were .6853, .6689, .6838, .6618 and .6906. Older calibration errors with recency weighting alone yielded .6855. Removing trend worsened bias from −10.10% to −12.22%. No consistent evidence to force a change.

## X8 · Regional demand

Normalize context-predicted proportions or direct cluster demand, or take historical shares. Multiply each national weekly path by proportions. For the joint alternative mix 75% predicted share with 25% of the corresponding historical regional vector, a sensitivity assumption. Allocate by a shared empirical quantile found by bisection and round remainders. All six regional quantities sum exactly to each national path within floating precision. National quantiles are computed after aggregation. Direct bottom-up achieved .6638 nationally. The other alternatives preserve .6853.

At 833,543 total orders subcategory shares improved fill from 75.01% to 76.10% over global shares. Regional WAPE 51.15% and coverage 62.44% indicate poor regional uncertainty. The joint alternative improved coverage only to 62.88% and worsened realized loss. Historical six-way correlations are in correlations.csv and include common volume effects. The official stretch reports fill, shortages and leftovers only. Regional WAPE and coverage are research diagnostics.

## X9 · Purchase policy

Estimate cost-specific total quantiles directly or via paths. For the cost-selected comparator, predict January calibration outcomes using older tuning residuals, then choose the lowest-loss model per ratio. Exact hindsight ordering has zero loss for an unconstrained integer target. [Per-item regret](../outputs/advanced/regret.csv) includes every order. At 3 to 1, median regret 2,076 falls to 1,651 under the same global paths. The direct total quantile model scores 1,878 loss and the inner selector 1,718. At equal costs, a 15% buffer narrowly wins over the global median (904 vs 906). Cost-specific selection does not consistently win. Keep the transparent empirical fractile and show sensitivity.

## X10 · Portfolio cap

Hypothetical uniform procurement cost of one per unit. Cap each portfolio at 80% of the independent total. Sort expected marginal benefits from rounded integer scenarios and assign the highest positive increments up to the cap. Compare at fixed realized budget. On 150 new products independent buys need 364,501 units. Both constrained plans spend 291,600. Model-expected loss falls from 946.45 to 945.02 per product versus proportional cuts, but historical loss increases by .22 on average. Selling price is never treated as cost. No official budget constraint was identified. Reject as default.
