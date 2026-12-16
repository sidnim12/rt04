"""Generate rolling forecasts and leave-level-out predictions before scoring."""
from time import perf_counter
import numpy as np
import pandas as pd
from catboost import CatBoostRegressor
from .data import read,features,eligible,CAT,OUT
from .config import TREE
from .gower import gower,nearest,shape,evidence
from .models import group,distance,weights
from .audit2 import DEST

DATES=['2024-07-01','2025-01-06','2025-07-07','2025-10-06','2026-01-05','2026-04-06','2026-07-06']
ENDS=['2024-11-01','2025-05-01',*DATES[3:],'2026-10-01']
RATIOS=[(1,3),(1,1),(2,1),(3,1),(5,1)]
LOCAL=OUT/'local'

def fit(train,target,label,iterations=60,loss='RMSE',weight=None):
    config={**TREE,'iterations':iterations,'loss_function':loss}
    cat=[k for k in train if k in CAT+['imd_season','cluster']]
    model=CatBoostRegressor(**config).fit(train,label,cat_features=cat,sample_weight=weight)
    return model,model.predict(target)

def averages(h,t,y):
    # Strictly mature per-training-row group statistics.
    totals=pd.Series(y.sum(1),index=h.index)
    records=[]
    for fields in [['sub_category'],['sub_category','price_band']]:
        by=h[fields].copy()
        by['when']=h.launch_date+pd.Timedelta(days=56)
        by['units']=totals
        table=by.groupby(fields+['when']).units.agg(['sum','size']).reset_index().sort_values('when')
        table[['sum','size']]=table.groupby(fields)[['sum','size']].cumsum()
        both=pd.concat([h,t])
        result=pd.merge_asof(both[fields+['launch_date']].reset_index().sort_values('launch_date'),table,
             left_on='launch_date',right_on='when',by=fields).set_index('sku_id').reindex(both.index)
        records.append(np.log1p((result['sum']/result['size']).fillna(0)))
    return np.array(records).T

