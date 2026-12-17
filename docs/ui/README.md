# LaunchIQ local setup

This is the RT-04 buyer demo on amaan/ui-from-testing. Run commands in PowerShell from the checkout root. The app serves the built React client and JSON from a single loopback server. No cloud accounts, database, model fitting or runtime internet connection are needed.

## Start after setup

```powershell
.\.venv\Scripts\python.exe -m uvicorn launchiq.api:app --host 127.0.0.1 --port 8040
```

Open [LaunchIQ](http://127.0.0.1:8040/). Stop the foreground server with Ctrl+C. If the port is occupied by LaunchIQ, use the existing instance. Otherwise choose a free port and change the URL accordingly.

## First run

Clone the dedicated branch and enter the checkout before running the setup commands.

```powershell
git clone --branch amaan/ui-from-testing --single-branch https://github.com/sidnim12/rt04.git
Set-Location rt04
```

Test environment uses Windows, Git, Python 3.12, uv, Node 24 with npm and Chrome for tests. Obtain the [official R4 ZIP](https://www.zenith2k26.tech/packs/R4_New_Product_Demand_Forecasting.zip). Keep the ZIP unchanged at .lab/pack.zip. The copy in the prepared workspace is already there. For a fresh checkout run these commands once.

```powershell
New-Item -ItemType Directory -Force .lab
curl.exe -fL https://www.zenith2k26.tech/packs/R4_New_Product_Demand_Forecasting.zip -o .lab/pack.zip
uv venv --python 3.12 .venv
uv pip install --link-mode copy -r launchiq/requirements.txt
.\.venv\Scripts\python.exe -m launchiq.provision .lab/pack.zip
npm.cmd --prefix ui ci --ignore-scripts
npm.cmd --prefix ui run build
```

Provision verifies all eight fingerprints and writes only missing organizer inputs to data/, baseline/ and evaluate.py. Leave tracked data/demo CSVs in place. The app needs three candidate inputs plus the archived review identities, and uses historical metrics under research/outputs/accuracy. No generator is needed to run the demo. Running research generators may modify outputs. See [contracts](DATA_CONTRACTS.md) for the pinned sources. When package caches are populated, add --offline to uv pip install and npm ci.

For frontend development, start the API first and run `npm.cmd --prefix ui run dev` in a second terminal. Vite proxies /api to port 8040. After edits rebuild the client and restart the single server. No .env needed.

## Verification

```powershell
.\.venv\Scripts\python.exe -m pytest tests -q
.\.venv\Scripts\ruff.exe check launchiq tests/test_launchiq.py
.\.venv\Scripts\python.exe evaluate.py --submission data/demo/inner_blend_incoming.csv --check-only
npm.cmd --prefix ui run lint
npm.cmd --prefix ui run build
npm.cmd --prefix ui test
```

Build runs tsc --noEmit and Vite. Tests use Chrome and a dedicated temporary server on port 8042. Screenshots go under ignored .lab/. See [test evidence](TEST_EVIDENCE.md), [demo](DEMO_GUIDE.md), [recovery](HANDOFF.md) and [release gates](RELEASE_CHECKLIST.md).

## Troubleshooting

- A 404 at the root with a working /api/health means build ui first and restart Python.
- A 503 means check the original ZIP, working directory and tracked fixture files. Restore originals from a known good checkout without discarding local edits. Then retry or use Data & methodology → Recheck snapshot.
- A stale snapshot returns 409. Reload the tab to discard the old selection.
- Keep the loopback binding. Before any hosted use, review organizer permissions, authentication, data access, storage, TLS, limits and a production serving arrangement. No deployment is configured.
