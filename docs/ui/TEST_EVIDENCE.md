# Local verification log

A0 · clean dedicated branch from 58aa223. SHA-256 verified all eight organizer files from official ZIP and three candidate inputs against V2-P01-003. No model fits. Checkpoint references below identify the preceding commit.

After 347c26e docs(ui): map buyer workflow, verified inputs and implementation gates · A1 · 5 Python tests, official check-only, build, lint and Chrome smoke passed.

After 519b232 build(ui): lock FastAPI and React tooling and smoke test local serving · A2 · 6 tests passed including all SKU routes, invalid SKU and stale ID. X3-3cc3f4f1d3.

After 6d1d343 feat(api): verify candidate artifacts and serve aligned product forecasts · A3 · Lint, production build, overview screenshot .lab/overview.png and search passed in integrated working tree.

After 7b98125 feat(ui): add portfolio overview, category mix and shared workspace components · A4 · Chrome 2 passed including keyboard, filters, paging and 375px .lab/forecast.png. Fetch unchanged.

After 0e6a818 feat(ui): connect navigation, launch filters and weekly forecast bands · B1 · 7 tests passed including 750 preset comparisons. Equal-cost allocation SHA-256 matched 0b7c5ca78d3c1dfd18784d6353f8386e171a3413bd0dc1c5df7059cfea6db667.

After c3655e5 feat(api): connect integer decisions, mature donors and conserved allocations · B2 · 3 Chrome tests passed including export content and SKU-0LNJNANY 2739 to 3759. Build and lint passed.

After 5a35005 feat(ui): compare live buys, drivers, historical curves and regional quantities · B3 · 4 Chrome tests, build and lint passed including review persistence and portfolio category selection.

After adf8ccb feat(ui): add portfolio selection and persistent ten-product review queue · B4 · 7 Python and 5 browser tests passed, build and lint passed. Phase 2 fetch unchanged.

After 91e3a30 feat(ui): validate launch forms and bounded CSV previews without inference · C1 · 6 buyer walkthrough tests passed after scoping tied score to candidate. Extracted 30 aggregate rows at 582ef8e.

After e76bb77 feat(ui): surface audited cohort metrics, source hashes and model limitations · C2a · 10 pytest tests passed. Organizer provisioning verified existing inputs.

After 3a211ed test(api): exercise pack recovery, import limits and joint total parity · C2b · 11 Python checks and Chrome override and export passed. CLI confirmed 2079 at 1:3.

After 3d89e04 feat(planner): compare preset quantities at common penalties and guard invalid JSON · C2 · 8 Chrome tests passed in 46.9s, 44 route-width checks, axe desktop scans and clean clone smoke at 3a211ed.

## Final verification · 17 Dec 2026

Commands are in README.md. Main working checkout at 9e4181e passed 11 tests under tests/ including the original purchase suite, Ruff, ESLint, TypeScript, Vite build and 8 Playwright tests. The original evaluator accepted the unchanged candidate forecast with 1,200 expected keys. No hidden score was computed. Starlette warns about its httpx test client. Vite warns about Lucide client directives in this browser-only build. No browser console errors in the route sweep.

Playwright captured .lab/{width}-{route}.png for 11 screens at widths 1440, 1024, 768 and 375. All 44 passed document-width checks. Desktop axe scans used WCAG 2 A/AA and 2.1 A/AA tags. These checks do not constitute a complete accessibility certification. Screenshots reviewed included overview, forecast, planner, review, portfolio and comparables. Fixed mobile holiday cell order, tablet search clipping and mobile focus handling. Initial test errors included a tied audit score selector, a generic live-region wait, a port collision during test changes and a stale rounded 1:3 expectation. The final suite passed after targeting the candidate row, route-specific readiness and canonical CLI quantity. Delayed 3:1 responses cannot replace the later 1:3 plan.

Isolated local clone at 3a211ed provisioned fresh environments with cached packages and the original ZIP. Python copy-mode install took 48.63 s and npm ci took 54 s. All 10 then-current Python tests passed, build passed and Chrome startup with catalogue filtering and paging passed. Final comparison, validation and layout refinements were tested in the main working checkout. No release archive rehearsal or training run.

