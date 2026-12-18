# Rolling ablation results

Four disjoint windows contain 107, 97, 91 and 43 products. Score the pooled 2,704 national rows using the unchanged evaluator. All comparison metrics are in [scores0](../outputs/advanced/scores0.csv). The reference is 160 depth-six trees, log1p weekly units, seed 42, four threads and 123 whole relative error vectors. Principal controls share calibration rules, with method-specific calibration residuals. Direct quantile and baseline outputs use their own bounds.

| Change | Reference → candidate | Benefit | Relative | 95% interval | Verdict |
|---|---|---:|---:|---|---|
| X1 shift comparable conditions | .56121 → .56628 | +.00507 | +.90% | −.00504 to .01763 | REJECT |
| X2 adapt 10% neighbor blend | .68099 → .68099 | 0 | 0% | 0 to 0 | REJECT |
| X3 relative vs additive paths | .66031 → .68535 | +.02504 | +3.79% | .01094 to .03907 | RETAIN |
| X4 separate magnitude, local shape | .68535 → .67653 | −.00881 | −1.29% | −.02440 to .00618 | REJECT |
| X5 local residuals | .68535 → .66045 | −.02489 | −3.63% | −.03899 to −.01090 | REJECT |
| X6 family compression | .68535 → .68441 | −.00094 | −.14% | −.01851 to .01430 | MODIFY |
| X7 one-year decay | .68535 → .68380 | −.00155 | −.23% | −.00860 to .00547 | REJECT |
| X8 subcategory vs global allocation | 1,100.41 → 1,040.46 | +59.95 | +5.45% | 31.52 to 92.93 | OPTIONAL |
| X9 3-to-1 fractile vs median | 2,075.96 → 1,651.28 | +424.68 | +20.46% | 167.54 to 705.30 | RETAIN |
| X10 constrained vs proportional | 1,031.16 → 1,031.38 | −.22 | −.02% | −4.12 to 1.84 | REJECT |

Positive benefits increase score in rows 1–7 and decrease hypothetical per-product cost in rows 8–10. Intervals use 3,000 paired launch-week draws for scores and unconstrained inventory. Allocation and portfolio summaries resample four whole folds, so their intervals are particularly fragile. X1 trails the incumbent by .1191 even after adjustment. X2 near and far validation weights coincide. X3 beats additive and square-root scaling. X4 improves proportions only. X5 has weaker tail coverage. X6 needs separate evaluation on naturally new attributes. X7 one-year decay saves 1.71% equal-cost loss, below the 2% rule. X8 is an unscored stretch. X9 improves decisions with precisely the same estimates. X10 optimizes a hypothetical constraint with no measured realized benefit.

## Interactions and removals

Inner WAPE favored mature-group features (.3960) and removing trend (.3821) over plain trees (.4034). The combination scores .67827. Removing the aggregates raises it to .69064. Removing the trend ablation gives .67902. Removing both restores .68535. Removing the raw trend alone gains .00529 with paired interval −.00604 to .01577. It crosses the practical threshold but reverses in January and worsens aggregate bias. **INCONCLUSIVE** pending fresh evidence. The recommendation keeps the incumbent.

Removing X3, X8 or X9 gives the controls listed above. X8 and X9 operate downstream of national scoring. A cost-selected model trained on older errors lost to global trajectories at 3 to 1. No stacking of the rejected mechanisms is justified.

## Cost of computation

Average fit and prediction time over four batches was .33 s for the official baseline recipe, 3.64 s for the incumbent, 3.78 s without trend, 4.09 s for family compression and 3.92 s for annual decay. Alternative fits replace the main fit. Gower variants and evidence writing took .10 s together. X1 added .038 s after model fit. X2 gating took .007 ms. X3 bands took .82 ms after the separate calibration fit. The X4 shape suite took 2.98 s, X5 local weighting including evidence about .059 s, X8 integer allocation .024 ms, X9 ordering .061 ms and X10 about 8 ms for 150 products. Measurements are descriptive. See [timings](../outputs/advanced/times.csv), [microbenchmarks](../outputs/advanced/overhead.csv) and [portfolio](../outputs/advanced/portfolio.csv).
