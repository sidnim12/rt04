# Evidence and reproduction

Run from the Test worktree using the virtual environment. Install the root requirements and research/accuracy_requirements.txt. Verify the organizer files against research/outputs/inputs.sha256. Run the following modules with python -m research.src.NAME in this order.

1. accuracy_baseline, accuracy_errors, accuracy_knn
2. accuracy_screen, accuracy_tuning, accuracy_neighbor, accuracy_ensemble
3. accuracy_report, accuracy_audit

Model-specific CSVs, additional dependency versions, figures and the executed notebook are research outputs. National labels in per-row diagnostic exports are local research intermediates. Forecasts for incoming products use the same 123 earlier calibration trajectories. All outer-period labels enter only retrospective scoring at their respective origin. Previously matured labels may enter later snapshots.

The official evaluator computes WAPE from pooled absolute P50 errors divided by pooled actual units. It averages the interval score (width plus 10 times distance outside the interval) and divides by average actual units. Its weights are 0.60 for 1 minus WAPE clipped at 1, 0.25 for the clipped coverage component targeting 0.80, and 0.15 for 1 minus scaled interval score divided by 4 and clipped at 1. See evaluate.py for boundary handling. All reported official scores call that file.

The primary bootstrap interval measures candidate minus incumbent. WAPE intervals measure incumbent minus candidate in percentage points. They resample launch Mondays with all SKU-weeks attached. The screens use CPU and seed 42. Per-estimator timing includes training and prediction over multiple snapshots. Missing timings mean uninstrumented shared work. Raw WAPE is scored before the January trajectory ratio distribution adjusts weekly medians.

CatBoost's objective documentation defines MAE, quantile, RMSE, Huber and Poisson. Its training parameter reference describes depth, learning rate, iterations and regularization. These define the candidates. Only the local evaluation can establish their usefulness here.
https://catboost.ai/docs/en/concepts/loss-functions-regression
https://catboost.ai/docs/en/references/training-parameters/common

The XGBoost and LightGBM manuals describe alternative boosted-tree implementations. Both implementations were fitted to the same log target here.
https://xgboost.readthedocs.io/en/stable/
https://lightgbm.readthedocs.io/en/stable/

TabR studies learned retrieval on tabular benchmarks. Our hand-designed neighbour features are a distinct, simpler hypothesis.
https://proceedings.iclr.cc/paper_files/paper/2024/hash/4ef594af0d9a519db8fb292452c461fa-Abstract-Conference.html

The Gower paper is the reference for mixed-type similarity. The publisher page exposed only metadata. Our cyclical month, price and hierarchy terms are project-specific extensions.
https://doi.org/10.2307/2528823

The two M5 references concern retail forecasting and robustness. The study uses its own SKU cold-start protocol and imports no accuracy claims from M5.
https://doi.org/10.1016/j.ijforecast.2021.11.013
https://doi.org/10.1016/j.ijforecast.2021.09.002


## Verify the shared path without replacing saved forecasts

From the Test root, use the original organizer files and the dependencies above. The verification checks hashes, maturity, the 2024 weight choice, calibration order, archived forecast rows and official metrics. It writes the replay to the ignored research/outputs/local/replay folder.

~~~powershell
python -m research.src.verify_accuracy
python evaluate.py --submission research/outputs/accuracy/inner_blend_incoming.csv --check-only
python -m pytest -q research/tests/test_accuracy.py
~~~

Run the full notebook sequence above only when regenerating the research. The shared ensemble step also writes inner_blend_orders, inner_blend_drivers, inner_blend_review and inner_blend_allocation CSVs under research/outputs/accuracy. Archived submission files are unchanged. The frozen comparison contains only predictions and keys. It is rescored against organizer labels without maintaining a second training pipeline.