## Local changes through 9e4181e
- 347c26e docs(ui): map buyer workflow, verified inputs and implementation gates
- 519b232 build(ui): lock FastAPI and React tooling and smoke test local serving
- 6d1d343 feat(api): verify candidate artifacts and serve aligned product forecasts
- 7b98125 feat(ui): add portfolio overview, category mix and shared workspace components
- 0e6a818 feat(ui): connect navigation, launch filters and weekly forecast bands
- c3655e5 feat(api): connect integer decisions, mature donors and conserved allocations
- 5a35005 feat(ui): compare live buys, drivers, historical curves and regional quantities
- adf8ccb feat(ui): add portfolio selection and persistent ten-product review queue
- 91e3a30 feat(ui): validate launch forms and bounded CSV previews without inference
- e76bb77 feat(ui): surface audited cohort metrics, source hashes and model limitations
- 3a211ed test(api): exercise pack recovery, import limits and joint total parity
- 3d89e04 feat(planner): compare preset quantities at common penalties and guard invalid JSON
- 9e4181e test(ui): cover responsive layouts, accessibility, retry and stale requests

After 9e4181e test(ui): cover responsive layouts, accessibility, retry and stale requests · C3 · Local demo ready on port 8040. All 11 Python and 8 Chrome tests passed. Setup links verified. No external release.

## Publication validation · 17 December 2026

The 14 prototype commits through 254f17acbc43a5ff7758fa9a88d3cec487ac8f58 were tested before the documentation and ignore-rule checkpoint. A fresh single-branch clone from the local repository in .lab/publish-check used Python 3.12, uv copy mode, npm ci with lifecycle scripts disabled and previously cached packages. The original organizer ZIP was provisioned separately. All eight files passed SHA-256 verification. This verifies a fresh install with warm dependency caches. No public dataset or local environment was added to Git.

- Working checkout and isolated clone each passed all 11 Python tests. Ruff passed. Official check-only confirmed 1,200 keys across 150 incoming launches. The tests compare 750 SKU-policy combinations to purchase.recommend and verify six-way conservation.
- The running application at 127.0.0.1:8040 returned HTTP 200. The X3-3cc3f4f1d3 workspace returned 150 products, eight weeks and 123 scenario totals. The 3:1 buy and six-region sum both returned 3,759 for SKU-0LNJNANY.
- Fresh clone passed ESLint, TypeScript, production build and all 8 Playwright tests in Chrome (54.2 s). The server started on port 8042. Layout checks covered 11 views at four widths and desktop axe scans. Both clone and primary tests left no tracked application edits. Nonblocking warnings remain for Starlette TestClient with httpx and Lucide client directives during bundling.
- No common credential-pattern matches in the UI history. No changes to data, research, evaluator or submission. Local environment variants and Ruff caches are ignored. Branch-specific clone instructions are in README.md.


## Phase 1 QA Remediation · 17 December 2026

- **Baseline sweep:** 11/11 Python tests, `ruff`, `evaluate.py --check-only`, `eslint`, `tsc + vite build`, 8/8 Playwright tests, `npm audit` (0 vulnerabilities), and 5-viewport + 200% zoom Playwright audit (`.lab/baseline/audit_report.json`).
- **QA-DATA-001 & QA-SEC-001 fixes:** Explicit UTF-8 reads, zero-demand `fill_rate` guard, Gower `"?"` missing attribute separation, root-resolved history path, `GZipMiddleware` + security headers, calendar event context, and CSV `csvCell` formula neutralization.
- **Verification after edits:** `pytest tests -q` (12 passed in 7.36s), `ruff check` (0 errors), `evaluate.py --check-only` (Format OK, 1,200 keys), `eslint` (0 errors), `tsc + vite build` (built), and direct `csvCell` verification (8/8 cases passed).


## Phase 2 Buyer UX & Visual Refinement · 17 December 2026

