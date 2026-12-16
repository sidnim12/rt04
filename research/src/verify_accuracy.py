"""Replay the shared experiment without replacing the committed predictions."""
import ast
from pathlib import Path
from unittest.mock import patch
import hashlib
import runpy
import numpy as np
import pandas as pd
import evaluate
from . import data
from .folds import DATES, ENDS

def main():
    root=data.OUT
    for line in (root/'inputs.sha256').read_text().splitlines():
        digest,name=line.split('  ')
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==digest,name
    reference=root/'accuracy'
    replay=root/'local'/'replay'
    target=replay/'accuracy'
    target.mkdir(exist_ok=True,parents=True)
    a,y,*_=data.read()
    history=a.loc[y.index]
    prior=None
    for date,end in zip(DATES,ENDS):
        train=history[data.eligible(history,date)]
        batch=a[(a.launch_date>=date)&(a.launch_date<end)]
        assert train.index.intersection(batch.index).empty
        assert train.launch_date.max()+pd.Timedelta(days=56)<=batch.launch_date.min()
        if date==DATES[2]:
            assert prior.launch_date.max()+pd.Timedelta(days=56)<=batch.launch_date.min()
        prior=batch
    with patch.object(data,'OUT',replay):
        runpy.run_module('research.src.accuracy_ensemble',run_name='__main__')
    selection=(target/'ensemble_selection.txt').read_text()
    weights=ast.literal_eval(selection.split("'weights': ",1)[1].split(", 'price_factors'",1)[0])
    assert weights==(.5,0,.5)
    print('Selected CatBoost, XGBoost and LightGBM shares',weights)
    for method in ['inner_blend','price_correction']:
        rows=pd.read_csv(target/f'{method}.csv')
        expected=y.loc[rows.sku_id.unique()].to_numpy().ravel()
        assert np.array_equal(rows.actual,expected)
        assert len(rows)==2704 and rows.sku_id.nunique()==338
        assert not rows.duplicated(['sku_id','week_number']).any()
        verified=evaluate.validate_submission(rows.copy())
        labels=rows[['sku_id','week_number','actual']].rename(columns={'actual':'actual_units'})
        result=evaluate.score(verified,labels)
        recorded=pd.read_csv(reference/f'{method}_metrics.csv').iloc[0]
        measured=pd.read_csv(target/f'{method}_metrics.csv').iloc[0]
        for col in ['wape','primary','coverage','sis','raw_wape','total_wape','cost_1_1','cost_3_1','cost_1_3']:
            np.testing.assert_allclose(measured[col],recorded[col],rtol=1e-7,atol=1e-8)
        if method=='inner_blend':
            control=pd.read_csv(reference/'frozen_reference.csv')
            assert control[['sku_id','week_number']].equals(rows[['sku_id','week_number']])
            comparison=evaluate.score(evaluate.validate_submission(control),labels)
            assert comparison['primary_score']==.715236
            assert comparison['components']['wape']==.365673
            print('Frozen comparison',comparison['primary_score'],comparison['components'])
        assert result['primary_score']==recorded.primary
        fresh=evaluate.validate_submission(pd.read_csv(target/f'{method}_incoming.csv'))
        saved=pd.read_csv(reference/f'{method}_incoming.csv')
        pd.testing.assert_frame_equal(fresh,saved,rtol=1e-7,atol=1e-8)
        assert len(fresh)==1200
        print(method,measured[['primary','wape','coverage','sis','cost_3_1']].to_dict(),'1200 predictions matched')
        for date,end in zip(DATES[2:6],ENDS[2:6]):
            part=rows[rows.sku_id.map(a.launch_date).between(date,end,inclusive='left')]
            print(date,len(part)//8,abs(part.actual-part.p50).sum()/part.actual.sum())

if __name__=='__main__':
    main()
