# Phase 1A comparative descriptive error diagnosis

**Completed 2026-12-17 IST.** CatBoost + X3 remains the scientific reference. Frozen CatBoost/XGBoost + X3 remains the performance reference. The team CatBoost/LightGBM blend is a secondary comparator. All diagnostics use the same 338 launches and 2,704 national SKU-weeks verified in Phase 0B. The four historical origins have all been inspected. These results do not provide fresh chronological evidence. [Benchmark verification](BENCHMARK_VERIFICATION.md) · [Run and tables](results/manifests/V2-P01-001/phase-1a.md)

## Concentration and complementarity

| Diagnostic | Frozen performance reference vs. CatBoost |
| --- | ---: |
| Pooled weekly WAPE | 36.57% vs. 39.44% |
| Paired WAPE improvement | 2.87 points, descriptive 95% interval 2.14–3.63 |
| Better by summed weekly absolute loss | Frozen 219 SKUs, CatBoost 119 |
| Share of model loss from each model's own worst 34 SKUs | 39.2% vs. 38.3% |
| Overlap of the two worst-34 lists | 31 of 34 SKUs |
| Weekly signed error correlation | 0.976 |
| Weeks with errors in opposite directions | 9.7% |
| Average absolute loss on weeks both models underforecast | 61.7% of loss |

The performance reference improves WAPE in every origin. Its gains are 3.71, 4.75, 0.59 and 1.13 points in date order. In total it saves about 26,508 units of summed absolute error. Roughly 42,788 units gained on improved SKUs offset 16,281 units lost on the others. The scientific reference's worst 34 account for 36.0% of the net gain. Excluding the three highest-loss CatBoost SKUs in the pooled panel still leaves 24,484 units of net gain. The improvement is broad enough to survive that check, while the hardest launches largely remain the same.

Selecting the lower realized loss per whole SKU after seeing its outcomes would leave 34.80% WAPE for the scientific/performance pair, 1.76 points below the performance reference. This is the retrospective best loss obtainable by choosing between these two saved curves per SKU. The team blend also shares 31 of the 34 highest-loss SKUs with the scientific reference and has very similar signed errors (correlation 0.976). Both comparisons point toward shared demand-scale misses as the next research target.

## Demand scale and lifecycle

Signed bias uses the sum of weekly forecast minus actual, divided by actual units. Raw and P50 columns below are distinct saved estimates. The P50 values are weekly medians summed for bias. A scenario quantile of total demand would require summing each path before taking its quantiles.

| Observed eight-week volume | SKUs | Scientific raw bias | Scientific P50 bias | Performance raw bias | Performance P50 bias | Performance share of absolute loss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Lowest quartile | 85 | +31.58% | +44.57% | +17.97% | +29.82% | 7.6% |
| Second quartile | 84 | +4.05% | +14.42% | +1.08% | +11.38% | 13.7% |
| Third quartile | 84 | −14.10% | −5.85% | −14.27% | −5.81% | 21.9% |
| Highest quartile | 85 | −29.57% | −23.01% | −26.43% | −19.32% | 56.9% |
| Pooled | 338 | −17.94% | −10.10% | −17.35% | −9.23% | 100% |

The low/high asymmetry already exists in the raw forecasts for all three models. Relative to their raw estimates, the saved P50s reduce top-quartile underforecasting and increase bottom-quartile overforecasting. Pooled WAPE improves only modestly, from 39.75% to 39.44% for CatBoost and 36.83% to 36.57% for the performance reference. The standard deviation of log-transformed eight-week predicted totals is about 84% and 87% of actual dispersion for the raw scientific and performance forecasts, respectively. The P50s have similar relative dispersion. These are descriptive signs of compression. Sorting by realized volume can itself produce extreme-group bias, and observed demand includes unpredictable variation. The analysis cannot assign the effect to the objective, data mix, or calibration alone. In particular, these quartiles cannot be used for a launch-time correction.

Week one has the highest WAPE in both references (43.24% scientific, 40.08% performance). It contributes about 11.3% of performance-reference absolute loss. Week three contributes 15.3%, the largest single week. Summing signed weekly deviations within each SKU cancels only 16.0% of weekly absolute loss for the scientific reference and 17.1% for the performance reference. Much of the weekly loss therefore survives eight-week aggregation. This does not isolate shape error causally. Value-band products account for 62.0% of performance-reference loss, and t-shirts and kurtas together account for 40.2%. Winterwear improves from 60.89% to 44.63% WAPE, but its bias becomes more negative (−15.36% to −19.35%, 27 SKUs). This distinction matters when prioritizing total error exposure versus very poor proportional fit.

