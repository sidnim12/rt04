"""Median CPU-side wall time per operation, pooled over four held-out batches."""
from time import perf_counter
import numpy as np
import pandas as pd
from .advanced import loadfold,DEST,settings
from .data import read
from .decisions import buy,allocate
from .gower import shape
from .uncertainty import bands,paths

def main():
    a,y,r,*_=read()
    cal=loadfold(0,1)
    yc=y.loc[cal['ids']].to_numpy()
    params=settings(loadfold(0,0),y)
    rows=[]
    for i in range(2,6):
        p=loadfold(0,i)
        z=paths(p['cb'],cal['cb'],yc)
        totals=z.sum(2)
        shares=shape(r[y.index.get_indexer(p['train'])].sum((0,1)))
        mix=np.tile(shares,(len(totals),1))
        qty=buy(totals,1,1)
        def gate():
            v=np.where(p['dist']<=params['cut'],params['near'],params['far'])[:,None]
            return v*p['gower']+(1-v)*p['cb']
        tasks={'gate':gate,'scenarios':lambda:bands(paths(p['cb'],cal['cb'],yc)),
               'allocation':lambda:allocate(qty,mix),'buy':lambda:buy(totals,3,1)}
        for name,func in tasks.items():
            times=[]
            for _ in range(30):
                start=perf_counter()
                func()
                times.append(1000*(perf_counter()-start))
            rows.append([i,name,np.median(times)])
    df=pd.DataFrame(rows,columns=['fold','method','milliseconds'])
    df.to_csv(DEST/'overhead.csv',index=False)
    print(df.groupby('method').milliseconds.mean())

if __name__=='__main__':
    main()
