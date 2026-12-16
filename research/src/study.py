import json
import numpy as np
import pandas as pd
import evaluate as ev
from .data import read,OUT
from .uncertainty import forecasts
from .score import evaluate,compare,breakdown,frame

def load(split):
    with np.load(OUT/f'{split}.npz') as file:
        return dict(file)


def main():
    a,y,r,c,g,d,n=read()
    cal,tune=load('cal'),load('tune')
    cut=json.loads((OUT/'parameters.json').read_text())['cut']
    results,intervals,groups=[],[],[]
    for split in ['dev','test','new']:
        p=load(split)
        ids=p['ids']
        t=a.loc[ids]
        q,draws,times=forecasts(p,cal,tune,y)
        print(split,'unseen',p['novel'].sum(),'zero exact',(p['hits']==0).sum(),'clipped',p['cliprate'],
              'crossings before repair',(np.diff(p['direct'],axis=2)<0).sum())
        print('seconds',times['log'],times['scaled'])
        np.savez(OUT/f'{split}_bands.npz',**q)
        np.savez(OUT/f'{split}_draws.npz',**draws)
        if split=='new':
            continue
        actual=y.loc[ids].to_numpy()
        table=[evaluate(split,k,ids,v,actual,draws.get(k)) for k,v in q.items()]
        intervals.extend(compare(split,table,actual,q,t))
        for k,v in q.items():
            groups.extend(breakdown(split,k,t,p,v,actual,cut))
        if split=='dev':
            for row in table:
                assert row['primary']==ev.score(frame(ids,q[row['model']]),d)['primary_score']
        results.extend(table)
        print(pd.DataFrame(table).iloc[:,1:6].round(4).to_string(index=False))
    pd.DataFrame(results).to_csv('research/experiment_results.csv',index=False,float_format='%.6f')
    pd.DataFrame(intervals).to_csv(OUT/'paired.csv',index=False,float_format='%.6f')
    pd.DataFrame(groups).to_csv(OUT/'groups.csv',index=False,float_format='%.6f')

if __name__=='__main__':
    main()
