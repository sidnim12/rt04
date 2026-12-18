# RT-04 · CatBoost/LightGBM buyer rehearsal

This is an isolated candidate preview. Install the pinned requirements in a Python 3.12.12 environment. Place the organizer pack's six CSVs in \`FULL_CODE/data/\` and the original \`baseline.py\` and scorer in the locations described by \`FULL_CODE/inputs.sha256\`. Keep pack data and local environments outside release commits. The rehearsal staging command copies these files privately to check the generator in a clean directory.

From \`FULL_CODE\`, install \`requirements.txt\` and \`research/accuracy_requirements.txt\`. Run the generator once into a fresh output directory.

~~~powershell
python -B generate_candidate.py --output-dir ../rehearsal
python -B evaluate.py --submission ../rehearsal/candidate/forecasts.csv --check-only
New-Item -ItemType Directory -Force data/demo
Copy-Item ../rehearsal/candidate/scenario_totals.csv data/demo/scenario_totals.csv
python -B decide.py SKU-0LNJNANY --shortage-cost 3 --leftover-cost 1
~~~

Use \`rehearsal/candidate/\` for buyer evidence. \`forecasts.csv\` contains weekly national quantiles. The order table and CLI use the same integer expected-loss decision for illustrative shortage and leftover costs. Review priority is by the width of total demand scenarios, which can favor high-volume items. Attribute drivers describe the individual models before X3 and do not establish causal effects. Weekly forecasts and purchase totals share the same joint trajectories. The normalized regional allocation conserves the equal-cost national purchase. Four previously inspected historical periods support the archived comparison. The organizer alone can score the hidden test.

The preview excludes a selected submission. A release decision requires the organizer's current participant instructions, a clean-clone review with the intended data layout, and an authorized final archive.
