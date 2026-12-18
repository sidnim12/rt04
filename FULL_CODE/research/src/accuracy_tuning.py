"""Select a CatBoost configuration on the 2024 tuning cohort before recalibration."""
from pathlib import Path
from time import perf_counter
import numpy as np
import pandas as pd
from catboost import CatBoostRegressor
from .config import TREE
from .data import OUT,read,features,eligible,CAT
from .folds import DATES,ENDS
from .gower import nearest,gower
from .score import evaluate,frame
from .uncertainty import bands

out=OUT/"accuracy"
a,y,*pack=read()
weekly=features(a,pack[1])
h=a.loc[y.index]
library={}
for date,g in h.groupby("launch_date"):
    bank=h[eligible(h,date)]
    if bank.empty:
        continue
    ix,w=nearest(gower(g,bank)[0],12)
    library.update(zip(g.index,(y.loc[bank.index].to_numpy().sum(1)[ix]*w).sum(1)))
candidates=[(4,100,.08,3),(4,240,.05,5),(6,160,.08,3),(6,240,.05,8),(8,120,.06,8)]
inner=[]
predictions=[]
quarters=[]
elapsed=0
for i in range(7):
    bank=h[eligible(h,DATES[i])]
    g=a[(a.launch_date>=DATES[i])&(a.launch_date<ENDS[i])]
    ix,w=nearest(gower(g,bank)[0],12)
    X=weekly.loc[bank.index].copy()
    X["neighbor"]=X.index.map(library)
    T=weekly.loc[g.index].copy()
    T["neighbor"]=np.repeat((y.loc[bank.index].to_numpy().sum(1)[ix]*w).sum(1),8)
    for depth,it,lr,reg in candidates if i==0 else [winner]:
        start=perf_counter()
        config=dict(TREE,depth=depth,iterations=it,learning_rate=lr,l2_leaf_reg=reg)
        model=CatBoostRegressor(**config).fit(X,np.log1p(y.loc[bank.index].to_numpy().ravel()),cat_features=CAT+["imd_season"])
        mid=np.expm1(model.predict(T)).clip(0).reshape(-1,8)
        elapsed+=perf_counter()-start
        if i==0:
            truth=y.loc[g.index].to_numpy()
            inner.append(dict(depth=depth,it=it,lr=lr,reg=reg,wape=abs(mid-truth).sum()/truth.sum()))
        else:
            predictions.append(mid)
            quarters.append(g.index)
    if i==0:
        pd.DataFrame(inner).to_csv(out/"depth_grid.csv",index=False)
        winner=candidates[int(np.argmin([v["wape"] for v in inner]))]
ratio=y.loc[quarters[0]].to_numpy()/predictions[0].clip(1)
raw=np.concatenate(predictions[1:5])
ids=quarters[1].append(quarters[2:5])
truth=y.loc[ids].to_numpy()
draws=raw[:,None,:]*ratio
q=bands(draws)
r=evaluate("rolling","tuned_neighbor",ids,q,truth,draws)
r.update(raw_wape=abs(raw-truth).sum()/truth.sum(),fit_predict_seconds=elapsed)
pd.DataFrame([r]).to_csv(out/"tuned_neighbor_metrics.csv",index=False)
frame(ids,q).assign(raw=raw.ravel(),actual=truth.ravel()).to_csv(out/"tuned_neighbor.csv",index=False)
frame(quarters[-1],bands(predictions[-1][:,None,:]*ratio)).to_csv(out/"tuned_neighbor_incoming.csv",index=False)
