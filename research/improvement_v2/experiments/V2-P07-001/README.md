# V2-P07-001 · Full-history calendar lifts, Tweedie, seed bagging and age shape

**Requested 2026-12-18 by the user**, who asked the team to learn sale, festival, season and weather demand surges from the full sales history and to test three further accuracy ideas. The user directed optimization for the jury rubric.

**Control.** The adopted season-by-subcategory CatBoost/LightGBM blend with fixed X3 (V2-P06-002). The runner must reproduce its 2,704 historical rows and the 1,200-row submission before scoring any arm.

| Arm | Hypothesis |
| --- | --- |
| `lift` | About 73% of historical units were sold after launch week 8 and are unused by the forecast. A within-SKU ridge regression on every complete national week before the origin estimates subcategory lifts for festive sale, end-of-season sale, Diwali, Navratri, wedding season and national holiday weeks, plus season-by-subcategory levels. The summed lift is one numeric feature. |
| `shape` | The same fit gives an age-by-category decay curve from complete lifetimes, net of calendar effects, as one numeric feature. |
| `lift_shape` | Both features together. |
| `tweedie` | A Tweedie objective (power 1.5) on raw units replaces RMSE on `log1p(units)`. The log target predicts a geometric-mean-like value, which is a candidate cause of the −21% high-volume bias. |
| `bag5` | Five seeds per learner, with 0.8 row and column subsampling for LightGBM, averaged in units. |

**Leakage control.** The lift index uses only weeks that ended before the forecast origin. It is refitted at every origin. Product fixed effects keep product popularity out of the calendar terms.

**Selection.** Arms that lower pooled raw weekly WAPE by at least 0.0025 on the two 2024 inner cohorts are selected. If two or more qualify, their union is also scored. On the outer panel, every arm, the union and one launch-quarter routed variant are scored with the unchanged evaluator logic and a 3,000-draw paired launch-Monday bootstrap. The routed variant keeps the control for October–December launches and uses the selected challenger otherwise, following the Phase 4 finding that October-quarter launches lost score with a holiday feature. All 150 incoming SKUs launch from July to September 2026, so routing does not change the incoming forecast.

**Command**

```bash
PYTHONPATH="$(pwd)" .venv/Scripts/python.exe -B -X utf8 research/improvement_v2/experiments/V2-P07-001/run_screen.py --output-dir research/improvement_v2/results/runs/V2-P07-001/<run-id>
```

Dependencies are pinned in [configuration.json](configuration.json). The outer cohorts were previously inspected, so outer results are historical evidence, not a fresh holdout.
