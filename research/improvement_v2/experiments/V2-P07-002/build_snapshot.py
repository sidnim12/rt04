"""Build the buyer snapshot for a V2-P07-001 arm with the V2-P06-002 table logic.

``control`` must reproduce the current data/demo files byte for byte. Incoming SKUs launched in
October to December would keep the control forecast under the registered routing rule; the July 2026
catalogue has none, which the builder asserts.
"""

import argparse
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd

from research.src.decisions import allocate
from research.src.score import frame
from research.src.uncertainty import bands

HERE = Path(__file__).parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


P7 = load('p7_screen', HERE.parent / 'V2-P07-001' / 'run_screen.py')
P6 = load('p6_snapshot', HERE.parent / 'V2-P06-002' / 'build_snapshot.py')


def build(arm, output):
    study = P7.Study()
    ctx = study.ctx
    spec = P7.ARMS[arm]
    assert spec['bag'] == 1 and not spec['tweedie'], 'Driver tables need one log-target model per learner'
    calibration_ids, calibration_raw = study.raw(spec, *P7.CALIBRATION)
    library = ctx.truth.loc[calibration_ids].to_numpy() / calibration_raw.clip(1)
    train, ids = ctx.cohort(*P7.INCOMING)
    months = ctx.catalogue.loc[ids].launch_date.dt.month
    assert not months.isin(P7.OCTOBER_QUARTER).any()
    source, query = study.design(spec, P7.INCOMING[0], train, ids)
    labels = ctx.truth.loc[train].to_numpy().ravel()
    point, points, models, categorical, encoded_query = P7.fit_predict(spec, source, labels, query, return_models=True)
    raw = point.reshape(-1, 8)
    np.testing.assert_array_equal(raw, study.raw(spec, *P7.INCOMING)[1])
    cat, light = models[0][1], models[1][1]
    draws = raw[:, None, :] * library
    quantiles = bands(draws)
    totals = draws.sum(axis=2)
    output.mkdir(parents=True, exist_ok=False)
    write, legacy = dict(lineterminator='\n'), dict(lineterminator='\r\n')
    frame(ids, quantiles).to_csv(output / 'inner_blend_incoming.csv', index=False, **legacy)
    scenarios = pd.DataFrame(totals, index=ids, columns=[f'scenario_{k}' for k in range(1, totals.shape[1] + 1)])
    scenarios.index.name = 'sku_id'
    scenarios.to_csv(output / 'scenario_totals.csv', **legacy)
    bank = ctx.history.loc[train]
    orders = P6.orders_table(ids, totals, ctx.catalogue, bank)
    orders.to_csv(output / 'inner_blend_orders.csv', float_format='%.6f', **write)
    review = orders.nlargest(10, 'width').copy()
    review['reason'] = [
        f'Total range {r.low:.0f} to {r.high:.0f} units. Check whether a shortage or excess is costlier. '
        f'The buy changes by {r.cost_sensitivity} units.' for r in review.itertuples()]
    review['relative_width'] = review.relative_width.round(6)
    review[['name', 'buy_1_1', 'relative_width', 'unseen', 'reason']].to_csv(output / 'inner_blend_review.csv', **write)
    evidence = P6.drivers(query, encoded_query, categorical, cat, light, points)
    evidence['before_calibration'] = raw.ravel()
    evidence['p50'] = quantiles[:, :, 1].ravel()
    evidence.index.name = 'sku_id'
    evidence.to_csv(output / 'inner_blend_drivers.csv', float_format='%.8f', **legacy)
    regions = ctx.regions[ctx.truth.index.get_indexer(bank.index)]
    volumes = pd.DataFrame(regions.sum(1), index=bank.index).groupby(bank.sub_category).sum()
    target = ctx.catalogue.loc[ids]
    shares = volumes.reindex(target.sub_category).fillna(volumes.sum()).to_numpy()
    shares = shares / shares.sum(1, keepdims=True)
    units = allocate(orders.buy_1_1.to_numpy(), shares)
    clusters = ctx.clusters.index.to_numpy()
    pd.DataFrame(dict(sku_id=ids.repeat(len(clusters)), cluster_id=np.tile(clusters, len(ids)),
                      buy_qty=units.ravel())).to_csv(output / 'inner_blend_allocation.csv', index=False, **write)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('arm', choices=['control', 'shape'])
    parser.add_argument('--output-dir', required=True, type=Path)
    arguments = parser.parse_args()
    build(arguments.arm, arguments.output_dir)
