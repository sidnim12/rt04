# Zenith RT-04 | Research decision

**Recommend log CatBoost with calibrated eight-week demand scenarios and a separate purchasing rule.** Keep the review queue. Offer coherent regional allocation as an option. Drop reconstruction and adaptive blending. This is a recommendation for approval.

## The decision

A buyer commits stock before seeing a single sale. Forecast the distribution of weekly national units. Choose a buy only after specifying the cost of missed sales and excess inventory. The two outputs answer different questions.

## Evidence

The synthetic Saffron pack provides 1,050 complete historical launches, six regions and 150 unknown products. Demand typically peaks in week three. Sales vary substantially by price, product, campaign and season. Normalize colour and missing material, use eight complete weeks and preserve observed zeros. Nine incoming products have unseen levels. See the [audit](DATA_PREPROCESSING_REPORT.md).

The [precommitted design](../protocol.md) freezes a model for each launch block. Eligible products must have finished their eight-week window. July 2024 tuning uses 295 prior and 151 target products. January 2025 calibration uses 499 and 123. July 2025 practice uses 672 and 107. January 2026 evaluation uses 869 and 134. July 2026 inference uses 1,050 and 150. Practice outcomes are available to later models only once complete. No hidden labels were available.

| Period and model | Primary ↑ | WAPE ↓ | Coverage near 80% | SIS ↓ |
|---|---:|---:|---:|---:|
| Practice, shipped baseline | .625677 | 44.55% | 71.38% | 2.1352 |
| Practice, strict baseline | .621908 | 44.59% | 70.68% | 2.1719 |
| Practice, blend with paths | .706230 | 37.06% | 77.92% | 1.7315 |
| Practice, recommended | .703230 | 37.74% | 78.62% | 1.7600 |
| Later historical, strict baseline | .645727 | 42.12% | 73.23% | 2.1431 |
| Later historical, weighted neighbors | .626214 | 43.23% | 74.72% | 2.6110 |
| Later historical, log tree with additive bands | .687735 | 37.19% | 77.89% | 2.2010 |
| Later historical, direct quantiles | .665516 | 38.22% | 69.31% | 1.9141 |
| Later historical, conformal-style expansion | .693816 | 38.22% | 82.09% | 1.8761 |
| Later historical, recommended | **.703194** | **37.36%** | **78.82%** | **1.8397** |

WAPE divides total absolute weekly error by actual units. SIS penalizes both width and misses, scaled by mean actual demand. The organizer score combines point accuracy, proximity to 80% coverage and interval score. A small practice advantage for the blend reverses on later launches. The recommended model improves primary by .057467 over the matched later baseline, with a paired 95% range of .032829 to .080435. Fit plus prediction takes 2.98 s versus .44 s for that baseline. Calibration adds a reusable 2.87 s fit. These are CPU observations, excluding loading, explanations and exports.

## What earns its place

1. Fit log weekly demand from catalogue and available calendar signals. Price and subcategory account for about 47% of test-model importance combined. Keep weekly signed contributions for explanation.
2. **X3 retained.** Reapply each calibration launch's eight relative errors as a unit. This gives 123 equally weighted paths. Obtain weekly bounds and medians across paths. For the purchase, first sum each path. Empirical frequencies below weekly p10, p50 and p90 were 11.94%, 53.26% and 90.76%. No quantile crossings. The average weekly width is 412 units. Calibrated paths lower pinball loss from 45.36 to 41.42 versus additive bands. Temporal shift prevents a distribution-free guarantee.
3. **X1 and X2 rejected.** Reconstruction improves weighted KNN on the later window but underperforms log forecasting. The adaptive gate learns the same 25% neighbor share on both sides. Conditional simulation, recency weighting and hierarchical pooling also fall short. See the [ablation study](ABLATION_REPORT.md) for paired uncertainty and component removals.
4. **Purchasing.** Minimize shortage cost times unmet units plus excess cost times leftover units. Choose the empirical total quantile at shortage cost divided by both costs combined, then round. The single-period model assumes one initial order, linear costs, no replenishment, no binding constraints and no returns. Ratios are illustrative. No official currency or caps were supplied.

| Shortage to excess | Target | Mean buy | Held-out mean loss | Median policy | Rounded point | 15% buffer |
|---|---:|---:|---:|---:|---:|---:|
| 1 to 1 | 50% | 2,452 | 834.70 | 834.70 | 846.04 | 837.56 |
| 3 to 1 | 75% | 3,419 | 1,592.30 | 1,898.45 | 2,143.34 | 1,791.92 |
| 1 to 3 | 25% | 1,922 | 1,118.40 | 1,440.36 | 1,240.81 | 1,558.32 |

Costs are per product in scenario-specific units. Compare within a row. Equal-cost ordering leaves shortages on 50% of launches and averages 532 units short and 303 left. The gain over the point policy is only 1.34%, below the 2% decision threshold. Higher shortage costs cut misses to 23.13% of products while raising leftovers. These backtests do not establish profit.

5. **Regional option.** Allocate the national buy by historical launch volumes within product family. Round using largest remainders. All scenarios conserve the national total before rounding. Fill increases from 76.75% to 77.55% against store counts at the same order quantity. Both shortages and excess fall by 2,873 units. Fixed shares cannot model region-specific uncertainty.
6. **Review.** Rank 10 new products by the width of total demand between p10 and p90. The widest historical tenth averaged 2,439 units of absolute purchase error, versus 835 overall. Cost sensitivity flags 2,306, leave-one-neighbor influence 1,384 and nearest distance 815. Width measures exposure and favors large products. Inspect the [list with reasons](../outputs/review.csv).

## Where to be careful

The largest purchase error was 8,894 units on SKU-HDTLM9ZI. Winterwear coverage was 40% across five launches, rainwear 65.6% across twelve. Products with weaker nearest support had 39.89% WAPE versus 36.55% for closer ones. The recommended model reached 36.52% WAPE on 93 products without exact matches versus 41.54% for weighted neighbors. Neither evaluated block contained truly unseen catalogue levels, leaving novelty risk unmeasured. Forecast uncertainty is conditional on the available training history. A single later season, synthetic sales, overlapping trading weeks and large distribution shifts limit extrapolation.

## Next decision

Follow the [reproduction instructions](../README.md) and [prototype proposal](PROPOSED_PROTOTYPE_PLAN.md). Keep the official exports, buyer explanations and review queue. On site, test changed costs, capacity limits and new calendar windows only when revealed. Revalidate with another untouched cohort before tuning categories.

## Technical references

- [Prokhorenkova et al., CatBoost](https://arxiv.org/abs/1706.09516) explains categorical boosting and prediction shift. The temporal cutoff still matters.
- [Romano, Patterson and Candès, Conformalized Quantile Regression](https://arxiv.org/abs/1905.03222) motivates the held-out quantile expansion comparator. Our nonshrinking weekly adjustment is a variant. Future launches need not be exchangeable.
- [Official RT-04 guide](https://www.zenith2k26.tech/problem-statements/R4.md) specifies the public scoring contract, assumptions and deliverables.
