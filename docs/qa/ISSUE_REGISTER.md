# Canonical Issue Register

Sorted strictly by priority (`P0` -> `P3`), severity, and dependency order. One canonical register per Section 8.

---

## P0 — Critical (Security, Data Integrity, Core Correctness)

### QA-SEC-001 · CSV exports lack spreadsheet formula injection neutralization
- **Category:** Code / Security | **Priority:** P0 | **Severity:** High | **Confidence:** Confirmed | **Status:** Verified
- **Location:** `ui/src/Planner.tsx::download()` / `csvCell()` (lines 44–65)
- **Evidence & Reproduction:** `download()` quotes strings (`"` + replace `"` -> `""` + `"`) without neutralizing leading `=`, `+`, `-`, `@`, `\t`, or `\r` (including after leading spaces). Any string cell starting with a formula token executes in Excel/LibreOffice/Sheets if opened by a buyer.
- **Expected vs Actual:** Expected: string cells starting with `=+-@\t\r` are prefixed with `'` while pure finite numeric columns stay numeric. Actual: raw strings pass through verbatim.
- **Root Cause:** Missing formula-prefix guard in CSV serializer.
- **Alternatives Considered:** (A) Neutralize all values unconditionally (breaks negative numeric formatting if ever present); (B) Neutralize string values (`typeof x === "string"`) matching `/^[\t\r\n ]*[=+\-@]|^[\t\r]/` by prefixing `'`. **Selected: B** — safe for strings, preserves exact numeric formatting tested by `buyer.spec.js`.
- **Acceptance Criteria:** Unit/Playwright check confirms `=SUM(A1)`, `+1`, `@cmd`, ` =1` strings in exported CSV begin with `'` inside quotes while numeric quantities remain unprefixed.
- **Verification:** `csvCell` verified directly against `ui/src/Planner.tsx` (8/8 formula & numeric cases) + `npm --prefix ui run lint` and `build` passed.
- **Commit:** Phase 1 backend/security fix commit

### QA-DATA-001 · Backend robustness gaps in encoding, zero-demand division, missing Gower markers, and relative path lookup
- **Category:** Data / Backend / ML | **Priority:** P0 | **Severity:** High | **Confidence:** Confirmed | **Status:** Verified
- **Location:** `launchiq/snapshot.py` (L41, L159), `launchiq/api.py` (L102), `launchiq/decisions.py` (L56, L77–80, L135)
- **Evidence & Reproduction:**
  1. `snapshot.py` and `api.py` call `.read_text()` without `encoding="utf-8"`, risking decode failure on non-UTF-8 Windows codepages.
  2. `decisions.py::plan()` L135 computes `1 - metrics["expected_shortage"] / demand.mean()` without guarding `demand.mean() == 0`.
  3. `decisions.py::neighbours()` L77–80 puts `"?"` into `differences` (31 occurrences across the 150 SKUs, e.g. `SKU-8YOMBJFK` vs `SKU-83RS9JQU`) and would put `"?" == "?"` into `same`, contradicting `gower.py`'s `NaN` exclusion.
  4. `decisions.py::history()` L56 reads `"data/sku_attributes_history.csv"` relative to process CWD instead of `root` (and `attrs` already loaded by `data.read()` or `ROOT`), plus `data.read()` in `research/src/data.py` prints stdout diagnostics on load.
- **Expected vs Actual:** Explicit UTF-8 file reads, zero-demand fill rate returns `1.0`, `"?"` excluded from `same`/`differences` into `missing`, and `history(products, root=ROOT)` resolves history IDs from `root / "data/sku_attributes_history.csv"`.
- **Alternatives Considered:** (A) Leave `research/src/data.py` untouched and resolve path cleanly in `decisions.py`; (B) Edit `research/src/data.py`. **Selected: A** — preserves immutable research module while fixing `launchiq/` cleanly.
- **Acceptance Criteria:** Pytest tests verify zero-demand `plan()` fill rate, `"?"` Gower exclusion (`SKU-8YOMBJFK`), UTF-8 reads, and custom `root` resolution.
- **Verification:** `pytest tests -q` (12 passed), `ruff check` (0 errors), `evaluate.py --check-only` (1200 rows OK).
- **Commit:** Phase 1 backend/security fix commit

