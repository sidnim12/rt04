"""Distance and k sensitivity with fixed trajectory calibration and paired cohorts."""
from time import perf_counter
import numpy as np
import pandas as pd
from .data import OUT, read, eligible
from .folds import DATES, ENDS
from .gower import gower, nearest, ess
from .models import distance, weights
from .score import evaluate,resample
from .uncertainty import bands

out=OUT/"accuracy"
a,y,*_=read()
h=a.loc[y.index]
saved=pd.read_csv(OUT/"advanced"/"rolling_predictions.csv").set_index(["sku_id","week_number"])
records=[]
support=[]
prior={}
ids=[]
for i in range(1,6):
    source=h[eligible(h,DATES[i])]
    target=h[(h.launch_date>=DATES[i])&(h.launch_date<ENDS[i])]
    if i>1:
        ids.extend(target.index)
    ext,coverage,_=gower(target,source)
    mismatch=target.sub_category.to_numpy()[:,None]!=source.sub_category.to_numpy()
    pricegap=np.abs(np.log(target.price_inr.to_numpy()[:,None]/source.price_inr.to_numpy()))
    for metric,d in dict(original=distance(target,source),standard=gower(target,source,False,False)[0],weighted=gower(target,source,True,False)[0],cycle=ext,hierarchical=ext+.4*mismatch+.2*np.minimum(pricegap,1)).items():
        for k in [3,5,8,12,20]:
            start=perf_counter()
            ix,w=nearest(d,k)
            ds=np.take_along_axis(d,ix,1)
            if metric=="original":
                w=weights(ds)
            prediction=(y.loc[source.index].to_numpy()[ix]*w[:,:,None]).sum(1)
            name=(metric,k)
            if i==1:
                prior[name]=(y.loc[target.index].to_numpy()/prediction.clip(1),[])
            else:
                ratio,outer=prior[name]
                outer.append((prediction,bands(prediction[:,None,:]*ratio)))
                support.append(dict(metric=metric,k=k,fold=i,n=len(target),effective=ess(w).mean(),distance=(ds*w).sum(1).mean(),price_band=((target.price_band.to_numpy()[:,None]==source.price_band.to_numpy()[ix])*w).sum(1).mean(),coverage=(np.take_along_axis(coverage,ix,1)*w).sum(1).mean(),subcategory=((~np.take_along_axis(mismatch,ix,1))*w).sum(1).mean(),no_close=int((ds[:,0]>.35).sum()),query_seconds=perf_counter()-start))
truth=y.loc[ids].to_numpy()
dates=a.loc[ids].launch_date
q0=saved.loc[pd.MultiIndex.from_product([ids,range(1,9)])].to_numpy().reshape(-1,8,3)
ref=resample(truth,q0,dates)
for (metric,k),(ratio,outer) in prior.items():
    raw,q=map(np.concatenate,zip(*outer))
    draws=raw[:,None,:]*ratio
    row=evaluate("rolling",metric,ids,q,truth,draws)
    ci=np.quantile((resample(truth,q,dates)-ref)[1:],[.025,.975])
    records.append(dict(row,k=k,raw_wape=abs(raw-truth).sum()/truth.sum(),low=ci[0],high=ci[1]))
pd.DataFrame(records).to_csv(out/"knn_sensitivity.csv",index=False)
pd.DataFrame(support).to_csv(out/"knn_support.csv",index=False)
