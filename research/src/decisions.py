"""Separate scenario-based purchasing from forecasting. Costs in illustrative units."""
import numpy as np
import pandas as pd
import evaluate as ev
from .data import OUT,read,eligible
from .config import COSTS,DATES
from .score import frame
from .study import load


def buy(totals,u,o):
    k=int(np.ceil(totals.shape[1]*u/(u+o)))-1
    return np.sort(totals,axis=1)[:,k].round().astype(int)


def cost(d,q,u,o):
    return u*np.maximum(d-q,0)+o*np.maximum(q-d,0)


def allocate(q,shares):
    expected=q[:,None]*shares
    units=np.floor(expected).astype(int)
    ranks=np.argsort(np.argsort(units-expected,axis=1,kind='stable'),axis=1)
    units+=(ranks<(q-units.sum(1))[:,None])
    assert np.array_equal(units.sum(1),q) and (units>=0).all()
    return units


def risk(t,p,plan,actual):
    signals=pd.DataFrame(dict(width=plan.high-plan.low,disagreement=abs(p['weighted'].sum(1)-p['log'].sum(1)),
        distance=p['distance'],loo=p['influence'],sensitivity=plan.shortage_priority-plan.leftover_priority,
        unseen=p['novel']),index=t.index)
    if actual is not None:
        signals['error']=abs(plan.buy_qty-actual)
        signals.to_csv(OUT/f'local/{plan.split.iloc[0]}_risk.csv')
        for col in signals.columns[:-1]:
            if signals[col].nunique()>1:
                top=signals.nlargest(int(np.ceil(.1*len(t))),col)
                yield dict(split=plan.split.iloc[0],indicator=col,top=top.error.mean(),overall=signals.error.mean(),
                            rank_correlation=signals[col].rank().corr(signals.error.rank()))
    else:
        signals.to_csv(OUT/'risk.csv',float_format='%.3f')
        review=plan.nlargest(10,'span').copy()
        review['name']=t.sku_name
        review['reason']=[f'80% scenario range {r.low:.0f} to {r.high:.0f} units. Cost priorities move the buy from {r.leftover_priority} to {r.shortage_priority}.'
                          for r in review.itertuples()]
        review[['name','buy_qty','reason']].to_csv(OUT/'review.csv')


def main():
    a,y,r,c,g,d,n=read()
    losses,risks,regional,clusters=[],[],[],[]
    for split in ['dev','test','new']:
        p=load(split)
        bands=load(split+'_bands')
        ids=p['ids']
        t=a.loc[ids]
        actual=None if split=='new' else y.loc[ids].sum(axis=1).to_numpy()
        sub=frame(ids,bands['scaled'])
        sub.to_csv(OUT/f'{split}_predictions.csv',index=False)
        if split!='test':
            sub.to_csv('submission/R4_'+('dev_' if split=='dev' else '')+'predictions.csv',index=False)
        totals={key:draw.sum(2) for key,draw in load(split+'_draws').items()}
        z=totals['scaled']
        low,mid,high=np.quantile(z,[.1,.5,.9],axis=1)
        plan=pd.DataFrame(dict(split=split,expected=z.mean(1),low=low,median=mid,high=high,span=high-low),index=t.index)
        for (u,o),label in zip(COSTS,['buy_qty','shortage_priority','leftover_priority']):
            qty=buy(z,u,o)
            plan[label]=qty
            gap=z-qty[:,None]
            plan[label+'_short_probability']=(gap>0).mean(1)
            plan[label+'_excess_probability']=(gap<0).mean(1)
            plan[label+'_short']=gap.clip(0).mean(1)
            plan[label+'_left']=(-gap).clip(0).mean(1)
            plan[label+'_loss']=cost(z,qty[:,None],u,o).mean(1)
            if actual is None:
                continue
            policies={key:buy(values,u,o) for key,values in totals.items()}
            policies.update(point=p['log'].sum(1).round(),mean=z.mean(1).round(),median=mid.round(),
                            safety=(1.15*p['log'].sum(1)).round(),baseline=bands['strict'][:,:,1].sum(1).round())
            for key,order in policies.items():
                losses.append(dict(split=split,u=u,o=o,policy=key,mean_loss=cost(actual,order,u,o).mean(),
                    mean_buy=order.mean(),stockout=(actual>order).mean(),short=(actual-order).clip(0).mean(),
                    excess=(order-actual).clip(0).mean()))
        plan.to_csv(OUT/f'{split}_buys.csv',float_format='%.4f')
        risks.extend(risk(t,p,plan,actual))
        h=a.loc[y.index]
        valid=eligible(h,DATES[split])
        volumes=r[valid].sum(1)
        stores=np.tile(g.n_stores.to_numpy(),(len(t),1))
        by_sub=np.array([volumes[h.loc[valid,'sub_category'].to_numpy()==k].sum(0) for k in t.sub_category])
        by_sub[by_sub.sum(1)==0]=volumes.sum(0)
        for method,v in [('stores',stores),('sub',by_sub)]:
            shares=v/v.sum(1,keepdims=True)
            allocation=allocate(plan.buy_qty.to_numpy(),shares)
            assert np.allclose((z[:,:,None]*shares[:,None,:]).sum(2),z)
            al=pd.DataFrame(dict(sku_id=ids.repeat(6),cluster_id=np.tile(g.cluster_id,len(t)),buy_qty=allocation.ravel()))
            path=OUT/f'{split}_{method}.csv'
            al.to_csv(path,index=False)
            if split=='new':
                if method=='sub':
                    al.to_csv('submission/R4_cluster_allocation.csv',index=False)
                continue
            real=r[y.index.get_indexer(ids)].sum(1)
            report=ev.score_allocation(str(path),al.assign(actual_units=real.ravel()))
            regional.append(dict(split=split,method=method,**report))
            for i,cluster in enumerate(g.cluster_id):
                clusters.append(dict(split=split,method=method,cluster=cluster,
                    relative_absolute_gap=abs(real[:,i]-allocation[:,i]).sum()/real[:,i].sum()))
    for key,rows in [('losses',losses),('risk_checks',risks),('regional',regional),('clusters',clusters)]:
        pd.DataFrame(rows).to_csv(OUT/f'{key}.csv',float_format='%.5f',index=False)

if __name__=='__main__':
    main()
