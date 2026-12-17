# Architecture, UX, and Remediation Decisions

## Prior Prototype Decisions (Preserved)
- Single loopback FastAPI process serving static Vite output and same-origin JSON (`no database/auth`).
- Hash navigation (`#overview`, `#catalogue`, `#product/{sku}/...`, `#portfolio`, `#review`, `#input`, `#insights`, `#sources`) for offline deep links.
- All ML and optimization stays in Python (`purchase.recommend`, `research.src.decisions.allocate`, `research.src.gower`); no duplicate JS math.
- Arbitrary new-SKU inference remains disabled (`B5`) until an approved fitted model + calibration pipeline package is supplied.

## Refinement Decisions (17 December 2026)

1. **Unified Buyer Decision Workspace (`QA-UX-001`):**
   - *Alternatives:* (A) Keep Forecast and Purchase Planner strictly isolated behind separate tabs; (B) Surface recommended order, central estimate, truthful range bar, quick cost presets (`1:1`, `3:1`, `1:3`), deterministic reasoning, and export above the fold on `#product/{sku}` while fetching `detail` and `plan` in parallel and retaining `/plan`, `/drivers`, `/matches` deep links.
   - *Chosen:* **B** — eliminates sequential API waterfall and lets buyers see forecast + order + reasoning on the primary screen without tab hopping.

2. **Deterministic Template Reasoning (`QA-ML-001`):**
   - *Alternatives:* (A) Generic explanatory prose; (B) Pure deterministic synthesis (`ui/src/reasoning.ts`) directly citing actual top component fields, calibration shift (`before_calibration` vs `p50`), launch calendar holidays/retail windows, unseen material/colour flag, active cost ratio, and override loss delta.
   - *Chosen:* **B** — 100% grounded in verified snapshot artifacts, zero causal exaggeration, zero external LLM dependency.

3. **Non-`<select>` Searchable Product Switcher (`QA-UX-001`):**
   - *Rationale:* A popover button + filterable listbox scales cleanly to 150 SKUs and avoids polluting native `<select>` DOM queries on `Comparables`.

4. **Preserve Last Valid Plan While Editing Costs (`QA-UX-002`):**
   - *Alternatives:* (A) Clear workspace immediately on input change; (B) Auto-fire requests on every keystroke; (C) Keep last valid calculated order/charts visible with a non-blocking `"Inputs edited — click Calculate"` banner until applied, and reset single-SKU overrides whenever SKU selection changes.
   - *Chosen:* **C** — prevents jarring layout collapse and stale override leaks in `Portfolio`.

5. **Eliminate Double Scrollbars & Focusable Scroll Regions (`QA-VIS-001`, `QA-A11Y-001`):**
   - *Rationale:* Compacted sidebar rhythm (`~538px` total natural height) prevents secondary sidebar scrollbars on standard laptop screens (`1280x800`, `1024x768`, `1366x768`). Wrapped all overflowing tables in `<ScrollRegion tabIndex={0} role="region">` to resolve WCAG 2.1 AA `scrollable-region-focusable` on mobile/tablet.

6. **CSV Formula Neutralization (`QA-SEC-001`):**
   - *Rationale:* `csvCell()` prefixes string cells starting with `=`, `+`, `-`, `@`, `\t`, or `\r` (including after whitespace) with `'` while preserving exact finite numeric columns.

7. **Design Skill & Benchmark Selection (`SKILLS.md`):**
   - *Rationale:* Investigated `pbakaus/impeccable` (Apache-2.0) and `vercel-labs/web-interface-guidelines`; rejected unverified `RedTomatoes`. Removed decorative repeated category tiles, dead `SR` profile avatar, and landing-page `Historical score` jargon card in favor of buyer-first framing (`#F6F8F8`, `#18252B`, `#08766C`, right-aligned `tabular-nums`).
