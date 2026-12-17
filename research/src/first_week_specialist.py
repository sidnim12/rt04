"""Compare a dedicated launch-week tree with the shared eight-week blend."""
import numpy as np
import pandas as pd
from catboost import CatBoostRegressor
from .advanced import loadfold
from .config import TREE
from .data import CAT, OUT, eligible, features, read
from .first_week import BASE, summarize
from .folds import LOCAL
from .uncertainty import bands, paths


def main():
    a,y,_,c,*_=read()
    x=features(a,c).iloc[::8].copy()
    history=a.loc[y.index]
    def relative(t,h):
        med=h.groupby("sub_category").price_inr.median()
        return t.price_inr/t.sub_category.map(med).fillna(h.price_inr.median()).fillna(t.price_inr)
    x["relative_price"]=pd.concat([relative(t,history[eligible(history,date)])
                                    for date,t in a.groupby("launch_date")])
    x["season_family"]=x.sub_category+"_"+x.imd_season
    cats=CAT+["imd_season","season_family"]
    cache=LOCAL/"accuracy"
    def incumbent(i):
        return np.load(cache/f"{BASE}_{i}.npy")
    cal=loadfold(0,1)
    yc=y.loc[cal["ids"]].to_numpy()
    weekly,rows=[],[]
    for i in range(1,6):
        f=loadfold(0,i)
        h,t=f["train"],f["ids"]
        # Recompute target price positioning from the eligible forecast snapshot.
        target=x.loc[t].assign(relative_price=relative(a.loc[t],a.loc[h]))
        model=CatBoostRegressor(**TREE)
        model.fit(x.loc[h],np.log1p(y.loc[h,1]),cat_features=cats)
        point=incumbent(i).copy()
        point[:,0]=np.expm1(model.predict(target)).clip(0)
        if i==1:
            fitted=point
            continue
        ref=paths(incumbent(i),incumbent(1),yc)
        weekly.append((t,y.loc[t].to_numpy(),ref,paths(point,fitted,yc)))
    ids,z,ref,new=[np.concatenate(v) for v in zip(*weekly)]
    error=abs(z[:,0]-bands(ref)[:,0,1])
    for label,scenario in [("specialist",new),("half_specialist",(ref+new)/2)]:
        rows.append(dict(model=label,**summarize(ids,z,scenario,a.loc[ids].launch_date,error)))
    results=pd.DataFrame(rows)
    results.to_csv(OUT/"accuracy"/"first_week_specialist_metrics.csv",index=False)
    print(results.round(5).to_string(index=False))


if __name__=="__main__":
    main()
