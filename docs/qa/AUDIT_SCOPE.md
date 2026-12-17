# Audit Scope and Baseline Environment

**Timestamp:** 2026-12-17 IST  
**Branch:** `amaan/ui-from-testing` (HEAD `e96c458cb70823bbbae39aff6185b249bebcb0a7`)  
**Remote URL:** `https://github.com/sidnim12/rt04.git`  
**Active snapshot:** `X3-3cc3f4f1d3` (source revision `58aa223686786f70393896c5878598f0a7b3046d`)

## Remote Branch Inventory (`git fetch --all --prune`)

| Branch | Head SHA | Notes |
| --- | --- | --- |
| `amaan/ui-from-testing` | `e96c458cb70823bbbae39aff6185b249bebcb0a7` | Dedicated UI branch (branched from `58aa223`) |
| `main` | `4a32e1df030d27a88f1331c158e393ae3bed1b36` | Merge of `research/improvement-v2` and `testing`; includes `AGENTS.md`, `JUDGING_REQUIREMENTS.md` |
| `research/improvement-v2` | `582ef8e7f62315852c904050a1371db9eaa67b67` | Phase 5 closed, score audit (`results/score_audit/`), `V2-P01-003` candidate verification |
| `testing` | `6af4abf1bdffdc58708497ad7ad3fdc5440256a6` | Research instructions and Phase 6 design |
| `Test` | `0d58e908800f2d3896968c9ae08867cf50436dc7` | Seasonal calibration and accuracy outputs |
| `UI-stuff` | `f69bf2da408ee96543b0c5f7d434b6552dad0f7f` | Merged `Test` tree |

## Inspected Files

- **Root contracts & scripts:** `README.md`, `purchase.py`, `decide.py`, `evaluate.py`, `export_scenarios.py`, `baseline/baseline.py`, `requirements.txt`, plus `origin/main:AGENTS.md`, `origin/main:JUDGING_REQUIREMENTS.md`, and `origin/main:research/improvement_v2/*` reports/scripts (`CURRENT_STATE.md`, `NEXT_STEPS.md`, `TEAM_CANDIDATE_VERIFICATION.md`, `BUYER_REVIEW_RANKING.md`, `RESEARCH_DECISIONS.md`, `V2-P01-003/generate_candidate.py`, `verify_candidate.py`).
- **Backend (`launchiq/`):** `__init__.py`, `api.py`, `snapshot.py`, `decisions.py`, `intake.py`, `provision.py`, `extract_audit.py`, `audit.json`, `requirements.in`, `requirements.txt`.
- **Frontend (`ui/`):** `package.json`, `index.html`, `vite.config.js`, `playwright.config.js`, `src/main.tsx`, `src/domain.ts`, `src/shared.tsx`, `src/Overview.tsx`, `src/Catalogue.tsx`, `src/ProductPage.tsx`, `src/Planner.tsx`, `src/Evidence.tsx`, `src/Portfolio.tsx`, `src/Intake.tsx`, `src/Insights.tsx`, `src/theme.css`.
- **Tests:** `tests/test_launchiq.py`, `tests/test_purchase.py`, `research/tests/test_accuracy.py`, `ui/tests/buyer.spec.js`, `ui/tests/layout.spec.js`.
- **Data schemas & provenance:** `data/new_skus.csv`, `data/holiday_calendar.csv`, `data/sku_attributes_history.csv`, `data/store_clusters.csv`, `data/demo/inner_blend_*.csv`, `data/demo/scenario_totals.csv`, `research/outputs/accuracy/inner_blend_metrics.csv`, `research/outputs/inputs.sha256`.

## Exclusions

- `.venv/`, `ui/node_modules/`, `ui/dist/`, `.git/`, `.pytest_cache/`, `.ruff_cache/`, `__pycache__/`, `.lab/clean/`, `.lab/publish-check/`, `.lab/pack.zip`, and bulk CSV rows beyond schema/invariant verification (`weekly_sales_history.csv`, `dev_truth.csv`, historical research notebooks/figures).
- Untracked root prompt files (`RT04_Antigravity_QA_Master.md`, `RT04_Final_UI_Refinement.md`) kept out of git commits.

## Baseline Checks & Environment

- **OS / Runtimes:** Windows, Python 3.12 (`.venv`), Node v24.20.0, Google Chrome (Playwright).
- **Startup:** `.\.venv\Scripts\python.exe -m uvicorn launchiq.api:app --host 127.0.0.1 --port 8040`
- **Baseline suite results (pre-edit):**
  - `pytest tests -q`: 11 passed (25.76s)
  - `ruff check launchiq tests/test_launchiq.py`: passed (0 errors)
  - `evaluate.py --submission data/demo/inner_blend_incoming.csv --check-only`: Format OK (1200 rows, 150 SKUs)
  - `npm --prefix ui run lint` & `build`: passed (tsc + vite build)
  - `npm --prefix ui test`: 8 passed (49.5s)
  - `npm --prefix ui audit --json`: 0 vulnerabilities (185 deps)
  - **Live Playwright baseline sweep** (`.lab/baseline/audit_report.json`): 0 console/HTTP errors across 11 routes at `1440x900`, `1280x800`, `1024x768`, `768x1024`, `390x844`, and `720x450` (200% zoom). Detected serious WCAG `scrollable-region-focusable` violation on `.scroll` at `390x844` on 4 routes, undersized touch targets (`<36px`), sequential loading waterfall on `/plan`, and dual vertical scrollbars when sidebar height exceeds shorter laptop viewports.
