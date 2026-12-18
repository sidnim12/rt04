# V2-P01-002 · Season boundary timing

Approved Phase 1B ablation. Run one fixed feature treatment against the unchanged scientific CatBoost model. Keep the archived CatBoost/XGBoost forecasts as the performance reference. The rolling data are previously inspected and results are exploratory.

## Feature and support

Append one numeric feature, `season_boundary_offset`. For each launch, take the first week `b` in weeks 2–8 whose supplied IMD season differs from the preceding week. The feature for forecast week `w` is `w - b`. Use `8` for an unchanged season. Use the first boundary if multiple occur and report the count. Check for unique, nonmissing calendar weeks and valid launch-week row ordering before fitting. No direction, category interaction, other feature, or tuning trial is added.

The earlier studies used weekly season, age, calendar week, a season-by-subcategory interaction, and seasonal interval adjustments. The new column expresses the location of the upcoming scheduled boundary within the launch horizon. The observed outer panel has 199 transitions and 139 stable launches. Only 26 launches lie in origin–month–subcategory cells with at least two of each. The eight stable April launches share one Monday. Each origin has a different transition direction. The supplied calendar is assumed to be known at launch. The pack does not contain per-SKU planned store coverage. Static cluster store counts, realized sales and demo allocations do not establish that coverage.

## Chronology, parity, and decision rules

Use the exact existing CatBoost fit, 160 trees, depth 6, learning rate .08, seed 42, four threads, and RMSE on log1p weekly units. Begin each arm by fitting on 499 complete launches eligible at 2025-01-06. Predict the same 123 calibration launches and build that arm's global X3 library using whole vectors of `actual / max(raw_calibration, 1)`. For each of the four outer fits, use only complete launches satisfying `launch_date + 56 days <= origin`. Multiply its raw curves by all 123 paths from the arm's library and take P10/P50/P90 using the original quantile routine. Use exactly 338 launches and 2,704 rows over the four known origins.

Before any treatment fit, require control P10/P50/P90 to agree with the archive at absolute tolerance `1e-6` plus relative tolerance `1e-7`. Require the available archived official metrics to agree to `1e-6` absolute on the pooled and four origin scores. Stop immediately on a failure. Record the mismatch and investigate with read-only evidence.

Advance only if the pooled official score improves by at least .005 with a paired launch-Monday bootstrap lower bound above zero, transition absolute bias improves by at least two percentage points and transition WAPE does not worsen. Pooled and stable-subgroup WAPE and WAPE in each 2026 origin may worsen by at most one percentage point. Pooled distance from 80% coverage may increase by at most one percentage point and pooled scaled interval score by at most .05. Use 3,000 draws with seed 42 within origins. Treat paired subgroup comparisons as descriptive when either side has fewer than 10 launches or three Mondays. A pass permits a prospective check only. A miss ends this screen without tuning.

## Reproduction

Run from the repository root with Python 3.12.12, CatBoost 1.2.10, NumPy 2.5.5 and pandas 3.1.2. The source revision and artifact fingerprints are pinned in the configuration. The run records the exact source-file hashes for the uncommitted experiment. Budget is one process, four CatBoost threads, ten fits, 20 minutes and 20 MiB. Use a new output directory.

```powershell
.\.venv\Scripts\python.exe -B research/improvement_v2/experiments/V2-P01-002/run_ablation.py --output-dir research/improvement_v2/results/runs/V2-P01-002/20261216T192000Z-01
```
