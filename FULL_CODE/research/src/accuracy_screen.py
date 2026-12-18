"""Frozen rolling accuracy screen. Run from repository root as a module."""
from pathlib import Path
from time import perf_counter
import numpy as np
import pandas as pd
from catboost import CatBoostRegressor
from xgboost import XGBRegressor
from lightgbm import LGBMRegressor
from .data import read, features, eligible, CAT
from .folds import DATES, ENDS
from .config import TREE, COSTS
from .gower import gower, nearest, shape
from .models import distance
from .score import evaluate, frame, resample
from .uncertainty import bands
from .decisions import buy, cost

OUT = Path("research/outputs/accuracy")
OUT.mkdir(exist_ok=True)
a, y, _, calendar, _, _, new = read()
weekly = features(a, calendar)
history = a.loc[y.index]
losses = dict(raw_mae="MAE", raw_median="Quantile:alpha=0.5", raw_rmse="RMSE",
              huber="Huber:delta=100", poisson="Poisson")
models = ["incumbent", *losses, "depth4", "price", "calendar", "marketing", "momentum",
          "interaction", "neighbor", "novelty", "xgb", "lgb"]
predictions = {}
times = {}
targets = []
# Historical features are frozen separately at every launch Monday.
extra = pd.DataFrame(index=a.index, columns=["price","momentum","neighbor","novelty"], dtype=float)
for date, group in a.groupby("launch_date"):
    past = history[eligible(history,date)]
    if past.empty:
        continue
    ix, weights = nearest(gower(group,past)[0],12)
    totals = y.loc[past.index].sum(axis=1)
    extra.loc[group.index,"neighbor"] = (totals.to_numpy()[ix]*weights).sum(1)
    extra.loc[group.index,"price"] = group.price_inr / group.sub_category.map(past.groupby("sub_category").price_inr.median())
    extra.loc[group.index,"momentum"] = group.sub_category.map(totals.groupby(past.sub_category).median())
    extra.loc[group.index,"novelty"] = group.material.map(past.material.value_counts(normalize=True)).fillna(0)
for fold in range(7):
    date = DATES[fold]
    train = history[eligible(history,date)].index
    target = a.index[(a.launch_date>=date)&(a.launch_date<ENDS[fold])]
    targets.append(target)
    assert not train.intersection(target).size
    labels = y.loc[train].to_numpy().ravel()
    snapshot = a.loc[train]
    target_attributes = a.loc[target]
    totals = y.loc[train].sum(axis=1)
    nbr, weight = nearest(gower(target_attributes,snapshot)[0],12)
    query_features = dict(
        price=target_attributes.price_inr / target_attributes.sub_category.map(snapshot.groupby("sub_category").price_inr.median()),
        momentum=target_attributes.sub_category.map(totals.groupby(snapshot.sub_category).median()),
        neighbor=(totals.to_numpy()[nbr]*weight).sum(1),
        novelty=target_attributes.material.map(snapshot.material.value_counts(normalize=True)).fillna(0),
    )
    outputs = {}
    for name in models:
        start = perf_counter()
        X = weekly.copy()
        if name in extra:
            X[name] = extra[name].reindex(X.index).to_numpy()
            X.loc[target,name] = np.repeat(np.asarray(query_features[name]),8)
        if name == "calendar":
            X["season_sub"] = X.imd_season + "_" + X.sub_category
        if name == "marketing":
            X["campaign_age"] = X.campaign * X.age
        if name == "interaction":
            X["material_sub"] = X.material + "_" + X.sub_category
        if name in ["xgb","lgb"]:
            Xtrain = pd.get_dummies(X.loc[train],dtype=float)
            Xt = pd.get_dummies(X.loc[target],dtype=float).reindex(columns=Xtrain.columns,fill_value=0)
            model = (XGBRegressor(n_estimators=160,max_depth=4,learning_rate=.08,n_jobs=4,random_state=42)
                     if name=="xgb" else LGBMRegressor(n_estimators=160,num_leaves=15,learning_rate=.08,n_jobs=4,random_state=42,verbosity=-1))
            model.fit(Xtrain,np.log1p(labels))
        else:
            config = dict(TREE,loss_function=losses.get(name,"RMSE"))
            if name=="depth4":
                config["depth"]=4
            model = CatBoostRegressor(**config)
            Xt = X.loc[target]
            model.fit(X.loc[train], labels if name in losses else np.log1p(labels),
                      cat_features=[c for c in X if c in CAT+["imd_season","season_sub","material_sub"]])
        raw = model.predict(Xt)
        outputs[name] = (raw if name in losses else np.expm1(raw)).clip(0).reshape(-1,8)
        times[name] = times.get(name,0) + perf_counter()-start
    for metric, dist in [("gower",gower(a.loc[target],a.loc[train])[0]),("custom",distance(a.loc[target],a.loc[train]))]:
        for k in (5,12,25):
            ix,w = nearest(dist,k)
            outputs[f"{metric}{k}"] = (y.loc[train].to_numpy()[ix]*w[:,:,None]).sum(1)
    base = outputs["incumbent"]
    outputs["blend"] = (base+outputs["xgb"])/2
    outputs["shape"] = base.sum(1,keepdims=True)*shape(outputs["gower12"])
    close = gower(a.loc[target],a.loc[train])[0].min(1)<.1
    outputs["selective"] = np.where(close[:,None],.9*base+.1*outputs["gower12"],base)
    if fold:
        past = targets[0][eligible(a.loc[targets[0]],date)]
        ix,w = nearest(gower(a.loc[target],a.loc[past])[0],12)
        residual = y.loc[past].to_numpy()-predictions[0]["incumbent"][targets[0].get_indexer(past)]
        outputs["residual"] = (base + .25*(residual[ix]*w[:,:,None]).sum(1)).clip(0)
        outputs["bias_adjust"] = base*(y.loc[past].to_numpy().sum()/predictions[0]["incumbent"][targets[0].get_indexer(past)].sum())
    if fold == 0:
        candidates = ["incumbent","depth4","price","momentum","neighbor","xgb","lgb","blend",*losses]
        inner_truth = y.loc[target].to_numpy()
        selected = min(candidates,key=lambda k: abs(outputs[k]-inner_truth).sum())
        (OUT/"inner_selection.txt").write_text(selected)
    outputs["inner_selected"] = outputs[selected]
    predictions[fold]=outputs
    print("completed snapshot",date,flush=True)

