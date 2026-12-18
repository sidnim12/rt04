# Provenance recovery and end-to-end candidate verification

**Completed 2026-12-17 IST.** The time-boxed local recovery ended without the original frozen CatBoost/XGBoost run package. The approved fallback replayed the existing CatBoost/LightGBM pipeline successfully. The scientific CatBoost + X3 and frozen 75/25 CatBoost/XGBoost + X3 performance references remain in their existing roles. The candidate review left the tracked submission and all legacy outputs intact. [Previous provenance findings](PERFORMANCE_REFERENCE_PROVENANCE.md) · [Run manifest](results/manifests/V2-P01-003/20261216T195500Z-01.md)

## What to obtain from the original experiment owner

The bounded pass checked the current workspace and worktree, relevant Git records and stashes, and named backups and handoff locations for new evidence. It ended before the fallback replay began, in under six minutes elapsed including fallback preparation, below the 30-minute active-investigation cap. The authoring protocol, 75/25 unit-space blend and scored archive are available. The original winning run package remains missing.

Ask for the **original immutable run directory or a single bundle** containing:

1. **Producing source and resolved settings.** Exact commit or working-tree diff, run command and working directory, dependency and Python versions, learner parameters and seeds, target and inverse transform, retained iterations or early-stopping configuration for each learner, and ordered feature and encoder manifests, including the exact price and calendar features.
2. **Selection and split evidence.** July–October 2024 selection logs showing the winning trial IDs, candidate table and selected blend weights, plus ordered training, calibration and evaluation SKU IDs and cutoffs. Include the data hashes and any artifact manifest. The design protocol alone does not establish which settings actually won.
3. **Calibration and replay artifacts.** The original ordered `G_price_calendar_selected_1.npy` with its 123 SKU IDs and eight raw predictions per SKU, or the exact joint X3 library with provenance and the code that generated it. Include the original fitted component models or raw component outputs, the historical `_2`–`_5` arrays, and an incoming cache or final fitted models if available. A calibration cache can confirm trajectory replay. The producing source and selection record are still needed to certify the training run.

No configuration was inferred by matching the archive. The frozen reference remains scored-only until the missing provenance is supplied.

## Isolated fallback replay

The staged `FULL_CODE/` filesystem contained the verified source files and pinned organizer inputs. The replay used Python 3.12.12 and the recorded dependencies. It ran the existing seven chronological snapshots once, using 21 fits across CatBoost, XGBoost and LightGBM. The existing early selection chose weights `(0.5, 0, 0.5)`. The run used one model process with a four-thread learner ceiling, 32.2 seconds, and under 13 MiB with the subsequent demo fixture included, within the approved bounds.

| Historical reference or replay | Official score | Weekly WAPE | P10–P90 coverage | Role |
| --- | ---: | ---: | ---: | --- |
| CatBoost + X3 | 0.685349 | 39.4392% | 77.7737% | Unchanged scientific reference |
| CatBoost/LightGBM + X3 | 0.702213 | 37.6228% | 78.1065% | Reproduced candidate |
| Frozen CatBoost/XGBoost + X3 | 0.715236 | 36.5673% | 79.8817% | Unchanged scored performance reference |

The team replay matched the 2,704 archived historical rows and official metrics at the existing tolerances. Its incoming forecast CSV and its eight-week scenario totals are byte-for-byte identical to their archived team counterparts. The unchanged official format CLI verified 150 SKUs and all 1,200 expected incoming keys. The historical cohorts were previously inspected. These are neither hidden results nor fresh chronological validation.

## One coherent buyer snapshot

- **Forecast and evidence:** The 1,200 weekly quantile rows independently agree with the 150 × 123 × 8 joint scenarios. The 1,200 driver rows match the same forecast keys, reproduce the weighted raw unit blend, and retain component-specific attribution. The snapshot stores the 123 ordered calibration vectors and the corresponding eight-week scenario totals.
- **Purchase and review:** Recomputed 150 orders for each of five stated cost pairs using the CLI's integer expected-loss rule. All exported orders and expected losses match that rule. Compared with the older rounded export, one order differs at 1:1, 32 at 3:1 and 37 at 1:3. The ten named review rows use the updated orders and preserve the absolute-width ranking. These are isolated buyer-policy reconciliations. The weekly forecasts and historical scoring path are unchanged.
- **Allocation and live check:** All 900 optional SKU–cluster rows are present and their sums match the canonical equal-cost buys. The CLI ran from the staged directory and matched the exported 2,739-unit and 3,759-unit orders for SKU-0LNJNANY at 1:1 and 3:1, respectively. Zero cost and unrecognized SKU checks rejected the inputs as expected.
- **Judging readiness:** A source-only staged run and README were exercised with the pinned installed environment. This verifies one coherent candidate across buyer outputs. A final clean Git clone with a new dependency installation, team rehearsal, organizer Rule 12 check, and release selection remain separate. The preview has no selected submission and was not packaged or uploaded. [Judging requirements](../../JUDGING_REQUIREMENTS.md)

**Stop at this checkpoint.** The team replay provides a verified end-to-end candidate for review. It does not replace either research reference or select which model to submit. Further accuracy research remains pending approval.
