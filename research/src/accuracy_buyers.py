"""Buyer evidence for the shared inner-period blend. Keep each model's attribution scale."""
import numpy as np
import pandas as pd
from catboost import Pool
from xgboost import DMatrix
from .data import CAT
from .decisions import allocate, buy, cost
from .uncertainty import bands

def drivers(cb, models, native, encoded, predictions, weights):
    """Return component-specific log contributions and the unit forecasts they explain."""
    details = pd.DataFrame(index=native.index)
    details['week_number'] = native.age
    for i, name in enumerate(['catboost','xgboost','lightgbm']):
        if weights[i] == 0:
            continue
        if i == 0:
            pool = Pool(native,cat_features=CAT+['imd_season'])
            values = cb.get_feature_importance(pool,type='ShapValues',thread_count=4)
            columns = native.columns
        else:
            if i == 1:
                values = models[0].get_booster().predict(DMatrix(encoded),pred_contribs=True)
            else:
                values = models[1].booster_.predict(encoded,pred_contrib=True,num_threads=4)
            columns = encoded.columns
        np.testing.assert_allclose(np.expm1(values.sum(1)).clip(0),predictions[i].ravel(),rtol=2e-5,atol=1e-5)
        # Combine all dummy levels of an input before ranking signed effects.
        effects = pd.DataFrame(0., index=native.index, columns=native.columns)
        for j, col in enumerate(columns):
            source = col if col in native else next(k for k in CAT+['imd_season'] if col.startswith(k+'_'))
            effects[source] += values[:,j]
        pos = np.abs(effects.to_numpy()).argmax(1)
        details[name+'_units'] = predictions[i].ravel()
        details[name+'_weight'] = weights[i]
        details[name+'_top_field'] = effects.columns.to_numpy()[pos]
        details[name+'_log_effect'] = effects.to_numpy()[np.arange(len(pos)),pos]
    return details

def plan(ids, draws):
    totals = draws.sum(2)
    low, mid, high = np.quantile(totals,[.1,.5,.9],axis=1)
    result = pd.DataFrame(dict(low=low,median=mid,high=high,width=high-low),index=ids)
    for u,o in [(1,3),(1,1),(2,1),(3,1),(5,1)]:
        quantity = buy(totals,u,o)
        result[f'buy_{u}_{o}'] = quantity
        result[f'expected_loss_{u}_{o}'] = cost(totals,quantity[:,None],u,o).mean(1)
    result['shortage_probability'] = (totals>result.buy_1_1.to_numpy()[:,None]).mean(1)
    result['relative_width'] = result.width/result['median'].clip(lower=1)
    result['cost_sensitivity'] = result.buy_3_1-result.buy_1_3
    return result

def export(out, t, h, draws, raw, evidence, regions, clusters):
    orders = plan(t.index,draws)
    orders['name'] = t.sku_name
    orders['unseen'] = (~t.material.isin(h.material)) | (~t.colour.isin(h.colour))
    orders.to_csv(out/'inner_blend_orders.csv',float_format='%.6f')
    review = orders.nlargest(10,'width').copy()
    review['reason'] = [
        f'Total range {r.low:.0f} to {r.high:.0f} units. Check whether a shortage or excess is costlier. The buy changes by {r.cost_sensitivity} units.'
        for r in review.itertuples()]
    review[['name','buy_1_1','relative_width','unseen','reason']].to_csv(out/'inner_blend_review.csv')
    evidence['before_calibration'] = raw.ravel()
    evidence['p50'] = bands(draws)[:,:,1].ravel()
    evidence.to_csv(out/'inner_blend_drivers.csv',float_format='%.8f')
    volumes = pd.DataFrame(regions.sum(1),index=h.index).groupby(h.sub_category).sum()
    shares = volumes.reindex(t.sub_category).fillna(volumes.sum()).to_numpy()
    shares = shares/shares.sum(1,keepdims=True)
    units = allocate(orders.buy_1_1.to_numpy(),shares)
    pd.DataFrame(dict(sku_id=t.index.repeat(len(clusters)),cluster_id=np.tile(clusters.cluster_id,len(t)),
                      buy_qty=units.ravel())).to_csv(out/'inner_blend_allocation.csv',index=False)