ids = targets[2].append(targets[3:6])
truth = y.loc[ids].to_numpy()
rows, periods, segments = [], [], []
reference = None
for name in predictions[1]:
    raw = np.concatenate([predictions[i][name] for i in range(2,6)])
    ratios = y.loc[targets[1]].to_numpy()/predictions[1][name].clip(1)
    draws = raw[:,None,:]*ratios
    q = bands(draws)
    row = evaluate("rolling",name,ids,q,truth,draws)
    boot = resample(truth,q,a.loc[ids].launch_date)
    if reference is None:
        reference = boot
        saved = pd.read_csv("research/outputs/advanced/rolling_predictions.csv").set_index(["sku_id","week_number"])
        rebuilt = frame(ids,q).set_index(["sku_id","week_number"])
        np.testing.assert_allclose(rebuilt,saved.loc[rebuilt.index],rtol=1e-5,atol=.001)
    row["primary_low"],row["primary_high"]=np.quantile((boot-reference)[1:],[.025,.975])
    row.update(raw_wape=abs(raw-truth).sum()/truth.sum(),bias=(q[:,:,1]-truth).sum()/truth.sum(),
               fit_predict_seconds=times.get(name,np.nan),total_wape=abs(np.median(draws.sum(2),axis=1)-truth.sum(1)).sum()/truth.sum())
    for u,o in COSTS:
        row[f"cost_{u}_{o}"]=cost(truth.sum(1),buy(draws.sum(2),u,o),u,o).mean()
    rows.append(row)
    result=frame(ids,q)
    result["actual"]=truth.ravel()
    result["raw"]=raw.ravel()
    result.to_csv(OUT/(name+".csv"),index=False)
    for field in ["sub_category","price_band","season","launch_month","week_number"]:
        groups=result.groupby(field if field=="week_number" else result.sku_id.map(a[field]))
        for value,g in groups:
            segments.append([name,field,value,abs(g.actual-g.p50).sum()/g.actual.sum()])
    for i in range(2,6):
        g=result[result.sku_id.isin(targets[i])]
        periods.append([name,DATES[i],abs(g.actual-g.p50).sum()/g.actual.sum()])
    frame(targets[6],bands(predictions[6][name][:,None,:]*ratios)).to_csv(OUT/(name+"_incoming.csv"),index=False)
pd.DataFrame(rows).to_csv(OUT/"leaderboard.csv",index=False)
pd.DataFrame(periods,columns=["model","origin","wape"]).to_csv(OUT/"periods.csv",index=False)
pd.DataFrame(segments,columns=["model","field","value","wape"]).to_csv(OUT/"segments.csv",index=False)


