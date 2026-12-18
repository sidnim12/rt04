"""Inner WAPE screen supported mature aggregates and dropping trend. Test together."""
import pandas as pd
import numpy as np
from time import perf_counter
from .advanced import loadfold,settings,points
from .folds import fit,averages,DEST,LOCAL,RATIOS
from .data import read,features
from .decisions import buy,cost

def main():
    a,y,r,c,*_=read()
    f=features(a,c).drop(columns='trend')
    timing=[]
    for i in range(6):
        p=loadfold(0,i)
        h=a.loc[p['train']]
        t=a.loc[p['ids']]
        start=perf_counter()
        train=f.loc[h.index]
        both=pd.concat([train,f.loc[t.index]])
        labels=y.loc[h.index].to_numpy()
        both[['sub_mean','band_mean']]=np.repeat(averages(h,t,labels),8,axis=0)
        _,pred=fit(both.iloc[:len(train)],both.iloc[len(train):],np.log1p(labels.ravel()),160)
        np.save(LOCAL/f'combo{i}.npy',np.expm1(pred).clip(0).reshape(-1,8))
        timing.append(perf_counter()-start)
    pd.DataFrame({'seconds':timing}).to_csv(DEST/'combined_time.csv',index=False)
    tune,cal=loadfold(0,0),loadfold(0,1)
    params=settings(tune,y)
    z=y.loc[cal['ids']].to_numpy().sum(1)
    err=y.loc[tune['ids']].to_numpy()
    candidates=['cb','context_shape','aggregate','no_trend','drift1']
    runs=[]
    for m,(u,o) in enumerate(RATIOS):
        for k in candidates+['direct']:
            if k=='direct':
                q=cal['cost_q'][:,m]
            else:
                totals=(cal[k][:,None,:]*(err/tune[k].clip(1))).sum(2)
                q=buy(totals,u,o)
            runs.append([u,o,k,cost(z,q,u,o).mean()])
    df=pd.DataFrame(runs,columns='u o model loss'.split())
    df['selected']=df.loss==df.groupby(['u','o']).loss.transform('min')
    df.to_csv(DEST/'selection.csv',index=False)
    print(df[df.selected])

if __name__=='__main__':
    main()
