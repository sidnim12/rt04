# Executable Test Plan (T01–T25)

| ID | Workflow | Execution Method | Assertions |
| --- | --- | --- | --- |
| T01 | Startup / clean build | `pytest`, `ruff`, `npm run lint`, `npm run build`, live `uvicorn` `/api/health` | Clean build and startup; 0 console/HTTP errors |
| T02 | Overview | Playwright (`buyer.spec.js`) + DOM check | Genuine counts (`150`, `366,421` at `1:1`, `10` review, `8 weeks`), no jargon KPI card, working primary/secondary CTAs |
| T03 | Catalogue | Playwright (`buyer.spec.js`) | Search case/whitespace, category/subcategory/date/campaign/priority filters, deterministic sort, right-aligned numbers, `Not flagged` state, back navigation preserves query |
| T04 | SKU details | Playwright + `pytest` (`test_contract`) | Direct URL, reload, invalid ID (`404`), snapshot mismatch (`409`), product switcher, truthful range scale |
| T05 | Forecast parity | `pytest` (`test_contract`, `evaluate.py --check-only`) | 1,200 rows match `inner_blend_incoming.csv`, `0 <= p10 <= p50 <= p90`, joint total quantiles != sum of weekly medians |
| T06 | Cost controls | `pytest` (`test_decisions`, `test_purchase`) + Playwright | `1:1`, `3:1`, `1:3`, custom, invalid (`0`, `-2`, `NaN`, `Infinity`, bool, str -> `422`), rapid edits keep last valid plan, stale response guard |
| T07 | Quantity override | Playwright + `pytest` | Integer validation, reset, recalculated loss/fill/allocation without modifying recommendation |
| T08 | Product form | Playwright + `pytest` (`test_preview_bounds`) | Required fields, launch Monday sync, unseen material/colour warnings vs errors, honest unsupported inference notice |
| T09 | CSV upload | `pytest` (`test_preview_bounds`) + Playwright | Valid, empty, malformed quotes, duplicate SKU, wrong header, `>256 KiB` (`413`), formula-prefix input safety |
| T10 | Batch planning | Playwright (`buyer.spec.js`) | Category filter, select all/none, shared costs, totals parity, no stale single-SKU override leak |
| T11 | Explanations | Vitest/Playwright + unit checks | Plain-English forecast + purchase reasoning across `1:1`, `3:1`, `1:3`, override, holidays, unseen attributes; no causal claims |
| T12 | Comparables | `pytest` (`test_decisions`, Gower invariants) + Playwright | 12 unique mature donors (`launch <= 2026-05-11`), `"?"` excluded from `same`/`differences`, clean field labels & formatted tooltips |
| T13 | Review | `pytest` (`test_totals_and_review`) + Playwright | Top-10 ranked by total P90–P10 width, localStorage note persistence independent of rank |
| T14 | Allocation | `pytest` (`test_decisions` all 150 SKUs at `0,1,5,1:1,3:1,1:3`) | 6 clusters, nonnegative integers summing exactly to national buy |
| T15 | Exports | Playwright download inspection | Parse CSV, verify values, verify formula-injection neutralization (`'=` etc.) on string cells, no submission overwrite |
| T16 | Model insights | `pytest` (`test_totals_and_review`) + Playwright | Cohort switching, audited scores (`0.702213` pooled, `0.695627` Jan 2026), status badges, caveats |
| T17 | Data sources | `pytest` (`test_missing_and_corrupt_files`) + Playwright | Snapshot verification, missing/corrupt 503 without host paths, smooth refresh |
| T18 | API resilience | Playwright (`layout.spec.js`) | 503 retry recovery, stale policy response ordering (`3:1` delayed behind `1:3`) |
| T19 | Navigation | Playwright (`layout.spec.js`) + interactive | All routes, deep links, back/forward, invalid hash route fallback, SKU persistence across sidebar |
| T20 | Accessibility | Playwright + `@axe-core/playwright` | `wcag2a/aa/21a/21aa` at `1440x900` AND `390x844`, keyboard Tab/Enter/Escape/Ctrl+K, focusable `.scroll` regions, reduced motion |
| T21 | Responsive | Playwright across 5 viewports + 200% zoom | `1440x900`, `1280x800`, `1024x768`, `768x1024`, `390x844`, `720x450` (200% zoom): 0 horizontal overflow, no double scrollbar at desktop height, adequate touch targets |
| T22 | Performance | Measured curl/Playwright + Vite bundle check | Gzip response bytes, parallel detail+plan load, chart/table render times |
| T23 | Security | Static inspection + `npm audit` + `pytest` | No secrets/CORS wildcard/XSS/path traversal/formula injection; `npm audit` 0 vulns |
| T24 | Demo walkthrough | Timed Playwright + `browser` subagent walkthrough | Overview -> Search/Catalogue -> Product -> Cost change -> Reasoning -> Evidence -> Review -> Export |
| T25 | Regression | Full `pytest`, `ruff`, `evaluate.py`, `eslint`, `tsc`, `vite build`, `playwright test` | All suites green after final commit |
