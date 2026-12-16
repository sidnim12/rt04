"""Audit persisted predictions and construct descriptive diagnostics after the screen."""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from .data import OUT
from .score import ev
from pathlib import Path

out = OUT / "accuracy"
board = pd.read_csv(out/"comparison.csv").set_index("model")
base = pd.read_csv(out/"incumbent.csv")
history = pd.read_csv("data/sku_attributes_history.csv").set_index("sku_id")
errors = {}
for name, row in board.iterrows():
    p = pd.read_csv(out/(name+".csv"))
    keys = ["sku_id","week_number"]
    assert p[keys].equals(base[keys]) and p.actual.equals(base.actual)
    assert len(p)==2704 and p.sku_id.nunique()==338 and not p.duplicated(keys).any()
    y = p.actual.to_numpy()
    assert abs(abs(y-p.raw).sum()/y.sum()-row.raw_wape)<1e-8
    score = ev.score(ev.validate_submission(p),p[keys].assign(actual_units=y))
    assert score["primary_score"]==row.primary
    incoming = ev.validate_submission(pd.read_csv(out/(name+"_incoming.csv")))
    assert len(incoming)==1200 and set(incoming.sku_id)==set(pd.read_csv("data/new_skus.csv").sku_id)
    errors[name]=p.p50-y
groups = pd.read_csv(out/"segments.csv").query("model=='incumbent'")
fig,axes = plt.subplots(2,3,figsize=(15,9),layout="constrained")
for ax,field in zip(axes.flat,["sub_category","price_band","launch_month","week_number"]):
    view=groups[groups.field==field].set_index("value")
    view.wape.plot.bar(ax=ax,title="WAPE by "+field.replace("_"," "),color="#375e81")
    ax.set_xlabel("")
axes.flat[4].scatter(base.actual,base.p50,s=4,alpha=.3)
axes.flat[4].plot([0,base.actual.max()],[0,base.actual.max()],color="grey")
axes.flat[4].set(xlabel="Observed units",ylabel="P50 units",title="Weekly forecasts")
axes.flat[5].scatter(board.wape,board.primary)
axes.flat[5].set(xlabel="WAPE",ylabel="Official score",title="Pooled candidate results")
fig.savefig(out/"diagnosis.png",dpi=135)
corr=pd.DataFrame(errors).corr()
corr.to_csv(out/"error_correlations.csv")
period=pd.read_csv(out/"periods.csv").pivot(index="origin",columns="model",values="wape")
fig,axes=plt.subplots(2,2,figsize=(13,9),layout="constrained")
for ax,names,title in [(axes[0,0],["incumbent","raw_mae","raw_rmse","poisson"],"Training objectives"),(axes[0,1],["incumbent","lgb","xgb","blend"],"Boosting and blend"),(axes[1,0],["incumbent","price","momentum","neighbor","novelty"],"Historical features"),(axes[1,1],["incumbent","residual","depth4","selective"],"Corrections and depth")]:
    period[names].plot(ax=ax,marker="o",title=title,ylabel="WAPE",rot=10)
fig.savefig(out/"stability.png",dpi=135)
print(f"Verified {len(board)} rolling forecasts and {len(board)} incoming files")
