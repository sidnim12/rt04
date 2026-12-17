# LaunchIQ / Zenith RT-04 — Final QA & UI Refinement Report

**Date:** 17 December 2026  
**Branch:** `amaan/ui-from-testing` (local commits ahead of `origin/amaan/ui-from-testing`, unpushed)  
**Active Verified Snapshot:** `X3-3cc3f4f1d3` (`58aa223686786f70393896c5878598f0a7b3046d`, V2-P01-003 candidate replay)  
**Local Hosting URL:** `http://127.0.0.1:8040/`

---

## 1. Executive Summary

LaunchIQ has been audited end-to-end and refined across all three planned phases (code/data/security integrity, buyer-first decision UX and deterministic reasoning, and full regression/accessibility verification) while preserving the verified Python optimization engine (`purchase.recommend`), existing routes, and immutable research/submission outputs.

### Key Outcomes
- **P0/P1 Correctness & Security Fixed:** CSV exports now neutralize spreadsheet formula injection (`csvCell`); backend snapshot/audit file reads explicitly enforce UTF-8; zero-demand `fill_rate` division is guarded; Gower missing `"?"` attributes are excluded into `missing` instead of distorting differences/matches; GZip compression and security headers (`X-Content-Type-Options`, `Referrer-Policy`) are active; `/api/plan` exposes `recommended_loss`, `recommended_shortage`, and `recommended_leftover` for exact override deltas.
- **Buyer-First Decision Workspace:** Above the fold on `#product/{sku}`, buyers immediately see the **Recommended initial order**, **Central 8-week sales estimate**, **Estimated sales range**, a **Truthful numeric `<RangeScale>`** with unclipped order marker, inline `1:1`/`3:1`/`1:3` cost switches, a **Searchable Product Switcher**, CSV export, and two separate deterministic plain-language explanations (*Why this sales estimate* and *Why this order quantity*). Sequential `detail -> plan` waterfalls were eliminated, and cost/override edits keep the last valid plan visible until `Calculate` is pressed.
- **Buyer-First Overview & Catalogue:** Removed `Historical score 0.7022` from the landing KPI grid and removed the fake `SR` user-avatar circle from the header. Added plain-language framing, `"How recommendations work"` links, and review reasons. Cleaned Catalogue headers (`Estimated sales (units)`, `Estimated range (units)`, `Review status` with `Not flagged`), removed repeated category icon tiles in tables, right-aligned numeric columns with `tabular-nums`, and eliminated the filter-to-sort vertical gap.
- **Accessibility & Responsive Polish:** Eliminated the serious WCAG 2.1 AA `scrollable-region-focusable` violation on mobile/tablet via `<ScrollRegion>`, tightened sidebar vertical rhythm (`~538px` height) to eliminate dual vertical scrollbars on laptop viewports, and verified 0 horizontal overflow across `1440x900`, `1280x800`, `1024x768`, `768x900`, `390x844`, and `720x450` (200% zoom).

---

## 2. Issue Counts by Priority and Status

All 15 confirmed issues tracked in [ISSUE_REGISTER.md](ISSUE_REGISTER.md) are **Verified** (`0` unresolved P0/P1/P2/P3 defects):

| Priority | Count | Verified | Issue IDs |
| --- | ---: | ---: | --- |
| P0 (Critical) | 2 | 2 | `QA-SEC-001`, `QA-DATA-001` |
| P1 (Major) | 6 | 6 | `QA-UX-001`, `QA-ML-001`, `QA-UX-002`, `QA-UX-003`, `QA-UX-004`, `QA-A11Y-001` |
| P2 (Usability / Perf) | 6 | 6 | `QA-VIS-001`, `QA-UX-005`, `QA-UX-006`, `QA-UX-007`, `QA-UX-008`, `QA-PERF-001` |
| P3 (Polish) | 1 | 1 | `QA-VIS-002` |
| **Total** | **15** | **15** | All resolved and verified on `amaan/ui-from-testing` |

---

## 3. Changes Retained, Refined, or Removed