- **Implemented:** Unified Product Decision Workspace (`ProductPage.tsx`, `RangeScale.tsx`, parallel plan+detail fetch, searchable Product Switcher), deterministic forecast & purchase reasoning (`reasoning.ts`), preserved last valid state during cost edits + isolated SKU overrides (`Planner.tsx`), buyer-first Overview & Catalogue (`Overview.tsx`, `Catalogue.tsx`), dead `SR` avatar removal & arrow-key search (`main.tsx`), clean driver/comparable labels (`Evidence.tsx`), human-readable Intake labels & structured validation table (`Intake.tsx`), accessible `<ScrollRegion>` & touch target sizing + single-scrollbar sidebar rhythm (`shared.tsx`, `theme.css`).
- **Verification:** `eslint` (0 errors), `tsc --noEmit && vite build` (built in 3.74s), `playwright test` (8/8 passed in 54.1s — including 55 viewport-route checks at 1440, 1280, 1024, 768, 390; 0 horizontal overflow; 0 desktop sidebar scrollbars; 0 WCAG 2.1 AA axe violations at both `1440` and `390`).


## Phase 3 Final Verification · 17 December 2026

- **Backend & Evaluator (post-`0b24857`):** `pytest tests -q` (12 passed in 7.36s), `ruff check` (0 errors), `evaluate.py --submission data/demo/inner_blend_incoming.csv --check-only` (Format OK: 1,200 rows, 150 SKUs).
- **Frontend & Browser (post-`0b24857`):** `eslint src` (0 errors), `tsc --noEmit && vite build` (2.35s), `playwright test` (8/8 passed in 59.6s across `1440`, `1280`, `1024`, `768`, `390` viewports; 0 horizontal overflow; 0 desktop sidebar scrollbars; 0 WCAG 2.1 AA axe violations at `1440` and `390`).
- **Live Server (`http://127.0.0.1:8040`):** Warm `/api/workspace` GZip response `29,713 bytes` in `49.5 ms` (down from `101,736 bytes` / `205.8 ms`); timed E2E buyer walkthrough `5,808 ms` with `0` console errors; 200% zoom (`720x450`) `0` overflow; live browser subagent verification completed (`BROWSER_HOST_FACTS`: `visited_origins: http://127.0.0.1:8040`, `blocked_origins: none`).


## Multi-Skill UI Craft Refinement · 18 December 2026

- **Skills installed locally (`.md`/`.txt` only, script hooks excluded):** `impeccable`, `frontend-design`, `taste-skill`, `ui-ux-pro-max`, `web-design-guidelines` under `C:\Users\DELL\.agents\skills\`.
- **Refinements verified after final UI build (`theme.css` + React views):** Hairline-divided 4-column `.kpiStrip`, compact `.guideStrip`, scannable `.attrBar`, scoped underline `.tabNav` (wrapping cleanly at `390px`), flat hairline `.reasonSplit`/`.driverSplit` (zero nested card-in-card), `RangeScale` percentile tick marks, `.planSummaryBar` inside `Cost assumptions`, arrow-suffix cleanup on internal controls, and `>=44px` mobile/coarse pointer touch targets.
- **Verification (post-final UI edits):**
  - `npm.cmd --prefix ui run lint` (`eslint src`): 0 errors.
  - `npm.cmd --prefix ui run build` (`tsc --noEmit && vite build`): succeeded in 4.56s.
  - `npm.cmd --prefix ui test` (`playwright test`): 8/8 passed (1.9m) across 5 viewports (`1440`, `1280`, `1024`, `768`, `390`), 0 horizontal overflow, 0 desktop sidebar scrollbars, 0 WCAG 2.1 A/AA axe violations at `1440` and `390`.
  - Backend & format checks (`pytest tests -q`: 12/12 in 17.16s; `ruff check`: 0 errors; `evaluate.py --check-only`: Format OK, 1,200 rows, 150 SKUs) passed with zero Python code changes since.
  - Screenshot inspection confirmed clean above-the-fold `Priority review` row on `1440-overview.png`, clean top-right actions + underline tabs on `1440-product-SKU-0LNJNANY.png`, and complete 4-tab wrapping without truncation on `390-product-SKU-0LNJNANY.png`.
