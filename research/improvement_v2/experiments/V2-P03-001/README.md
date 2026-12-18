# V2-P03-001 · Rolling X3 trajectory library

Approved registration for the single calibration comparison in [CALIBRATION_ANALYSIS.md](../../CALIBRATION_ANALYSIS.md#recommended-controlled-experiment-for-approval). The hypothesis is that recently matured residual trajectories transfer better than the fixed January–April 2025 library. Freeze the archived scientific log1p CatBoost forecasts, original ratio formula, 123 equal-weight complete paths, quantile extraction, official scorer and integer buying rule. Keep both references and the approved working candidate.

Use the archived out-of-time raw trajectories from earlier outer snapshots when `launch_date + 56 days <= target_origin`. Select the 123 latest launch dates, breaking ties by ascending SKU ID. With fewer than 123 newer paths, retain the fixed library. Expect 0, 40, 157 and 248 eligible paths and affected panels only in January and April 2026. Require the registered donor counts and source origin breakdown, 338 full-cohort SKUs and 134 primary SKUs. Verify hashes, independent truth, provenance, support, and exact control parity at all four origins and pooled before applying the treatment.

Apply all registered gates to the 134-SKU affected panel. Require official gain at least 0.005, paired 95% lower bound above zero, pooled WAPE no worse, WAPE deterioration at most one percentage point in each affected origin, distance from 80% coverage deterioration at most one point and scaled interval score increase at most 0.05. Require no increase in pooled realized 3:1 purchase loss and at most 5% relative increase in either affected origin. Require at most 2% increase in pooled 1:1 and 1:3 loss. Use 3,000 paired launch-Monday draws stratified by origin with seed 42. Report the four-origin policy comparison separately. For diagnostics, use fixed predicted-total bins from the original library and retrospective actual-total quartiles from the full historical panel. Only the registered gates affect the decision.

The budget is one process, one numerical thread, zero fits, one treatment, 600 seconds, and 10 MiB. Stop on hash, chronology, provenance, support, control parity or budget failure. Close the screen if any acceptance gate fails. A pass permits a separate proposal to replay with the CatBoost/LightGBM candidate's own residuals. All historical cohorts were inspected previously.

Run from the repository root on `29c1b42f084c3f827e8ea6adaad65fb9d80492d0` with Windows CPython 3.12.12, NumPy 2.5.5 and pandas 3.1.2. The run evidence captures the resulting exact path and hashes the experiment definition. Use the original local runs referenced in the configuration.

~~~powershell
$rt04RunId = (Get-Date -AsUTC -Format yyyyMMddTHHmmssZ) + '-01'
.\.venv\Scripts\python.exe -B research/improvement_v2/experiments/V2-P03-001/run_refresh.py --output-dir "research/improvement_v2/results/runs/V2-P03-001/$rt04RunId"
~~~
