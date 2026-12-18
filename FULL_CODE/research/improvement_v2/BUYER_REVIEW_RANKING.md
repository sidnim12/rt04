# Phase 5 · Analogue dispersion for buyer review

**V2-P05-001 is closed. Retain the working candidate's width-based review queue.** Adding analogue dispersion captured **27.06%** of historical shortage-heavy purchase loss, compared with **36.39%** for width alone, a decline of **9.34 percentage points**. The tested rule captured less loss in all four origins and failed both registered gates. [Registration](experiments/V2-P05-001/README.md) · [Run manifest](results/manifests/V2-P05-001/20261217T112059Z-01.md)

## Phase 4 context

| Phase 4 treatment | Result relative to the verified candidate | Decision |
| --- | --- | --- |
| Week-9+ holiday sales feature | Festive WAPE improved from 35.97% to 33.38%, while the official score fell from 0.702213 to 0.701773. | Missed both official-score gates. |
| Mature partial launch histories | Official score fell to 0.687496 and realized 3:1 purchase loss rose 5.59%. | Missed eight gates, including all three purchase cost caps. |
| Named-holiday-only follow-up | Holiday WAPE improved from 35.06% to 32.06%. The score rose by 0.000809, with ordinary weeks matching the candidate. | Missed the +0.005 gate. The incoming forecast remains a format-checked research preview. |

Phase 5 used the archived **untreated** Phase 4 candidate as its fixed snapshot. [Phase 4 report](HISTORICAL_SALES_REUSE.md)

## Frozen comparison and chronology

The archive covered 338 launches and 2,704 SKU-weeks. The runner matched its keys and actuals against reconstructed organizer truth. The raw forecasts and January–April 2025 library reproduced all weekly quantiles and the 123 eight-week scenario totals per SKU exactly. Reapplying the candidate's integer purchase rule reproduced the archived 3:1 mean loss in each origin and pooled. Both queues used that single set of SKU orders. The official forecast score stayed at 0.702213, and portfolio-wide mean realized 3:1 loss was 1,592.22 illustrative units per SKU. [Phase 4 snapshot provenance](results/manifests/V2-P04-001/screen-01.md) · [Parity and input hashes](results/runs/V2-P05-001/20261217T112059Z-01/evidence.json)

The Gower bank contained 672, 752, 869 and 960 eligible complete launches at the four origins. Each donor satisfied `launch_date + 56 days <= origin` and all eight weeks across the six clusters. Every target had 12 unique finite matches, for 4,056 selected target–analogue pairs. The fixed Gower distance used weighted launch-time attributes, circular month distance and the original overlap rule, with numeric bounds fit on the eligible bank. Ascending analogue SKU IDs resolved equal distances. [Eligibility](../src/data.py#L21) · [Gower distance](../src/gower.py#L9) · [Donor ledger](results/runs/V2-P05-001/20261217T112059Z-01/analogue_ledger.csv)

For each origin, the control ranked the absolute eight-week P90–P10 range. The treatment averaged the percentile rank of that width and the percentile rank of the 12 neighbours' `log1p` total-demand interquartile range. Both percentiles used average ranks on the same full origin population and the same scale. Ascending target SKU ID resolved equal queue scores. Both queues had ten slots at each origin and used the same realized loss denominator. [Frozen ranks and outcomes](results/runs/V2-P05-001/20261217T112059Z-01/rankings.csv)

## Buyer review results

The measured share is captured loss divided by total realized loss at the **3:1 shortage-to-excess** ratio. A flagged SKU's loss counts as exposed for review. The test gives no estimate of savings from buyer intervention.

| Origin | SKUs | Width-only queue | Width + dispersion | Change in share |
| --- | ---: | ---: | ---: | ---: |
| July 2025 | 107 | 28.37% | 19.44% | −8.93 pp |
| October 2025 | 97 | 37.67% | 25.19% | −12.49 pp |
| January 2026 | 91 | 38.45% | 33.26% | −5.19 pp |
| April 2026 | 43 | 48.25% | 35.67% | −12.58 pp |
| **Pooled** | **338** | **36.39%** | **27.06%** | **−9.34 pp** |

The queues surfaced **195,842** and **145,603** units of illustrative loss, respectively, from the same **538,172** total. The 40 review slots shared 20 SKUs across methods. The 20 SKUs selected only by the blend had a mean 3:1 order of 4,852 units, compared with 9,396 for the 20 selected only by width. Their respective realized losses were 32,034 and 82,273. The observed reranking therefore redirected review slots away from the larger exposures in this panel. It does not establish whether dispersion is useful for another buyer objective. [Review metrics](results/runs/V2-P05-001/20261217T112059Z-01/review_metrics.csv)

| Registered check | Required | Observed |
| --- | ---: | ---: |
| Pooled gain in loss captured | ≥ +5 pp | −9.3351 pp |
| Origins with strictly higher loss capture | ≥ 3 of 4 | 0 of 4 |

The descriptive paired 95% interval was **[−18.5229, +0.0067] pp**, from 3,000 resamples of the 45 launch Mondays within origins with fixed queue membership. All cohorts were previously inspected. Budget use was zero model fits, one process with one numerical thread, 1.217 seconds of recorded runtime, and 615,268 bytes of artifacts. Reference, candidate and submission hashes matched. [Machine-readable gates](results/runs/V2-P05-001/20261217T112059Z-01/evidence.json)

## Judging implications

| Criterion | Evidence and remaining gap |
| --- | --- |
| Problem framing · 20% | A buyer has ten review slots and a fixed order and cost policy. The objective is surfacing material modeled purchasing risk. |
| Technical soundness · 25% | Matched forecasts and purchase quantities, fixed ranks, strictly mature donors and auditable ties isolate the queue decision. |
| Hidden split · 20% | The comparison changed only historical review order. Hidden forecast evidence remains with the organizers. |
| Real-world usability · 15% | Width surfaced more loss in all four origins at equal review capacity. Keep the named width-based queue for the working candidate. |
| Responsibility · 15% | Width tends to favor large exposures. Treat analogue spread as descriptive evidence and keep costs illustrative. |
| Demo · 5% | The verified buyer flow already shows the reason for width-based review. Release rehearsal and evidence of successful human intervention remain open. |

[Judging requirements](../../JUDGING_REQUIREMENTS.md) · [Verified working candidate](TEAM_CANDIDATE_VERIFICATION.md)
