# From sales records to launch curves

## What was verified

Both local organizer data copies matched. The existing 33-cell analysis was preserved. The independent [audit](../src/audit.py) and [reader](../src/data.py) verified 1,200 historical and 150 new SKUs, 283,572 sales records, 183 calendar weeks, six clusters and 5,136 practice records. No duplicate catalogue IDs or sales keys, overlapping IDs, missing join keys or unmatched sales references were found. The practice values equal historical sales on every joined key.

Trim and lowercase text. Eight explicit colour aliases plus case and spacing normalization reduce 48 historical values to 35. Mark the 18 absent materials with a question mark and charge partial mismatch distance. The 310 absent discontinuation dates supply no known end date. Exclude this field entirely from inference. Check positive prices, binary marketing, month alignment, whole nonnegative sales and Monday launches.

Age is one plus elapsed whole weeks. Keep weeks 1–8 only after checking exact week alignment. Retain 1,050 complete 8 by 6 panels, including 622 zero cluster cells. Aggregate to 8,400 national rows. All 150 excluded launches predate history. No observed discontinuation falls within 56 days. Observations stop before recorded end dates. The pack permits an adequate-stock assumption and excludes returns. Without inventory availability, latent lost sales remain unidentified.

## Observations and choices

- Weekly means are 263, 377, 394, 368, 312, 285, 267 and 250 units. Eight-week totals span 69 to 25,706. Log targets reduce the influence of the right tail.
- Rainwear averages 3,406 units for monsoon launches and 590 in winter. Winterwear averages 1,704 after monsoon and 266 before it. Launch timing matters.
- Campaign products average 1,687 units in weeks 1–4 versus 1,312 without. Later totals reverse to 1,014 versus 1,146. Bedsheets average 468 in festive sale weeks versus 276 elsewhere. These are associations.
- Value, mid and premium average 4,396, 1,942 and 925 units. Annual means rise from 2,151 in partial 2023 to 2,761 in 2025 and 2,681 in partial 2026. Product mix and seasonal coverage differ. The matched recency ablation tests predictive value without asserting a growth rate.
- Four unseen colours and five unseen materials affect nine new products. Zero lack subcategory plus price band support, 89 lack all six catalogue fields together, 103 lack those plus campaign status and 134 lack those plus launch month. See [matching](../outputs/matching.csv).

## Features and leakage

The six catalogue fields capture family, subcategory, price positioning, brand tier, colour and material. Exact price provides within-band variation. Launch month and elapsed years encode timing, age tracks the lifecycle and calendar week and Indian season encode the selling week. National holidays, Navratri, Diwali, festive and end-of-season sales and wedding flags represent known events. Campaign status and an active first-four-weeks flag allow time-varying associations. Trees learn interactions without external target encodings. Regional proportions use training subcategory volumes, compared with cluster store counts.

Use fixed dictionaries and calendars, fit models only on the [eligible cohort](../outputs/timings.csv), and take no future aggregate features. Product identifiers and names only index or label outputs. Every training panel ends before the target snapshot. The tuning cohort chooses weights and provides the older error library. The separate calibration cohort provides forecast errors from its own earlier model. Development labels enter later snapshots only after maturity. Neither evaluation cohort determines model settings. The July 2026 refit may use completed historical test launches.
