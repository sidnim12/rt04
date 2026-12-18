# LaunchIQ · RT-04

Team **ZE2K26334**. LaunchIQ helps a retail buyer place an initial order for a new product. It shows eight weeks of national demand forecasts, explains the CatBoost and LightGBM base forecasts, and calculates an initial buy under buyer-specified shortage and leftover costs. The release covers 150 incoming SKUs and six store clusters.

## Submission files

- `submission/R4_predictions.csv` contains the adopted Phase 39 weekly forecasts.
- `submission/R4_cluster_allocation.csv` allocates each equal-cost buy across six clusters.
- `submission/R4_buy_plan.csv` gives the national buy and its illustrative cost settings. Each penalty is one cost unit per unit of unmet demand or leftover stock.

The ten-item review queue ranks absolute eight-week scenario width. It highlights commercial exposure and tends to prioritize higher-volume SKUs. The dashboard serves the frozen release catalogue and supports separately labelled fitted Phase 6 inference for new products. [Demo walkthrough](FULL_CODE/DEMO_SCRIPT.md)

## Setup and demo

Use Python 3.12 and Node.js 24. Obtain the original organizer R4 data-pack ZIP separately. The provisioning command checks its input fingerprints and places the organizer files under `FULL_CODE/`. The archive includes the generated release fixtures under `FULL_CODE/release_snapshot/`.

```powershell
cd FULL_CODE
python -m venv .venv
$py = (Resolve-Path .\.venv\Scripts\python.exe).Path
& $py -m pip install -r requirements-phase41.txt
& $py -m launchiq.provision 'C:\path\to\R4_New_Product_Demand_Forecasting.zip'
& py -m launchiq.train
npm.cmd --prefix ui ci
npm.cmd --prefix ui run build
& $py -m uvicorn launchiq.api:app --host 127.0.0.1 --port 8041
```

Open [LaunchIQ](http://127.0.0.1:8041/). On POSIX, use `.venv/bin/python` and `npm` in the equivalent commands. The dashboard verifies all six generated fixtures against their release fingerprints before serving data. The two example orders are 2,368 units at 1:1 and 3,189 at 3:1.

```powershell
& $py evaluate.py --submission ../submission/R4_predictions.csv --allocation ../submission/R4_cluster_allocation.csv --check-only
& $py -m pytest -q tests
& $py decide.py SKU-0LNJNANY --shortage-cost 1 --leftover-cost 1
& $py decide.py SKU-0LNJNANY --shortage-cost 3 --leftover-cost 1
```

## Forecast provenance

The Phase 39 release was adopted at source revision `d20858080ed3ce2bda867a272d8ee5206e550d2c`. It uses a season- and product-age-aware CatBoost and LightGBM base, additional level and weekly profile adjustments, and 369 scenarios formed from the 123 calibration trajectories across three alignments. The archived historical score is 0.737302 across 338 previously inspected launches. Selection used these same cohorts. Hidden performance is unknown. [Phase 39 evaluation](FULL_CODE/research/improvement_v2/PHASE39_RESULTS.md) · [Release build report](FULL_CODE/research/improvement_v2/PHASE40_RESULTS.md)

From `FULL_CODE/`, run `& $py export_submission.py replayed_submission` with a new destination directory to validate and re-export the frozen submission and buy plan. The Phase 39 retraining producer and its upstream experiment artifacts were unavailable for packaging. The included Phase 7 research builder reproduces an earlier benchmark. No downloaded model files are required to run the saved-snapshot demo.

## Attribution and originality

The RT-04 inputs, baseline and evaluator are organizer materials provisioned separately. The frontend and Python dependency versions are specified in their lockfiles and requirements. OpenAI Codex assisted with this packaging, audit and verification. Team confirmation of prior assistance, originality and any Rule 12 declaration remains pending. [Third-party notices](FULL_CODE/research/improvement_v2/THIRD_PARTY_NOTICES.md)

## Phase 41 research branch

The official catalogue uses the frozen Phase 39 snapshot. New product input uses the separately verified Phase 6 model. Follow the setup below, then validate one product or a batch in New product input. Choose costs, generate the candidate forecast, inspect its weeks and cluster buys, and export CSV. For the current evidence and limitations see [Phase 41 report](FULL_CODE/research/improvement_v2/phase41/REPORT.md).

From FULL_CODE with Python 3.12, install requirements-phase41.txt in the virtual environment, provision the original pack, then run the following before starting the server. Run training once in a fresh installation. It verifies the expected forecast fingerprint before publishing models/season_sub.

~~~powershell
& $py -m pip install -r requirements-phase41.txt
& $py -m launchiq.train
& $py -m pytest -q
~~~

GET /api/ready checks the fitted model and verified catalogue. POST /api/v1/forecast accepts the same CSV header as intake, with query parameters snapshot, shortage and leftover. Use the snapshot value returned by /api/workspace. The response contains eight ordered quantile triples per SKU, 123 summed demand scenarios, component predictions, calibration deltas, expected costs, comparable IDs and six cluster quantities. The frozen export remains available through export_submission.py.


