"""Score frozen outer folds. Model and decision comparisons share trajectory indices."""
from time import perf_counter
import numpy as np
import pandas as pd
from .data import read,MARK,features
from .folds import LOCAL,DEST,RATIOS
from .gower import gower,nearest,ess,shape,evidence
from .score import evaluate,resample,frame
from .uncertainty import bands
from .decisions import buy,cost

def loadfold(j,i):
    with np.load(LOCAL/f'f{j}_{i}.npz') as f:
        return dict(f)

def settings(p,y):
    actual=y.loc[p['ids']].to_numpy()
    def error(key):
        return abs(p[key]-actual).sum()/actual.sum()
    out={'fallback':min(['cb','pool','fine','gower','aggregate','family'],key=error),
         'rec':min(['rec0.5','rec1'],key=error),
         'cut':np.median(p['dist'])}
    if 'base' in p:
        out['drift']=min(['drift0.5','drift1'],key=error)
        near=p['dist']<=out['cut']
        for name,mask in [('near',near),('far',~near),('fixed',slice(None))]:
            def loss(v):
                return abs((v*p['gower']+(1-v)*p['cb']-actual)[mask]).sum()
            out[name]=min([0,.1,.25,.5,.75,1],key=loss)
    return out

def points(p,params):
    names='cb gower uniform standard attribute category sub fine exact pool aggregate family prior x1 window no_trend global_shape sub_shape local_shape context_shape drift0.5 drift1'.split()
    result={k:p[k] for k in names if k in p}
    result['fallback']=p[params['fallback']]
    result['recency']=p[params['rec']]
    if 'base' in p:
        result['bottom']=p['bottom'].sum(2)
        for key,v in [('half',.5),('fixed',params['fixed']),('adaptive',np.where(p['dist']<=params['cut'],params['near'],params['far'])[:,None])]:
            result[key]=v*p['gower']+(1-v)*p['cb']
    return result

def local_weights(t,h,y,tag,half):
    d,c,parts=gower(t,h)
    ix,w=nearest(d,k=35)
    full=np.zeros_like(d)
    np.put_along_axis(full,ix,w,axis=1)
    evidence(tag+'cal',t,h,y,ix,w,d,c,parts)
    n=ess(full)
    support=(n>=8)&(d.min(1)<=.35)&((full*c).sum(1)>=.7)
    alpha=np.where(support,n/(n+35),0)[:,None]
    uniform=np.ones_like(d)/len(h)
    safe=np.where(support[:,None],full,uniform)
    weights={'local':safe,'shrink':alpha*safe+(1-alpha)*uniform}
    decay=2**((h.trend.to_numpy()-h.trend.max())/half)
    weights['recent_local']=shape(safe*decay)
    weights['recent_errors']=np.tile(decay/decay.sum(),(len(t),1))
    for key in ['sub_category','season']:
        same=t[key].to_numpy()[:,None]==h[key].to_numpy()[None,:]
        weights['cal_'+key]=np.where(same.sum(1,keepdims=True)>=8,shape(same),uniform)
    return weights,n,support

def systematic(w):
    # Midpoints give deterministic whole-trajectory resampling.
    u=(np.arange(w.shape[1])+.5)/w.shape[1]
    return np.stack([np.searchsorted(row.cumsum(),u) for row in w])

