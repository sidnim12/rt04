"""Fixed-buy allocation, one-period portfolio and review policy backtests."""
import numpy as np
import pandas as pd
from time import perf_counter
from .advanced import loadfold,settings,scenarios
from .audit2 import DEST
from .folds import LOCAL
from .data import read
from .decisions import allocate,buy,cost
from .gower import shape
from .uncertainty import bands

def constrained(z,budget,u=1,o=1):
    # Equal hypothetical procurement cost. Sort exact one-unit expected loss reductions.
    z=np.asarray(z).round().astype(int)
    cap=buy(z,u,o)
    if cap.sum()<=budget:
        return cap
    gains=[]
    for row,q in zip(z,cap):
        cdf=np.searchsorted(np.sort(row),np.arange(q),side='right')/len(row)
        gains.append(u-(u+o)*cdf)
    owners=np.repeat(np.arange(len(z)),cap)
    best=np.argsort(-np.concatenate(gains),kind='stable')[:budget]
    return np.bincount(owners[best],minlength=len(z))

def coherent(national,shares):
    out=national[...,None]*shares
    assert np.allclose(out.sum(-1),national) and (out>=0).all()
    return out

def place(draws,qty):
    # Allocate exactly Q units using the same quantile level across regional totals.
    totals=draws.sum(2)
    lower=np.zeros(len(qty))
    upper=np.ones(len(qty))
    ordered=np.sort(totals,axis=1)
    for _ in range(12):
        prob=(lower+upper)/2
        target=ordered[np.arange(len(qty)),np.floor(prob*(ordered.shape[1]-1)).astype(int)]
        small=target.sum(1)<qty
        lower=np.where(small,prob,lower)
        upper=np.where(small,upper,prob)
    return allocate(qty,shape(target))

def backtest():
    a,y,r,c,g,*_=read()
    cal=loadfold(0,1)
    params=settings(loadfold(0,0),y)
    observed=r[y.index.get_indexer(cal['ids'])]
    residual_shares=shape(observed)
    correlation=np.corrcoef(observed.sum(1).T)
    pd.DataFrame(correlation,index=g.cluster_id,columns=g.cluster_id).to_csv(DEST/'correlations.csv')
    results,portfolio=[],[]
    for i in range(2,7):
        p=loadfold(0,i)
        ids=p['ids']
        tr=p['train']
        history=r[y.index.get_indexer(tr)]
        t=a.loc[ids]
        ds,*_=scenarios(p,cal,a,y,params,f'f0_{i}')
        z=ds['cb'].sum(2)
        qty=buy(z,1,1)
        budget=int(.8*qty.sum())
        start=perf_counter()
        opt=constrained(z,budget)
        elapsed=perf_counter()-start
        proportional=allocate(np.array([budget]),shape(qty[None,:]))[0]
        if i==6:
            pd.DataFrame(dict(sku_id=ids,independent=qty,proportional=proportional,optimized=opt)).to_csv(DEST/'budget_plan.csv',index=False)
        for method,order in [('independent',qty),('proportional',proportional),('optimized',opt)]:
            if method!='independent':
                assert order.sum()<=budget
            loss=abs(y.loc[ids].sum(axis=1).to_numpy()-order).mean() if i<6 else np.nan
            portfolio.append(dict(fold=i,policy=method,budget=budget,spent=order.sum(),n=len(t),
                feasible=order.sum()<=budget,expected=abs(z-order[:,None]).mean(),realized=loss,
                seconds=elapsed if method=='optimized' else np.nan))
        if i==6:
            continue
        truth=r[y.index.get_indexer(ids)]
        shares=shape(np.stack([history[a.loc[tr].sub_category.to_numpy()==k].sum((0,1)) for k in t.sub_category]))
        mixes={'fixed':shape(history.sum((0,1))),'category':shares[:,None,None,:],
               'context':p['shares'][:,None,:,:],'reconciled':shape(p['bottom'])[:,None,:,:],
               'joint':shape(.75*p['shares'][:,None,:,:]+.25*residual_shares[None,:,:,:]),
               'bottom':shape(p['bottom'])[:,None,:,:]}
        for method,mix in mixes.items():
            national=ds['bottom' if method=='bottom' else 'cb']
            reg=coherent(national,mix)
            lo,mid,hi=np.quantile(reg,[.1,.5,.9],axis=1)
            if method=='joint':
                order=place(reg,qty)
            else:
                order=allocate(qty,shape(reg.sum((1,2))))
            gap=truth.sum(1)-order
            results.append(dict(fold=i,method=method,n=len(ids),demand=truth.sum(),error=abs(mid-truth).sum(),
                covered=((lo<=truth)&(truth<=hi)).sum(),short=gap.clip(0).sum(),left=(-gap).clip(0).sum(),
                total_error=abs(gap).sum(),national_units=order.sum()))
    table=pd.DataFrame(results)
    table.to_csv(DEST/'regional_folds.csv',index=False)
    v=table.groupby('method').sum()
    v['wape']=v.error/v.demand
    v['coverage']=v.covered/(48*v.n)
    v['fill']=1-v.short/v.demand
    v['loss']=v.total_error/v.n
    v.to_csv(DEST/'regional.csv')
    pd.DataFrame(portfolio).to_csv(DEST/'portfolio.csv',index=False)

def queues():
    rows=[]
    for i in ['signals0','incoming']:
        t=pd.read_csv(DEST/f'{i}.csv')
        t['combined']=t[['relative','distance','expected_loss','instability']].rank(pct=True).mean(axis=1)
        if i=='incoming':
            review=t.nlargest(10,'combined').copy()
            review['reason']=[f"Range {v.low:.0f} to {v.high:.0f} units, {v.relative:.0%} of buy. Changing cost priorities shifts the order by {v.instability:.0f} units. Check campaign and price before buying." for v in review.itertuples()]
            review.to_csv(DEST/'review_combined.csv',index=False)
            continue
        for field in ['relative','distance','width','expected_loss','local_error','instability','combined','effective']:
            for fold,sub in t.groupby('fold'):
                ranked=sub.sort_values(field,ascending=field=='effective').head(10)
                rows.append(dict(fold=fold,signal=field,regret=ranked.regret.mean(),relative=ranked.relative_error.mean(),
                                 overall=sub.regret.mean(),overall_relative=sub.relative_error.mean()))
    pd.DataFrame(rows).to_csv(DEST/'queues.csv',index=False)

if __name__=='__main__':
    backtest()
    queues()
