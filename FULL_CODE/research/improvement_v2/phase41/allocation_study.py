from pathlib import Path
import numpy as np
import pandas as pd
from purchase import recommend
from research.src.data import read, eligible
from research.src.decisions import allocate

dest = Path(__file__).resolve().parent
run = dest.parent / "results/runs/V2-EVAL-001/20261218T170000Z-04"
attrs, truth, regional, *_ = read()
hist = attrs.loc[truth.index]
volume = pd.DataFrame(regional.sum(1), index=hist.index)
weekly = pd.read_csv(run/"historical_shape.csv")
rows = []
with np.load(run/"historical_paths.npz") as paths:
    for origin, block in weekly.groupby("origin", sort=False):
        targets = block.sku_id.drop_duplicates()
        bank = hist[eligible(hist,origin)]
        orders = np.array([recommend(t,1,1).units for t in paths[origin].sum(axis=2)])
        base, variant = [], []
        for sku in targets:
            product = attrs.loc[sku]
            group = bank[bank.sub_category.eq(product.sub_category)]
            if group.empty:
                group = bank
            prior = volume.loc[group.index].mean()
            recent = volume.loc[group[group.season.eq(product.season)].index].sum()
            base.append(prior/prior.sum())
            values = recent + 20*prior
            variant.append(values/values.sum())
        actual = volume.loc[targets].to_numpy()
        row = {"origin":origin,"n":len(targets)}
        for name, shares in [("base",base),("variant",variant)]:
            units = allocate(orders,np.array(shares))
            assert np.array_equal(units.sum(1),orders)
            row[name] = int(abs(units-actual).sum())
        rows.append(row)
df = pd.DataFrame(rows)
df.to_csv(dest/"allocation_results.csv",index=False)
print(df.to_string(index=False), (df.variant.sum()/df.base.sum()-1))
