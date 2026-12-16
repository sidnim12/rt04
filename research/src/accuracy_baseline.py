"""Reproduce the official baseline and quantify historical analogue agreement."""
import numpy as np
import pandas as pd
from baseline.baseline import fit_predict
from .data import read,eligible,OUT
from .gower import gower,nearest
from .folds import DATES,ENDS
from .score import ev

a,y,*_=read()
(OUT/"accuracy").mkdir(parents=True,exist_ok=True)
h=a.loc[y.index]
pred=[]
truth=[]
evidence=[]
for i in range(2,6):
    bank=h[eligible(h,DATES[i])]
    target=h[(h.launch_date>=DATES[i]) & (h.launch_date<ENDS[i])]
    assert bank.launch_date.max()+pd.Timedelta(days=56)<=target.launch_date.min()
    assert not bank.index.intersection(target.index).size
    train=y.loc[bank.index].rename_axis(columns="week_number").stack().rename("units_sold").reset_index()
    pred.append(fit_predict(bank.reset_index(),train,target.reset_index()))
    truth.append(y.loc[target.index].rename_axis(columns="week_number").stack().rename("actual_units").reset_index())
    d,coverage,parts=gower(target,bank)
    ix,w=nearest(d,12)
    for field in ["price_band","sub_category","material"]:
        agree=(target[field].to_numpy()[:,None]==bank[field].to_numpy()[ix])
        evidence.append(dict(origin=DATES[i],field=field,weighted_agreement=(agree*w).sum(1).mean()))
    gap=np.abs(bank.price_inr.to_numpy()[ix]/target.price_inr.to_numpy()[:,None]-1)
    evidence.append(dict(origin=DATES[i],field="relative_price_gap",weighted_agreement=(gap*w).sum(1).mean()))
result=ev.score(ev.validate_submission(pd.concat(pred,ignore_index=True)),pd.concat(truth,ignore_index=True))
import json
dest=OUT/"accuracy"
(dest/"baseline.json").write_text(json.dumps(result,indent=2))
pd.DataFrame(evidence).to_csv(dest/"comparables.csv",index=False)
print(result)
