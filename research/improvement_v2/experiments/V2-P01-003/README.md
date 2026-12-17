# V2-P01-003 · Team candidate reproducibility and delivery check

The provenance investigation found no original trained configuration, producing code, or ordered calibration inputs for the frozen 75/25 archive. Keep that artifact as the performance reference and the original CatBoost as the scientific reference. This approved fallback replays the existing CatBoost/LightGBM candidate once. It makes no accuracy intervention.

Run from the research checkout with Python 3.12.12 and the versions in `configuration.json`. The wrapper verifies fingerprints, stages the unchanged production source files and organizer inputs in a new `FULL_CODE` directory, and runs the unchanged team experiment there. The existing seven snapshots fit CatBoost, XGBoost, and LightGBM once each. XGBoost remains in the original inner weight selection. Confirm the registered 50/50 CatBoost/LightGBM result, official metrics and saved forecast parity before marking the candidate verified.

The replay preserves the original research export for parity. The isolated buyer snapshot uses the existing CLI's integer expected-loss rule consistently across all exported costs, review quantities, and cluster allocation. Store the full joint weekly scenarios plus scenario totals and the ordered X3 multipliers. Verify all 1,200 forecast and explanation keys, the 150 buy rows, the ten named review rows, the 900 allocation keys, and exact order-to-allocation conservation. Check the two named historical references and submission files before and after. Do not copy any replay files into the repository submission directory.

Use the original shared verification tolerances of relative `1e-7` and absolute `1e-8` for incoming predictions and reported historical metrics. Historical rolling rows are also compared to the available archived team row file on exact keys and truth. Use one replay process, four threads per learner, at most 21 fits, 20 minutes wall time and 50 MiB of new output including staged source and pack inputs. Stop on source, cutoff, archive parity, or budget failure. Historical performance is already inspected. No promotion or final package is part of this check.

```powershell
.\.venv\Scripts\python.exe -B research/improvement_v2/experiments/V2-P01-003/verify_candidate.py --run-dir research/improvement_v2/results/runs/V2-P01-003/20261216T195500Z-01
```
