"""First-week forecast ablations using frozen predictions and mature residuals."""
import numpy as np
import pandas as pd

from .advanced import loadfold
from .data import OUT, eligible, read
from .decisions import buy, cost
from .folds import DATES, LOCAL
from .score import evaluate
from .uncertainty import bands, paths

BASE = "G_price_calendar_selected"
CONTROLS = {"price": "B_price", "calendar": "B_calendar", "price_calendar": "B_drop_interact",
            "plain_tree": "A0"}


def factor(observed, forecast, strength, minimum):
    """Absolute-error-optimal multiplier, shrunk toward the current forecast."""
    good = forecast > 1
    if good.sum() < minimum:
        return 1.
    weights = forecast[good]
    ratio = observed[good] / weights
    order = np.argsort(ratio)
    median = ratio[order[np.searchsorted(weights[order].cumsum(), weights.sum()/2)]]
    return 1 + (np.clip(median,.75,1.25)-1)*good.sum()/(good.sum()+strength)


def summarize(ids, truth, scenario, dates, reference):
    q = bands(scenario)
    r = evaluate("rolling", "first_week", ids, q, truth, scenario)
    errors = abs(truth[:,0]-q[:,0,1])
    gain = reference-errors
    sums = pd.DataFrame({"gain":gain,"sales":truth[:,0]},index=dates.to_numpy()).groupby(level=0).sum().to_numpy()
    sample = np.random.default_rng(42).integers(len(sums),size=(4000,len(sums)))
    numerator, denominator = sums[sample].sum(1).T
    lo,hi = np.quantile(numerator/denominator,[.025,.975])
    totals = scenario.sum(2)
    return dict(n=len(ids), week1=errors.sum()/truth[:,0].sum(),
                bias=(q[:,0,1]-truth[:,0]).sum()/truth[:,0].sum(),
                week1_coverage=((truth[:,0]>=q[:,0,0])&(truth[:,0]<=q[:,0,2])).mean(),
                low=lo,high=hi,wape=r["wape"],score=r["primary"],coverage=r["coverage"],sis=r["sis"],
                loss31=cost(truth.sum(1),buy(totals,3,1),3,1).mean())


def main():
    a,y,*_=read()
    cache=LOCAL/"accuracy"
    def prediction(model,i):
        return np.load(cache/f"{model}_{i}.npy")
    cal=loadfold(0,1)["ids"]
    yc=y.loc[cal].to_numpy()
    ratios=paths(prediction(BASE,1),prediction(BASE,1),yc)
    ratios[np.arange(len(cal)),np.arange(len(cal))]=np.nan
    history=[(cal,np.nanmedian(ratios[:,:,0],axis=1))]
    results=[]
    factors=[]
    for i in range(2,6):
        ids=loadfold(0,i)["ids"]
        target=a.loc[ids]
        truth=y.loc[ids].to_numpy()
        parent=paths(prediction(BASE,i),prediction(BASE,1),yc)
        med=bands(parent)[:,0,1]
        historical=np.concatenate([entry[0] for entry in history])
        past=np.concatenate([entry[1] for entry in history])
        mature=eligible(a.loc[historical],DATES[i]).to_numpy()
        assert not set(ids)&set(historical[mature])
        actual=y.loc[historical].to_numpy()[:,0]
        variants={"baseline":parent}
        for key,model in CONTROLS.items():
            scenarios=paths(prediction(model,i),prediction(model,1),yc)
            variants[key]=parent.copy()
            variants[key][:,:,0]=scenarios[:,:,0]
        for group in ("global","price_band","season"):
            adjust=np.ones(len(ids))
            if group=="global":
                adjust[:]=factor(actual[mature],past[mature],30,12)
            else:
                field=a.loc[historical,group].to_numpy()
                for level in target[group].unique():
                    use=mature & (field==level)
                    scale=factor(actual[use],past[use],30,12)
                    adjust[target[group].eq(level)]=scale
                    factors.append(dict(origin=DATES[i],field=group,level=level,n=use.sum(),factor=scale))
            variants["adjust_"+group]=parent.copy()
            variants["adjust_"+group][:,:,0]*=adjust[:,None]
        results.append((i,ids,truth,variants))
        history.append((ids,med))
    ids=np.concatenate([r[1] for r in results])
    yall=np.concatenate([r[2] for r in results])
    keep=np.concatenate([r[3]["baseline"] for r in results])
    saved=pd.read_csv(OUT/"accuracy"/"frozen_reference.csv")
    assert np.array_equal(saved.sku_id.to_numpy(),ids.repeat(8))
    np.testing.assert_allclose(bands(keep).reshape(-1,3),saved.iloc[:,2:5],atol=1e-6)

    rows=[]
    for method in results[0][3]:
        for fold,keys,z,variants in results+[(None,ids,yall,{method:np.concatenate([r[3][method] for r in results]),"ref":keep})]:
            ref=abs(z[:,0]-bands(variants["baseline"] if fold else variants["ref"])[:,0,1])
            q=variants[method]
            rows.append(dict(origin=DATES[fold] if fold else "all",model=method,
                             **summarize(keys,z,q,a.loc[keys].launch_date,ref)))
    dest=OUT/"accuracy"
    table=pd.DataFrame(rows)
    table.to_csv(dest/"first_week_metrics.csv",index=False)
    pd.DataFrame(factors).to_csv(dest/"first_week_factors.csv",index=False)

    target=a.loc[ids]
    q=bands(keep)[:,0,1]
    diag=[]
    for group in ["sub_category","price_band","season","marketing_spend_flag","launch_month","observed_volume"]:
        value=pd.qcut(yall[:,0],4,labels=False) if group=="observed_volume" else target[group].to_numpy()
        for item in np.unique(value):
            use=value==item
            delta=q[use]-yall[use,0]
            diag.append(dict(group=group,value=item,n=use.sum(),error=abs(delta).sum(),
                             wape=abs(delta).sum()/yall[use,0].sum(),bias=delta.sum()/yall[use,0].sum()))
    pd.DataFrame(diag).to_csv(dest/"first_week_segments.csv",index=False)
    print(table.query("origin=='all'").round(5).to_string(index=False))
    print(pd.DataFrame(diag).query("group in ['price_band','observed_volume','season']").round(4).to_string(index=False))


if __name__=="__main__":
    main()
