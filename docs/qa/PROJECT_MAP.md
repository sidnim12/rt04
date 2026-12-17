# Project Architecture and Subsystem Map

## End-to-End Data Lineage

```text
Organizer Pack (8 pinned SHA-256 files in data/, verified against research/outputs/inputs.sha256)
  + Tracked V2-P01-003 Candidate CSVs (data/demo/inner_blend_incoming.csv, inner_blend_drivers.csv, scenario_totals.csv)
  + Archived Review Cross-Check (data/demo/inner_blend_review.csv) & Metrics (research/outputs/accuracy/inner_blend_metrics.csv)
    -> launchiq/snapshot.py::load()  [atomic verification -> snapshot X3-3cc3f4f1d3]
    -> launchiq/decisions.py::history() [1,050 mature donors <= 2026-07-06, Gower k=12, cluster shares, unseen flags]
    -> launchiq/api.py (FastAPI on 127.0.0.1:8040)
       |- GET  /api/health
       |- GET  /api/workspace              -> 150 products, weekly medians, joint P10/P50/P90, 1:1/1:3/3:1 buys, top-10 ranks
       |- GET  /api/products/{sku}         -> 8 weekly quantile/driver/holiday rows + 12 Gower donor curves
       |- POST /api/plan                   -> purchase.recommend(totals, u, o) + decisions.allocate() + comparison policies
       |- POST /api/preview                -> launchiq/intake.py::preview() [validation only, no model inference]
       |- GET  /api/audit                  -> launchiq/audit.json (30 score_audit rows from 582ef8e)
       |- POST /api/refresh                -> clears @lru_cache on current() and reloads snapshot
    -> ui/src/ (React 19 + TypeScript + Vite static bundle served at /)
```

## Frontend Route-to-API-to-Backend Mapping

| Route | Component | API Endpoint | Canonical Python Symbol | Source Artifact |
| --- | --- | --- | --- | --- |
| `#overview` | `Overview.tsx` | `GET /api/workspace` | `snapshot.load()`, `purchase.recommend()` | `new_skus.csv`, `scenario_totals.csv`, `inner_blend_incoming.csv` |
| `#catalogue` | `Catalogue.tsx` | `GET /api/workspace` | `snapshot.load()` | `new_skus.csv`, `scenario_totals.csv`, `inner_blend_review.csv` |
| `#product/{sku}` (`/forecast`) | `ProductPage.tsx` | `GET /api/products/{sku}`, `POST /api/plan` | `snapshot.load()`, `decisions.plan()` | `inner_blend_incoming.csv`, `holiday_calendar.csv` |
| `#product/{sku}/plan` | `ProductPage.tsx` + `Planner.tsx` | `POST /api/plan` | `purchase.recommend()`, `research.src.decisions.allocate()` | `scenario_totals.csv`, `weekly_sales_history.csv`, `store_clusters.csv` |
| `#product/{sku}/drivers` | `ProductPage.tsx` + `Evidence.tsx` | `GET /api/products/{sku}` | `snapshot.load()` | `inner_blend_drivers.csv` |
| `#product/{sku}/matches` | `ProductPage.tsx` + `Evidence.tsx` | `GET /api/products/{sku}` | `decisions.neighbours()`, `research.src.gower.gower()` | `sku_attributes_history.csv`, `weekly_sales_history.csv` |
| `#review` | `Portfolio.tsx::Review` | `GET /api/workspace` + `localStorage` | `snapshot.load()` (`width = high - low`) | `scenario_totals.csv`, `inner_blend_review.csv` |
| `#portfolio` | `Portfolio.tsx::Portfolio` | `POST /api/plan` | `purchase.recommend()` | `scenario_totals.csv` |
| `#input` | `Intake.tsx` | `POST /api/preview` | `intake.preview()` | `sku_attributes_history.csv`, `new_skus.csv`, `research.src.data.ALIASES` |
| `#insights` | `Insights.tsx` | `GET /api/audit` | `extract_audit.extract()` | `launchiq/audit.json` |
| `#sources` | `Insights.tsx::Sources` | `GET /api/workspace`, `POST /api/refresh` | `snapshot.load()` | `inputs.sha256`, `CANDIDATE` SHA-256 map |

## Unused or Subordinate Legacy Files

- `research/outputs/accuracy/inner_blend_orders.csv`: Uses legacy quantile rounding (`decisions.py::buy()`) and is NOT consumed by live API or UI (live decisions use `purchase.recommend()`).
- `submission/R4_predictions.csv`, `submission/R4_cluster_allocation.csv`: Tracked scientific incumbent artifacts; intentionally kept separate and immutable.
- `decide.py`: Standalone CLI reading `data/demo/scenario_totals.csv` via `purchase.recommend()`; matches `/api/plan` output.