- **Retained:** Sidebar layout (`Workspace`, `Planning`, `Intelligence`), all existing deep-link hash routes, `purchase.recommend` canonical optimization, `research.src.decisions.allocate` conserved 6-cluster split, weighted Gower `k=12` comparables, 10-product width-ranked Risk review queue with localStorage notes, audited historical score comparison (`Model insights`), SHA-256 provenance verification (`Data & methodology`), and honest attribute-screening-only mode for `New product` (`B5` arbitrary inference blocked pending fitted pipeline package).
- **Refined:** Unified Product Decision Workspace (`ProductPage.tsx`, `Planner.tsx`, `RangeScale.tsx`, `reasoning.ts`), Overview buyer KPIs and priority preview (`Overview.tsx`, `shared.tsx`), Catalogue toolbar/columns/alignment (`Catalogue.tsx`), Driver & Comparable translations (`Evidence.tsx`), Intake labels/month sync/structured validation table (`Intake.tsx`), Portfolio quick priority filter & joint-interval caveat (`Portfolio.tsx`), keyboard arrow-key search (`main.tsx`), and CSS tokens/single-scrollbar sidebar (`theme.css`).
- **Removed:** Fake `SR` header avatar circle, `Historical score` card on Overview landing screen, repeated decorative category tiles inside table rows, `—` ambiguous review dashes, and blank-screen wipe while editing Planner inputs.

---

## 4. Verification Results and Measured Evidence

### Final Suite Run (Post-Final Code/Test Edit)

| Check | Command | Exit Code | Result |
| --- | --- | ---: | --- |
| Python unit & API contract tests | `.\.venv\Scripts\python.exe -m pytest tests -q` | 0 | **12 passed** in 7.36s (includes `test_purchase.py` + `test_launchiq.py`) |
| Python lint | `.\.venv\Scripts\ruff.exe check launchiq tests/test_launchiq.py` | 0 | All checks passed (0 errors) |
| Official submission format check | `.\.venv\Scripts\python.exe evaluate.py --submission data/demo/inner_blend_incoming.csv --check-only` | 0 | Format OK: 1,200 rows, 150 SKUs |
| TypeScript & ESLint | `npm.cmd --prefix ui run lint` | 0 | 0 errors, 0 warnings |
| Production bundle | `npm.cmd --prefix ui run build` | 0 | `tsc --noEmit` + Vite build in 2.35s (`dist/assets/index-*.js` 77.29 kB / 23.47 kB gzip) |
| Playwright E2E, Responsive & Axe | `npm.cmd --prefix ui test` | 0 | **8 passed** in 59.6s (55 viewport-route checks, desktop `1440` + mobile `390` WCAG 2.1 AA axe scans: 0 violations) |
| Dependency security audit | `npm.cmd --prefix ui audit --json` | 0 | 0 vulnerabilities across 185 packages |

### Numerical Parity & Invariants
- Across all **150 SKUs** (`test_decisions`, `test_contract`, `test_totals_and_review`, and exhaustive Python sweep): joint scenario quantiles (`low`, `median`, `high`) match `data/demo/scenario_totals.csv`; `purchase.recommend` matches `/api/plan` across `1:1`, `3:1`, `1:3`, `2:1`, `5:1`, extreme cost ratios, and `SKU-0LNJNANY` (`2,739` at `1:1`, `3,759` at `3:1`, `2,079` at `1:3`); 6-cluster allocation sums exactly for all 150 SKUs at `0`, `1`, `5`, `1:1`, `3:1`, and `1:3`; 12 Gower matches per SKU satisfy `launch <= 2026-05-11` with zero self-matches and `"?"` separated into `missing`.

