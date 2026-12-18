# LaunchIQ Phase 41 engineering and scientific review

Decision: retain the adopted Phase 39 forecast for the 150 competition products. Serve the independently reproducible Phase 6 season-by-subcategory candidate for new user input. The branch is a research candidate. Team adoption and originality sign-off are pending.

## Findings and fixes

| Priority | Path in FULL_CODE | Evidence, change and check |
| --- | --- | --- |
| P0 | research/improvement_v2/PHASE39_RESULTS.md and PHASE40_RESULTS.md | The release documents a winner selected from 738 configurations on 338 inspected launches. The Phase 17, 30, 32, 33, 38, 39 and 40 source closure and historical per-SKU outputs were absent in the inspected Git history, reflogs, unreachable commits, checkout, linked worktree and local backup searches. The project remote advertised only accuracy-v3 and improvement-v2 under research. Exact Phase 39 retraining and its individual adjustment attribution remain blocked. |
| P0 | launchiq/train.py and inference.py | Reused V2-P06-001 and V2-P06-002. Fit CatBoost and LightGBM at the calibration and incoming origins. Native model files, encoded columns and ordered donor ratios load independently of the trainer. Publishing the fitted directory requires parity after reloading. The 1,200-row incoming candidate matches its Phase 6 archived forecast SHA-256 29457cf177fdc0adcdc6fb81f5658bfb782a73b55ed64ffef8e8491eb68216db. This gives zero forecast difference against that reference. |
| P0 | research/src/data.py and launchiq/decisions.py | Resolve data relative to the code root. Removed output-directory creation on data-module import. Verified candidate API from an unrelated current directory. |
| P1 | launchiq/api.py and forecast_api.py | Separate health and readiness. Readiness checks the catalogue and fitted bundle. POST /api/v1/forecast reuses intake validation, frozen feature encoding and the fitted models. It handles single and batch CSV and reports 422 for invalid records and 503 for unavailable fitted inference. Snapshot refresh invalidates cached inference. |
| P1 | ui/src/Intake.tsx, Evidence.tsx and reasoning.ts | User-generated forecasts, base components, weekly range, aggregate scenarios, costs, comparables, cluster orders and CSV export now have an executable workflow. Archived release explanations identify 123 trajectories at three alignments and distinguish the median of path totals from the sum of weekly points. Only the combined adjustment is observable for Phase 39. |
| P1 | ui/src/Portfolio.tsx, domain.ts, launchiq/decisions.py | Show commercial exposure and a separate analogue-distance confidence screen. Both ten-item queues include reasons for buyer review. The distance is a support heuristic. It has no interpretation as a probability. |
| P0 | export_submission.py, ui/playwright.config.js, tests/test_phase41.py, research/tests/test_study.py and ui/tests | Frozen export uses a staged directory. Restored current UI selectors and source expectations, with Windows and POSIX interpreter defaults. Tested readiness failure, quantiles, explanation arithmetic, catalogue isolation, integer purchase optimum, conservation and browser workflow. |

## Scientific results

The July 2025 origin has 672 mature training SKUs and 107 evaluation SKUs. Fixed calibration uses 123 separate January–April 2025 launches. Four outer origins share 338 previously inspected launches. The latest complete launch in the pack is May 11, 2026. Phase 7 selected an age feature using a common cutoff for its historical training rows. The separate Phase 6 candidate uses calendar and launch attributes and excludes that lifetime-derived feature. No independent later holdout was available. The unchanged official evaluator and complete path arrays underlie the diagnostic tables.

| Comparison | Result | Interpretation |
| --- | --- | --- |
| Phase 39 protected snapshot | Historical score 0.737302, WAPE 33.8778%, coverage 79.9186%, SIS 1.578052, bias about −7.10% | Archived historical metrics. No new Phase 39 score or hidden-score estimate. |
| Phase 6 candidate | Archived historical score 0.710542. Verified incoming parity | A usable fitted new-product pipeline. No evidence supporting replacement of Phase 39. |
| Phase 7 confidence diagnostic | Distance-flagged top ten had mean SKU-relative weekly absolute errors of 50.01%, 54.95%, 112.84% and 37.64%. Width-selected launches had 36.76%, 38.35%, 36.95% and 30.41%. | Passed the four-origin exploratory screen. Transfer to Phase 39 is unverified. |
| Phase 7 regional decision experiment | Seasonal subcategory share shrinkage reduced total absolute regional purchase loss by 0.505%. Each origin improved. | Missed 2% adoption threshold. Keep protected allocation. |

See historical_slices.csv for pinball at each quantile, bias, WAPE, coverage and SIS by week, subcategory, season, campaign, volume and analogue support. ranking_validation.csv records hypothetical 1:1, 3:1 and 1:3 order losses. allocation_results.csv records paired regional losses. The earlier evaluator audit records the launch-Monday grouped interval for the Phase 7 high-volume calibration bias change (+3.38 to +4.13 percentage points). The ranking comparison has small top-ten samples and no independent validation.

## Rehearsal and integrity

The initial package had seven passing release Python tests and four passing, seven failing browser checks. An isolated extracted candidate provisioned eight organizer inputs, passed the unchanged official format check and all 11 final Playwright tests (including the responsive/accessibility route sweep and generated forecast export), lint and production build. A fresh combined Python environment ran the full suite: 23 passed, two failed, zero skipped. The failures are legacy train-boundary and driver-identity checks requiring the historical tune.npz and new.npz. Existing fold and candidate parity checks cover different evidence. Full Phase 39 reconstruction, verified stage-by-stage adjustment arrays and hidden truth remain unavailable.

Protected ZIP SHA-256: 67f81be044e4eb785bceffa3ca14d984bd55ba5d9fd69e272600c77035df402a. Preserved archive bytes were copied before implementation. The packaged forecast, allocation and national buy SHA-256 values respectively are 8a95d90457f5705d46cef9ba48d005415ac5fc2d1fc3e936a6015d7a2089c022, 8f90b180653084163124d6ba4922156902a79c3bc18b81f0a52765a64dd01706 and 00ee98fc53c937328476a2df413a8a7ebb9e987bd7444e77ea5b255e6b81f9fe. The frozen forecast covers 1,200 weeks, allocation reconciles 900 rows and equal-cost orders sum to 369,032. No replacement archive was authorized.

## Judging assessment and demo

Indicative engineering judgment: framing 18/20 for explicit buyer and costs; technical 20/25 for real fitted inference and unresolved release provenance; usability 13/15 for the new end-to-end intake flow; responsibility 12/15 for explicit exposure, uncertainty and evidence limitations; demo 4/5 for the browser rehearsal. Hidden performance (20%) is unscored. These estimates are unofficial.

For the jury, open one official product, inspect its weekly base components, then raise shortage cost from 1 to 3 for SKU-0LNJNANY. Show the order moving from 2,368 to 3,189 units and the six allocations reconciling. Compare the two review queues. Enter a new launch under New product input, validate, generate the separately labelled forecast and export its eight weeks. Compare assumed unit costs and expected shortages with the alternative order. The protected catalogue remains available throughout.
