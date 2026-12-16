# Accuracy phase decision

The official baseline refit on 338 rolling launches gives 44.5828% WAPE, 0.621429 primary score and 71.7825% coverage. The frozen 160-tree log CatBoost with X3 reproduces its saved forecasts and gives 39.4392%, 0.685349 and 77.7737%.

The early validation cohort selected an equal blend of log CatBoost and log LightGBM in unit space. Calibrate the blended curve using its own earlier trajectory ratios. Its pooled WAPE is 37.6228%, with primary 0.702213, coverage 78.1065%, and mean interval width 398.53 units (incumbent 413.69). The WAPE gain is 1.8164 percentage points, 4.61% relative, with a paired 95% interval of 0.570 to 3.008 points. The primary score gain is 0.016864 [0.004168, 0.030509]. These intervals are unadjusted for multiple comparisons.

The improvements in the first two quarters are 2.01 and 4.49 percentage points. The last two worsen by 0.15 and 0.96 points. All three price bands improve, but dinnerware WAPE rises about 1.4 points. At equal hypothetical costs, mean loss falls from 905.66 to 873.93. Under 3:1 shortage penalties it falls from 1651.28 to 1592.28, and under 1:3 it falls from 1300.77 to 1239.89. No hidden targets were available.

Recommendation for approval: keep the incumbent as the deployment reference. Advance the equal blend to prospective comparison. The experiment did not establish 35% pooled WAPE. A prospective forecast would use catalogue and known calendar → CatBoost and LightGBM weekly forecasts → equal blend in units → X3 calibrated paths → national quantiles and eight-week totals → X9 order recommendations. Revisit explanations for the blended estimator before any product approval.

A: keep log-target training. B: retain season by subcategory as a research challenger. C: no wider depth change supported. D: retain LightGBM as the complementary learner. E: reject direct KNN as the core. Rich neighbour features merit independent validation but their paired WAPE interval includes zero; K2 and K3 fail the promotion gate, K4 gains 0.52 points and K6 gains 0.30 points. K5 explains similarities, with exact subcategory agreement and only 47–49% weighted price-band agreement across quarters. F: retain diagnostic review; global scaling cancels under X3, price correction worsens WAPE. G: promote the CatBoost/LightGBM blend to challenger status.

In the incumbent, the top tenth of products by absolute error accounts for 38.3% of error. The largest three absolute misses are all value-band products: SKU-XJ2UMHEH (16,559 units), SKU-70N1EQ2T (10,723), SKU-HDTLM9ZI (8,897). These are sums of weekly median errors. A scenario-total median is a different estimate. The lowest actual-volume quartile is overforecast by 44.6%, while the highest is underforecast by 23.0%. Launch week one has the worst WAPE (43.24%). Actual volume is a retrospective grouping and cannot be used to choose the estimator at launch.

See comparison.csv, period_wape.csv, knn_sensitivity.csv and knn_support.csv under research/outputs/accuracy. See research/accuracy_scope.md for the bounded search, omitted variants and timing limitations.

## Shared verification

A fresh run of the team ensemble from commit 3d92c67 reproduced the 50/50 choice, the rolling measurements, all 1,200 incoming estimates and the price correction control. On the same 2,704 historical rows, the official scorer also verified one [frozen comparison](../outputs/accuracy/frozen_reference.csv) from the preceding feature experiments.

| Model | WAPE | Primary | Coverage | Scaled interval score |
| --- | ---: | ---: | ---: | ---: |
| Original CatBoost | 39.44% | 0.685349 | 77.77% | 1.8949 |
| Team blend | 37.62% | 0.702213 | 78.11% | 1.7635 |
| Frozen comparison | 36.57% | 0.715236 | 79.88% | 1.7331 |

The comparison used 75% price- and calendar-enhanced CatBoost and 25% XGBoost in units, followed by its own X3 calibration. It is retained as a scored reference only. The table establishes no hidden-test result. The team blend beats the original on aggregate, but trails the frozen comparison by 1.06 WAPE points. Keep one shared validation workflow. Require a new period before recommending any production switch.

## Buyer evidence

The forecast, initial buy, review list, regional allocation and component explanations now use the same selected blend. For example, the first product SKU-0LNJNANY has week-one component estimates of 354 and 371 units. The unrounded average is 362.37 and its calibrated weekly median is 357.13. Equal penalties give a purchase of 2,739 units from the eight-week scenario totals. Raising the shortage penalty to three times the excess penalty moves the buy to 3,759.

Each model's strongest signed field is measured on its own log scale after grouping dummy columns. The verification checks the full additive identity before reducing to one field. These fields explain component estimates. They do not give causal effects or additive contributions to the final calibrated median. Absolute range ranks the review queue, favoring high-volume exposure. Relative spread and unfamiliar levels are separate signals. The six-way allocation uses mature subcategory volume shares and largest-remainder rounding. Costs are hypothetical.
