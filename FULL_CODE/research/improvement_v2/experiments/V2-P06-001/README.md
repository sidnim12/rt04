# V2-P06-001 · Six accuracy screens

**Registered 2026-12-18 IST, before any inner or outer outcome was computed.** Approved by the user in session ("Do all, test, see if it improves, and implement if it does").

**Control.** The verified 50/50 CatBoost/LightGBM working candidate with its fixed X3 library: 160 depth-six CatBoost trees and 160 LightGBM trees with 15 leaves, both on `log1p` national weekly units, unit-space average, X3 ratios `actual / max(raw, 1)` from the 123 January–April 2025 launches. Control parity is required against the tracked pooled and per-origin metrics in [MODEL_COMPARISON.csv](../../MODEL_COMPARISON.csv) (within 1.5e-6) and against the archived incoming quantiles in `research/outputs/accuracy/inner_blend_incoming.csv`. The per-row historical archive `inner_blend.csv` is not present locally, so row-level historical parity is replaced by metric parity.

## Arms

| Arm | Hypothesis | Variants screened on inner cohorts |
| --- | --- | --- |
| leaf | Larger LightGBM `min_child_samples` limits splits on sparse one-hot rows (the Phase 6 design). | 40, 80 |
| weight | Weighting `log1p` rows by the SKU's eight-week total to the power α aligns training with WAPE and reduces high-volume underforecasting. | α = 0.5, 1.0 |
| cluster | Training on the 16,224-row six-cluster labels with cluster attributes (`cluster_id`, tier, climate zone, region, store count, store size), then summing, recovers signal lost in national sums. | cluster sum alone; 50/50 with national |
| calendar | Season-by-subcategory, optionally with price relative to the subcategory median of the training snapshot, as in the frozen reference's recorded ingredients. | season_sub; season_sub + relative price |
| name | Brand and gender parsed from `sku_name`, unused so far, carry launch-time demand signal. | brand + gender |
| scale | An out-of-time linear fit of `log1p(actual total)` on `log1p(forecast total)` stretches compressed eight-week totals. Each weekly forecast is multiplied by the factor for its launch total. | One fixed donor fit for both inner cohorts and one refit on the two inner cohorts for outer scoring |

## Chronology and selection

- **Inner cohorts:** launches from 2024-04-01 to 2024-06-30 and from 2024-07-01 to 2024-10-31, trained on complete trajectories with `launch_date + 56 days <= origin`. All targets mature before 2025-01-06.
- **Scale donors:** Before measuring any outcomes, replace the draft leave-one-cohort-out slope fit with two earlier out-of-time donor windows. The 97 launches from October through December 2023 and 26 launches from January 1 through February 4, 2024 all mature by March 25. The slope at the April and July inner origins uses only those donors. Refit using the two inner cohorts after they mature, for the January 2025 calibration origin and later cohorts.
- **Inner rule:** select per arm the variant with the lowest pooled raw weekly WAPE, provided it improves pooled raw WAPE by at least 0.25 percentage points and worsens neither inner cohort. Otherwise the arm stops. The selection file is hashed before the outer stage runs.
- **Outer:** calibration origin 2025-01-06 for each arm's own X3 library, then the four previously inspected rolling origins (338 launches, 2,704 rows), scored with the unchanged official evaluator. The incoming 2026-07-06 cohort is forecast for review only.

## Gates (against control, all required)

Official pooled score gain ≥ 0.005 with paired launch-Monday bootstrap 95% lower bound > 0 (3,000 draws, seed 42) · pooled calibrated WAPE no increase, each 2026 origin ≤ +1 pp · |coverage − 80%| may rise ≤ 1 pp · SIS may rise ≤ 0.05 · top actual-volume quartile |P50 bias| may rise ≤ 2 pp · pooled 3:1 purchase loss no increase and each origin ≤ +5% · pooled 1:1 and 1:3 loss ≤ +2%.

**Combination:** if two or more arms pass, evaluate one combination of all passing arms. Adopt it only if it passes every gate and beats the best passing single arm on pooled score; otherwise adopt the best single arm.

## Execution registration

Use the organizer inputs and evaluator pinned in `research/outputs/inputs.sha256`. The two 2024 inner cohorts supply the screening outcomes. The outer stage requires the saved inner selection, matching configuration and source fingerprints, and forecast parity for the control. Stop on a chronology, support, parity or resource failure. The two stages share a 30-minute wall budget. The maximum is 52 inner fits and 116 outer fits across the declared arms and possible combination, one process and four learner threads. Run output is capped at 64 MiB. The pooled paired interval uses 3,000 launch-Monday draws with seed 42 and repeats the same draw indices for each arm.

The source base is `c7b3826a6e15fa6434cb74b07e6fc20e5ecb0756` with the runner and configuration in this directory. The Windows replay uses the installed CPython 3.12.13 patch release. NumPy 2.5.5, pandas 3.1.2, SciPy 1.18.1, CatBoost 1.2.10, LightGBM 4.7.0 and scikit-learn 1.10.0 match the previous replay pins. Record all input, source and output hashes in the run manifest.

From the repository root, use the pinned packages on `PYTHONPATH` and append the repository root. Run the following commands sequentially. The second stage reads the selection generated by the first stage.

```powershell
$rt04Run = 'research/improvement_v2/results/runs/V2-P06-001/20261218-metric-screen-01'
$rt04Runner = 'research/improvement_v2/experiments/V2-P06-001/run_screens.py'
.\.venv\Scripts\python.exe -B -X utf8 $rt04Runner inner --output-dir $rt04Run
.\.venv\Scripts\python.exe -B -X utf8 $rt04Runner outer --output-dir $rt04Run
```

**Limitations.** All four outer cohorts were inspected before; this is historical evidence, not fresh chronological evidence. Six arms raise multiple-comparison risk, partly contained by inner-only selection and one challenger per arm.
