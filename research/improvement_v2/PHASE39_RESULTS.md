# Phase 39 | Combining the strongest methods

[Phase 38 individual comparisons](results/runs/V2-P38-001/comparison.md) · [Independent verification](results/runs/V2-P39-001/official.csv) · [Comparison with original](experiments/V2-P39-001/paired.py)

All 738 replays matched. The historical leader breaknovel_v0.5_p1_r1_1_100 uses half of 31's log total adjustment, an equal average of 04 and 18's log adjustments, and 41's weekly profile. That profile mixes 35% event-adjusted prototypes with 65% original shares. Refit the Phase 37 market calibration from the 123 donors and retain unchanged spread. No TabPFN weights needed to compute this candidate.

| Metric | Phase 37 | Phase 39 |
|---|---:|---:|
| Score | 0.732788 | 0.737302 |
| WAPE | 34.5061% | 33.8778% |
| Coverage | 79.9556% | 79.9186% |
| SIS | 1.600978 | 1.578052 |
| Signed bias | −9.66% | −7.10% |
| 1 to 1 loss | 785.54 | 770.00 |
| 3 to 1 loss | 1468.61 | 1455.78 |
| 1 to 3 loss | 1100.31 | 1087.11 |

Period scores were 0.753840, 0.725944, 0.729508 and 0.720694. All four improved against Phase 37. The paired Monday bootstrap interval for the 0.004514 gain is [0.000838, 0.008038] before accounting for repeated selection. Versus the registered Phase 38 reference, three periods improved, gain 0.002104 and interval [−0.001722, 0.005750]. No registered gate pass. The lowest WAPE was 33.8478% at score 0.735118. None reached 0.80.

Direct tree routing, learned rank threshold, tree complementarity, median rank bins, marginal counts and matched style differences were weaker individually. Selection across prior exposed outcomes makes the new result exploratory. Forecast, order and review evidence from this historical study cannot establish hidden performance. Keep Phase 7 for release and demo.

[Registration](experiments/V2-P39-001/README.md) · [Scores](results/runs/V2-P39-001/summary.csv) · [Period results](results/runs/V2-P39-001/metrics.csv) · [Diagnostics](results/runs/V2-P39-001/slices.csv)
