# Ordered checkpoints

Each row depends on the previous gate or task. See TEST_EVIDENCE for commit references and checks.

- A0 P0 DONE Branch and artifact inventory, organizer fingerprints, implementation plan
- A1 P0 DONE Lock dependencies and smoke test server
- A2 P0 DONE Validate and serve 150 products, 1200 forecasts, drivers, scenarios and calendar
- A3 P0 DONE Responsive shell and portfolio overview with real search
- A4 P0 DONE Filterable paged catalogue and eight-week SKU chart with table, browser gate
- B1 P0 DONE Canonical cost and portfolio API, matched cluster allocation and comparables
- B2 P0 DONE Planner, overrides, evidence, historical curves, allocation and exports
- B3 P0 DONE Review queue with local notes and batch planning
- B4 P1 DONE Manual and CSV validation, browser walkthrough and parity gate
- B5 P2 BLOCKED Arbitrary inference needs fitted pipeline and calibration package
- C1 P0 DONE Audited model comparisons, methodology and status
- C2 P0 DONE Responsive, keyboard, error, regression and isolated startup checks
- C3 P0 DONE Demo, recovery and release handoff
- P1 P0 DONE Prototype publication preflight, isolated installation, full regression suite and teammate handoff. Verify the published hash against GitHub using BRANCH_SYNC.md.

- R01–R13 QA Audit & Remediation (17 Dec 2026):
  - QA-P0 DONE `QA-DATA-001`, `QA-SEC-001` (UTF-8, zero-demand guard, Gower missing separation, CSV formula neutralization, gzip + security headers) -> `12439f8`
  - QA-P1/P2/P3 DONE `QA-UX-001`..`QA-VIS-002` (Unified Product Decision Workspace, deterministic reasoning, truthful RangeScale, buyer-first Overview & Catalogue, accessible ScrollRegion, single-scrollbar sidebar, polished design tokens, expanded Playwright + desktop/mobile axe checks)