def scenarios(p,cal,a,y,params,tag):
    actual=y.loc[cal['ids']].to_numpy()
    h,t=a.loc[cal['ids']],a.loc[p['ids']]
    assert h.launch_date.max()+pd.Timedelta(days=56)<=t.launch_date.min()
    start=perf_counter()
    w,n,support=local_weights(t,h,actual,tag,float(params['rec'][3:]))
    weights_time=perf_counter()-start
    raw=points(p,params)
    ref=points(cal,params)
    result={}
    for k in raw:
        result[k]=raw[k][:,None,:]*(actual/ref[k].clip(1))
    result['additive']=(p['cb'][:,None,:]+actual-cal['cb']).clip(0)
    result['sqrt']=(p['cb'][:,None,:]+np.sqrt(p['cb'][:,None,:]/cal['cb'].clip(1))*(actual-cal['cb'])).clip(0)
    for k,v in w.items():
        ix=systematic(v)
        for method in (['cb','additive','sqrt'] if k=='local' else ['cb']):
            name=k if method=='cb' else k+'_'+method
            result[name]=result[method][np.arange(len(t))[:,None],ix]
    if tag.startswith('f0_') and tag!='f0_6':
        combo=np.load(LOCAL/f'combo{tag[-1]}.npy')
        result['combo']=combo[:,None,:]*(actual/np.load(LOCAL/'combo1.npy').clip(1))
    return result,n,support,weights_time

def report(model,truth,q,draws,ids):
    row=evaluate('rolling',model,ids,q,truth,draws)
    m=q[:,:,1]
    err=truth[:,:,None]-q
    pin=np.maximum(err*[.1,.5,.9],err*[-.9,-.5,-.1]).mean((0,1))
    row.update(bias=(m-truth).sum()/truth.sum(),total_wape=abs((m-truth).sum(1)).sum()/truth.sum(),
        peak=abs(m.argmax(1)-truth.argmax(1)).mean(),shape_mae=abs(shape(m)-shape(truth)).mean(),
        pin10=pin[0],pin50=pin[1],pin90=pin[2])
    if draws is not None:
        lo,hi=np.quantile(draws.sum(2),[.1,.9],axis=1)
        row['total_coverage']=np.mean((lo<=truth.sum(1))&(truth.sum(1)<=hi))
    return row

