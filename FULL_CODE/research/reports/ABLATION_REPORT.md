# Controlled comparisons

All internal rows use the same mature training pool. The [full matrix](../experiment_results.csv) includes MAE, interval score, width, frequencies, pinball loss, crossings and a common equal-cost decision check. Higher primary is better. WAPE, scaled interval score and loss are minimized. For models without joint paths, equal_loss uses the rounded sum of weekly medians as a simple purchase proxy. Joint methods use the rounded median total.

| Test comparison | Primary before → after | Change | Relative | Paired 95% range |
|---|---|---:|---:|---|
| Strict baseline → recommended | .645727 → .703194 | +.057467 | +8.90% | .032829 to .080435 |
| X1 weighted → adjusted | .626214 → .647658 | +.021444 | +3.42% | −.003496 to .046533 |
| X2 fixed → adaptive | .678717 → .678717 | 0 | 0% | 0 to 0 |
| X3 additive → calibrated relative | .687735 → .703194 | +.015459 | +2.25% | .001617 to .033986 |
| Older relative → calibrated relative | .690968 → .703194 | +.012226 | +1.77% | −.002546 to .023145 |
| Recommended → X1 with relative errors | .703194 → .666371 | −.036823 | −5.24% | −.065766 to −.001929 |
| Recommended → blend with relative errors | .703194 → .696503 | −.006691 | −.95% | −.015593 to .005002 |

The [paired table](../outputs/paired.csv) uses 3,000 resamples of launch Mondays and preserves each product's eight weeks. Original scores were cross-checked against evaluate.py. Intervals condition on fitted models. Shared calendar shocks across adjacent Mondays, model selection and multiple comparisons limit interpretation. Practical thresholds were fixed in advance.

## X1 · REJECT

Mixed distance divides weighted mismatch by total feature weight. Subcategory receives six, price band and season two each. Month wraps over twelve months. Price uses absolute log ratio scaled to a fourfold change. Missing categories cost half. Neighbor aggregation uses normalized inverse squared distance with a 0.04 offset. The nearest twelve are retained.

Reconstruction holds catalogue and price fixed. Shift launch time, season, festivals and campaign using the log tree, floor both predictions at one and clip the ratio to 0.5–2. About 2.43% of test ratios hit a limit. The historical denominator is fitted in sample, so adjustment may damp historical residuals. All targets are out of time. This is associative and has no support guarantee for novel combinations.

For SKU-1CXK88SC mapped to SKU-0GK64X0J, observed units of 136, 395, 287, 251, 367, 206, 201, 181 become about 162, 491, 363, 319, 374, 210, 199, 179. The target has a campaign in the same broad season. Other dates shift too. The improvement over neighbors reverses on dev (−.004057). The test result trails direct log forecasting by .040077. Additional cost after fitting is 53 ms plus neighbor retrieval and dual context construction.

## X2 · REJECT

Grid weights 0, .1, .25, .5, .75 and 1 used tuning absolute errors. Below and above the median nearest distance of .08539, both choose .25. Adaptive equals fixed for all predictions. Its test delta versus log alone is −.009018. Computing all blends adds about .04 ms plus about 19 ms of neighbor search, storage and tuning. A learned gate has no demonstrated justification.

## X3 · RETAIN

Removing X3 returns log CatBoost with additive calibration bands. The relative method divides observed weekly demand by the temporally held-out forecast floored at one, then scales each new week by the same historical product's corresponding factor. Use all 123 complete vectors with equal probability. This enumerates the empirical bootstrap distribution without Monte Carlo noise. Each trajectory preserves a historical dependence pattern. Quantile correction can move p50. The older library of 151 tuning launches is the uncalibrated comparator. The calibration-only difference is uncertain and includes calendar drift.

With X3, WAPE rises slightly from 37.19% to 37.36%, SIS falls from 2.2010 to 1.8397 and pinball falls from 45.36 to 41.42. Width rises from 369 to 412 weekly units. Equal-cost loss falls only 0.33% versus additive paths. Retain for primary gain and joint decisions. Scenario generation takes about 0.87 ms versus 0.98 ms for additive paths on this test batch, excluding the separate calibration fit. X1 and X2 are already absent in the winning model. Both replacement checks above use the same relative procedure.

## Alternatives and failure modes

Pool weak price cells toward broader groups, reconcile regional quantities and prioritize human review by uncertainty. Pooling gains .101619 over subcategory means but loses to the strict baseline. Allocation and review complement X3. Recency is a KNN control. Splitting residuals into two volume groups loses .007720. No evidence warrants additional layers. See [group breakdown](../outputs/groups.csv), [regional gaps](../outputs/clusters.csv) and [risk tests](../outputs/risk_checks.csv).
