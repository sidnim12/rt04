"""Build one coherent buyer snapshot (forecast, scenarios, buys, review, drivers, allocation) for a V2-P06-001 arm.

The control snapshot must reproduce the current ``data/demo`` files byte for byte. The same code then
builds the season-by-subcategory snapshot into an isolated directory for review before any swap.
"""

import argparse
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
from catboost import Pool

from purchase import recommend
from research.src.decisions import allocate
from research.src.score import frame
from research.src.uncertainty import bands

HERE = Path(__file__).parent
RUNNER = HERE.parent / 'V2-P06-001' / 'run_screens.py'
COST_PAIRS = [(1, 3), (1, 1), (2, 1), (3, 1), (5, 1)]


def load_runner():
    spec = importlib.util.spec_from_file_location('run_screens', RUNNER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Unlimited:
    def before_fit(self):
        pass


def fit_incoming(rs, ctx, spec):
    """Refit both learners at the incoming origin and return models, frames and component predictions."""
    from catboost import CatBoostRegressor
    from lightgbm import LGBMRegressor
    train, target = ctx.cohort(*rs.INCOMING)
    source, query = rs.design(ctx, spec, train, target)
    log = np.log1p(ctx.truth.loc[train].to_numpy().ravel())
    categorical = rs.categorical(source)
    cat = CatBoostRegressor(**rs.TREE).fit(source, log, cat_features=categorical)
    encoded = pd.get_dummies(source, dtype=float)
    light = LGBMRegressor(**rs.LGB).fit(encoded, log)
    encoded_query = pd.get_dummies(query, dtype=float).reindex(columns=encoded.columns, fill_value=0)
    points = [np.expm1(p).clip(0) for p in (cat.predict(query), light.predict(encoded_query))]
    return train, target, query, encoded_query, categorical, cat, light, points


def drivers(query, encoded_query, categorical, cat, light, points):
    details = pd.DataFrame(index=query.index)
    details['week_number'] = query.age
    prefixes = sorted(categorical, key=len, reverse=True)
    contributions = [
        (cat.get_feature_importance(Pool(query, cat_features=categorical), type='ShapValues', thread_count=4), query.columns),
        (light.booster_.predict(encoded_query, pred_contrib=True, num_threads=4), encoded_query.columns),
    ]
    for (values, columns), name, units in zip(contributions, ['catboost', 'lightgbm'], points):
        np.testing.assert_allclose(np.expm1(values.sum(1)).clip(0), units.ravel(), rtol=2e-5, atol=1e-5)
        effects = pd.DataFrame(0., index=query.index, columns=query.columns)
        for j, column in enumerate(columns):
            source = column if column in query else next(k for k in prefixes if column.startswith(k + '_'))
            effects[source] += values[:, j]
        position = np.abs(effects.to_numpy()).argmax(1)
        details[name + '_units'] = units.ravel()
        details[name + '_weight'] = .5
        details[name + '_top_field'] = effects.columns.to_numpy()[position]
        details[name + '_log_effect'] = effects.to_numpy()[np.arange(len(position)), position]
    return details


def orders_table(ids, totals, catalogue, history):
    low, mid, high = np.quantile(totals, [.1, .5, .9], axis=1)
    result = pd.DataFrame(dict(low=low, median=mid, high=high, width=high - low), index=ids)
    for under, over in COST_PAIRS:
        decisions = [recommend(row, under, over) for row in totals]
        result[f'buy_{under}_{over}'] = [d.units for d in decisions]
        result[f'expected_loss_{under}_{over}'] = [d.expected_loss for d in decisions]
    result['shortage_probability'] = (totals > result.buy_1_1.to_numpy()[:, None]).mean(1)
    result['relative_width'] = result.width / result['median'].clip(lower=1)
    result['cost_sensitivity'] = result.buy_3_1 - result.buy_1_3
    target = catalogue.loc[ids]
    result['name'] = target.sku_name
    result['unseen'] = (~target.material.isin(history.material)) | (~target.colour.isin(history.colour))
    result.index.name = 'sku_id'
    return result


def build(arm, output):
    rs = load_runner()
    ctx = rs.Context(Unlimited())
    spec = rs.spec_of() if arm == 'control' else rs.spec_of(arm)
    calibration_ids, calibration_raw, _ = rs.forecast(ctx, spec, *rs.CALIBRATION)
    library = ctx.truth.loc[calibration_ids].to_numpy() / calibration_raw.clip(1)
    train, ids, query, encoded_query, categorical, cat, light, points = fit_incoming(rs, ctx, spec)
    raw = np.average(points, axis=0, weights=[.5, .5]).reshape(-1, 8)
    _, runner_raw, _ = rs.forecast(ctx, spec, *rs.INCOMING)
    np.testing.assert_array_equal(raw, runner_raw)
    draws = raw[:, None, :] * library
    quantiles = bands(draws)
    totals = draws.sum(axis=2)
    output.mkdir(parents=True, exist_ok=False)
    # Match the line endings of the files the demo and tests already use.
    write, legacy = dict(lineterminator='\n'), dict(lineterminator='\r\n')
    frame(ids, quantiles).to_csv(output / 'inner_blend_incoming.csv', index=False, **legacy)
    scenarios = pd.DataFrame(totals, index=ids, columns=[f'scenario_{k}' for k in range(1, totals.shape[1] + 1)])
    scenarios.index.name = 'sku_id'
    scenarios.to_csv(output / 'scenario_totals.csv', **legacy)
    bank = ctx.history.loc[train]
    orders = orders_table(ids, totals, ctx.catalogue, bank)
    orders.to_csv(output / 'inner_blend_orders.csv', float_format='%.6f', **write)
    review = orders.nlargest(10, 'width').copy()
    review['reason'] = [
        f'Total range {r.low:.0f} to {r.high:.0f} units. Check whether a shortage or excess is costlier. '
        f'The buy changes by {r.cost_sensitivity} units.' for r in review.itertuples()]
    review['relative_width'] = review.relative_width.round(6)
    review[['name', 'buy_1_1', 'relative_width', 'unseen', 'reason']].to_csv(output / 'inner_blend_review.csv', **write)
    evidence = drivers(query, encoded_query, categorical, cat, light, points)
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
    parser.add_argument('arm', choices=['control', 'season_sub'])
    parser.add_argument('--output-dir', required=True, type=Path)
    arguments = parser.parse_args()
    build(arguments.arm, arguments.output_dir)
