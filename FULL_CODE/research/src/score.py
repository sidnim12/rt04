"""Official scoring plus paired resampling of whole launch cohorts."""
import numpy as np
import pandas as pd
import evaluate as ev
from .config import LEVELS
from .data import OUT

def frame(ids,q):
    sub=pd.DataFrame(q.reshape(-1,3),columns=['p10','p50','p90'])
    sub.insert(0,'week_number',np.tile(np.arange(1,9),len(ids)))
    sub.insert(0,'sku_id',np.repeat(ids,8))
    assert np.isfinite(q).all() and (q>=0).all() and (np.diff(q,axis=2)>=0).all()
    return ev.validate_submission(sub)


def evaluate(split,key,ids,q,y,draws):
    sub=frame(ids,q)
    truth=sub[['sku_id','week_number']].assign(actual_units=y.ravel())
    report=ev.score(sub,truth)
    assert report['n_missing_sku_weeks']==0
    c=report['components']
    error=y[:,:,None]-q
    loss=np.maximum(error*LEVELS,error*(np.array(LEVELS)-1))
    total=np.median(draws.sum(2),axis=1) if draws is not None else q[:,:,1].sum(1)
    return dict(split=split,model=key,primary=report['primary_score'],wape=c['wape'],
        coverage=c['coverage_p10_p90'],sis=c['scaled_interval_score'],width=(q[:,:,2]-q[:,:,0]).mean(),
        mae=abs(error[:,:,1]).mean(),pinball=loss.mean(),crossings=(np.diff(q,axis=2)<0).sum(),
        equal_loss=abs(y.sum(1)-total.round()).mean(),
        **dict(zip(['cdf10','cdf50','cdf90'],(error<=0).mean((0,1)))))


def resample(y,q,dates):
    # Group contributions before bootstrapping. Mirror public constants and check against scorer.
    low,mid,high=q.transpose(2,0,1)
    stats=np.stack([y,abs(mid-y),(low<=y)&(y<=high),ev.interval_score(low,high,y),np.ones_like(y)],axis=2)
    cohorts=pd.DataFrame(stats.sum(1)).groupby(dates.to_numpy()).sum().to_numpy()
    rng=np.random.default_rng(42)
    idx=rng.integers(len(cohorts),size=(3000,len(cohorts)))
    total,err,covered,interval,n=np.vstack([cohorts.sum(0),cohorts[idx].sum(1)]).T
    coverage=1-abs(covered/n-ev.TARGET_COVERAGE)/ev.TARGET_COVERAGE
    return (ev.W_WAPE*(1-(err/total).clip(max=1))+ev.W_COVERAGE*coverage.clip(0)
            +ev.W_INTERVAL*(1-(interval/total/ev.K_INTERVAL).clip(max=1)))


def compare(split,table,y,q,t):
    scores={k:resample(y,v,t.launch_date) for k,v in q.items()}
    for row in table:
        assert abs(row['primary']-scores[row['model']][0])<1e-6
    comparisons=[('weighted','x1'),('log','x1'),('fixed','adaptive'),('log','adaptive'),
        ('log','scaled'),('uncal','scaled'),('direct','scaled'),('strict','scaled'),
        ('scaled','blend_scaled'),('scaled','conditional'),('strict','log'),('sub','pool'),
        ('weighted','recent'),('direct','cqr'),('strict','direct'),('scaled','x1_scaled')]
    rows=[]
    for base,key in comparisons:
        diff=scores[key]-scores[base]
        lo,hi=np.quantile(diff[1:],[.025,.975])
        rows.append(dict(split=split,base=base,candidate=key,delta=diff[0],relative=diff[0]/scores[base][0],low=lo,high=hi))
    return rows


def breakdown(split,key,t,p,q,y,cut):
    rows=[]
    groups={k:t[k].values for k in ['sub_category','price_band','season','marketing_spend_flag']}
    groups.update(novel=p['novel'],near=p['distance']<=cut,exact=p['hits']>0)
    for field,values in groups.items():
        for v in np.unique(values):
            rows.append((field,v,y[values==v],q[values==v]))
    for w in range(8):
        rows.append(('week',w+1,y[:,w],q[:,w]))
    for field,value,a,b in rows:
        yield dict(split=split,model=key,field=field,value=value,n=len(a),
            wape=abs(a-b[...,1]).sum()/a.sum(),coverage=((a>=b[...,0])&(a<=b[...,2])).mean())
