# V2-P00-001 · Saved benchmark verification

**Authorized scope:** Phase 0B. For each saved forecast, test whether the unchanged official scorer reproduces the archived metrics on the complete rolling cohort reconstructed independently from organizer data. Keep missing forecast archives as archived metrics only.

The configuration fixes the source revision, prediction files, cohort and archive sources. It compares five metrics at the scorer's six-decimal precision with an absolute tolerance of 0.000001. It requires one forecast per expected SKU-week and exact equality of any embedded label to source sales. A reference with invalid, missing or unexpected keys is ineligible for a fresh score. Record the gap and move on. Approval covers four references, one scoring process, one numerical thread, zero fits, a 15-minute phase limit and a 10 MiB limit on new artifacts.

Run from the repository root with CPython 3.12.12, pandas 3.1.2 and NumPy 2.5.5. The existing environment already supplies these dependencies. No CatBoost, LightGBM or XGBoost import is needed. Choose a new output directory on replay.

```powershell
.\.venv\Scripts\python.exe -B research/improvement_v2/experiments/V2-P00-001/verify.py --output-dir research/improvement_v2/results/runs/V2-P00-001/20261216T183400Z-01
```

The command checks the organizer input fingerprints before loading the scorer and exports comparison rows and a provenance record to the new run directory. The Phase 0B source files are uncommitted. The run captures their fingerprints separately from the base Git revision.
