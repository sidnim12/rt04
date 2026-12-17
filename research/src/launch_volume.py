"""Test pre-launch volume signals and correct only week one for flagged products."""
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

from .advanced import loadfold
from .data import OUT, eligible, read
from .first_week import BASE, factor, summarize
from .folds import DATES, LOCAL
from .uncertainty import bands, paths


def comparable_volume(target, historical, actual):
    """Shrink comparable first-week medians toward the subcategory median."""
    scores = []
    for row in target.itertuples():
        family = historical.sub_category.eq(row.sub_category)
        price = historical.price_inr.between(row.price_inr / 1.25, row.price_inr * 1.25)
        campaign = historical.marketing_spend_flag.eq(row.marketing_spend_flag)
        season = historical.season.eq(row.season)
        local = family & price & campaign & season
        broad = actual[family].median() if family.any() else actual.median()
        count = local.sum()
        estimate = (count*actual[local].median()+12*broad)/(count+12) if count else broad
        scores.append(estimate)
    return np.array(scores)


def highest(values):
    order = np.argsort(-values, kind="stable")
    flagged = np.zeros(len(values), dtype=bool)
    flagged[order[:int(np.ceil(len(values)/4))]] = True
    return flagged


def flags(ids, historical, actual, med, a):
    proxy = comparable_volume(a.loc[ids], historical, actual)
    avg_rank = pd.Series(med).rank(pct=True).to_numpy() + pd.Series(proxy).rank(pct=True).to_numpy()
    return {"forecast_top":highest(med), "comparable_top":highest(proxy),
            "combined_top":highest(avg_rank), "comparable_gap":highest(proxy-med)}


def main():
    for line in (OUT/"inputs.sha256").read_text().splitlines():
        digest,name=line.split("  ")
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==digest,name

    a,y,*_=read()
    cache = LOCAL/"accuracy"
    def pred(i):
        return np.load(cache/f"{BASE}_{i}.npy")
    cal=loadfold(0,1)
    yc=y.loc[cal["ids"]].to_numpy()
    raw=pred(1)
    loo=paths(raw,raw,yc)
    i=np.arange(len(raw))
    loo[i,i]=np.nan
    med=np.nanmedian(loo[:,:,0],axis=1)
    def get_flags(f,m):
        return flags(f["ids"],a.loc[f["train"]],y.loc[f["train"],1],m,a)
    history=[(cal["ids"],med,get_flags(cal,med))]
    batches=[]
    flagged=[]
    for i in range(2,6):
        f=loadfold(0,i)
        ids=f["ids"]
        assert eligible(a.loc[f["train"]],DATES[i]).all()
        actual=y.loc[ids].to_numpy()
        base=paths(pred(i),raw,yc)
        med=bands(base)[:,0,1]
        selected=get_flags(f,med)
        prev=np.concatenate([b[0] for b in history])
        before=eligible(a.loc[prev],DATES[i]).to_numpy()
        assert not set(ids)&set(prev[before])
        past_actual=y.loc[prev,1].to_numpy()
        past_pred=np.concatenate([b[1] for b in history])
        variants={"baseline":base}
        for method, chosen in selected.items():
            use=before & np.concatenate([b[2][method] for b in history])
            # Tune no weights on the evaluation products. Shrink learned scale toward one.
            scale=factor(past_actual[use],past_pred[use],30,12)
            variants[method]=base.copy()
            variants[method][chosen,:,0]*=scale
            flagged.append(pd.DataFrame(dict(origin=DATES[i],method=method,sku_id=ids,flagged=chosen,
                realized_top=highest(actual[:,0]),actual=actual[:,0],base=med,
                forecast=bands(variants[method])[:,0,1],prior_count=use.sum(),factor=scale)))
        history.append((ids,med,selected))
        batches.append((i,ids,actual,variants))

    dest=OUT/"accuracy"
    rows=[]
    for method in batches[0][3]:
        for period in [None,2,3,4,5]:
            subset=[b for b in batches if period is None or b[0]==period]
            ids=np.concatenate([b[1] for b in subset])
            actual=np.concatenate([b[2] for b in subset])
            ref=np.concatenate([b[3]["baseline"] for b in subset])
            predq=np.concatenate([b[3][method] for b in subset])
            reference=abs(actual[:,0]-bands(ref)[:,0,1])
            rows.append(dict(origin=DATES[period] if period else "all",model=method,
                             **summarize(ids,actual,predq,a.loc[ids].launch_date,reference)))
    df=pd.DataFrame(rows)
    df.to_csv(dest/"launch_volume_metrics.csv",index=False)
    results=pd.concat(flagged,ignore_index=True)
    groups=[]
    for method,r in results.groupby("method"):
        hit=r.flagged&r.realized_top
        top=r[r.realized_top]
        groups.append(dict(method=method,precision=hit.sum()/r.flagged.sum(),recall=hit.sum()/r.realized_top.sum(),
                           top_wape=abs(top.actual-top.forecast).sum()/top.actual.sum(),
                           top_baseline=abs(top.actual-top.base).sum()/top.actual.sum()))
    signal=pd.DataFrame(groups)
    signal.to_csv(dest/"launch_volume_signals.csv",index=False)
    results.groupby(["origin","method"])[["prior_count","factor"]].first().to_csv(dest/"launch_volume_factors.csv")
    print(df.query("origin=='all'").round(5).to_string(index=False))
    print(signal.round(5).to_string(index=False))
    print(df.pivot(index="origin",columns="model",values="week1").round(5).to_string())


if __name__=="__main__":
    main()
