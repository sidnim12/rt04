# Historical sales reuse results

**Phase 4 closed.** Both treatments missed their registered gates. The 50/50 CatBoost/LightGBM blend with fixed X3 remains the verified working candidate. The replay matched the archive byte for byte across 2,704 historical rows and 338 SKUs. Each arm calibrated on its own out-of-time predictions for the same 123 complete trajectories. [Registration](experiments/phase4_sales/README.md) · [Run evidence](results/manifests/V2-P04-001/screen-01.md)

| Model | Official score | Weekly WAPE | Festive-week WAPE | P10–P90 coverage | Mean 3:1 loss |
| --- | ---: | ---: | ---: | ---: | ---: |
| Verified candidate | 0.702213 | 37.62% | 35.97% | 78.11% | 1592.22 |
| Week-9+ holiday feature | 0.701773 | 37.32% | 33.38% | 77.48% | 1599.39 |
| Partial launch histories | 0.687496 | 39.07% | 34.87% | 76.70% | 1681.28 |

| Treatment | July 2025 score change | October 2025 | January 2026 | April 2026 | Paired 95% interval for pooled score change |
| --- | ---: | ---: | ---: | ---: | ---: |
| Week-9+ holiday feature | +0.011031 | −0.010340 | −0.002700 | −0.001073 | −0.00740 to +0.00725 |
| Partial launch histories | +0.000667 | −0.011011 | −0.049339 | +0.000145 | −0.03004 to −0.00214 |

The holiday feature missed the minimum official gain and the positive paired lower bound. All other gates passed. All 221 festive SKU-weeks, across 89 SKUs, were in the two 2025 evaluation rounds. The calibration target window had zero active festive rows. Festive bias moved from −6.76% to −7.07%, and non-festive bias from −9.83% to −13.56%. The pooled 3:1 loss rose 0.45%, while the 1:1 and 1:3 losses fell 1.43% and 1.64%. The historical associations can still reflect which older products stayed on sale, promotions, inventory and seasonal mix. The pack supplies static catalogue prices.

The partial-history arm added 164 complete weekly national labels from 43 SKUs at calibration. The four evaluation rounds added 161, 244, 180 and 174 labels from 40, 67, 47 and 47 SKUs. Eight gates failed: minimum official gain, paired lower bound, pooled WAPE, January WAPE, coverage distance and all three cost caps. January WAPE rose from 37.61% to 43.01%. Week-one absolute bias improved by 4.56 points while week-one WAPE rose from 41.22% to 43.19%. At 1:1, 3:1 and 1:3, pooled losses rose 6.19%, 5.59% and 6.52%. The tested rows used ordinary per-row weight, so extra labels are concentrated in early weeks.

## Buyer and judging evidence

**Problem framing.** The decision is the initial eight-week buy, with explicit shortage and leftover costs. **Technical soundness.** Eligibility checks and archive parity passed. The 30 fits took about 45 seconds combined and prediction took about 0.2 seconds. **Hidden split.** All four cohorts were previously inspected. The two paired intervals are unadjusted, and incoming labels are unavailable.

**Buyer usability and demo.** The unchanged purchase CLI ran against staged scenario totals for the first festive SKU, `SKU-1HI4NJ45`, which sold 823 units. For control, holiday and partial forecasts, the 3:1 recommendations were 1,862, 1,826 and 1,632 units. At 1:3 they were 1,014, 1,038 and 941. The example shows how changing the costs changes the initial buy. The experimental arms have no rebuilt explanations, review queue, allocation or release rehearsal. **Responsibility.** The cost results are retrospective and illustrative. Holiday associations do not identify a causal price effect. [Judging requirements](../../JUDGING_REQUIREMENTS.md)

## Follow-up · Named holiday weeks only

The follow-up used the holiday demand scenarios only in festive-sale weeks containing a named holiday. Every other weekly scenario came from the verified candidate. Both historical and incoming forecasts used the same calendar rule. Donor SKUs were paired across arms before summing the scenarios for eight-week buy decisions. [Registration](experiments/phase4_sales/HOLIDAY_ONLY.md) · [Manifest](results/manifests/V2-P04-003/20261217T105506Z-01.md)

The 75 historical holiday rows improved from 35.06% to 32.06% WAPE. All 2,629 other rows matched the control. Pooled WAPE moved from 37.62% to 37.53%, coverage from 78.11% to 78.14%, and the official score from 0.702213 to 0.703022. The paired interval was +0.000034 to +0.001702. The gain of +0.000809 missed the +0.005 gate. Holiday bias shifted from −4.17% to −5.70%, and mean 3:1 purchase loss rose 0.12%. All other registered gates passed. Both 2026 backtest origins had zero weeks in scope and matched the control.

The incoming research preview used the overlay on 110 SKU-weeks belonging to 67 of 150 launches. All other weeks used the verified candidate. The official format checker passed all 1,200 keys, and 450 example orders were derived from the same 123-scenario totals at the three cost ratios. This demonstrates an adjustable buy policy from a coherent forecast snapshot. Incoming outcomes remain unavailable. The search followed earlier inspection of the historical cohorts and uncovered no evidence about price causality. Explanations, review flags, allocation and a full release rehearsal would require a selected candidate. The screen closed at the registered gate and the verified working candidate retains its role.
