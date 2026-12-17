"""Select blend weights and estimate price-band correction on early OOT residuals."""
import numpy as np
import pandas as pd
from time import perf_counter
from catboost import CatBoostRegressor
from xgboost import XGBRegressor
from lightgbm import LGBMRegressor
from .config import TREE,COSTS
from .data import OUT,CAT,read,features,eligible
from .folds import DATES,ENDS
from .score import frame,evaluate
from .uncertainty import bands
from .decisions import buy,cost
out=OUT/"accuracy"
from .accuracy_buyers import drivers, export
out.mkdir(parents=True,exist_ok=True)
a,y,regions,calendar,clusters,*_=read()
h=a.loc[y.index]
f=features(a,calendar)
saved={}
ratios={}
elapsed=0
for i in range(7):
    start=perf_counter()
    bank=h[eligible(h,DATES[i])]
    g=a[(a.launch_date>=DATES[i])&(a.launch_date<ENDS[i])]
    X,T=f.loc[bank.index],f.loc[g.index]
    log=np.log1p(y.loc[bank.index].to_numpy().ravel())
    cb=CatBoostRegressor(**TREE).fit(X,log,cat_features=CAT+["imd_season"])
    p=[np.expm1(cb.predict(T)).clip(0).reshape(-1,8)]
    native=T
    X=pd.get_dummies(X,dtype=float)
    T=pd.get_dummies(T,dtype=float).reindex(columns=X.columns,fill_value=0)
    models=[XGBRegressor(n_estimators=160,max_depth=4,learning_rate=.08,n_jobs=4,random_state=42),LGBMRegressor(n_estimators=160,num_leaves=15,learning_rate=.08,n_jobs=4,random_state=42,verbosity=-1)]
    for m in models:
        p.append(np.expm1(m.fit(X,log).predict(T)).clip(0).reshape(-1,8))
    elapsed+=perf_counter()-start
    if i==0:
        truth=y.loc[g.index].to_numpy()
        choices=[(1-x-l,x,l) for x in (0,.25,.5) for l in (0,.25,.5) if x+l<=.75]
        weights=min(choices,key=lambda w: abs(np.average(p,axis=0,weights=w)-truth).sum())
        records=[]
        for band,idx in g.groupby("price_band").indices.items():
            # Fit a weighted median scale to raw absolute errors, shrinking toward one.
            raw=p[0][idx].ravel().clip(1)
            ratio=truth[idx].ravel()/raw
            order=ratio.argsort()
            median=ratio[order][np.searchsorted(raw[order].cumsum(),raw.sum()/2)]
            records.append((band,1+(median-1)*len(idx)/(len(idx)+30)))
        scale=dict(records)
        (out/"ensemble_selection.txt").write_text(str(dict(weights=weights,price_factors=scale)))
        continue
    for name,raw in {"inner_blend":np.average(p,axis=0,weights=weights),"price_correction":p[0]*g.price_band.map(scale).fillna(1).to_numpy()[:,None]}.items():
        if i==1:
            ratios[name]=y.loc[g.index].to_numpy()/raw.clip(1)
            saved[name]=[]
            continue
        draws=raw[:,None,:]*ratios[name]
        q=bands(draws)
        if i==6:
            frame(g.index,q).to_csv(out/(name+"_incoming.csv"),index=False)
            if name=="inner_blend":
                evidence=drivers(cb,models,native,T,p,weights)
                export(out,g,bank,draws,raw,evidence,regions[y.index.get_indexer(bank.index)],clusters)
        else:
            saved[name].append((g.index,raw,q,draws))
for name,parts in saved.items():
    ids=parts[0][0].append([r[0] for r in parts[1:]])
    raw,q,draws=[np.concatenate([r[k] for r in parts]) for k in (1,2,3)]
    truth=y.loc[ids].to_numpy()
    row=evaluate("rolling",name,ids,q,truth,draws)
    row.update(raw_wape=abs(raw-truth).sum()/truth.sum(),fit_predict_seconds=elapsed,bias=(q[:,:,1]-truth).sum()/truth.sum(),total_wape=abs(np.median(draws.sum(2),axis=1)-truth.sum(1)).sum()/truth.sum())
    for u,o in COSTS:
        row[f"cost_{u}_{o}"]=cost(truth.sum(1),buy(draws.sum(2),u,o),u,o).mean()
    pd.DataFrame([row]).to_csv(out/(name+"_metrics.csv"),index=False)
    frame(ids,q).assign(raw=raw.ravel(),actual=truth.ravel()).to_csv(out/(name+".csv"),index=False)