### Measured Performance & Timed Walkthrough (`http://127.0.0.1:8040`)
- **`/api/workspace` payload (GZip):** Reduced from **101,736 bytes** (205.8 ms baseline) to **29,713 bytes** (**49.5 ms** warm response, `-70.8%` size).
- **End-to-end timed Playwright walkthrough** (`.lab/phase3_report.json`): **5,808 ms** total across Overview (`1,358 ms`) -> `Ctrl+K` product search (`434 ms`) -> inline `3:1` cost update (`121 ms`) -> Purchase planner explanation & CSV export (`2,215 ms`, 304-byte CSV) -> Drivers, Comparables, Risk review, Portfolio, and Model insights (`588 ms`); `0` console errors.
- **200% Zoom (`720x450` CSS viewport):** `0` horizontal overflow across Overview, Catalogue, Product Forecast, and Purchase Planner.
- **Live Browser Subagent Check (`http://127.0.0.1:8040`):** Verified Overview, Catalogue, `SKU-0LNJNANY` (`2,739` -> `3,759` on `3:1`), Risk review, and Model insights (`final_step_14.png`) with `0` console errors (`BROWSER_HOST_FACTS` confirmed `visited_origins: http://127.0.0.1:8040`, `blocked_origins: none`).

### Before vs After Screenshots (`.lab/`)
- **Baseline:** `.lab/baseline/{1440x900,1280x800,390x844}-*.png`
- **Final:** `.lab/{1440,1280,1024,768,390}-*.png`, `.lab/overview.png`, `.lab/forecast.png`, plus `browser_evidence/.../final_step_14.png`.

---

## 5. Benchmark, Tools Used, and Source Provenance

- **Design Benchmark & Tools (`docs/ui/SKILLS.md`):** Consulted public Shopify inventory analytics/reports, Inventory Planner 101, Sage Inventory Planner developer docs, Linear, and Stripe Dashboard. Applied `pbakaus/impeccable` (Apache-2.0) anti-AI-slop critique principles and built-in `vercel-labs/web-interface-guidelines` rules. Evaluated `RedTomatoes` and rejected it as unverified. Used local locked libraries (`Inter Variable`, `Recharts`, `Lucide`, `Playwright`, `@axe-core/playwright`, `FastAPI`, `Pydantic`).
- **Source & Snapshot Provenance:** Snapshot `X3-3cc3f4f1d3` verifies 8 organizer pack hashes (`research/outputs/inputs.sha256`), 3 tracked V2-P01-003 candidate CSVs (`inner_blend_incoming.csv`, `inner_blend_drivers.csv`, `scenario_totals.csv`), `inner_blend_review.csv`, `inner_blend_metrics.csv`, and 30 `launchiq/audit.json` score audit rows from `582ef8e`.

---

## 6. Commit History on `amaan/ui-from-testing`

1. `905b7c5` — `docs(qa): record baseline audit, requirements matrix, benchmark, and issue register`
2. `12439f8` — `fix(qa): harden backend data/Gower integrity, gzip, and CSV formula safety`
3. `05fbdd0` — `feat(ui): implement buyer-first decision workspace, deterministic reasoning, range scale, and a11y fixes`
4. `0b24857` — `feat(api): expose recommended baseline loss metrics for override explanations`
5. *(Final checkpoint commit follows immediately upon persisting this report.)*

---

## 7. Startup, Demo Walkthrough & Remaining Blockers

- **Local Startup Command:**
  ```powershell
  .\.venv\Scripts\python.exe -m uvicorn launchiq.api:app --host 127.0.0.1 --port 8040
  ```
- **Local URL:** `http://127.0.0.1:8040/` (currently running locally as daemon).
- **Demo Walkthrough:** See [docs/ui/DEMO_GUIDE.md](../ui/DEMO_GUIDE.md) — covers Overview -> `Ctrl+K` `SKU-0LNJNANY` -> range & `1:1`/`3:1` order + plain-language reasoning -> Purchase planner override & CSV export -> Model drivers -> Comparables -> Risk review -> Portfolio & Model insights.
- **Known Blockers / Scope Boundaries (Non-UI Release Gates):**
  1. **Arbitrary new-SKU inference (`B5`):** Requires a versioned, fitted model + preprocessing + calibration package from the model owner; `New product` remains honest schema validation only.
  2. **Organizer Rule 12 & Final Model Selection:** Tracked `submission/R4_predictions.csv` uses the scientific incumbent while LaunchIQ runs the verified CatBoost/LightGBM `V2-P01-003` candidate; release packaging (`teamID_R4.zip`) and model selection remain pending team/organizer confirmation.
  3. **Remote Push:** Local commits only on `amaan/ui-from-testing`; not pushed to `origin` without separate authorization.
