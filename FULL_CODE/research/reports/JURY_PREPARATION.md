# A buyer's explanation

**Opening.** A new product has no sales history. We find what past launches tell us about the likely first eight weeks, then ask how costly it would be to order too little or too much.

**Why CatBoost?** It uses product categories alongside price, campaign, calendar and product age. A log target reduces the pull of extreme sellers. On the later historical period, log forecasting cut weekly error from 41.8% for the raw target to 37.2%.

**How do we explain a forecast?** For SKU-0LNJNANY the model associates kurtas and the active campaign with higher weekly sales and off white with lower sales. The reference is the average model output on the log scale. The scenario library then adjusts the weekly distribution. An equal-cost buyer would order 2,716 units. Changing colour is no guarantee of changed demand.

**What makes the approach useful?** A bad launch can stay weak across several weeks. Reuse eight errors from one launch together. Sum each possible path and inspect those totals. Adding weekly upper bounds would silently assume a particular dependence structure.

**What does 80% mean?** Across comparable weekly cases we want about eight in ten observations between the lower and upper bounds. We measured 78.82% on the later holdout. It says nothing certain about a particular product or all eight weeks simultaneously.

**Why is the order different from the forecast?** The forecast describes demand. The order minimizes the cost of being wrong. With equal unit penalties the median total balances both sides. Triple the shortage penalty and we target the 75th percentile. This assumes one purchase and linear costs.

**Why drop the original innovations?** Reconstruction still trails direct forecasting. The adaptive rule learned identical weights in both groups. Retain joint scenarios because uncertainty quality improved across both chronological comparisons.

**How do we know there was no leakage?** All 5,136 practice rows also appear in sales. The training cutoff requires eight finished weeks per product. Calibration errors come from an earlier model that never saw those targets.

**Where can it fail?** Winterwear covers only 40% on five products. Nine new items have unfamiliar attributes absent from evaluation. The review list measures potential unit exposure and can miss small but unusual products. Keep manual override, explain the limitations and collect launch feedback.

**Does it beat the hidden benchmark?** Unknown. The public evaluator accepts every forecast row. Only organizers have hidden outcomes. Show the matched comparison, sample sizes and interval before discussing the optional allocation.

## Second-stage jury questions

**Why did the primary change from .7032 to .6853?** The former described 134 already inspected launches. The latter pools 338 launches across four rolling calendar blocks, including an especially difficult October period. The strict baseline on the same pooled comparison is .6214.

**Why keep the original tree when the trend-free model leads?** The .0053 gain reverses in January and its paired range includes zero. Keep the challenger for a fresh period.

**Does the nearest comparable explain the forecast?** It supplies context. Signed tree contributions explain log-scale output. Only 54% of closest Gower matches shared price band. Surface differences.

**What about unfamiliar materials?** Excluding cotton blend entirely left 13 later cases. Family mapping improved primary from .519 to .603 there. Actual incoming novel materials remain unobserved.

**Where does value come from?** X3 improves primary by .025 over additive error paths. X9 changes the buy at fixed forecasts, saving 20.46% in the rolling hypothetical 3-to-1 comparison. X8 reduced absolute regional loss 5.45% versus global shares. Neither simulated comparison is a profit guarantee.
