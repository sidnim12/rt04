# V2-P01-001 descriptive run manifest

Base source revision `58aa223686786f70393896c5878598f0a7b3046d` plus the uncommitted experiment definitions linked here. CPython 3.12.12, pandas 3.1.2, NumPy 2.5.5 on Windows. Each of the two commands ran sequentially in one Python process with one numerical thread and zero model fits. The first script recorded 0.816 seconds for input checks and summary assembly. The second command used the same pinned inputs and reviewed source. The phase stayed within its 20-minute and 20 MiB limits.

- [Design and exact command](../../../experiments/V2-P01-001/README.md)
- [Configuration and reference hashes](../../../experiments/V2-P01-001/configuration.json) · SHA-256 `31393f181f8cc7091dfd4cfa442fa82425a3b2c49103fe1258e8774d782f08fc`
- [Analysis implementation](../../../experiments/V2-P01-001/diagnose.py) · SHA-256 `236f5915009db67541f7fe6cfe54aea986b06f46ce3826b7057e846e36bf207a`
- [Post hoc calendar contrast, command and method](../../../experiments/V2-P01-001/SEASON_FOLLOWUP.md) · [Implementation](../../../experiments/V2-P01-001/season_followup.py) · SHA-256 `1437e0299c5994ab49371775614a5d671a8bfbea306a9e222ab936fc3bbb60b7`

| Local artifact | Role | SHA-256 |
| --- | --- | --- |
| [paired.csv](../../runs/V2-P01-001/20261216T184700Z-01/paired.csv) | Full-panel and per-origin complementarity and concentration | `a7460f3b6361c339627912064657e795324b6c3c866a5a7b2749842cf04a18a7` |
| [slices.csv](../../runs/V2-P01-001/20261216T184700Z-01/slices.csv) | Raw and P50 volume, category, period, lifecycle week and launch attribute slices | `791ccb9a5b3c6d13cc6c132d169387aebcd55fd8918765732c2f7c1273a2348d` |
| [launch_signals.csv](../../runs/V2-P01-001/20261216T184700Z-01/launch_signals.csv) | Flagged and complement populations and absolute/directional errors | `ead692d58ff4388ad99a9f1dd5d15d239ad772c252af2f9d26be3067fcc4f39d` |
| [evidence.json](../../runs/V2-P01-001/20261216T184700Z-01/evidence.json) | Exact environment, input hashes, cohort provenance and uncertainty | `d0d91452e7dc11f56f7beb77982eeff875e84f8b6eda0ce18662f958b73a81ba` |
| [transition_by_origin.csv](../../runs/V2-P01-001/20261216T184920Z-02/transition_by_origin.csv) | Post hoc transition subgroup counts, bias and WAPE | `bc5c2a9e3fe5e7a9d87e983fd5317a06797056dd0d41e61e3405e3fd0450e954` |
| [transition_evidence.json](../../runs/V2-P01-001/20261216T184920Z-02/transition_evidence.json) | Origin-standardized estimates and usable draws | `28ab7541c34665e38354f2663085cc3157ee9218a19f184a8adb3dd2878b020d` |

The two run directories are local-only. The scientific raw archive and the full team archive are also local-only, pinned in the [configuration](../../../experiments/V2-P01-001/configuration.json). Recover those files by matching the recorded hashes before attempting to reproduce all comparisons. The scientific and performance P50 archives are tracked. [Persistent findings](../../../ERROR_ANALYSIS.md)
