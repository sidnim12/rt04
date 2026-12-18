# V2-EVAL-001 · Reference reconstruction

The evaluator specification explicitly approves a provisional Phase 8. Use the EVAL experiment namespace because the later release history already uses numbered Phase 8 for a separate calibration screen. This first experiment follows the [protocol](../../EXPERIMENT_PROTOCOL.md) and the [judging checklist](../../../../JUDGING_REQUIREMENTS.md).

**Hypothesis.** The frozen Phase 7 builder reproduces the adopted national and buyer artifacts and the reported historical metrics from the pinned organizer pack. The Phase 39 release commit should have an internally coherent saved snapshot. Compare each result with its own frozen reference. The older active branch's Phase 5 snapshot is a third provenance record.

**Acceptance.** Match all eight pinned inputs and exact forecast, buyer and allocation keys. Report matching file hashes separately from numeric agreement. Require absolute tolerance 0.0001 and relative tolerance 0.000001 for rebuilt numeric CSV fields, with exact labels and order quantities. Require agreement within 0.000001 of the registered primary, WAPE, coverage and interval scores. Confirm 123 ordered Phase 7 calibration paths, 369 Phase 39 saved total scenarios, 750 purchase checks per release, 900 coherent regional buy rows per release and exact membership and rank of the existing width review. Score the tracked Phase 7 development forecast independently and check whether its results support the values cited as public development metrics.

**Cohorts.** Reproduce January–April 2025 calibration and four historical July 2025–April 2026 origins. Verify complete eight-week label maturity and train–target SKU disjointness. Incoming July–September 2026 forecasts receive format and buyer checks. This is a reproduction with zero new candidate fits or selection. Inspect the legacy age-shape implementation against the current per-training-row feature availability rule separately.

**Execution.** Use repository root in PowerShell and an unused output directory. The runner snapshots the exact uncommitted source and configuration, archives the pinned Phase 7 source subset, copies and fingerprints the pack, and checks snapshots and replay in that scratch source tree. The archived builder only writes to an explicit new output folder. Imported modules create the research output directories inside the scratch tree.

```powershell
.venv/Scripts/python.exe -B -X utf8 research/improvement_v2/experiments/V2-EVAL-001/run.py research/improvement_v2/results/runs/V2-EVAL-001/20261218T170000Z-04
```

**Budget and stop.** One builder replay and one historical/component replay, up to 18 learner fits, four learner and numeric-library threads, 900 seconds for the audit and 320 MiB for the run directory. No network or hidden truth. Stop on incompatible dependencies, failed integrity assertions, missing mandatory inputs or a budget breach. Preserve each failed attempt and retry a verified audit defect in a new folder. Phase 39 source training and historical reconstruction require the release builder and its upstream intermediates. Saved-snapshot checks cannot substitute for those steps.

| Judging criterion | Evidence sought and gap |
| --- | --- |
| Problem framing | Check eight-week buyer decisions under five cost pairs. Costs remain hypothetical. |
| Technical soundness | Verify source and pack provenance, fold integrity, calibration and exact or numeric parity. |
| Hidden-test performance | Confirm valid incoming forecasts. Historical cohorts were inspected and hidden truth is unavailable. |
| Real-world usability | Check orders, explanations, risk queue and national-to-cluster conservation. |
| Responsibility | Check ranking dependence and unseen-attribute representation, and distinguish historical, development and incoming evidence. |
| Demo | Confirm snapshot coherence and evaluator format. Live demonstration is a later workstream. |
