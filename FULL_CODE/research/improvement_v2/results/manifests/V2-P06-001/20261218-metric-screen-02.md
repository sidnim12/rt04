# V2-P06-001 · 20261218-metric-screen-02

The six-arm Phase 6 screen ran on Windows 11 build 26300 with Python 3.12.13. The staged inputs passed all eight organizer fingerprints and the control matched the historical archive. The 52 inner fits took 128.71 seconds and the 24 outer fits took 54.46 seconds. The local evidence directory is `research/improvement_v2/results/runs/V2-P06-001/20261218-metric-screen-02/`.

- Source base `c7b3826a6e15fa6434cb74b07e6fc20e5ecb0756`. Runner SHA-256 `45d80772930365f6fdd6cfa679971d835c1047c696cc2cde86ac07b68accae17`. Configuration SHA-256 `0e9fbb7f5f50e4027823f1aa9bd6a43173b6382a1fe3201be5ec001f4c6489da`. [Runner, configuration and launch commands](../../../experiments/V2-P06-001/README.md)
- NumPy 2.5.5, pandas 3.1.2, SciPy 1.18.1, CatBoost 1.2.10, LightGBM 4.7.0, scikit-learn 1.10.0, seed 42 and four learner threads. Python loaded scikit-learn from the isolated dependency directory and joblib 1.6.0 and threadpoolctl 3.8.0 from their local wheel archives. Shell variables `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS` and `NUMEXPR_NUM_THREADS` were set to `1`.
- The exact invocation used `20261218-metric-screen-02` as `$rt04Run` in the registration. Official CLI scoring used `historical_control.csv` and `historical_season_sub.csv` with `--truth rolling_truth_clusters.csv`. The 16,224 truth rows come from the supplied cluster sales and aggregate to the national panel. The scorer SHA-256 is `4c5a5fa0161ba91f112f3dc2b96db9dc41c0275ee0544c5f7d194484d63f2da4`. [Organizer input manifest](../../../../outputs/inputs.sha256)

| Local run artifact | SHA-256 |
| --- | --- |
| `inner.csv` | `9bec24b211f566ed061eb51293dd9775b030b7fe2336c14681f27c4b0a9abdee` |
| `selection.json` | `8d2db69ecab50de45c82b28d2c99abb5c32c8605150af0aca04984943cfa4f9f` |
| `metrics.csv` | `cd6fd9536f1a8ea7b7deaa5df05ac399cb5bbcba9619f81c4033ea8311758f98` |
| `gates.csv` | `5f5e41498062d4f10726fc3c11fce45af8327b495a8abe8a78e439598b554947` |
| `historical_control.csv` | `e18b5dd85b49621baa88024644020f0bd4f7dd046ac80e5557134db23027152b` |
| `historical_season_sub.csv` | `5271dc3319f09d801f87fb71055087460ff755486cfb562098cbb212248cf339` |
| `rolling_truth_clusters.csv` | `a62afe44eb01ca72b6f900659f663a4f6e684887c5bd5a56d65daffa6846fbe9` |
| `incoming_control.csv` | `331b14d054f4ac304c1e9e55e5c23d8a37d8b1e86a9d595cb2e91cd7f4d4b8b0` |
| `incoming_season_sub.csv` | `29457cf177fdc0adcdc6fb81f5658bfb782a73b55ed64ffef8e8491eb68216db` |

The run folder also has the two official scorer JSON reports, calibration ratios and incoming scenario totals for each arm. [Results and decision](../../../PHASE6_METRIC_RESULTS.md)
