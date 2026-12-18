"""Run the pre-registered historical confidence diagnostic from the research checkout."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import evaluate
from purchase import recommend
from research.src.data import read, eligible
from research.src.gower import gower
from research.src.uncertainty import bands

dest = Path(__file__).resolve().parent
parent = dest.parent / "results/runs/V2-EVAL-001/20261218T170000Z-04"
attrs, truths, _, _, _, _, ids = read()
history = attrs.loc[truths.index]
weekly = pd.read_csv(parent / "historical_shape.csv")
paths = np.load(parent / "historical_paths.npz")
results = []
parts = []
for origin, fold in weekly.groupby("origin", sort=False):
    keys = fold.sku_id.drop_duplicates()
    scenarios = paths[origin]
    projected = bands(scenarios)
    np.testing.assert_allclose(projected.reshape(-1,3), fold[["p10","p50","p90"]], rtol=1e-12)
    totals = scenarios.sum(axis=2)
    actual = fold.actual_units.to_numpy().reshape(-1,8)
    distance = gower(attrs.loc[keys], history[eligible(history, origin)])[0].min(axis=1)
    widths = np.ptp(np.quantile(totals,[.1,.9],axis=1),axis=0)
    error = abs(actual-projected[:,:,1]).sum(axis=1)/actual.sum(axis=1).clip(1)
    table = pd.DataFrame(dict(sku_id=keys, distance=distance, width=widths, error=error))
    row = {"origin":origin}
    for rank in ("distance","width"):
        row[rank] = table.sort_values([rank,"sku_id"],ascending=[False,True]).head(10).error.mean()
    for under,over in [(1,1),(3,1),(1,3)]:
        buys=np.array([recommend(t,under,over).units for t in totals])
        delta=actual.sum(axis=1)-buys
        row[f"loss_{under}_{over}"]=float((under*delta.clip(0)+over*(-delta).clip(0)).mean())
    results.append(row)
    parts.append(fold.assign(novelty=np.repeat(np.where(distance==0,"exact","nonexact"),8)))
weekly=pd.concat(parts).join(attrs[["season","sub_category","marketing_spend_flag"]],on="sku_id")
weekly["volume"]=weekly.sku_id.map(pd.qcut(weekly.groupby("sku_id").actual_units.sum(),4,labels=False))
slices=[]
for field in ["week_number","sub_category","season","marketing_spend_flag","volume","novelty"]:
    for value,group in weekly.groupby(field):
        score=evaluate.score(group[["sku_id","week_number","p10","p50","p90"]],group[["sku_id","week_number","actual_units"]])
        row=dict(field=field,value=value,n=len(group),score=score["primary_score"],**score["components"],
                 bias=score["diagnostics"]["bias_p50_vs_actual"])
        for tau,col in [(0.1,"p10"),(0.5,"p50"),(0.9,"p90")]:
            delta=group.actual_units-group[col]
            row[col+"_pinball"]=np.maximum(tau*delta,(tau-1)*delta).mean()
        slices.append(row)
pd.DataFrame(slices).to_csv(dest/"historical_slices.csv",index=False)
scores=pd.DataFrame(results)
scores.to_csv(dest/"ranking_validation.csv",index=False)
print(scores.to_string(index=False))
orders=pd.read_csv(parent/"phase39/data/demo/inner_blend_orders.csv").set_index("sku_id").loc[ids]
orders["distance"]=gower(attrs.loc[ids],history)[0].min(axis=1)
for field,action in [("width","Review shortage and leftover costs"),("distance","Check specifications against historical comparables")]:
    queue=orders.reset_index().sort_values([field,"sku_id"],ascending=[False,True]).head(10).copy()
    queue["rank"]=range(1,11)
    queue["action"]=action
    queue[["rank","sku_id","name","distance","width","relative_width","unseen","action"]].to_csv(dest/(field+"_queue.csv"),index=False)

