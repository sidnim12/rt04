# Closed research screens

| Experiment | Tested approach | Decision and evidence |
| --- | --- | --- |
| V2-P01-002 | Add a single numeric offset from the first scheduled IMD season transition to the fixed CatBoost scientific reference, with separate unchanged X3 calibration | End the screen. Exact control parity passed. The official score fell 0.005498, transition P50 bias worsened by 3.8373 percentage points, and coverage moved 1.5903 points farther from 80%. Retain the observed raw improvement as exploratory evidence. [Results](SEASON_BOUNDARY_ABLATION.md) |
| V2-P02-001 | Replace log1p with a single shifted quarter-power target, with fixed CatBoost features and capacity and its own X3 library | End the screen. Raw Q4 bias improved, but Q4 P50 bias and WAPE worsened. The official score fell 0.002636 and six gates failed. Retain the calibration diagnostics as historical evidence. [Results](QUARTER_POWER_ABLATION.md) |

See the [research decisions](RESEARCH_DECISIONS.md) for related prior approaches and the [registry](HYPOTHESIS_REGISTRY.md) for the status of untested hypotheses.
