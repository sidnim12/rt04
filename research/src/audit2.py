from .data import read,OUT,eligible
from .study import load
from .config import DATES
from .score import frame
from .decisions import buy,cost
from .uncertainty import bands
import numpy as np
import pandas as pd
import evaluate as ev

DEST=OUT/'advanced'
DEST.mkdir(exist_ok=True)

def main():
    a,y,r,c,g,d,n=read()
    old=load('cal')
    ratio=y.loc[old['ids']].to_numpy()/old['log'].clip(1)
    windows=[]
    sensitivity=[]
    for split in ['dev','test','new']:
        p=load(split)
        ids=p['ids']
        evidence=pd.read_csv(OUT/f'local/{split}_evidence.csv')
        assert eligible(a.loc[evidence.source],DATES[split]).all()
        sh=pd.read_csv(OUT/f'{split}_drivers.csv').drop(columns=['week','sku_id'])
        assert np.allclose(sh.sum(axis=1),np.log1p(p['log'].ravel()),atol=.00002)
        if split=='new':
            continue
        actual=y.loc[ids].to_numpy()
        def score(paths):
            sub=frame(ids,bands(paths))
            return ev.score(sub,sub.iloc[:,:2].assign(actual_units=actual.ravel()))['primary_score']
        draws=p['log'][:,None,:]*ratio
        q=bands(draws)
        print(split,score(draws))
        assert np.allclose(q.reshape(-1,3),pd.read_csv(OUT/f'{split}_predictions.csv').iloc[:,2:])
        for seed in range(5):
            rng=np.random.default_rng(seed)
            for size in [25,60,100,123,500,2000]:
                lib=ratio[rng.choice(len(ratio),size,replace=size>123)]
                sensitivity.append((split,seed,str(size),score(p['log'][:,None,:]*lib)))
        for label,lib in [('trim',ratio.clip(*np.quantile(ratio,[.01,.99]))),('low',ratio[old['log'].sum(1)<np.median(old['log'].sum(1))]),('high',ratio[old['log'].sum(1)>=np.median(old['log'].sum(1))])]:
            sensitivity.append((split,0,label,score(p['log'][:,None,:]*lib)))
        for group in ['winterwear','rainwear']:
            mask=a.loc[ids].sub_category.eq(group).to_numpy()
            t=a.loc[ids[mask]]
            z=actual[mask]
            l,m,h=q[mask].transpose(2,0,1)
            e=z[:,:,None]-q[mask]
            pb=np.maximum(e*[.1,.5,.9],e*[-.9,-.5,-.1]).mean()
            cv=((l<=z)&(z<=h)).mean(1)
            ci=np.quantile(np.random.default_rng(42).choice(cv,(3000,len(cv))).mean(1),[.025,.975])
            windows.append([split,group,len(z),str(sorted(t.launch_date.dt.strftime('%Y-%m-%d').unique())),str(t.season.value_counts().to_dict()),(m-z).sum()/z.sum(),(h-l).mean(),pb,cv.mean(),*ci])
        j=np.argmax(abs(buy(draws.sum(2),1,1)-actual.sum(1)))
        print(a.loc[ids[j]].to_dict(),actual[j].sum(),np.quantile(draws[j].sum(1),[.1,.5,.9]))
    pd.DataFrame(windows,columns='split group n dates seasons bias width pinball coverage low high'.split()).to_csv(DEST/'season.csv',index=False)
    s=pd.DataFrame(sensitivity,columns=['split','seed','sample','primary'])
    s.to_csv(DEST/'sensitivity.csv',index=False)
    print(s[s.split=='test'].groupby('sample').primary.agg(['min','max']))
    print(pd.read_csv(DEST/'season.csv').iloc[:,[0,1,2,5,6,7,8,9,10]].round(3))
    print(ev.score(pd.read_csv(OUT/'local/R4_dev_predictions.csv'),d)['primary_score'])

if __name__=='__main__':
    main()