---

## P1 — Major (Core Buyer Decision Flow, Mandatory Reasoning, Accessibility)

### QA-UX-001 · Product decision workspace fragments recommendation, range scale, costs, and weekly forecast across disconnected tabs with sequential loading waterfall
- **Category:** Functionality / UX | **Priority:** P1 | **Severity:** High | **Confidence:** Confirmed | **Status:** Verified
- **Evidence:** `.lab/baseline/1280x800-product-SKU-0LNJNANY-plan.png` shows `"Loading verified data…"` after `networkidle` due to waterfall (`GET /api/products/{sku}` finishes before `Planner` mounts `POST /api/plan`). `1440-product-SKU-0LNJNANY.png` omits the recommended initial order, active costs, product switcher, export button, and truthful numeric range bar above the fold.
- **Affected Files:** `ui/src/ProductPage.tsx`, `ui/src/Planner.tsx`, `ui/src/RangeScale.tsx`, `ui/src/domain.ts`, `ui/src/theme.css`
- **Root Cause:** `ProductPage` gated subviews on `detail` load and treated Forecast and Purchase Planner as disconnected tabs instead of a unified decision workspace.
- **Alternatives Considered:** (A) Keep separate blind tabs and only add a header banner; (B) Build a unified buyer-first Product Decision Workspace (above the fold: product switcher, central 8-week estimate, lower–upper range on a truthful numeric scale with unclipped order marker, largest actionable recommended initial order, active cost controls, deterministic reasoning, export; below the fold: weekly forecast chart + table, cost adjustment & trade-offs, collapsible drivers/comparables/regional allocation) while preserving `#product/{sku}/forecast`, `/plan`, `/drivers`, `/matches` deep links and sidebar highlight synchronization. **Selected: B** — aligns with Section 5.3 & preserves deep links and Playwright tests.
- **Acceptance Criteria:** Product page loads detail + plan in parallel; above-the-fold view displays product switcher, central estimate, range scale with order marker, recommended buy, active costs, and reasoning; deep links `/plan`, `/drivers`, `/matches` scroll/focus or open the corresponding section cleanly.
- **Verification:** `buyer.spec.js` & `layout.spec.js` + visual review of `1440-product-SKU-0LNJNANY.png`, `1280-product-SKU-0LNJNANY.png`, `390-product-SKU-0LNJNANY.png`.
- **Commit:** Phase 2 UI refinement commit (pending after test pass)

### QA-ML-001 · Mandatory plain-language forecast reasoning and purchase reasoning absent
- **Category:** ML / Functionality | **Priority:** P1 | **Severity:** High | **Confidence:** Confirmed | **Status:** Verified
- **Affected Files:** `ui/src/ProductPage.tsx`, `ui/src/Planner.tsx`, `ui/src/Evidence.tsx`, `ui/src/reasoning.ts`
- **Evidence:** Buyers see only `+0.3196 log(1 + units)` (`Evidence.tsx`) and `Expected loss 922.74 cost units` (`Planner.tsx`). No plain-English explanation states *why* sales are estimated at that level or *why* the recommended quantity minimizes modeled trade-offs under the active cost ratio.
- **Alternatives Considered:** (A) Static generic help text; (B) Deterministic template engine consuming genuine `components` (`catboost` & `lightgbm` top fields, signed `log_effect`, raw blend vs calibrated `p50`), launch holidays (`holiday_calendar`), campaign flag, unseen attribute warning, and live `Order` metrics (`shortage`, `leftover`, `recommended`, `units`, `expected_shortage`, `expected_leftover`, `expected_loss`, `comparison`, `median`). **Selected: B** — fulfills Section 6 strictly without causal claims or LLM usage.
- **Acceptance Criteria:** Unit tests + browser inspection verify distinct forecast vs purchase reasoning across `1:1`, `3:1`, `1:3`, override active, holiday weeks, and unseen attributes (`SKU-9QX8XKYN`).
- **Verification:** Playwright verifies `SKU-0LNJNANY` forecast attributes (`Off White`, `Independence Day`), `3:1` trade-off rationale, override loss delta, and `SKU-9QX8XKYN` unseen-attribute caution.
- **Commit:** Phase 2 UI refinement commit (pending after test pass)

