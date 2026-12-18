# Zenith RT-04 · LaunchIQ Buyer Workspace & Research

A retail buyer must place an initial order before a new product has sold a single unit. This branch combines the **LaunchIQ local buyer application** with the latest team research, audit manifests, and candidate evaluation pack from `main`.

## LaunchIQ local buyer workspace

[Start the app](docs/ui/README.md) · [Buyer demonstration](docs/ui/DEMO_GUIDE.md) · [Verification](docs/ui/TEST_EVIDENCE.md) · [Release checklist](docs/ui/RELEASE_CHECKLIST.md) · [QA final report](docs/qa/FINAL_REPORT.md)

This UI branch (`amaan/ui-from-testing`) uses the verified team forecasts and joint scenario totals (`X3-3cc3f4f1d3`) with live purchase decisions (`purchase.recommend`, `research.src.decisions.allocate`, and `research.src.gower`). The tracked competition submission under `submission/` remains separate until final release selection.

## How it works

1. **Check the product.** Inspect launch attributes and flag missing, invalid, or unfamiliar values (`#input` validates attributes without arbitrary inference). LaunchIQ serves all 150 incoming launches and flags the ten widest eight-week demand ranges for risk review.
2. **Estimate weekly sales.** CatBoost and LightGBM learn from completed historical launches and blend predictions in units.
3. **Show the uncertainty.** X3 applies eight-week patterns of historical forecast error to produce 123 joint national demand trajectories per launch.
4. **Compare initial orders.** X9 uses buyer-supplied shortage and leftover penalties to pick the integer quantity with lowest average simulated loss, with interactive cost exploration, manual overrides, regional cluster allocations, and formula-safe CSV exports.

## What we verified

Across 338 historical launches, the working blend scored **0.702213** with the official evaluator. Its total absolute weekly error amounted to **37.62% of actual units**, and its intended 80% weekly interval covered **78.11%** of observations. The blend improved pooled error over CatBoost alone (`0.685349`), though CatBoost remained stronger on WAPE in the two 2026 periods. Hidden evaluation results are held by the organizer.

## Quick start (CLI & UI)

Follow the [LaunchIQ setup guide](docs/ui/README.md) (or the lightweight starter note at [buying desk setup](research/improvement_v2/buyer_app/README.md)). From the repository root, compare two purchase policies for `SKU-0LNJNANY` using the saved scenario totals:

```bash
python decide.py SKU-0LNJNANY --shortage-cost 1 --leftover-cost 1
python decide.py SKU-0LNJNANY --shortage-cost 3 --leftover-cost 1
```

The recommended national order moves from **2,739 to 3,759 units** while demand scenarios stay fixed. The penalties are illustrative and cover all six store clusters.

[Model comparison and limitations](research/reports/ACCURACY_PHASE_DECISION.md) · [Research reproduction](research/accuracy_reproduction.md) · [Historical validation](research/reports/FINAL_VALIDATION_AUDIT.md) · [Judging requirements](JUDGING_REQUIREMENTS.md)

## Current team study & shared outputs

[Research roadmap](research/improvement_v2/RESEARCH_ROADMAP.md) · [Candidate verification](research/improvement_v2/TEAM_CANDIDATE_VERIFICATION.md) · [Model comparison](research/outputs/accuracy/comparison.csv)

| Shared research output | What it answers |
| --- | --- |
| [Weekly forecasts](research/outputs/accuracy/inner_blend_incoming.csv) | How many units could sell each week? |
| [Purchase quantities](research/outputs/accuracy/inner_blend_orders.csv) | How does the order change with costs? |
| [Review list](research/outputs/accuracy/inner_blend_review.csv) | Which ten orders have the widest demand range? |
| [Model explanations](research/outputs/accuracy/inner_blend_drivers.csv) | Which field contributed most to each model's estimate? |
| [Regional allocation](research/outputs/accuracy/inner_blend_allocation.csv) | How is the equal-cost buy divided across clusters? |

## Earlier experiments

> **Advanced validation** · [Recommendation](research/reports/FINAL_ARCHITECTURE_RECOMMENDATION.md) · [Gower](research/reports/GOWER_KNN_RESEARCH.md) · [X1–X10](research/reports/UPDATED_ABLATION_REPORT.md)

Across 338 rolling launches, the incumbent scored **0.685349** versus **0.621429** for the matched baseline. Across the earlier 134 historical launches:

| Historical check | Official baseline recipe with mature launches | Recommended model |
| --- | ---: | ---: |
| Primary score ↑ | 0.645727 | **0.703194** |
| Weekly error share ↓ | 42.12% | **37.36%** |
| Coverage near 80% | 73.23% | **78.82%** |

[Findings](research/reports/FINAL_RESEARCH_REPORT.md) · [Run the study](research/README.md) · [Buy recommendations](research/outputs/new_buys.csv) · [Ten for review](research/outputs/review.csv) · [Proposed next step](research/reports/PROPOSED_PROTOTYPE_PLAN.md)
