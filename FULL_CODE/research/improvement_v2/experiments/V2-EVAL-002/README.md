# V2-EVAL-002 · Cohort integrity and scale diagnosis

**Hypothesis.** The pack has no later labeled launch cohort than the inspected rolling panel. In the reproducible Phase 7 benchmark, the highest actual-volume quartile has a greater underforecast than the lowest quartile before X3 and after X3. Reproduce the public organizer development baseline from its published recipe and measure the change when complete label maturity is imposed. This comparison tests chronology, not an alternative release.

**Comparison and gates.** Reconcile all replay SKU keys to origin, training maturity, and official truth. Require the original organizer development metrics to match `research/outputs/baseline.json` within 0.000001. Count eligible complete launch curves and verify the stored Phase 7 training/target lists at each origin. Quantile slices contain whole SKUs and report volume, bias and WAPE for raw and calibrated projections. Record actual-volume quartiles as retrospective diagnostics and mature training-only scale support where relevant. Confirm the scale hypothesis only if high-quartile bias is lower than low-quartile bias in both representations. Assert that the launch-Monday bootstrap paths are aligned with the four origins. No promotion or candidate selection follows this audit.

**Execution.** From repository root, use the same pinned organizer manifest, research revision and dependencies as [V2-EVAL-001](../V2-EVAL-001/README.md). The script uses the unchanged official evaluator and the organizer's pure functions. It does not invoke the organizer CLI, which writes forecasts into the submission directory. Python 3.12.12, four numeric-library threads, seed 42, 3,000 paired launch-Monday draws, zero learner fits, two organizer summary fits, 120 seconds and 32 MiB maximum new output. Stop if inputs, exact keys or baseline control checks fail. The run saves the invoked source and parent forecast hash.

```powershell
.venv/Scripts/python.exe -B -X utf8 research/improvement_v2/experiments/V2-EVAL-002/run.py research/improvement_v2/results/runs/V2-EVAL-001/20261218T170000Z-04 research/improvement_v2/results/runs/V2-EVAL-002/20261218T171000Z-02
```

| Criterion | Evidence and limits |
| --- | --- |
| Problem framing | Establish the eight-week cold-start comparison and report underforecasting for large launches. |
| Technical soundness | Separate the organizer recipe from the protocol's stricter maturity comparison and record matched exact keys. |
| Hidden-test performance | Separate historical evidence and current input availability from hidden truth. |
| Real-world usability | Quantify scale risk for interpreting buyer quantities. No order policy change. |
| Responsibility | Label actual-scale slices as retrospective and compare with a launch-time forecast scale slice. |
| Demo | Provide documented, reproducible explanations of limits. Browser and packaging acceptance remain open. |
