# Phase 4 shared run · screen-01

Both registered arms ran with a shared five-origin replay of the verified control and 30 total fits. Use the exact command in the [registration](../../../experiments/phase4_sales/README.md). The local-only run directory is `research/improvement_v2/results/runs/phase4_sales/screen-01/`.

- Source base `29c1b42f084c3f827e8ea6adaad65fb9d80492d0`. The exact uncommitted source and configuration are in the [experiment folder](../../../experiments/phase4_sales/README.md). Source SHA-256 `d92f49829071744a96e7f0b626ad41a0fed42f7b85cc179931f7e0b0f0fd775c`. Configuration SHA-256 `9b804da15ea7a238d52837234be9a0dc5324fd19ad012cb0b2216a460d0b5d39`.
- Windows 11 build 26300, Intel64 family 6 model 165, CPython 3.12.12, NumPy 2.5.5, pandas 3.1.2, SciPy 1.18.1, CatBoost 1.2.10, LightGBM 4.7.0, seed 42. All [pinned hashes](../../../../outputs/inputs.sha256) passed and are recorded in `metadata.json`.
- This run scores purchase loss using the verified CLI's integer rule. The original archive used rounded scenario quantiles, so its costs differ slightly even though the controls' forecast bytes match.

| Artifact | SHA-256 |
| --- | --- |
| `control.csv` | `b87e24626d2cb2b77aa189f497ddad954916b10827510ba94a625a0df2c6b909` |
| `holiday.csv` | `b2b7c5e8718e050c387dbf69d9c2bf9eb44de63a5e52af16d19590ad7489018a` |
| `partial.csv` | `f1e4fc9536117d981aa5dff10fbd7d2a689f874ae67ae50fe170d068eb53c945` |
| `control_scenarios.npz` | `1db5e972990950d54b28cd1af64ea4600b30dd59925d154e4ebff9f8dbf62002` |
| `holiday_scenarios.npz` | `bfdb602eadad039bb63322372a7c846ee7be4126328db2995fe48c0568f2f42d` |
| `partial_scenarios.npz` | `9eaca3eaea3714d594e26e243f2139b88a0346cb6ef90404594c17149d704a91` |
| `metrics.csv` | `4f3d6b87ebbf5241b64394e1f54218b6c3bc8e63cd644b54f7c1baa502e7d087` |
| `paired.csv` | `182052c326dc2c6e8c5adc7ab5a06a35f59be090d36f6a4ce1a2557484c638a0` |
| `slices.csv` | `9ba573c81417d2bc53cd548a1e791e05b154f43cf3be7bdab7a361e61453a19c` |
| `support.csv` | `9b94f3044d347f737c61f152e752e2664abdb7b299fef9adb1e4162a5499bb06` |
| `timings.csv` | `7cd5a7f5dde4e770ccb5cb9c27ac7fe26b8393e14c461212f5464c2952adf753` |
| `metadata.json` | `f0ebf4ca2fccff997cfacd437a3955e10fbd7c546f5c9edc51da93513a6fcf65` |

The post-run folder also contains `gate_deltas.json` and the staged `buyer_example/scenario_totals.csv`. [Results](../../../HISTORICAL_SALES_REUSE.md)
