# Repeat the study

Use the Test worktree root. Python 3.13.14 on Windows was used. For a fresh checkout, obtain the [organizer pack](https://www.zenith2k26.tech/problem-statements/?id=RT-04) and place data/, baseline/baseline.py and evaluate.py beside this branch's root README. Keep the pack README separately. Compare the eight input hashes with [inputs.sha256](outputs/inputs.sha256) before a rerun. No pretrained weights are needed.

~~~powershell
python -m venv .lab
.\.lab\Scripts\python.exe -m pip install -r requirements.txt
.\.lab\Scripts\python.exe -X utf8 -m research.src.reproduce
~~~

The existing worktree already has the environment and pack. Only the last command is needed there. It regenerates the research tables, local intermediates, figures, notebooks and submission CSVs in place. Preserve any manual edits to generated files separately. The baseline writes to submission first. Its files are copied to outputs/local before the research candidate replaces them.

- NumPy and pandas handle trajectories and tables. CatBoost fits CPU models. Matplotlib draws figures. Pytest and the Jupyter kernel, nbformat and nbclient run checks and notebooks. The lock includes PDF inspection and transitive packages.
- [Frozen protocol](protocol.md) and [settings](src/config.py) define dates, grids, costs and seeds. [Entry point](src/reproduce.py) shows the exact sequence. Run individual modules from the same root with python -m research.src.NAME.
- Read notebooks 01 through 12 in order. The earlier EDA is preserved locally as 01_data_exploration.ipynb. The executed verification notebook summarizes it. Run python -m research.src.notebooks to refresh after generating local arrays.
- [All metrics](experiment_results.csv) include loss per SKU, marginal frequencies, width and pinball. [Paired comparisons](outputs/paired.csv), [segments](outputs/groups.csv), [timings](outputs/timings.csv) and [plots](outputs/figures) support the [reports](reports).
- new, dev and test mean unknown launches, organizer practice and the internal 2026 holdout respectively. The latter two have observed outcomes. No hidden answers were used. new_buys.csv gives total scenario mean, 10th, 50th and 90th percentiles and width. Each policy has probabilities of positive shortage or excess, expected units short or left, and expected cost. Buy quantities use equal costs, shortage_priority uses 3 to 1 and leftover_priority uses 1 to 3.
- [Explanations](outputs/new_explanations.csv) summarize the largest average signed effects. [Weekly contributions](outputs/new_drivers.csv) plus intercept recover log(1 + predicted units) before scenario calibration. [Review](outputs/review.csv) ranks absolute exposure.
- Generated arrays in outputs/*.npz, neighbor evidence and raw-error diagnostics in outputs/local, organizer files and virtual environments stay local. Each SPLIT_evidence.csv includes both attribute sets, neighbor IDs, distance, normalized weight, original and shifted curves and weekly weighted estimates. SPLIT.npz holds the other point models and diagnostics. SPLIT_draws.npz retains complete scenarios.
- The independent research layout is intentionally separate from the proposed submission archive. Do not merge this branch wholesale into main.

## Advanced research

The research branch is Test in sidnim12/rt04. The earlier base files are preserved. From the same root, after the original reproduce command, run the following with the environment containing requirements.txt.

~~~powershell
.\.lab\Scripts\python.exe -X utf8 -m research.src.research2
~~~

The second pass runs [audit](src/audit2.py), rolling [fits](src/folds.py), [combined screen](src/combine.py), saved prediction checks, scoring, policies, paired comparisons, benchmarks, notebooks 13–21 and tests. Use [protocol](advanced_protocol.md) for eligibility and [settings](src/config.py), [dates and costs](src/folds.py) and [distance parameters](src/gower.py) for configuration. The code uses the active Python environment. This worktree was run with the existing sibling research environment at ../Zenith-Test/.lab/Scripts/python.exe.

[Advanced tables](outputs/advanced) use suffix 0 for ordinary evaluation and 1 through 4 for the exclusions listed in levels.csv. Scores summarize pooled rows, origins shows separate periods and segments gives subgroup metrics. See times.csv, inner.csv, pairs.csv, cost_delta.csv, regret.csv and portfolio.csv for the experiment log. The file rolling_predictions.csv contains research forecasts only. The official candidate CSVs remain unchanged.
