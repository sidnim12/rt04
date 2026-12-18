# Evaluator baseline audit

The Phase 7 recipe reproduced the requested benchmark. The Phase 39 model is the later release reference, adopted in Phase 40 at `d20858080ed3ce2bda867a272d8ee5206e550d2c`. Its archived incoming snapshot passed format and buyer checks. Its historical prediction rows, weekly joint paths and release builder could not be located in locally available refs, experimental directories or the release staging area. The active `research/improvement-v2` revision is still the Phase 5 checkpoint at `582ef8e7f62315852c904050a1371db9eaa67b67`. [Reconstruction manifest](results/manifests/V2-EVAL-001/20261218T170000Z-04.md) · [Cohort audit manifest](results/manifests/V2-EVAL-002/20261218T171000Z-02.md)

| Scope and forecast | Official score | WAPE | P10–P90 coverage | Scaled interval score | Evidence |
| --- | ---: | ---: | ---: | ---: | --- |
| Organizer public development recipe | 0.625677 | 44.5519% | 71.3785% | 2.135176 | Recomputed. Uses 712 complete launches, of which 40 had an eight-week maturity date after the July 7 origin. |
| Organizer recipe with matched maturity | 0.621908 | 44.5854% | 70.6776% | 2.171925 | Recomputed with 672 complete mature launches. |
| Phase 7 tracked development CSV | 0.703230 | 37.7436% | 78.6215% | 1.760022 | Direct rescore of the archived development CSV. |
| Phase 7 rebuilt July 2025 replay | 0.737043 | 33.2360% | 81.5421% | 1.565941 | Recomputed. Same 856 development SKU-week keys and actuals, different forecasts. |
| Phase 7 pooled historical replay | 0.712390 | 36.5489% | 78.7722% | 1.719459 | Recomputed on 2,704 rows, 338 launches. |
| Phase 39 pooled historical release report | 0.737302 | 33.8778% | 79.9186% | 1.578052 | Archived metrics at the release revision. Historical rows needed for independent rescore. |

Phase 7 used two seeded, four-thread learners per fit and 123 ordered January–April 2025 calibration trajectories. Rebuild byte parity passed for the forecast, drivers and scenario totals. The other three CSVs reproduced their documented Phase 7 hashes and differed from the archived Git copies only in line endings. Re-exporting the historical replay in the original schema and line endings matched the original historical prediction hash. The independent replay also matched incoming scenario totals from complete eight-week paths. Both releases passed the unchanged official format check, including all 1,200 incoming keys. For each release, recomputation checked 750 purchase quantities and their expected costs, 900 cluster allocations reconciled to national buys, forecast P50 linkage for 1,200 driver rows, and the ten-item width queue. Phase 7 contains 123 scenarios per SKU and recommends 344,346 units at equal costs. Phase 39 contains 369 saved scenario totals and recommends 369,032 units. Phase 39 weekly paths were unavailable for weekly-to-total reconciliation.

## Cohort and feature integrity

| Role | Forecast origin | Mature training SKUs | Target SKUs |
| --- | --- | ---: | ---: |
| Calibration | 2025-01-06 | 499 | 123 |
| Previously inspected | 2025-07-07 | 672 | 107 |
| Previously inspected | 2025-10-06 | 752 | 97 |
| Previously inspected | 2026-01-05 | 869 | 91 |
| Previously inspected | 2026-04-06 | 960 | 43 |
| Incoming format and buyer checks | 2026-07-06 | 1,050 | 150 |

The organizer pack's last sales week starts 2026-06-29. Its latest complete historical launch is 2026-05-11, which belongs to the previously inspected April origin. The pack therefore provides no fresh chronological outcomes. The replay checks training/target SKU disjointness and complete label maturity for every recorded fold.

The frozen Phase 7 age-shape regression uses national sales weeks ending before the fold forecast origin. Its `Study.design` fits a single pooled age/calendar index at that origin and attaches its coefficients to both training and query rows. A training SKU's own later observations may therefore contribute to its historical training-row features. This reproduces the release but fails the current protocol's per-training-row feature cutoff rule. A prospective comparison using this family needs a registered row-dated or out-of-time feature builder. Reproducing aggregate metrics does not resolve the training-row issue.

## Evaluator response and all six judging criteria

| Concern | Evidence and decision | Remaining limit |
| --- | --- | --- |
| A · Uncertainty ranking · usability and responsibility | Width-to-scenario-median correlation is 0.999883 for Phase 7 and 0.999888 for Phase 39. Mean relative width is 103.29% and 96.70% respectively. One of nine unfamiliar-material or unfamiliar-colour SKUs enters each ten-item width ranking. Keep the width result labelled as exposure evidence. | No historical error-ranking validation for a replacement confidence rule. |
| B · Validation overfitting · technical soundness and hidden split | Confirmed four exposed cohorts and an out-of-time calibration cohort. Recomputed both July and pooled results. Archived Phase 7 gain interval spans zero. Phase 39's release record describes repeated selection on the exposed panel. | Hidden outcomes and fresh chronological evidence are unavailable. The Phase 7 feature-construction exception above remains open. |
| C · High-volume compression · problem framing and technical soundness | Phase 7 raw bias is −24.59% in the top actual-volume quartile and +27.08% in the lowest. X3 moves these to −20.85% and +33.34%. For the top actual-volume quartile, calibration lifts bias 3.74 percentage points, with a 95% paired launch-Monday interval of 3.38 to 4.13 points. In the top forecast-volume quartile, P50 bias is −9.59% versus −13.87% raw. | Actual-volume quartiles use outcomes. The result does not isolate log transformation, missing covariates or other causes. Phase 39's reported −15.27% top-quartile bias remains archive-only. |
| D · Regional allocation · real-world usability | Both snapshots reconcile 900 nonnegative integer allocation rows to all 150 equal-cost national orders. The decision context is an initial eight-week buy under illustrative shortage and leftover costs. | Allocation coherence does not establish realized cost or service improvements. Phase 39 historical paths and orders are needed for the release policy comparison. |
| E · Live inference · demo and technical soundness | Five archived Phase 7 purchase tests pass. Both snapshots tie saved driver P50 and submitted forecasts to verified buyer outputs. | Genuine new-product inference and a verified live browser flow remain pending. The Phase 39 source producer was unavailable. |
| F · Release readiness · demo and responsibility | Pinned audit source, inputs, forecasts, configuration, reproduction instructions and limitations. Current-branch tests passed 17 of 19, with two legacy failures due to missing `tune.npz` and `new.npz`. | Team originality and sign-off, live demo and a new candidate package remain pending. |

## Decision

Keep the later Phase 39 release as the release reference and Phase 7 as the reproduced historical benchmark. The next comparative step needs the Phase 40 builder, called Phase 17/30/32/33/38/39 artifacts and matching per-SKU-week predictions and paths, or explicit direction to use Phase 7 as a separate research target and address row-dated age-shape before drawing new comparative conclusions. No forecasting, order or review challenger was selected in these two audits. [Known issues and required recovery bundle](KNOWN_ISSUES.md)
