# Experiment log

Run on Windows, Python 3.13.14, CPU, four CatBoost threads, seed 42. The [protocol](../protocol.md) was committed at 95831a0 before candidate scores. The [complete table](../experiment_results.csv) contains both evaluations for every method. The following scores are from the later holdout unless marked dev.

| Question | Experiment and setting | Result and action |
|---|---|---|
| Does the supplied baseline reproduce? | Unchanged script, two runs plus workflow replay | Identical original files. Dev 0.625677. Initial generation 5.434108 s and scoring 0.6257 s, repeat 1.526696 and 0.470108 s. Use a matched cutoff for fair comparisons |
| Do broad means suffice? | category, sub, exact six fields with sub fallback | 0.5025, 0.5253, 0.4786. Reject |
| Can small groups borrow strength? | pool adds eight subcategory pseudo-products to each price cell | 0.6270. Beats sub, trails strict 0.6457 |
| Can neighbors generalize? | Mixed distance. K of 5, 12, 25 gives tuning WAPE 46.43%, 44.14%, 45.58% | Choose 12. Ordinary 0.6266, weighted 0.6262, annual half-life 0.6087. No recency premium |
| Can context improve neighbors? | First-month campaign mean ratio, then X1 joint shift | 0.6236 and 0.6477. Direct model wins |
| Does right skew matter? | 160 trees, depth 6, learning rate 0.08, raw RMSE vs log1p RMSE vs log MultiQuantile | 0.6437, 0.6877, 0.6655. Use log RMSE |
| Do adaptive weights improve forecasts? | Equal, grid-selected and near/far mixtures | 0.6630, 0.6787, 0.6787. Drop mixtures |
| Are scale-dependent errors useful? | Older multiplicative, calibration multiplicative, split by predicted median volume | 0.6910, 0.7032, 0.6955. Keep pooled calibration library |
| Do prediction intervals alone suffice? | Expand direct bounds using positive part of finite-sample calibration order statistic per age | 0.6938. Strong comparison without joint trajectories |
| Do mixtures or X1 help with the same scenarios? | Re-estimate relative calibration errors for each point method | 0.6965 and 0.6664. Drop both |
| Are purchase costs material? | Three cost pairs and ten policies, including 15% buffer | See [losses](../outputs/losses.csv). Scenario policy wins or ties the lowest held-out loss in each pair |
| Do product-specific regional shares help? | Fixed national buy, largest-remainder rounding | +0.80 percentage points of fill. Optional |
| Which items deserve review? | Top tenth by each signal, leave-one-neighbor-out, cost sensitivity | Width flags 2.92 times overall unit error. Nearest distance alone fails |

## Execution notes

The two supplied data copies matched. A copied virtual environment was unsuitable for reuse, so an isolated .lab was created. The rendered website required checking its linked Markdown guide directly. No organizer script was changed. Jupyter emitted Windows event-loop and local kernel transport warnings during execution. Every notebook completed. Repeat training reproduced all three submission-folder CSVs and the experiment table byte for byte. See [input fingerprints](../outputs/inputs.sha256) and [timings](../outputs/timings.csv).

**NOT RUN** — hidden evaluation is inaccessible. Direct cluster trees were unnecessary for the allocation-only stretch. A learned gating model lacked validation support. Other tree families, neural models and further innovation candidates were outside the selected comparisons. The release archive, live demonstration and interface await approval.
