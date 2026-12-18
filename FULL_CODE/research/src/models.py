"""Fit independent snapshots. Arrays follow target, neighbour, lifecycle week."""
from time import perf_counter
import pandas as pd
import numpy as np
from catboost import CatBoostRegressor,Pool
from baseline.baseline import fit_predict
from .data import CAT,OUT,MARK,features,eligible,read
from .config import DATES,TREE,K,GRID,SIM


def distance(t,h):
    parts={}
    for col,w in SIM.items():
        x,z=t[col].to_numpy()[:,None],h[col].to_numpy()[None,:]
        if col=='price_inr':
            diff=np.minimum(abs(np.log(x/z))/np.log(4),1)
        elif col=='launch_month':
            gap=abs(x-z)
            diff=np.minimum(gap,12-gap)/6
        else:
            diff=np.where((x=='?')|(z=='?'),.5,x!=z)
        parts[col]=w*diff
    return sum(parts.values())/sum(SIM.values())


def weights(d,age=0):
    w=2.**(-age)/(.04+d)**2
    return w/w.sum(1,keepdims=True)


def group(h,t,y):
    result=[]
    for _,row in t.iterrows():
        same=h.sub_category==row.sub_category
        broader=h.category==row.category
        cat=y[broader].mean(0) if broader.any() else y.mean(0)
        sub=y[same].mean(0) if same.any() else cat
        fine=same & (h.price_band==row.price_band)
        exact=(h[CAT]==row[CAT]).all(axis=1)
        pooled=(y[fine].sum(0)+8*sub)/(fine.sum()+8)
        result.append([cat,sub,y[exact].mean(0) if exact.any() else sub,pooled,exact.sum()])
    return {key:np.array(val) for key,val in zip(['category','sub','exact','pool','hits'],zip(*result))}


def optimum(p,y,mask):
    return min(GRID,key=lambda l:abs((l*p['weighted']+(1-l)*p['log']-y)[mask]).sum())


def snapshot(name,h,t,y,params):
    p={}
    times={}
    start=perf_counter()
    long=y.rename_axis(columns='week_number').stack().rename('units_sold').reset_index()
    base=fit_predict(h.reset_index(),long,t.reset_index())
    p['strict']=base[['p10','p50','p90']].to_numpy().reshape(len(t),8,3)
    times['strict']=perf_counter()-start
    start=perf_counter()
    p.update(group(h,t,y.to_numpy()))
    times['groups']=perf_counter()-start
    start=perf_counter()
    d=distance(t,h)
    rank=d.argsort(axis=1,kind='stable')
    for k in K if name=='tune' else [params['k']]:
        ix=rank[:,:k]
        dist=np.take_along_axis(d,ix,axis=1)
        curves=y.to_numpy()[ix]
        w=weights(dist)
        p['w'+str(k)]=(w[:,:,None]*curves).sum(1)
    times['knn']=perf_counter()-start
    p['distance']=dist[:,0]
    p['novel']=np.logical_or.reduce([~t[c].isin(h[c]) for c in CAT])
    return p,rank,d,times