## Signals visible at launch

Signals were ranked separately within each origin. The flagged 86 launches are compared against the remaining 252. A severe miss here is a top-quartile performance-reference absolute loss within its origin. The severe label is used only to evaluate the flags.

| Launch-time flag, top quarter | Share of actual demand | Share of performance-reference loss | Severe misses captured | P50 bias, flagged vs. rest |
| --- | ---: | ---: | ---: | ---: |
| Largest performance-reference forecast | 54.1% | 55.1% | 69.8% | −8.31% vs. −10.31% |
| Largest relative absolute disagreement | 20.0% | 21.0% | 16.3% | −4.48% vs. −10.41% |
| Largest signed performance-minus-scientific gap | 34.2% | 33.9% | 33.7% | −14.01% vs. −6.74% |
| Widest relative sum of weekly marginal intervals | 36.0% | 38.4% | 39.5% | −14.81% vs. −6.09% |

Forecast scale captures high absolute exposure, much of it proportional to demand. Its flagged bias changes sign across origins. Absolute disagreement is a weak standalone severe-miss flag, despite the performance reference improving over CatBoost in that group in all four periods. The signed-gap and relative-width rows suggest possible underforecasting exposure, but all four pooled flag-versus-rest bias intervals include zero. Weekly marginal interval widths are a launch-visible signal. Their sum is not an interval for total demand. None of the four flags justifies an automatic adjustment.

**Calendar transition has a more consistent directional association.** For the 199 performance-reference launches whose supplied calendar moves between IMD seasons during weeks 1–8, pooled bias is −13.00%, versus −3.04% for the 139 without a transition. The gap is negative within all four origins for the performance reference. A post hoc check standardizing origin weights estimates −10.21 percentage points of performance-reference bias and −12.32 points for CatBoost. Their descriptive intervals are −18.34 to −0.90 and −20.86 to −2.86 points, respectively. Both WAPE contrasts span zero. Only 1,935 of 3,000 draws represented both groups in all origins. All eight no-transition April launches occur on a single Monday. Excluding April gives a descriptive weighted bias gap of −9.27 points for performance and −11.23 for CatBoost. These checks reduce concern about a pooled cohort mix artifact. They do not rule out within-period launch timing or product mix confounding, or establish that an adjustment reduces absolute error. [Calendar follow-up](experiments/V2-P01-001/SEASON_FOLLOWUP.md)

## Research implications

- **Do not repeat the previous first-week correction screens.** The earlier specialist and price corrections had small or inconsistent benefits. Mature comparable-sales ranking largely tracked scale and its correction gained only 0.03 WAPE points in week one. The current diagnosis separates exposure from the direction needed to improve P50.
- **Keep error mechanisms separate.** Demand-scale bias exists before calibration. Shared high-volume errors point toward omitted launch information or limits of the current objective and representation. The calendar association is a concrete within-pack lead, but no fitted change or gain has been demonstrated. Prior local seasonal interval work addressed coverage rather than shifting the centre by the boundary's timing within the lifecycle.
- **Rank future work by feasibility and evidence.** Start with a tightly controlled season-boundary hypothesis that can be studied in the available pack. If time-stamped launch distribution data becomes available, test whether it explains the broader shared scale error. Preserve the frozen performance comparison as the standard of practical improvement while testing mechanisms on the fully traceable CatBoost reference.

Launch-Monday intervals use paired or within-origin resampling where applicable, with 3,000 draws and seed 42. They describe the inspected panel and do not account for historical selection, overlapping trading weeks, or multiple comparisons. No local diagnostic slice changes the full-cohort benchmark or the approved model references. [Hypothesis registry](HYPOTHESIS_REGISTRY.md) · [Earlier first-week experiments](../reports/FIRST_WEEK_ACCURACY.md) · [Earlier launch-volume signals](../reports/LAUNCH_VOLUME_SIGNALS.md) · [Prior seasonal work](../reports/SEASONAL_CALIBRATION.md)
