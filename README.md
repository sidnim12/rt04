# Zenith RT-04 purchase engine

Compute an initial stock order from the team blend's eight-week demand scenarios. Set a cost per unit short and per unit left over. The result includes the order, expected loss, expected shortage and leftovers, and the fraction of scenarios where demand exceeds the order.

~~~powershell
python -m pip install -r requirements.txt
python decide.py SKU-0LNJNANY --shortage-cost 3 --leftover-cost 1
python -m unittest discover -s tests
~~~

The snapshot contains 123 scenario totals for each of 150 synthetic products. The weekly forecast stays fixed as costs change. The purchase code compares the adjacent whole-unit quantities around the empirical cost-weighted quantile and returns the one with lower expected loss.

The saved research CSVs under data/demo include weekly forecasts, explanations, a review list and balanced regional allocations. Scenario totals were regenerated from the team blend at Test commit 67e78dd. To regenerate them, prepare that research checkout and its organizer inputs, then run this command using its research Python environment.

~~~powershell
python export_scenarios.py ../rt04-Test data/demo/scenario_totals.csv
~~~

This engine is the purchase calculation for the planned React experience. [Research evidence](https://github.com/sidnim12/rt04/tree/Test)