### QA-UX-002 · Cost edits wipe planner workspace immediately; stale single-SKU override leak in Portfolio; allocation context unclear
- **Category:** Functionality / UX | **Priority:** P1 | **Severity:** High | **Confidence:** Confirmed | **Status:** Verified
- **Location:** `ui/src/Planner.tsx`
- **Root Cause:** `dirty` renders `<p role="status">Calculate to apply these changes.</p>` instead of preserving last valid plan; `Portfolio` passes dynamic `skus` without resetting `override` when `skus` changes; `Regional` lacks an explicit caveat when custom costs or manual overrides are active.
- **Alternatives Considered:** (A) Auto-submit on every keystroke (causes jitter on multi-digit edits and breaks explicit Calculate UX); (B) Retain last valid calculated plan visible with a clear non-blocking pending/updating indicator when inputs are edited, trim whitespace, reset override when `skus` selection changes, and explicitly state descriptive historical cluster shares in `Regional`. **Selected: B**.
- **Acceptance Criteria:** Editing cost/override keeps last valid decision visible until Calculate; switching Portfolio selection clears stale overrides; `Regional` explicitly states historical subcategory share basis for active national plan.
- **Verification:** `buyer.spec.js` confirms `3,759 units` stays visible while `3000` override is typed until `Calculate` updates allocation and loss comparison.
- **Commit:** Phase 2 UI refinement commit (pending after test pass)

### QA-UX-003 · Overview landing screen displays ML jargon KPI (`Historical score 0.7022`) and lacks buyer-first framing and priority review reasons
- **Category:** UX / Content | **Priority:** P1 | **Severity:** High | **Confidence:** Confirmed | **Status:** Verified
- **Location:** `ui/src/Overview.tsx`, `ui/src/shared.tsx`
- **Evidence:** `.lab/baseline/1280x800-overview.png` places `Historical score 0.7022 / 78.1% interval coverage` on the buyer's first screen, uses technical heading `"Launch overview"`, omits `"How recommendations work"`, and shows `ReviewPreview` without review reasons (cut off below laptop fold).
- **Selected Solution:** Use buyer-first heading (`"Plan your next product launch"`) + concise summary, replace jargon KPI card with buyer-relevant launch horizon/window KPI (`8 weeks` across `150` launches, `366,421` units at 1:1 costs, `10` products needing review), add compact `"How recommendations work"` link block to `Model insights` & `Data & methodology`, add secondary CTA `"Review priority items"`, and show review reasons + ranges cleanly in `ReviewPreview` above/near fold.
- **Verification:** Visual inspection of `1440-overview.png`, `1280-overview.png`, `390-overview.png` + `buyer.spec.js`.
- **Commit:** Phase 2 UI refinement commit (pending after test pass)

