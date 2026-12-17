# Seasonal calibration experiment

The frozen CatBoost–XGBoost challenger supplies the same weekly medians and eight-week purchasing scenarios for all variants. Only the displayed weekly P10/P90 change. Test a fixed 10% widening around the median, an asymmetric adjustment from earlier errors, and that same adjustment reduced by n / (n + 20). For each quarter, the learned variants use at least eight mature launches in the same subcategory. January 2025 calibration intervals use leave-one-product-out errors. Later rolling errors join the library after the labels mature.

| Weekly bounds | Winterwear coverage | Rainwear coverage | Overall coverage | Official score | Average width |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 66.20% | 75.57% | 79.88% | 0.715236 | 403.0 |
| Fixed widening | 69.44% | 77.84% | 80.29% | 0.714661 | 407.0 |
| Adaptive | 70.37% | 77.27% | 80.33% | 0.714522 | 405.4 |
| Reduced adjustment | 67.59% | 77.27% | 80.10% | 0.715301 | 403.9 |

The adaptive winterwear gain came from the January block with five products. The learned variants lacked support in both 2025 blocks. Rainwear coverage in January stayed at 33.33% on three products under the adaptive method. Lower-tail misses dominate pooled rainwear, while January can behave differently. Pooling these products across seasons leaves large shifts unresolved. Cohort bootstrap uncertainty includes zero for the adaptive winterwear gain. Weekly WAPE remains 36.57%, and the purchase distribution stays fixed.

Keep the original intervals for now. The reduced adjustment merits a check on a new labeled winterwear and rainwear cohort. The inspected 338 launches cannot verify future coverage.

Run python -m research.src.seasonal_calibration from the Test root with the research environment and saved challenger predictions. [Summary](../outputs/accuracy/seasonal_metrics.csv) · [By quarter](../outputs/accuracy/seasonal_folds.csv) · [Mature sample counts](../outputs/accuracy/seasonal_support.csv)
