import numpy as np
import pandas as pd
import pytest
import evaluate
from research.src.data import read,week,eligible,clean,features,OUT
from research.src.models import distance,weights
from research.src.uncertainty import paths,bands
from research.src.decisions import buy,cost,allocate
from research.src.study import load
from research.src.config import DATES

@pytest.fixture(scope='module')
def pack():
    return read()

def test_age():
    start=pd.Series(pd.to_datetime(['2025-01-06','2025-02-24']))
    assert week(start,start.iloc[0]).tolist()==[1,8]
    with pytest.raises(AssertionError):
        week(start,start.iloc[1])

def test_train_boundary(pack):
    a,y,*_=pack
    assert eligible(pd.DataFrame({'launch_date':pd.to_datetime(['2024-01-01','2024-01-08'])}),'2024-02-26').tolist()==[True,False]
    seen=set()
    for key,date in DATES.items():
        ids=set(load(key)['ids'])
        train=a.loc[y.index]
        allowed=set(train[eligible(train,date)].index)
        assert not ids & allowed and seen<=allowed
        seen.update(ids)

def test_features(pack):
    a,y,r,c,g,d,n=pack
    assert clean(pd.Series([' Gray ','NAVY'])).tolist()==['grey','navy blue']
    f=features(a,c)
    assert len(y)==1050 and len(n)==150 and len(d)==5136
    assert 'discontinued_date' not in f and f.loc[f.age>4,'campaign'].eq(0).all()
    np.testing.assert_array_equal(r.sum(2),y)

def test_neighbors(pack):
    a=pack[0].iloc[:6].copy()
    d=distance(a,a)
    assert (d>=0).all() and (d<=1).all()
    np.testing.assert_allclose(d,d.T)
    w=weights(np.array([[0,.1,.5]]))
    np.testing.assert_allclose(w.sum(1),1)
    assert np.all(np.diff(w)<0)

def test_scenarios():
    b=bands(paths(np.ones((1,8)),np.ones((3,8)),np.arange(24).reshape(3,8)))
    assert (b>=0).all() and (np.diff(b,axis=2)>=0).all()
    assert np.allclose(b[0,:,1],np.arange(8,16))

def test_buy():
    z=np.array([[1,4,6,10]])
    for u,o in [(1,1),(3,1),(1,3)]:
        q=buy(z,u,o)[0]
        assert cost(z,q,u,o).sum()==min(cost(z,i,u,o).sum() for i in range(12))

def test_conservation():
    assert allocate(np.array([5]),np.array([[.5,.3,.2]])).tolist()==[[3,1,1]]
    al=pd.read_csv('../submission/R4_cluster_allocation.csv')
    plan=pd.read_csv('../submission/R4_buy_plan.csv',index_col=0)
    assert not al.duplicated(['sku_id','cluster_id']).any() and len(al)==900
    pd.testing.assert_series_equal(al.groupby('sku_id').buy_qty.sum(),plan.buy_qty.sort_index())

def test_schema(pack):
    sub=evaluate.validate_submission(pd.read_csv('../submission/R4_predictions.csv'))
    assert len(sub)==1200 and set(sub.sku_id)==set(pack[-1])
    assert sub.groupby('sku_id').week_number.nunique().eq(8).all()
    assert len(pd.read_csv(OUT/'review.csv').sku_id.unique())==10

def test_driver_identity():
    drivers=pd.read_csv(OUT/'new_drivers.csv').drop(columns=['sku_id','week'])
    np.testing.assert_allclose(drivers.sum(axis=1),np.log1p(load('new')['log'].ravel()),atol=.00002)

