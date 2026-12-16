"""Pairwise Gower dissimilarities with explicit support and rank safeguards."""
import numpy as np
import pandas as pd
from .data import MARK,OUT

FIELDS=['sub_category','material','colour','brand_tier',MARK,'price_inr','launch_month','season']
IMPORTANCE=[6,.7,.4,1,1,3,1,2]

def gower(t,h,weighted=True,cycle=True):
    imp=np.array(IMPORTANCE if weighted else [1]*len(FIELDS))
    parts=[]
    for key in FIELDS:
        x=t[key].replace('?',np.nan).to_numpy()
        y=h[key].replace('?',np.nan).to_numpy()
        valid=pd.notna(x)[:,None]&pd.notna(y)[None,:]
        if key in ['price_inr','launch_month']:
            delta=np.abs(x[:,None].astype(float)-y[None,:].astype(float))
            if key=='launch_month' and cycle:
                diff=np.minimum(delta,12-delta)/6
            else:
                span=np.nanmax(y)-np.nanmin(y) if pd.notna(y).any() else 0
                diff=np.clip(delta/span,0,1) if span else np.full(delta.shape,np.nan)
        else:
            diff=(x[:,None]!=y[None,:]).astype(float)
        parts.append(np.where(valid,diff,np.nan))
    parts=np.stack(parts,axis=2)
    available=np.isfinite(parts)@imp
    coverage=available/imp.sum()
    distance=np.nansum(parts*imp,axis=2)/available.clip(1)
    distance[coverage<.5]=np.inf
    return distance,coverage,parts

def normalize(w):
    return w/w.sum(1,keepdims=True).clip(1e-15)

def ess(w):
    return w.sum(1)**2/(w*w).sum(1).clip(1e-15)

def nearest(dist,k=12,uniform=False):
    ix=dist.argsort(axis=1,kind='stable')[:,:k]
    d=np.take_along_axis(dist,ix,axis=1)
    exact=d==0
    w=np.where(exact.any(1,keepdims=True),exact,1/(d+.04)**2)
    if uniform:
        w=np.isfinite(d).astype(float)
    return ix,normalize(w)

def shape(z):
    return np.divide(z,z.sum(-1,keepdims=True),out=np.full(z.shape,1/z.shape[-1]),where=z.sum(-1,keepdims=True)>0)

def evidence(tag,t,h,y,ix,w,d,c,parts):
    i=np.arange(len(t))[:,None]
    frame=pd.DataFrame(parts[i,ix].reshape(-1,len(FIELDS)),columns=FIELDS)
    frame['target']=t.index.repeat(ix.shape[1])
    frame['source']=h.index.to_numpy()[ix.ravel()]
    frame['distance']=d[i,ix].ravel()
    frame['coverage']=c[i,ix].ravel()
    frame['weight']=w.ravel()
    frame[[f'week{j+1}' for j in range(8)]]=y[ix.ravel()]
    frame.to_csv(OUT/'local'/f'{tag}.csv.gz',index=False,float_format='%.7g')
