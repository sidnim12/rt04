# UI prototype checkpoint · 17 December 2026

**Branch** [amaan/ui-from-testing](https://github.com/sidnim12/rt04/tree/amaan/ui-from-testing) · **Phase** UI 3 complete for the supported catalogue. Use `git log -1 --oneline` for this checkpoint and [BRANCH_SYNC](BRANCH_SYNC.md) for inspected heads. Commit 254f17a closes the 14 incremental prototype commits. This checkpoint updates handoff and ignore rules only.

## What runs

React and TypeScript render the dashboard, catalogue, national forecast bands, planner, portfolio, regional split, driver and historical comparisons, ten-product review queue, CSV exports, input validation, score audit and data provenance. Buyer notes and reviewed flags are browser-local. The FastAPI adapter serves the Vite build and validates the original pack and candidate on load.

The active snapshot is X3-3cc3f4f1d3 from V2-P01-003, using an equal CatBoost and LightGBM blend in units, fixed X3 calibration and 123 saved scenario totals per SKU. The Python purchase engine recalculates initial buys from unit penalties. No fitting runs in the app.

## Start or resume

Follow [setup](README.md) for the pack and dependencies. From the installed checkout run `.\.venv\Scripts\python.exe -m uvicorn launchiq.api:app --host 127.0.0.1 --port 8040` and open [LaunchIQ](http://127.0.0.1:8040/). For verification results see [TEST_EVIDENCE](TEST_EVIDENCE.md). Keep the original pack, evaluator, research artifacts and submissions unchanged.

**Next development task B5** Obtain a versioned, approved fitted pipeline, preprocessing and matching calibration evidence from the model owner. Before enabling inference, verify that it reproduces the pinned SKU forecasts, drivers and scenario totals in isolation. Until then, new product forms and CSVs provide validation only. For the current milestone, rehearse [the demo](DEMO_GUIDE.md). Release selection, organizer guidance and packaging remain open in [RELEASE_CHECKLIST](RELEASE_CHECKLIST.md).

**Publication checks** 11 Python tests and 8 Chrome tests passed in a fresh local clone using cached packages. Ruff, ESLint, TypeScript, Vite and the official 1,200-key format check passed.
