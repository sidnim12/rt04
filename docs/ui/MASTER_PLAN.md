# LaunchIQ implementation plan

A buyer at Saffron Retail needs one national buy before the first sale. Start with the incoming assortment, inspect one eight-week forecast, compare shortage and leftover penalties, challenge the order with historical evidence and flag wide intervals. Save planning CSVs only. The jury can inspect assumptions, provenance and historical tests separately.

## Delivery order

Use CHECKLIST IDs as local commit checkpoints in order. Run focused tests at each change, then full checks, browser inspection and fetch at each phase gate. Only work on amaan/ui-from-testing. No research runs, packaging, submission changes, push or deployment.

1. Foundation. Verify the organizer pack, forecast, attribution and joint totals. Serve a bounded portfolio summary and keyed details from FastAPI. React shell with linked search, keyboard navigation, accessible chart/table pairs, recoverable errors. Overview shows initial buys and launch mix. Catalogue filters and sorts all real records. Product workspace shows weekly band and joint totals.
2. Decisions. Require Phase 1 browser and data checks. Connect purchase.recommend to the planner and portfolio. Compare cost policies, inspect component drivers, mature Gower neighbours and cluster shares. Review ten names with local notes. Validate manual/CSV inputs separately. Require all preset decisions, conservation and buyer journey to pass.
3. Evidence. Require Phase 2 tests. Add model insights and data sources from pinned audit tables. Check keyboard navigation, multiple widths, failures, offline startup and isolated install. Document setup, demo, jury questions and release dependencies.

## Components and design

Shell → navigation, search, page header → overview, catalogue, SKU tabs, portfolio, review, intake, insights and sources. Shared chart, table, number, field, badge, export and status primitives. Use local Inter, restrained teal and slate, thin rules, clear focus, responsive grids and horizontally scrollable tables. Keep filters addressable. No external runtime services.

## Risks

No browser app, trained weights, arbitrary inference endpoint or isolated run directory in any fetched tree. Pin the matching archived forecasts, drivers and totals, recalculate the decisions and allocation. Missing inputs must give recovery instructions. Historical evidence is pre-inspected. Submission differs. Rule 12 and participant coding guidelines need owner confirmation.
