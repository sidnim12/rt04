# Zenith RT-04 · Research

> **Advanced validation** · [Recommendation](research/reports/FINAL_ARCHITECTURE_RECOMMENDATION.md) · [Audit](research/reports/FINAL_VALIDATION_AUDIT.md) · [Gower](research/reports/GOWER_KNN_RESEARCH.md) · [X1–X10](research/reports/UPDATED_ABLATION_REPORT.md)

Across 338 rolling launches, the incumbent scored **0.685349** versus **0.621429** for the matched baseline. The earlier 134-product comparison below was already inspected.

**How many units should a buyer order before a product sells once?**

| Historical check | Official baseline recipe with mature launches | Recommended model |
|---|---:|---:|
| Primary score ↑ | 0.645727 | **0.703194** |
| Weekly error share ↓ | 42.12% | **37.36%** |
| Coverage near 80% | 73.23% | **78.82%** |

134 historical launches. Hidden score unknown. The official development run scored 0.703230.

[Findings](research/reports/FINAL_RESEARCH_REPORT.md) · [Run the study](research/README.md) · [Buy recommendations](research/outputs/new_buys.csv) · [Ten for review](research/outputs/review.csv) · [Proposed next step](research/reports/PROPOSED_PROTOTYPE_PLAN.md)

![Holdout score differences and uncertainty](research/outputs/figures/09_ablation_testing.png)

The chart shows how much the first method gains over the second. A range crossing zero leaves the direction uncertain.

This is the independent Test branch. The prototype stays on main. The files under submission are experimental forecasts. Packaging and application work await approval.
