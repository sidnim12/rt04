# Verified inputs

From 58aa223, data/demo/inner_blend_incoming.csv and inner_blend_drivers.csv keyed by sku_id and week_number 1–8, scenario_totals.csv keyed by sku_id with 123 full-precision totals. See V2-P01-003 manifest on 582ef8e. No joint weekly NPZ in Git. Use saved totals for eight-week quantiles. No weekly quantile sums. Source generation timestamp unknown.

Organizer data in ignored data/ verified against research/outputs/inputs.sha256. new_skus.csv includes INR price, Monday launch, campaign and categorical fields. Calendar by week_start. Historical launch curves require all 48 weekly cluster observations and maturity by 2026-07-06. Synthetic observed sales may be stock constrained.

## Local API · X3-3cc3f4f1d3

Run from the repository root because research.src.data.read resolves the organizer directory there. FastAPI serves the built static tree at / and exposes its generated schema at /docs. The hash routes are #overview, #catalogue, #product/{sku_id} with /forecast, /plan, /drivers or /matches, #input, #portfolio, #review, #insights and #sources.

- GET /api/health is liveness only. GET /api/workspace loads and verifies the cached portfolio atomically. Example response fields are snapshot, products, weeks, scenarios, revision and hashes. Product buy is an integer at 1:1, lowBuy and highBuy are at 1:3 and 3:1. Curve is eight weekly medians. Low, median, high and width use the 123 totals. Rank appears on ten products. Catalogue filters and 12-row pagination operate on this bounded array.
- GET /api/products/SKU-0LNJNANY?snapshot=X3-3cc3f4f1d3 gives weeks with dates, holidays, quantiles and two signed log effects, plus 12 historical donor curves. Weighted Gower uses mature history for price bounds, circular launch month and at least half weighted overlap. Ties retain source order.
- POST /api/plan receives {"snapshot":"X3-3cc3f4f1d3","skus":["SKU-0LNJNANY"],"shortage":3,"leftover":1,"overrides":{}}. Returns snapshot and orders. Example recommended and planned units are 3759. Positive finite penalties up to 1e12, 1–150 unique SKUs. Optional SKU-keyed integer overrides 0–10 million. For one product include totals, six allocations, expected unit fill (one minus mean short divided by mean demand) and alternatives evaluated at the active penalties. Shortage probability is the fraction of totals above planned units. Fill is national. Shares are descriptive and use research.src.decisions.allocate. Legacy rounded orders never enter live calculations.
- POST /api/preview?snapshot=… accepts raw UTF-8 CSV up to 256 KiB and 150 rows. Use the form template header. Returns rows with errors and warnings, no inference or persistence. GET /api/audit?snapshot=… serves aggregate evidence only. POST /api/refresh invalidates the cache and rechecks inputs. It never invokes Git, model training or a shell.
- Unknown SKU 404, stale ID 409, oversized CSV 413, invalid input 422, unavailable data 503. Liveness and error responses can precede an active snapshot. Client aborts stale requests and checks snapshot IDs. Browser review notes use a versioned local key scoped to snapshot and SKU.

## Provenance

[Candidate manifest](https://github.com/sidnim12/rt04/blob/582ef8e7f62315852c904050a1371db9eaa67b67/research/improvement_v2/results/manifests/V2-P01-003/20261216T195500Z-01.md) pins three CRLF-normalized CSV hashes under launchiq/snapshot.py. Snapshot ID fingerprints the organizer and candidate digests. Source files remain unchanged. Review IDs and names are cross-checked against data/demo/inner_blend_review.csv. Blend historical summary comes from research/outputs/accuracy/inner_blend_metrics.csv.

launchiq/audit.json is a compact metric extract from the [score audit](https://github.com/sidnim12/rt04/tree/582ef8e7f62315852c904050a1371db9eaa67b67/research/improvement_v2/results/score_audit). To regenerate with that Git object available run python -m launchiq.extract_audit. This is a maintainer step and never needed for startup. It reads the pooled and origin comparisons, joining cohort counts from MODEL_COMPARISON.csv. Archived precision and official rescore status are preserved.