def fit(name,h,t,y,f,params,actual):
    p,rank,d,times=snapshot(name,h,t,y,params)
    if name=='tune':
        errors={k:abs(p['w'+str(k)]-actual).sum()/actual.sum() for k in K}
        params.update(k=min(errors,key=errors.get),errors=errors,cut=np.median(p['distance']))
    k=params['k']
    ix=rank[:,:k]
    dist=np.take_along_axis(d,ix,axis=1)
    curves=y.to_numpy()[ix]
    w=weights(dist)
    age=t.trend.to_numpy()[:,None]-h.trend.to_numpy()[ix]
    p['ordinary']=curves.mean(1)
    p['weighted']=p['w'+str(k)]
    p['recent']=(weights(dist,age)[:,:,None]*curves).sum(1)
    p['effective']=1/(w*w).sum(1)
    loo=(p['weighted'].sum(1)[:,None]-w*curves.sum(2))/(1-w)
    p['influence']=abs(loo-p['weighted'].sum(1)[:,None]).max(1)
    train=f.loc[h.index]
    target=f.loc[t.index]
    cats=CAT+['imd_season']
    for key,loss in [('raw','RMSE'),('direct','MultiQuantile:alpha=0.1,0.5,0.9'),('log','RMSE')]:
        start=perf_counter()
        labels=y.to_numpy().ravel()
        model=CatBoostRegressor(**TREE,loss_function=loss)
        model.fit(train,labels if key=='raw' else np.log1p(labels),cat_features=cats)
        pred=model.predict(target)
        if key!='raw':
            pred=np.expm1(pred)
        p[key]=pred.clip(0).reshape((len(t),8,3) if key=='direct' else (len(t),8))
        times[key]=perf_counter()-start
    start=perf_counter()
    old=f.loc[h.index.to_numpy()[ix.ravel()]].copy()
    shifted=old.copy()
    for col in train.columns.difference(CAT+['price_inr']):
        shifted[col]=np.repeat(target[col].to_numpy().reshape(-1,8),k,axis=0).ravel()
    def demand(frame):
        return np.expm1(model.predict(frame)).reshape(curves.shape).clip(1)
    ratio=demand(shifted)/demand(old)
    p['cliprate']=np.mean((ratio<.5)|(ratio>2))
    adjusted=curves*ratio.clip(.5,2)
    p['x1']=(adjusted*w[:,:,None]).sum(1)
    times['x1_extra']=perf_counter()-start
    # Simpler training-only correction for marketing in the first four weeks
    totals=y.to_numpy()[:,:4].mean(1)
    factors=np.array([totals[h[MARK]==i].mean() for i in (0,1)])
    scale=factors[t[MARK].to_numpy()][:,None]/factors[h[MARK].to_numpy()[ix]]
    simple=curves.copy()
    simple[:,:,:4]*=scale.clip(.5,2)[:,:,None]
    p['simple']=(simple*w[:,:,None]).sum(1)
    start=perf_counter()
    near=p['distance']<=params['cut']
    if name=='tune':
        params.update(fixed=optimum(p,actual,slice(None)),near=optimum(p,actual,near),far=optimum(p,actual,~near))
    for key,l in [('half',.5),('fixed',params['fixed']),('adaptive',np.where(near,params['near'],params['far'])[:,None])]:
        p[key]=l*p['weighted']+(1-l)*p['log']
    times['blend_extra']=perf_counter()-start
    if name in ['dev','test','new']:
        pd.Series(model.feature_importances_,index=f.columns).sort_values(ascending=False).to_csv(OUT/f'{name}_importance.csv',header=['importance'])
        shap=model.get_feature_importance(Pool(target,cat_features=cats),type='ShapValues',thread_count=4)
        pd.DataFrame(shap,columns=list(f)+['intercept'],index=target.index).assign(week=target.age.to_numpy()).to_csv(OUT/f'{name}_drivers.csv',float_format='%.6f')
    evidence=pd.DataFrame(dict(target=t.index.repeat(k),source=h.index.to_numpy()[ix.ravel()],distance=dist.ravel(),weight=w.ravel()))
    for col in SIM:
        evidence[col]=h[col].to_numpy()[ix.ravel()]
        evidence['target_'+col]=t[col].to_numpy().repeat(k)
    for label,array in [('observed',curves),('adjusted',adjusted),('forecast',np.repeat(p['weighted'][:,None,:],k,axis=1))]:
        evidence[[label+str(i+1) for i in range(8)]]=array.reshape(-1,8)
    evidence.to_csv(OUT/f'local/{name}_evidence.csv',index=False,float_format='%.6f')
    return p,times


def main():
    import json
    (OUT/'local').mkdir(exist_ok=True)
    a,y,r,c,g,d,n=read()
    f=features(a,c)
    params={}
    history=a.loc[y.index]
    audit=[]
    for name,date in DATES.items():
        h=history[eligible(history,date)]
        if name in ['tune','cal']:
            t=history[history.launch_date.between(date,'2024-10-31' if name=='tune' else '2025-04-30')]
        elif name=='dev':
            t=a.loc[d.sku_id.unique()]
        elif name=='test':
            t=history[history.launch_date>=date]
        else:
            t=a.loc[n]
        assert len(t) and t.launch_date.min()>=pd.Timestamp(date) and h.index.intersection(t.index).empty
        if audit:
            assert audit[-1]['last_target']+pd.Timedelta(days=56)<=pd.Timestamp(date)
        audit.append(dict(split=name,origin=date,train=len(h),targets=len(t),last_train=h.launch_date.max(),last_target=t.launch_date.max()))
        print(audit[-1],flush=True)
        actual=y.loc[t.index].to_numpy() if name!='new' else None
        p,times=fit(name,h,t,y.loc[h.index],f,params,actual)
        np.savez(OUT/f'{name}.npz',ids=t.index.to_numpy(str),**p)
        audit[-1].update(times)
        print(params,flush=True)
    pd.DataFrame(audit).to_csv(OUT/'timings.csv',index=False)
    (OUT/'parameters.json').write_text(json.dumps(params,indent=2))

if __name__=='__main__':
    main()
