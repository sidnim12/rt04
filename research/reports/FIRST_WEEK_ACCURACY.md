# First-week forecast errors

Compare 338 products on four previously inspected rolling origins. Freeze the CatBoost–XGBoost reference. Replace only week one with saved price and calendar ablations or a dedicated launch-week CatBoost. Its price feature uses the mature subcategory median. Each forecast has its own 2025 calibration residuals. The blended specialist averages aligned scenarios with equal weights. Other variants multiply week-one scenarios by a weighted median correction learned only from mature prior outcomes, with shrinkage and a minimum of 12 products. The initial calibration predictions exclude the matching trajectory when estimating a residual.

| Week-one method | Week-one WAPE | Signed bias | Overall WAPE | Official score |
| --- | ---: | ---: | ---: | ---: |
| Frozen reference | 40.08% | −20.79% | 36.57% | 0.71524 |
| Price only | 42.13% | −19.15% | 36.78% | 0.71400 |
| Calendar only | 42.34% | −21.80% | 36.80% | 0.71387 |
| Price + calendar tree | 41.22% | −18.78% | 36.68% | 0.71354 |
| Dedicated first-week model | 42.96% | −15.93% | 36.86% | 0.71131 |
| Equal blend with specialist | 40.96% | −15.82% | 36.66% | 0.71464 |
| Price-band correction | 40.02% | −20.83% | 36.56% | 0.71547 |

The price-band correction gains only 0.06 percentage points of week-one WAPE. Its paired 95% range spans −0.34 to +0.50 points, and three of four origins worsen. The dedicated model reduces signed underforecasting while increasing absolute error and 3:1 purchase loss, which rises from 1,570 to 1,582 per product. Value products account for 64% of week-one error. The highest observed volume quarter contributes 66% and is underforecast by 32.6%. Observed volume is a retrospective diagnostic. Future volume cannot be used as an input.

Keep the current first-week model. A useful follow-up would test a launch-volume signal known before launch and evaluate it on a fresh cohort.

Reproduce with python -m research.src.first_week and python -m research.src.first_week_specialist using the existing environment and cached challenger predictions. [Rolling metrics](../outputs/accuracy/first_week_metrics.csv) · [Specialist metrics](../outputs/accuracy/first_week_specialist_metrics.csv) · [Subgroups](../outputs/accuracy/first_week_segments.csv)
