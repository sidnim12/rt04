# Gower analysis

[Implementation](../src/gower.py) · [Rolling scores](../outputs/advanced/scores0.csv) · [Matches](../outputs/advanced/matches.csv)

## What changed

Prior KNN used clipped log-price ratios, overlapping category and price-band fields, circular month and half-distance for unknown materials. Its denominator stayed fixed. Gower averages available feature dissimilarities with the same availability mask in numerator and denominator. The standard variant uses training-range absolute differences for price and month, nominal mismatch for subcategory, material, colour, brand tier and season, and symmetric binary campaign mismatch. Brand tier has no defensible universal ordinal rank. Exclude category and price band to avoid counting product family and price twice.

Exclude missing values and constant numeric ranges. Cap out-of-range price differences at one. An unseen nonmissing level is a mismatch. Below half of the possible feature weight the pair is ineligible. No eligible neighbors yields zero weights and the direct fit asserts adequate support. Such a case should defer to global forecasting. No ordinary fold failed that check.

Custom weights in field order subcategory, material, colour, brand, campaign, price, month and season are 6, .7, .4, 1, 1, 3, 1 and 2. Cyclical month takes the shorter gap divided by six. These are fixed hypotheses. Weight the twelve chosen launches uniformly or in inverse proportion to squared distance after adding .04. If any distances are zero, divide mass equally among exact neighbors for the weighted version. Effective count is squared total weight divided by sum of squared weights.

## Direct demand

| Variant | Rolling primary | WAPE |
|---|---:|---:|
| Earlier mixed distance with common relative calibration | .6521 | 42.90% |
| Standard Gower, uniform | .5580 | 54.90% |
| Standard Gower, inverse distance | .5420 | 57.11% |
| Attribute weights | .5611 | 55.59% |
| Circular month plus attribute weights | .5612 | 55.74% |
| With time decay | .5507 | 56.40% |
| With X1 context adjustment | .5663 | 55.04% |
| Equal tree mixture | .6403 | 45.24% |
| Fixed and adaptive validation mixtures | .6810 | 39.68% |
| Tree with global X3 | .6853 | 39.44% |

The circular version trails the prior mixed metric by .0909 primary with paired range −.1200 to −.0665. Linear price scaling over a wide catalogue can make economically different products seem close. Only 54.4% of closest matches share price band despite 100% sharing subcategory and 99.7% sharing season. This is a diagnostic hypothesis. The old metric also differs in other ways.

## Distinct uses

- **Direct demand — REJECT.** No advantage over the prior approach. X1 and X2 were run as required controls. No further gate was fit.
- **Historical evidence — OPTIONAL.** Show shared and mismatched fields, especially price, date, original curves and available coverage. These examples do not generate the CatBoost estimate. Average effective count 8.68.
- **Shape — REJECT for core.** Local shapes scored .6765 compared with .6724 using subcategory shapes and .6853 using direct forecasting.
- **Local uncertainty — REJECT.** Search 35 calibration launches. Require effective count at least eight, minimum distance at most .35 and weighted coverage at least .7. Otherwise use global weights. About 84% passed. Systematic midpoint sampling preserves entire trajectories. Local primary .6605, shrunk .6832, global .6853. Shrinkage uses effective count divided by itself plus 35.
- **Novelty — OPTIONAL review cue.** Distance concentrated relative error in historical cases. Keep literal unseen-level flags separate. This does not validate extrapolation to genuinely new products.

Full per-feature distances, coverage, weight, source and target IDs and curves regenerate locally under research/outputs/local/fJ_I{standard,attribute,gower,cal}.csv.gz. J indexes the level exclusion and I the time origin. Alternative weights can be recovered from the same neighbor order. Original organizer sales are excluded from Git.
