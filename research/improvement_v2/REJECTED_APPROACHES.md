# Closed research screens

| Experiment | Tested approach | Decision and evidence |
| --- | --- | --- |
| V2-P01-002 | Add a single numeric offset from the first scheduled IMD season transition to the fixed CatBoost scientific reference, with separate unchanged X3 calibration | End the screen. Exact control parity passed. The official score fell 0.005498, transition P50 bias worsened by 3.8373 percentage points, and coverage moved 1.5903 points farther from 80%. Retain the observed raw improvement as exploratory evidence. [Results](SEASON_BOUNDARY_ABLATION.md) |
| V2-P02-001 | Replace log1p with a single shifted quarter-power target, with fixed CatBoost features and capacity and its own X3 library | End the screen. Raw Q4 bias improved, but Q4 P50 bias and WAPE worsened. The official score fell 0.002636 and six gates failed. Retain the calibration diagnostics as historical evidence. [Results](QUARTER_POWER_ABLATION.md) |
| V2-P03-001 | Replace the fixed X3 library with the 123 latest mature out-of-time trajectories where supported, using identical archived CatBoost point forecasts | End the screen. The primary score fell 0.002512, and pooled 3:1 and 1:3 realized losses worsened beyond their gates. The working candidate retains its fixed X3 library. [Results](X3_ROLLING_LIBRARY.md) |
| V2-P05-001 | Average the percentile ranks of eight-week interval width and demand dispersion from 12 mature analogues for buyer review | End the screen. At ten reviews per origin the blend captured 9.34 percentage points less pooled 3:1 loss and lost in all four origins. Retain width-based review. [Results](BUYER_REVIEW_RANKING.md) |

See the [research decisions](RESEARCH_DECISIONS.md) for related prior approaches and the [registry](HYPOTHESIS_REGISTRY.md) for the status of untested hypotheses.
