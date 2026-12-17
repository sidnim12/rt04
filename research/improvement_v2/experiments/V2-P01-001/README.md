# V2-P01-001 · Comparative descriptive error diagnosis

Phase 1A is a fixed comparison of saved forecasts on the full, previously inspected rolling cohort of 338 SKUs and 2,704 weekly keys. CatBoost + X3 is the scientific reference, frozen CatBoost/XGBoost + X3 is the performance reference, and the team blend provides a third descriptive comparator. Use only the archived P50 and archived raw forecasts. Generate no new forecast or correction.

The working hypotheses are that a small set of shared misses dominates the loss, that volume compression persists in raw forecasts, and that some launch-visible signals can identify cases worth review. Previous work established incumbent tail concentration and tried price and analogue-based week-one corrections. This diagnosis adds matched concentration overlap, actual paired wins and losses, common residual direction, raw versus P50 comparisons across references, and a fixed screen of launch-time signals for error exposure.

Record weekly absolute loss and WAPE, plus signed bias from the sum of weekly predictions. Align the cohorts and require exact keys, matching stored truth and Phase 0B artifact hashes. Measure outcomes by launch week, price band, subcategory, campaign, and fixed actual-volume quartile. Actual-volume ranks, severe-error labels and best-reference comparisons use hindsight. They cannot choose a forecast at launch. The unsigned and signed disagreement, scheduled season transition, predicted P50 scale and summed marginal interval widths are available from saved launch-time inputs and outputs. Test only their descriptive association with later errors. Top quarter means the largest ceiling of 25% within each origin, with SKU ID breaking ties.

Use 3,000 paired launch-Monday resamples within each origin (seed 42) for the pooled WAPE gain. Use the same mechanism for selected high-signal bias and WAPE contrasts. Report counts, effect signs across periods, and support. Sparse slices are descriptive. No promotion threshold applies because this phase changes no forecasts. A signal can motivate a later registered hypothesis, but the historical panel cannot validate a selector or establish a causal correction.

Use one Python process, one numeric thread, no fits, 20 minutes and 20 MiB total. Stop on data or reference hash mismatch, inequivalent cohort, budget, or once the registered descriptive tables are written. Keep follow-up tests behind the next approval. Use the existing CPython 3.12.12 environment with pandas 3.1.2 and NumPy 2.5.5. Run from the repository root.

```powershell
.\.venv\Scripts\python.exe -B research/improvement_v2/experiments/V2-P01-001/diagnose.py --output-dir research/improvement_v2/results/runs/V2-P01-001/20261216T184700Z-01
```