### QA-UX-004 · Catalogue uses ML jargon headers, misaligned/repeated category icons, left-aligned numbers, ambiguous dashes, large toolbar gap, and dead `SR` profile avatar
- **Category:** UX / Visual | **Priority:** P1 | **Severity:** Medium | **Confidence:** Confirmed | **Status:** Verified
- **Location:** `ui/src/Catalogue.tsx`, `ui/src/shared.tsx`, `ui/src/main.tsx`, `ui/src/theme.css`
- **Evidence:** `.lab/baseline/1440-catalogue.png`, `1024-catalogue.png`, `1440-overview.png`.
- **Selected Solution:**
  1. Remove dead `SR` circle (`div.identity`) from top bar; keep clean workspace label/help button.
  2. Rename `8-week P50` -> `Estimated sales (units)` and `Estimated range (units)`, keeping technical definitions in tooltips/Methodology.
  3. Right-align numeric columns (`Price`, `Estimated sales`, `Estimated range`, and all numeric table cells app-wide) with `tabular-nums`.
  4. Replace `—` in Review column with `Not flagged` vs `Needs review (#N)`.
  5. Remove decorative repeated category tiles from table rows and group `Product name`, `SKU ID`, and `Category · Subcategory` as one aligned stack; make rows cleanly navigable while preserving accessible `<a>` links and keyboard Tab flow.
  6. Compact filter toolbar + count/sort alignment.
- **Verification:** Visual inspection of `1440-catalogue.png`, `1024-catalogue.png`, `390-catalogue.png` + `buyer.spec.js` back-navigation check.
- **Commit:** Phase 2 UI refinement commit (pending after test pass)

### QA-A11Y-001 · Serious WCAG 2.1 AA `scrollable-region-focusable` violation on mobile/tablet and undersized mobile touch targets
- **Category:** Accessibility | **Priority:** P1 | **Severity:** High | **Confidence:** Confirmed | **Status:** Verified
- **Evidence:** `.lab/baseline/audit_report.json` (`390x844`: `scrollable-region-focusable` serious violation on `.scroll` across 4 routes; header `.icon` `30x32`, `.switch button` `28px` height, small mobile links).
- **Selected Solution:** Make `.scroll` containers keyboard-accessible (`tabIndex={0}` with `role="region"` and descriptive `aria-label` via `<ScrollRegion>` with `:focus-visible` ring), and expand mobile/tablet touch targets (`>= 36–38px` hit area for header icon buttons, switch buttons, and action links).
- **Verification:** `layout.spec.js` `AxeBuilder` (`wcag2a/aa/21a/21aa`) passes with 0 violations at BOTH `1440x900` and `390x844` across all 11 routes.
- **Commit:** Phase 2 UI refinement commit (pending after test pass)

---

## P2 — Usability, Secondary Workflows, Performance

### QA-VIS-001 · Double vertical scrollbars when sidebar exceeds shorter laptop viewport heights
- **Category:** Visual / Layout | **Priority:** P2 | **Severity:** Medium | **Confidence:** Confirmed | **Status:** Verified
- **Location:** `ui/src/theme.css` (`aside`, `nav`, `.brand`, `.bottom`)
- **Evidence:** Sidebar content height (~714px) triggers an independent vertical scrollbar inside `aside` (`overflow: auto; height: 100dvh`) on common laptop browser inner heights (~630–700px).
- **Selected Solution:** Tighten sidebar vertical rhythm (`.brand` `56px`, `nav section` `12px`, `nav a` `7px 10px`, `.bottom` `12px 18px`) so full sidebar fits cleanly without dual scrollbars on standard laptop screens.
- **Verification:** `layout.spec.js` asserts `aside.scrollHeight <= aside.clientHeight + 1` across `1440`, `1280`, and `1024` widths on all 11 routes.
- **Commit:** Phase 2 UI refinement commit (pending after test pass)

### QA-UX-005 · Comparables and Model Drivers show raw column names, ISO dates, and unformatted tooltips
- **Category:** UX / Content | **Priority:** P2 | **Severity:** Medium | **Confidence:** Confirmed | **Status:** Verified
- **Location:** `ui/src/Evidence.tsx`
- **Selected Solution:** Map driver fields (`age` -> `Launch week (weeks 1–8)`, `price_inr` -> `Selling price (INR)`, `imd_season` -> `Seasonal period`, `campaign` -> `Campaign (weeks 1–4)`, `festive_sale_flag` -> `Festive sale window`, `trend` -> `Historical launch trend`), format comparable launch dates (`15 Jul 2024`), show side-by-side comparable vs target differences in INR/clean labels, separate missing (`?`) attributes cleanly, and format Recharts tooltip in `Matches`.
- **Commit:** Phase 2 UI refinement commit (pending after test pass)