def generate(tag,h,t,y,r,f,full):
    times={}
    p={'ids':t.index.to_numpy(str),'train':h.index.to_numpy(str)}
    train,target=f.loc[h.index],f.loc[t.index]
    log=np.log1p(y.ravel())
    def weekly(key,X=train,T=target,labels=log,it=60,weight=None):
        start=perf_counter()
        m,v=fit(X,T,labels,it,weight=weight)
        times[key]=perf_counter()-start
        p[key]=np.expm1(v).clip(0).reshape(-1,8)
        return m
    model=weekly('cb',it=160)
    start=perf_counter()
    for key,attr,cycle in [('standard',False,False),('attribute',True,False),('gower',True,True)]:
        d,c,parts=gower(t,h,attr,cycle)
        ix,w=nearest(d)
        assert np.all(w.sum(1)>.99)
        p[key]=(y[ix]*w[:,:,None]).sum(1)
        if key=='standard':
            p['uniform']=y[ix].mean(1)
        evidence(tag+key,t,h,y,ix,w,d,c,parts)
    times['retrieval']=perf_counter()-start
    p.update(ix=ix,weights=w,dist=d.min(1),cover=c[np.arange(len(t)),ix[:,0]])
    age=t.trend.to_numpy()[:,None]-h.trend.to_numpy()[ix]
    for half in [.5,1]:
        rec=w*2**(-age/half)
        p['rec'+str(half)]=(y[ix]*shape(rec)[:,:,None]).sum(1)
    p.update(group(h,t,y))
    p['fine']=np.stack([y[(h.sub_category==s)&(h.price_band==b)].mean(0)
        if ((h.sub_category==s)&(h.price_band==b)).any() else p['sub'][i]
        for i,(s,b) in enumerate(zip(t.sub_category,t.price_band))])
    start=perf_counter()
    agg=averages(h,t,y)
    both=pd.concat([train,target]).copy()
    both[['sub_mean','band_mean']]=np.repeat(agg,8,axis=0)
    weekly('aggregate',both.iloc[:len(train)],both.iloc[len(train):],it=160)
    family=pd.concat([train,target]).copy()
    for col,tokens in [('material','cotton|nylon|silk|polyester|wool|linen|leather'),('colour','blue|grey|green|white|pink|yellow')]:
        family[col]=family[col].str.extract('('+tokens+')',expand=False).fillna('?')
    weekly('family',family.iloc[:len(train)],family.iloc[len(train):],it=160)
    if full:
        start=perf_counter()
        from baseline.baseline import fit_predict
        long=pd.DataFrame(y,index=h.index,columns=range(1,9)).rename_axis(columns='week_number').stack().rename('units_sold').reset_index()
        p['base']=fit_predict(h.reset_index(),long,t.reset_index())[['p10','p50','p90']].to_numpy().reshape(-1,8,3)
        times['base']=perf_counter()-start
        d0=distance(t,h)
        i0=d0.argsort(axis=1,kind='stable')[:,:12]
        p['prior']=(y[i0]*weights(np.take_along_axis(d0,i0,1))[:,:,None]).sum(1)
        start=perf_counter()
        old=f.loc[h.index.to_numpy()[ix.ravel()]]
        shifted=old.copy()
        for col in train.columns.difference(CAT+['price_inr']):
            shifted[col]=np.repeat(target[col].to_numpy().reshape(-1,8),12,axis=0).ravel()
        ratio=np.expm1(model.predict(shifted)).clip(1)/np.expm1(model.predict(old)).clip(1)
        p['x1']=(y[ix]*ratio.reshape(len(t),12,8).clip(.5,2)*w[:,:,None]).sum(1)
        times['x1']=perf_counter()-start
        start=perf_counter()
        _,v=fit(train,target,log,160,'MultiQuantile:alpha=0.1,0.5,0.9')
        p['quantile']=np.sort(np.expm1(v).clip(0).reshape(-1,8,3),axis=2)
        times['quantile']=perf_counter()-start
        start=perf_counter()
        X,T=train.iloc[::8],target.iloc[::8]
        _,total=fit(X,T,np.log1p(y.sum(1)))
        scale=np.expm1(total).clip(0)[:,None]
        shapes=shape(y)
        p['global_shape']=scale*shapes.mean(0)
        p['sub_shape']=scale*np.stack([shapes[h.sub_category==s].mean(0) for s in t.sub_category])
        p['local_shape']=scale*(shapes[ix]*w[:,:,None]).sum(1)
        _,v=fit(train,target,shapes.ravel())
        p['context_shape']=scale*shape(v.reshape(-1,8).clip(0))
        times['shape']=perf_counter()-start
        start=perf_counter()
        _,q=fit(X,T,np.log1p(y.sum(1)),100,'MultiQuantile:alpha='+','.join(str(u/(u+o)) for u,o in RATIOS))
        p['cost_q']=np.expm1(q).clip(0).round()
        times['cost_q']=perf_counter()-start
        for half in [.5,1]:
            weekly('drift'+str(half),it=160,weight=2.**((train.trend-train.trend.max())/half))
        recent=train.trend>train.trend.max()-1
        weekly('window',train[recent],target,log[recent],160)
        weekly('no_trend',train.drop(columns='trend'),target.drop(columns='trend'),it=160)
        def expand(df):
            return df.iloc[np.repeat(np.arange(len(df)),6)].assign(cluster=np.tile(list('ABCDEF'),len(df)))
        start=perf_counter()
        _,v=fit(expand(train),expand(target),np.log1p(r.ravel()))
        p['bottom']=np.expm1(v.reshape(len(t),8,6)).clip(0)
        _,v=fit(expand(train),expand(target),shape(r).ravel())
        p['shares']=shape(v.reshape(len(t),8,6).clip(0))
        times['region']=perf_counter()-start
    np.savez_compressed(LOCAL/(tag+'.npz'),**p)
    print(tag,len(t),times,flush=True)
    return dict(tag=tag,**times)

def main():
    a,y,r,c,*_=read()
    f=features(a,c)
    hist=a.loc[y.index]
    inner=hist[eligible(hist,DATES[0])]
    levels=[('regular','')]+[(key,v) for key in ['material','colour'] for v in inner[key].value_counts().drop('?',errors='ignore').index[:2]]
    times=[]
    for j,(key,v) in enumerate(levels):
        for i,(date,end) in enumerate(zip(DATES,ENDS)):
            if j and i==6:
                continue
            h=hist[eligible(hist,date)]
            t=a[(a.launch_date>=date)&(a.launch_date<end)]
            if j:
                h=h[h[key]!=v]
                t=t[t[key]!=v] if i<2 else t[t[key]==v]
            tag=f'f{j}_{i}'
            if t.empty:
                continue
            assert not set(h.index)&set(t.index)
            index=y.index.get_indexer(h.index)
            times.append(generate(tag,h,t,y.to_numpy()[index],r[index],f,j==0))
            pd.DataFrame(times).to_csv(DEST/'times.csv',index=False)
    pd.DataFrame(levels,columns=['field','level']).to_csv(DEST/'levels.csv',index=False)

if __name__=='__main__':
    main()