def score_group(j,a,y,calendar):
    params=settings(loadfold(j,0),y)
    cal=loadfold(j,1)
    tables,inner,groups,decisions,signals=[],[],[],[],[]
    actuals,identifiers,allq,alldraws=[],[],{},{}
    for i in range(2,7 if not j else 6):
        if not (LOCAL/f'f{j}_{i}.npz').exists():
            continue
        p=loadfold(j,i)
        ids=p['ids']
        t=a.loc[ids]
        tag=f'f{j}_{i}'
        assert a.loc[p['train']].launch_date.max()+pd.Timedelta(days=56)<=t.launch_date.min()
        draws,n,ok,elapsed=scenarios(p,cal,a,y,params,tag)
        q={k:bands(v) for k,v in draws.items()}
        if not j:
            q.update(base=p['base'],quantile=p['quantile'])
        z=draws['cb'].sum(2)
        plan=buy(z,1,1)
        low,high=np.quantile(z,[.1,.9],axis=1)
        near=p['dist']
        unseen=np.logical_or.reduce([~t[k].isin(a.loc[p['train'],k]) for k in CAT_NOVEL])
        signal=pd.DataFrame(dict(sku_id=ids,fold=i,width=high-low,relative=(high-low)/plan.clip(1),
            expected_loss=abs(z-plan[:,None]).mean(1),instability=buy(z,3,1)-buy(z,1,3),
            novelty=unseen,distance=near,effective=ess(p['weights']),local_n=n,local_ok=ok,
            local_error=abs(draws['local'].sum(2)-plan[:,None]).mean(1),buy=plan,low=low,high=high,
            local_seconds=elapsed))
        if i==6:
            signal.to_csv(DEST/'incoming.csv',index=False)
            continue
        truth=y.loc[ids].to_numpy()
        signal['regret']=abs(truth.sum(1)-plan)
        signal['relative_error']=signal.regret/truth.sum(1).clip(1)
        signals.append(signal)
        actuals.append(truth)
        identifiers.extend(ids)
        for k,values in q.items():
            allq.setdefault(k,[]).append(values)
            if k in draws:
                alldraws.setdefault(k,[]).append(draws[k])
            inner.append(dict(fold=i,**report(k,truth,values,draws.get(k),ids)))
        if not j:
            for m,(u,o) in enumerate(RATIOS):
                policies={k:buy(draws[k].sum(2),u,o) for k in ['cb','local','shrink','context_shape','additive','aggregate','bottom','no_trend','drift1','combo']}
                policies.update(median=plan,point=p['cb'].sum(1).round(),buffer=(1.15*p['cb'].sum(1)).round(),
                                direct=p['cost_q'][:,m],baseline=p['base'][:,:,1].sum(1).round())
                for key,order in policies.items():
                    decisions.append(pd.DataFrame(dict(sku_id=ids,fold=i,policy=key,u=u,o=o,order=order,
                        regret=cost(truth.sum(1),order,u,o))))
    ids=np.array(identifiers)
    truth=np.concatenate(actuals)
    t=a.loc[ids]
    dates=t.launch_date
    qs={k:np.concatenate(v) for k,v in allq.items()}
    ds={k:np.concatenate(v) for k,v in alldraws.items()}
    ref=resample(truth,qs['cb'],dates)
    for k,q in qs.items():
        row=report(k,truth,q,ds.get(k),ids)
        diff=resample(truth,q,dates)-ref
        lo,hi=np.quantile(diff[1:],[.025,.975])
        tables.append(dict(**row,delta=diff[0],lower=lo,upper=hi,n=len(t)))
        if k in ['cb','local','shrink','aggregate','gower','context_shape','drift1','bottom']:
            festive=features(t,calendar).festive_sale_flag.to_numpy().reshape(-1,8).max(1)
            for field,values in [('sub_category',t.sub_category),('season',t.season),(MARK,t[MARK]),('festival',festive)]:
                for val in np.unique(values):
                    mask=np.array(values==val)
                    groups.append(dict(model=k,field=field,value=val,n=mask.sum(),
                        coverage=((truth[mask]>=q[mask,:,0])&(truth[mask]<=q[mask,:,2])).mean(),
                        wape=abs(truth[mask]-q[mask,:,1]).sum()/truth[mask].sum(),
                        shape_error=abs(shape(truth[mask])-shape(q[mask,:,1])).mean()))
    for name,df in [('scores',pd.DataFrame(tables)),('origins',pd.DataFrame(inner)),('segments',pd.DataFrame(groups)),('signals',pd.concat(signals))]:
        df.to_csv(DEST/f'{name}{j}.csv',index=False,float_format='%.7g')
    if not j:
        frame(ids,qs['cb']).to_csv(DEST/'rolling_predictions.csv',index=False)
        pairs=[]
        for base,key in [('gower','x1'),('fixed','adaptive'),('additive','cb'),('aggregate','combo'),('no_trend','combo'),('prior','gower'),('uniform','gower')]:
            diff=resample(truth,qs[key],dates)-resample(truth,qs[base],dates)
            pairs.append([base,key,diff[0],*np.quantile(diff[1:],[.025,.975])])
        pd.DataFrame(pairs,columns='base candidate change lower upper'.split()).to_csv(DEST/'pairs.csv',index=False)
        orders=pd.concat(decisions)
        selection=pd.read_csv(DEST/'selection.csv').query('selected').rename(columns={'model':'policy'})
        chosen=orders.merge(selection[['u','o','policy']],on=['u','o','policy']).assign(policy='cost_selected')
        orders=pd.concat([orders,chosen])
        orders.to_csv(DEST/'regret.csv',index=False)
        orders.groupby(['u','o','policy']).regret.agg(['mean','sum']).to_csv(DEST/'costs.csv')
    return params

CAT_NOVEL=['material','colour']
if __name__=='__main__':
    a,y,r,c,*_=read()
    pd.DataFrame([score_group(j,a,y,c) for j in range(5)]).to_csv(DEST/'inner.csv',index=False)