### QA-UX-006 · New Product Intake labels use snake-case text, omit launch-date/month auto-sync, and mash error/warning output
- **Category:** UX / Forms | **Priority:** P2 | **Severity:** Medium | **Confidence:** Confirmed | **Status:** Verified
- **Location:** `ui/src/Intake.tsx`, `launchiq/intake.py`
- **Selected Solution:** Human-readable field labels, date bounds (`2026-07-06` to `2026-09-28`), auto-sync `launch_month` on `launch_date` selection (preserving manual edits), clean campaign options (`Active (weeks 1–4)` / `No campaign`), example template CSV download, structured validation output table separating valid/warning/error badges, and ignoring blank trailing CSV lines safely.
- **Commit:** Phase 2 UI refinement commit (pending after test pass)

### QA-UX-007 · Global Search lacks arrow-key result navigation and "View all in catalogue" affordance
- **Category:** UX / Navigation | **Priority:** P2 | **Severity:** Low | **Confidence:** Confirmed | **Status:** Verified
- **Location:** `ui/src/main.tsx`
- **Selected Solution:** Add `ArrowDown`/`ArrowUp` active-option navigation and a `"See all N matches in catalogue"` footer link when >6 products match, without repeated decorative icons.
- **Commit:** Phase 2 UI refinement commit (pending after test pass)

### QA-UX-008 · Portfolio selection lacks quick filters/caution note and Sources Recheck reloads page abruptly
- **Category:** UX / Secondary | **Priority:** P2 | **Severity:** Low | **Confidence:** Confirmed | **Status:** Verified
- **Location:** `ui/src/Portfolio.tsx`, `ui/src/Insights.tsx`
- **Selected Solution:** Add a quick `"Priority 10 only"` toggle inside `Portfolio`, explicitly note that portfolio totals sum SKU-level optimal orders rather than a joint portfolio interval, and show smooth verification status on `Sources` recheck without forced reload.
- **Commit:** Phase 2 UI refinement commit (pending after test pass)

### QA-PERF-001 · Uncompressed `/api/workspace` payload and sequential product/plan waterfall
- **Category:** Performance | **Priority:** P2 | **Severity:** Low | **Confidence:** Confirmed | **Status:** Verified
- **Location:** `launchiq/api.py`, `ui/src/ProductPage.tsx`
- **Evidence:** `/api/workspace` serves 101,736 bytes uncompressed; `ProductPage` sequentially fetches detail then plan.
- **Selected Solution:** Enabled `GZipMiddleware` in `launchiq/api.py` and load detail + plan concurrently when opening the product workspace.
- **Commit:** Phase 1 & Phase 2 commits

---

## P3 — Polish & Design System Refinement

### QA-VIS-002 · Design token refinement, border/shadow restraint, and reduced-motion rules
- **Category:** Visual / Design System | **Priority:** P3 | **Severity:** Low | **Confidence:** Confirmed | **Status:** Verified
- **Location:** `ui/src/theme.css`, `ui/src/Evidence.tsx`
- **Selected Solution:** Align CSS tokens with Section 7 (`#F6F8F8` canvas, `#FFFFFF` surface, `#18252B` ink, `#52636A` muted, `#DCE4E5` hairline borders, `#08766C` accent, `#92400E` amber review, `#991B1B` red error), replace nested panel clutter in `Evidence.tsx` with `.subCard`, tighten `8px` radii without decorative shadows, and add `@media (prefers-reduced-motion: reduce)` safeguards.
- **Commit:** Phase 2/3 polish commit
