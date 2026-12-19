# LaunchIQ · ZENITH RT-04

Team **ZE2K26334**. LaunchIQ helps a retailer decide how many units to buy before a new product has any sales history. It forecasts the first eight weeks of national demand, explains the expected range, and compares initial orders under the buyer's shortage and leftover costs. The competition release covers 150 SKUs and six store clusters.

## Run the catalogue

**You need:** Python 3.12, Node.js 24 with npm, access to the Python and npm package registries, and the original organizer R4 data-pack ZIP. Get the pack from the [official RT-04 problem page](https://www.zenith2k26.tech/problem-statements/?id=RT-04). Keep the pack zipped. LaunchIQ uses local files and requires no API keys, .env file, database, or runtime environment variables.

Extract **ZE2K26334_R4.zip**. Open a terminal in the extracted folder containing this README. In the commands below, change the organizer ZIP path to its actual location. The provisioning command verifies the pack and puts the inputs in `FULL_CODE/data/` and the official evaluator in `FULL_CODE/`.

**Windows PowerShell**

```powershell
cd FULL_CODE
python --version
node --version
python -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements-phase41.txt
& $py -m launchiq.provision "C:\path\to\R4_New_Product_Demand_Forecasting.zip"
npm.cmd --prefix ui ci
npm.cmd --prefix ui run build
& $py -m uvicorn launchiq.api:app --host 127.0.0.1 --port 8041
```

**macOS or Linux**

```bash
cd FULL_CODE
python3.12 --version
node --version
python3.12 -m venv .venv
./.venv/bin/python -m pip install -r requirements-phase41.txt
./.venv/bin/python -m launchiq.provision "/path/to/R4_New_Product_Demand_Forecasting.zip"
npm --prefix ui ci
npm --prefix ui run build
./.venv/bin/python -m uvicorn launchiq.api:app --host 127.0.0.1 --port 8041
```

These commands use the virtual environment's Python directly, so activation is optional. Keep the server terminal open and visit [http://127.0.0.1:8041/](http://127.0.0.1:8041/). The [workspace endpoint](http://127.0.0.1:8041/api/workspace) verifies the catalogue. If port 8041 is busy, use `--port 8043` and open port 8043 in your browser. Press Ctrl+C to stop the server.

## Try one purchase decision

Open SKU **SKU-0LNJNANY** in the catalogue. The recommended order is **2,516 units** at equal shortage and leftover costs. Set the shortage cost to 3 and leave the leftover cost at 1. The order becomes **3,374 units** while the demand scenarios stay fixed. Review expected shortages and leftovers, compare an alternative, and inspect the allocation across six clusters. [Demo walkthrough](FULL_CODE/DEMO_SCRIPT.md)

For **New product input**, open a second terminal in `FULL_CODE/` and run the one-time training command. Use `.\.venv\Scripts\python.exe -m launchiq.train` on Windows or `./.venv/bin/python -m launchiq.train` on macOS or Linux. Training verifies the Phase 6 reference forecast and writes model files to `FULL_CODE/models/season_sub/`. After training, restart Uvicorn and check [model readiness](http://127.0.0.1:8041/api/ready). The saved competition catalogue works before training.

## Rebuild the competition submission from training

After installing the pinned Python requirements and provisioning the organizer pack, run the command below from `FULL_CODE/`. On PowerShell, use `& $py` or `.\.venv\Scripts\python.exe` in place of `./.venv/bin/python`. Use a new output directory for each run.

```bash
./.venv/bin/python rebuild_phase7.py models/phase7-rebuild --backtest
```

The command fits CatBoost and LightGBM with season-by-subcategory and lifetime sales shape features. It fits the historical calibration cohort separately, uses its 123 eight-week error paths, and refits both learners at the July 2026 forecast cutoff. It checks the six generated catalogue files against the published Phase 7 file hashes and runs the organizer’s format check on the rebuilt submission. The output directory contains `submission/`, `release_snapshot/`, and a `training_manifest.json` with package versions and input and output hashes.

`--backtest` refits and scores four historical cohorts using the organizer’s evaluator and records the metrics in the manifest. Omit it to rebuild the submission only. The [release evidence](FULL_CODE/phase7_training_evidence.json) records the verified run, including all nine generated file hashes and the historical scores. The organizer data stays outside the submission ZIP and is installed locally by the provisioning command.

## Verify the submission

Run these commands from `FULL_CODE/` after provisioning. Use `& $py` in place of `./.venv/bin/python` in the original PowerShell session, or use `.\.venv\Scripts\python.exe` from a new session.

```bash
./.venv/bin/python evaluate.py --submission ../submission/R4_predictions.csv --allocation ../submission/R4_cluster_allocation.csv --check-only
./.venv/bin/python -m pytest -q tests/test_purchase.py tests/test_launchiq_release.py
```

The official format check should report **1,200 rows, 150 SKUs, and all eight weeks per SKU**. After the Phase 6 training step, run `python -m pytest -q tests` using the virtual environment's Python for all application tests. The browser suite needs Chrome, a running server, and the Phase 6 intake model. From `FULL_CODE/`, run `npm --prefix ui test` with `LAUNCHIQ_TEST_URL=http://127.0.0.1:8041` set in that test terminal. Two legacy research tests require missing historical `tune.npz` and `new.npz` artifacts.

## Architecture and submitted outputs

| Component | What it does |
| --- | --- |
| `FULL_CODE/ui/` and `FULL_CODE/launchiq/api.py` | React and TypeScript interface served by FastAPI |
| `FULL_CODE/purchase.py` and `FULL_CODE/launchiq/decisions.py` | Orders and cluster allocation. X9 minimizes the expected shortage and leftover cost across demand scenarios. |
| `FULL_CODE/rebuild_phase7.py` and `FULL_CODE/launchiq/snapshot.py` | Regenerate and verify the submitted Phase 7 forecasts and catalogue. |
| `FULL_CODE/launchiq/train.py` and `FULL_CODE/launchiq/inference.py` | Train and serve the Phase 6 forecast for new inputs. |
| `FULL_CODE/tests/` and `FULL_CODE/ui/tests/` | Purchase rules, forecast and allocation integrity, API behavior, and browser workflow |

`submission/R4_predictions.csv` is the required weekly P10/P50/P90 forecast. `R4_cluster_allocation.csv` and `R4_buy_plan.csv` contain the optional cluster and national buys. `export_submission.py` can also export all three CSVs directly from the saved snapshot.

## Limitations, AI use, and originality

- The submitted Phase 7 forecast scored **0.712390** on 338 previously inspected launches, with **36.55% WAPE** and **78.77% coverage**. The team selected the model using those same cohorts. The organizers hold the hidden outcomes.
- Forecast ranges describe modeled demand. Buyer costs are assumptions and model drivers describe associations. The local demo binds to loopback, processes product uploads without server-side persistence, and stores review choices in the browser.
- Runtime forecasting uses CatBoost and LightGBM. Anthropic Claude assisted with the Phase 7 implementation. OpenAI Codex assisted with development, documentation, audits, and packaging. The app uses local model files and performs inference locally.
- The organizer pack supplies the inputs, evaluator, and baseline separately. Dependency versions are pinned and [third-party notices](FULL_CODE/research/improvement_v2/THIRD_PARTY_NOTICES.md) identify the dependency licenses. Team confirmation of other tools, templates, snippets, and the final Rule 12 originality declaration is pending.
