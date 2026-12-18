"""Verify recorded comparisons without refitting the original model suite."""
from .audit2 import DEST
from .data import read,OUT
from .study import load
from .score import frame
from .decisions import buy,cost
from .folds import LOCAL
from .advanced import loadfold
import numpy as np
import pandas as pd
import evaluate as ev

def check_original():
    a,y,r,c,g,d,n=read()
    original=pd.read_csv('research/experiment_results.csv')
    rows=[]
    for split in ['dev','test']:
        pred=load(split)
        ids=pred['ids']
        truth=y.loc[ids].to_numpy()
        labels=frame(ids,np.zeros((len(ids),8,3))).iloc[:,:2].assign(actual_units=truth.ravel())
        for model,q in load(split+'_bands').items():
            official=ev.score(frame(ids,q),d if split=='dev' else labels)
            recorded=original[(original.split==split)&(original.model==model)].iloc[0]
            assert abs(official['primary_score']-recorded.primary)<1e-6
            rows.append([split,model,official['primary_score'],official['components']['wape'],official['components']['coverage_p10_p90']])
        if split=='test':
            costs=[]
            for method,draws in load('test_draws').items():
                z=draws.sum(2)
                for u,o in [(1,1),(3,1)]:
                    qty=buy(z,u,o)
                    costs.append([method,u,o,cost(truth.sum(1),qty,3,1).mean()])
            pd.DataFrame(costs,columns=['method','buy_u','buy_o','realized_3to1']).to_csv(DEST/'attribution.csv',index=False)
    pd.DataFrame(rows,columns='split model primary wape coverage'.split()).to_csv(DEST/'verified.csv',index=False)
    print('Verified',len(rows),'scores')

def check_folds():
    a,y,*_=read()
    levels=pd.read_csv(DEST/'levels.csv')
    for j,row in levels.iterrows():
        ids=set()
        for i in range(7 if j==0 else 6):
            if not (LOCAL/f'f{j}_{i}.npz').exists():
                continue
            p=loadfold(j,i)
            h,t=a.loc[p['train']],a.loc[p['ids']]
            assert h.launch_date.max()+pd.Timedelta(days=56)<=t.launch_date.min()
            assert not ids.intersection(t.index)
            ids.update(t.index)
            if j:
                assert row.level not in set(h[row.field])
                assert (t[row.field].eq(row.level)==(i>=2)).all()
            assert np.allclose(p['weights'].sum(1),1)
    print('Verified level exclusions and maturity')

if __name__=='__main__':
    check_original()
    if (DEST/'levels.csv').exists():
        check_folds()
