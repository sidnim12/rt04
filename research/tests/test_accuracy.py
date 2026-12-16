import numpy as np
import pandas as pd
from research.src.data import eligible
from research.src.uncertainty import bands
from research.src.score import evaluate

def test_maturity_at_quarter_boundary():
    products=pd.DataFrame({"launch_date":pd.to_datetime(["2025-05-12","2025-05-19","2025-07-07"])})
    assert eligible(products,"2025-07-07").tolist()==[True,False,False]

def test_official_wape_uses_calibrated_median():
    raw=np.full((2,8),10.)
    ratios=np.repeat(np.array([1.,2.,3.])[:,None],8,axis=1)
    draws=raw[:,None,:]*ratios
    observed=np.full((2,8),20.)
    q=bands(draws)
    scored=evaluate("toy","controlled",["a","b"],q,observed,draws)
    assert abs(raw-observed).sum()/observed.sum()==.5
    assert scored["wape"]==0 and scored["coverage"]==1
    assert np.all(q[:,:,0]<=q[:,:,1]) and np.all(q[:,:,1]<=q[:,:,2])
