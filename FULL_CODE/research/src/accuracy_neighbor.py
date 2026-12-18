"""Fit a richer K1 challenger with leakage-safe neighbour curves and dispersion."""
import numpy as np
import pandas as pd
from catboost import CatBoostRegressor
from time import perf_counter
from .config import TREE
from .data import OUT, CAT, read, features, eligible
from .folds import DATES, ENDS
from .gower import gower, nearest, ess
from .score import frame,evaluate
from .uncertainty import bands
from .decisions import buy,cost
from .config import COSTS

out=OUT/"accuracy"
a,y,_,calendar,*_=read()
h=a.loc[y.index]
f=features(a,calendar)
def summary(g,bank):
    d,c,_=gower(g,bank)
    ix,w=nearest(d,12)
    curves=y.loc[bank.index].to_numpy()[ix]
    totals=curves.sum(-1)
    curve=(curves*w[:,:,None]).sum(1)
    result=pd.DataFrame(index=g.index)
    result["similar_total"]=(totals*w).sum(1)
    result["similar_median"]=np.median(totals,axis=1)
    result["similar_spread"]=np.quantile(totals,.75,axis=1)-np.quantile(totals,.25,axis=1)
    result["closest"]=d.min(1)
    result["effective"]=ess(w)
    result["overlap"]=(np.take_along_axis(c,ix,1)*w).sum(1)
    result=result.loc[result.index.repeat(8)].copy()
    result["similar_week"]=curve.ravel()
    return result
historic=[]
for date,g in h.groupby("launch_date"):
    bank=h[eligible(h,date)]
    if len(bank):
        historic.append(summary(g,bank))
combined=f.copy()
earlier=pd.concat(historic)
for col in earlier:
    combined[col]=np.nan
combined.loc[earlier.index.unique(),earlier.columns]=earlier.to_numpy()
rows=[]; importance=[]; elapsed=0
for i in range(1,7):
    bank=h[eligible(h,DATES[i])]
    g=a[(a.launch_date>=DATES[i])&(a.launch_date<ENDS[i])]
    T=f.loc[g.index].copy()
    stats=summary(g,bank)
    for col in stats:
        T[col]=stats[col].to_numpy()
    start=perf_counter()
    m=CatBoostRegressor(**TREE).fit(combined.loc[bank.index],np.log1p(y.loc[bank.index].to_numpy().ravel()),cat_features=CAT+["imd_season"])
    raw=np.expm1(m.predict(T)).clip(0).reshape(-1,8)
    elapsed+=perf_counter()-start
    importance.append(pd.Series(m.feature_importances_,index=T.columns,name=DATES[i]))
    if i==1:
        ratio=y.loc[g.index].to_numpy()/raw.clip(1)
        continue
    draws=raw[:,None,:]*ratio
    q=bands(draws)
    if i==6:
        frame(g.index,q).to_csv(out/"neighbor_curve_incoming.csv",index=False)
    else:
        rows.append((g.index,raw,q,draws))
ids=rows[0][0].append([r[0] for r in rows[1:]])
raw,q,draws=[np.concatenate([r[k] for r in rows]) for k in (1,2,3)]
truth=y.loc[ids].to_numpy()
r=evaluate("rolling","neighbor_curve",ids,q,truth,draws)
r.update(raw_wape=abs(raw-truth).sum()/truth.sum(),fit_predict_seconds=elapsed,bias=(q[:,:,1]-truth).sum()/truth.sum(),total_wape=abs(np.median(draws.sum(2),axis=1)-truth.sum(1)).sum()/truth.sum())
for u,o in COSTS:
    r[f"cost_{u}_{o}"]=cost(truth.sum(1),buy(draws.sum(2),u,o),u,o).mean()
pd.DataFrame([r]).to_csv(out/"neighbor_curve_metrics.csv",index=False)
frame(ids,q).assign(actual=truth.ravel(),raw=raw.ravel()).to_csv(out/"neighbor_curve.csv",index=False)
pd.DataFrame(importance).to_csv(out/"neighbor_importance.csv")
