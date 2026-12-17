import numpy as np
import pandas as pd
from research.src.gower import gower,nearest,ess,shape
from research.src.portfolio import constrained,coherent
from research.src.data import read
from research.src.advanced import systematic
from research.src.uncertainty import bands

def test_distance():
    a=read()[0].iloc[:3].copy()
    a['launch_month']=[1,12,6]
    a['price_inr']=123
    a.loc[a.index[0],'colour']='?'
    d,c,p=gower(a,a)
    assert np.isclose(p[0,1,6],1/6) and np.isnan(p[0,1,5]) and np.isnan(p[0,1,2])
    assert d[0,0]==0 and c[0,0]<1 and np.allclose(d,d.T)
    blank=a.copy().astype(object)
    blank.loc[:,:]=np.nan
    assert np.isinf(gower(blank,a)[0]).all()

def test_exact_and_support():
    ix,w=nearest(np.array([[0,0,.2],[np.inf,np.inf,np.inf]]))
    np.testing.assert_allclose(w,[[.5,.5,0],[0,0,0]])
    np.testing.assert_allclose(ess(w),[2,0])

def test_shape_and_paths():
    assert np.allclose(shape(np.zeros((3,8))),.125)
    z=np.arange(48).reshape(2,3,8)
    np.testing.assert_array_equal(systematic(np.ones((2,3))/3),[[0,1,2],[0,1,2]])
    q=bands(z)
    assert (np.diff(q,axis=2)>=0).all()
    assert np.allclose(coherent(z,np.ones(6)/6).sum(-1),z)

def test_budget():
    z=np.array([[2,4,5],[1,3,4]])
    q=constrained(z,4)
    assert q.sum()<=4 and (q>=0).all()
    best=min(abs(z-np.array([[i],[j]])).sum() for i in range(5) for j in range(5-i))
    assert abs(z-q[:,None]).sum()==best
