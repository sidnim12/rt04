# UI refinement checkpoint · 17 December 2026

**Branch:** `amaan/ui-from-testing` · **Active Snapshot:** `X3-3cc3f4f1d3` (from `58aa223`)  
**Current Phase:** Phase 1 (Audit complete; entering P0/P1 backend & security fixes)  
**Canonical Issue Register:** [docs/qa/ISSUE_REGISTER.md](../qa/ISSUE_REGISTER.md) · **Requirements Matrix:** [docs/qa/REQUIREMENTS_MATRIX.md](../qa/REQUIREMENTS_MATRIX.md)

## Last Completed Task
- Completed repository sync (`git fetch --all --prune`), inspected `main` (`4a32e1d`) and `research/improvement-v2` (`582ef8e`), read `AGENTS.md` and `JUDGING_REQUIREMENTS.md`.
- Ran full baseline checks (`pytest` 11/11, `ruff`, `evaluate.py --check-only`, `eslint`, `tsc + vite build`, `playwright` 8/8, `npm audit` 0 vulns) and live 5-viewport + 200% zoom browser sweep (`.lab/baseline/audit_report.json`).
- Researched benchmark products (Shopify, Inventory Planner, Sage, Linear, Stripe) and verified free design skills (`pbakaus/impeccable`, `vercel-labs/web-interface-guidelines`, `reactbits.dev`; confirmed `RedTomatoes` unverified).
- Documented 14 prioritized issues (`QA-SEC-001` through `QA-VIS-002`) in `docs/qa/ISSUE_REGISTER.md`.

## Exact Next Action
- Fix **Phase 1 P0/P1 backend & security issues**:
  1. `QA-DATA-001`: Add explicit UTF-8 file reads in `launchiq/snapshot.py` & `launchiq/api.py`, zero-demand `fill_rate` guard in `launchiq/decisions.py`, exclude `"?"` missing attributes from `same`/`differences` in `decisions.py::neighbours()`, resolve history path cleanly via `root`, and add `GZipMiddleware` (`QA-PERF-001`).
  2. `QA-SEC-001`: Add CSV formula injection neutralization in `ui/src/Planner.tsx::download()` for string values.
  3. Add regression tests in `tests/test_launchiq.py` and verify with `pytest`, `ruff`, `evaluate.py`, and commit on `amaan/ui-from-testing`.

## Startup & Commands
- Start server: `.\.venv\Scripts\python.exe -m uvicorn launchiq.api:app --host 127.0.0.1 --port 8040`
- URL: `http://127.0.0.1:8040/`
- Blockers: None for local refinement. Final release selection, Rule 12 confirmation, and arbitrary new-SKU inference remain separate authorization/producer dependencies (`B5`).
