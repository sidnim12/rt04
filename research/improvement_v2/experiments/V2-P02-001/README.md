# V2-P02-001 · Fixed quarter-power target

Approved Phase 2 screen. Test whether less target compression reduces high-volume errors under the same CatBoost capacity and launch features. The scientific control is the tracked log1p CatBoost + X3 model. The approved working candidate remains the verified CatBoost/LightGBM pipeline. The frozen CatBoost/XGBoost forecasts remain the performance reference.

## Fixed treatment and validation

The control uses log1p units and clipped expm1. The single treatment uses `g(y) = 4 * ((1 + y)^0.25 - 1)` and inverse `(1 + max(z, 0) / 4)^4 - 1`. Keep the original categorical handling, feature order, RMSE on the transformed target, 160 trees, depth 6, learning rate 0.08, seed 42, and four threads. The power is fixed at 0.25. Apply no additional bias correction.

Use the January 6, 2025 snapshot and four historical outer origins from the verified Phase 1B control. Use complete launch histories with eight weeks mature by origin. Check exact evaluation keys and independent organizer truth for 338 SKUs and 2,704 rows. Require control archived quantile parity with absolute `1e-6` plus relative `1e-7`, and archived official metrics within absolute `1e-6`, before any treatment fits. Use each arm's own 123 January–April 2025 eight-week X3 trajectories with ratio `actual / max(calibration_raw, 1)`. Use both crossed forecast/library pairs as diagnostics and retain only the own-library arms for decisions.

The actual-volume quartiles use pooled realized eight-week totals and the same quantile cuts as Phase 1A. The launch-visible quartiles use the control's raw eight-week forecast sums, ranked separately for each origin, with ascending SKU ID breaking ties. Neither categorization influences a forecast or scenario library. Report signed bias, WAPE and log1p dispersion for raw units and calibrated weekly P50, plus official score and interval metrics. For buyer evidence, sum each complete scenario and apply the common integer expected-loss rule at 1:1, 1:3 and 3:1. Report realized loss, shortages and excess in illustrative units. Previously inspected periods supply exploratory evidence only.

## Acceptance

All registered gates must pass. Require pooled official gain at least 0.005 with paired 95% lower bound above zero, using 3,000 launch-Monday resamples within origins, seed 42. Require the highest observed-volume quartile's absolute signed bias to improve at least 1 percentage point raw and 2 points after X3, and require its calibrated WAPE to not worsen. Require pooled calibrated WAPE to not worsen. Allow at most 2 percentage points of deterioration in lowest-quartile calibrated WAPE and positive signed bias, and at most 1 percentage point of WAPE deterioration in each 2026 origin. Allow pooled distance from 80% coverage to increase at most 1 percentage point, scaled interval score at most 0.05, and realized 3:1 loss at most 2% relative. Report 1:1 and 1:3 costs without additional gates.

A pass permits consideration of a separately approved blend integration experiment. A miss closes this screen. Stop on parity, data or budget failure. The budget is one process, four CatBoost threads, ten fits, 20 minutes and 20 MiB. Protect the scientific archive, frozen performance reference, verified working candidate and submission files.

Run from the repo root with Python 3.12.12, CatBoost 1.2.10, NumPy 2.5.5 and pandas 3.1.2. Use a new run directory.

```powershell
.\.venv\Scripts\python.exe -B research/improvement_v2/experiments/V2-P02-001/run_ablation.py --output-dir research/improvement_v2/results/runs/V2-P02-001/20261216T200700Z-01
```
