"""Temporal forecast errors as a finite library of joint scenarios."""
from time import perf_counter
import numpy as np
from .config import LEVELS

POINTS='category sub exact pool ordinary weighted recent simple x1 raw log half fixed adaptive'.split()

def paths(pred,prior,truth,scaled=True):
    errors=truth-prior
    if scaled:
        errors=errors/prior.clip(1)
        return (pred[:,None,:]*(1+errors)).clip(0)
    return (pred[:,None,:]+errors).clip(0)


def bands(draws):
    return np.quantile(draws,LEVELS,axis=1).transpose(1,2,0)


def forecasts(p,cal,tune,y):
    q={'strict':p['strict'],'direct':np.sort(p['direct'],axis=2)}
    samples={}
    elapsed={}
    yc=y.loc[cal['ids']].to_numpy()
    yt=y.loc[tune['ids']].to_numpy()
    for key in POINTS:
        start=perf_counter()
        draws=paths(p[key],cal[key],yc,False)
        q[key]=bands(draws)
        # Keep the original point for controlled comparisons.
        q[key][:,:,1]=p[key]
        q[key].sort(axis=2)
        elapsed[key]=perf_counter()-start
        if key=='log':
            samples[key]=draws
    for key,base,history,actual in [('uncal','log',tune,yt),('scaled','log',cal,yc),
                                     ('blend_scaled','fixed',cal,yc),('x1_scaled','x1',cal,yc)]:
        start=perf_counter()
        samples[key]=paths(p[base],history[base],actual)
        q[key]=bands(samples[key])
        elapsed[key]=perf_counter()-start
    # Conditional residuals by predicted scale, with at least 30 examples per bin.
    boundary=np.median(cal['log'].sum(1))
    high=cal['log'].sum(1)>boundary
    q['conditional']=q['scaled'].copy()
    for side in [False,True]:
        use=(p['log'].sum(1)>boundary)==side
        if (high==side).sum()>=30 and use.any():
            q['conditional'][use]=bands(samples['scaled'][use][:,high==side])
    low,_,upper=np.sort(cal['direct'],axis=2).transpose(2,0,1)
    errors=np.maximum(low-yc,yc-upper)
    index=int(np.ceil(.8*(len(yc)+1)))-1
    pad=np.sort(errors,axis=0)[index].clip(0)
    q['cqr']=q['direct'].copy()
    q['cqr'][:,:,0]=(q['cqr'][:,:,0]-pad).clip(0)
    q['cqr'][:,:,2]+=pad
    return q,samples,elapsed
