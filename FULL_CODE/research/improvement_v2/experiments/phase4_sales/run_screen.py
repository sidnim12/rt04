"""Run the two registered historical sales-reuse comparisons."""

import argparse
import hashlib
import json
import os
import platform
import subprocess
import threading
from importlib.metadata import version
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
from catboost import CatBoostRegressor
from lightgbm import LGBMRegressor

from purchase import recommend
from research.src.config import COSTS, TREE
from research.src.data import CAT, clean, eligible, features, read
from research.src.decisions import cost
from research.src.folds import DATES, ENDS
from research.src.score import evaluate, frame, resample
from research.src.uncertainty import bands


HERE = Path(__file__).parent
CONFIG = json.loads((HERE / 'configuration.json').read_text())
WEEK = pd.Timedelta(days=7)
ARMS = ('control', 'holiday', 'partial')
KEY = ['sku_id', 'week_number']
LGB = dict(n_estimators=160, num_leaves=15, learning_rate=.08, n_jobs=4,
           random_state=42, verbosity=-1)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def national_sales(catalogue, calendar, clusters):
    sales = pd.read_csv('data/weekly_sales_history.csv', parse_dates=['week_start'])
    grouped = sales.groupby(['sku_id', 'week_start']).units_sold.agg(['sum', 'size'])
    rows = grouped[grouped['size'].eq(len(clusters))].reset_index().rename(columns={'sum': 'units'})
    rows['launch'] = rows.sku_id.map(catalogue.launch_date)
    rows['category'] = rows.sku_id.map(catalogue.category)
    rows['age'] = (rows.week_start - rows.launch).dt.days // 7 + 1
    rows['festive'] = rows.week_start.map(calendar.festive_sale_flag).eq(1)
    return rows


def holiday_pairs(rows, calendar):
    older = rows[rows.age.ge(9)].copy()
    ordinary = older[~older.festive].set_index(['sku_id', 'week_start']).units
    calendar_index = calendar.index.sort_values()
    sale = calendar.loc[calendar_index].festive_sale_flag.eq(1)
    ordinary_dates = calendar_index[~sale]
    bounds = pd.DataFrame({'week_start': calendar_index[sale]})
    bounds['previous_date'] = pd.Series(ordinary_dates).reindex(
        ordinary_dates.searchsorted(bounds.week_start) - 1).to_numpy()
    bounds['following_date'] = pd.Series(ordinary_dates).reindex(
        ordinary_dates.searchsorted(bounds.week_start)).to_numpy()
    paired = older[older.festive].copy()
    paired = paired.merge(bounds, on='week_start', validate='m:1')
    for name in ('previous', 'following'):
        keys = pd.MultiIndex.from_frame(paired[['sku_id', f'{name}_date']])
        paired[name] = ordinary.reindex(keys).to_numpy()
    paired = paired.dropna(subset=['previous', 'following']).copy()
    paired['available'] = paired.following_date + WEEK
    paired['lift'] = np.log1p(paired.units) - (np.log1p(paired.previous) + np.log1p(paired.following)) / 2
    return paired


def holiday_feature(weekly, attributes, as_of, pairs):
    result = weekly.copy()
    mature = pairs[pairs.available.le(as_of)]
    by_sku = mature.groupby(['category', 'sku_id']).lift.median()
    pools = by_sku.groupby('category').agg(['size', 'median'])
    supported = pools.loc[pools['size'].ge(CONFIG['holiday_min_donor_skus']), 'median']
    active = result.festive_sale_flag.eq(1) & result.category.isin(supported.index)
    assert attributes.index.intersection(mature.sku_id).empty
    result['historical_festive_lift'] = result.category.map(supported).fillna(0) * active
    return result, int(active.sum())


def partial_labels(rows, origin, train, target):
    recent = rows[rows.launch.gt(origin - 8 * WEEK) & rows.age.between(1, 7)]
    selected = recent[recent.week_start.add(WEEK).le(origin)]
    assert not selected.sku_id.isin(train.union(target)).any()
    keys = selected.set_index(['sku_id', 'age']).units
    assert keys.index.is_unique
    return keys


def fit_blend(train, target, labels):
    start = perf_counter()
    log = np.log1p(labels)
    cat = CatBoostRegressor(**TREE).fit(train, log, cat_features=CAT + ['imd_season'])
    encoded = pd.get_dummies(train, dtype=float)
    light = LGBMRegressor(**LGB).fit(encoded, log)
    fitted = perf_counter()
    encoded_target = pd.get_dummies(target, dtype=float).reindex(columns=encoded.columns, fill_value=0)
    points = [np.expm1(p).clip(0) for p in [cat.predict(target), light.predict(encoded_target)]]
    return np.average(points, axis=0, weights=[.5, .5]).reshape(-1, 8), fitted - start, perf_counter() - fitted


def measure(arm, label, ids, truth, raw, quantiles, draws):
    report = evaluate(label, arm, ids, quantiles, truth, draws)
    mid = quantiles[:, :, 1]
    totals = draws.sum(axis=2)
    report.update(skus=len(ids), bias=(mid - truth).sum() / truth.sum(),
                  raw_wape=np.abs(raw - truth).sum() / truth.sum(),
                  lower_miss=(truth < quantiles[:, :, 0]).mean(), upper_miss=(truth > quantiles[:, :, 2]).mean(),
                  total_wape=np.abs(np.median(totals, axis=1) - truth.sum(axis=1)).sum() / truth.sum())
    for under, over in COSTS:
        order = [recommend(scenarios, under, over).units for scenarios in totals]
        report[f'cost_{under}_{over}'] = cost(truth.sum(axis=1), order, under, over).mean()
    return report


def slices(arm, targets, truth, forecast):
    error = forecast[:, :, 1] - truth
    for field, values in targets.items():
        for value in np.unique(values):
            mask = values == value
            observed = truth[mask]
            yield dict(arm=arm, field=field, value=value, rows=mask.sum(), skus=mask.any(axis=1).sum(),
                       wape=np.abs(error[mask]).sum() / observed.sum(), bias=error[mask].sum() / observed.sum(),
                       coverage=((forecast[:, :, 0][mask] <= observed) & (observed <= forecast[:, :, 2][mask])).mean())


def verify_control(rows):
    saved = pd.read_csv('research/outputs/accuracy/inner_blend.csv')
    pd.testing.assert_frame_equal(rows[KEY], saved[KEY])
    np.testing.assert_array_equal(rows.actual, saved.actual)
    np.testing.assert_allclose(rows[['raw', 'p10', 'p50', 'p90']], saved[['raw', 'p10', 'p50', 'p90']],
                               atol=1e-8, rtol=1e-7)


def main(output):
    inputs = dict(line.split('  ', 1)[::-1] for line in Path('research/outputs/inputs.sha256').read_text().splitlines())
    for path, expected in inputs.items():
        assert digest(path) == expected, path
    revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    assert revision == CONFIG['revision']
    output.mkdir(parents=True)
    watchdog = threading.Timer(CONFIG['seconds'], lambda: os._exit(124))
    watchdog.daemon = True
    watchdog.start()
    catalogue, truth, _, calendar, clusters, *_ = read()
    history = catalogue.loc[truth.index]
    weekly = features(catalogue, calendar)
    raw_catalogue = pd.read_csv('data/sku_attributes_history.csv', parse_dates=['launch_date']).set_index('sku_id')
    for column in CAT:
        raw_catalogue[column] = clean(raw_catalogue[column]).fillna('?')
    raw_catalogue['trend'] = (raw_catalogue.launch_date - pd.Timestamp('2023-07-03')).dt.days / 365
    sales = national_sales(raw_catalogue, calendar, clusters)
    pairs = holiday_pairs(sales, calendar)
    historical_holiday = pd.concat([
        holiday_feature(weekly.loc[group.index], group, date, pairs)[0]
        for date, group in history.groupby('launch_date')
    ])

    designs = []
    for start, end in zip(DATES[1:6], ENDS[1:6]):
        origin = pd.Timestamp(start)
        train = history.index[eligible(history, start)]
        target = catalogue[catalogue.launch_date.between(start, end, inclusive='left')]
        assert train.intersection(target.index).empty and target.index.isin(truth.index).all()
        extra = partial_labels(sales, origin, train, target.index)
        holiday, active = holiday_feature(weekly.loc[target.index], target, origin, pairs)
        designs.append((start, train, target, extra, holiday, active))
    assert len(designs[0][2]) == 123
    assert (designs[0][2].launch_date + 8 * WEEK).le(pd.Timestamp(DATES[2])).all()
    support = pd.DataFrame([
        dict(origin=start, train_skus=len(train), target_skus=len(target), extra_rows=len(extra),
             extra_skus=extra.index.get_level_values('sku_id').nunique(), active_holiday_rows=active)
        for start, train, target, extra, _, active in designs
    ])
    support.to_csv(output / 'support.csv', index=False)
    assert support.extra_skus.ge(CONFIG['partial_min_skus_per_origin']).all(), 'Partial support'
    assert support.active_holiday_rows.iloc[1:].sum() >= CONFIG['holiday_min_active_outer_rows'], 'Holiday support'

    forecasts, libraries, timings = {}, {}, []
    all_ids = designs[1][2].index.append([design[2].index for design in designs[2:]])
    for arm in ARMS:
        predictions = []
        for fold, (start, train, target, extra, holiday, _) in enumerate(designs):
            source, query = weekly.loc[train], weekly.loc[target.index]
            labels = truth.loc[train].to_numpy().ravel()
            if arm == 'holiday':
                source, query = historical_holiday.loc[train], holiday
            if arm == 'partial':
                extra_ids = extra.index.get_level_values('sku_id').unique()
                added = features(raw_catalogue.loc[extra_ids], calendar)
                added = added.set_index('age', append=True).loc[extra.index].reset_index('age')
                added = added[source.columns]
                source = pd.concat([source, added])
                labels = np.concatenate([labels, extra.to_numpy()])
            raw, fit, inference = fit_blend(source, query, labels)
            timings.append(dict(arm=arm, origin=start, fit_seconds=fit, predict_seconds=inference))
            if fold == 0:
                libraries[arm] = truth.loc[target.index].to_numpy() / raw.clip(1)
            else:
                predictions.append(raw)
        forecasts[arm] = np.concatenate(predictions)
        if arm == 'control':
            calibrated = bands(forecasts[arm][:, None, :] * libraries[arm])
            verify_control(frame(all_ids, calibrated).assign(raw=forecasts[arm].ravel(), actual=truth.loc[all_ids].to_numpy().ravel()))
        print('Completed', arm, flush=True)

    observed = truth.loc[all_ids].to_numpy()
    dates = catalogue.loc[all_ids].launch_date
    repeat = lambda series: np.repeat(np.asarray(series)[:, None], 8, axis=1)
    festive = weekly.loc[all_ids].festive_sale_flag.to_numpy().reshape(-1, 8)
    season_slices = dict(festive=festive, category=repeat(catalogue.loc[all_ids].category),
                         launch_week=np.tile(np.arange(1, 9), (len(all_ids), 1)),
                         actual_volume_quartile=repeat(pd.qcut(observed.sum(axis=1), 4, labels=False) + 1))
    metrics, segments, scores = [], [], {}
    for arm, raw in forecasts.items():
        draws = raw[:, None, :] * libraries[arm]
        q = bands(draws)
        metrics.append(measure(arm, 'pooled', all_ids, observed, raw, q, draws))
        for start, _, target, *_ in designs[1:]:
            mask = all_ids.isin(target.index)
            metrics.append(measure(arm, start, all_ids[mask], observed[mask], raw[mask], q[mask], draws[mask]))
        segments.extend(slices(arm, season_slices, observed, q))
        scores[arm] = resample(observed, q, dates)
        frame(all_ids, q).assign(raw=raw.ravel(), actual=observed.ravel()).to_csv(output / f'{arm}.csv', index=False)
        np.savez_compressed(output / f'{arm}_scenarios.npz', sku_ids=all_ids.to_numpy(str), totals=draws.sum(axis=2),
                            calibration_sku_ids=designs[0][2].index.to_numpy(str), ratios=libraries[arm])
    decisions = []
    for arm in ARMS[1:]:
        delta = scores[arm] - scores['control']
        low, high = np.quantile(delta[1:], [.025, .975])
        decisions.append(dict(arm=arm, score_delta=delta[0], ci_low=low, ci_high=high))
    for name, table in [('metrics', metrics), ('slices', segments), ('paired', decisions), ('timings', timings)]:
        pd.DataFrame(table).to_csv(output / f'{name}.csv', index=False)
    metadata = dict(revision=revision, platform=platform.platform(), processor=platform.processor(),
                    python=platform.python_version(), packages={p: version(p) for p in ['numpy', 'pandas', 'scipy', 'catboost', 'lightgbm']},
                    inputs=inputs, archive_sha256=digest('research/outputs/accuracy/inner_blend.csv'),
                    source_sha256=digest(__file__), config_sha256=digest(HERE / 'configuration.json'))
    (output / 'metadata.json').write_text(json.dumps(metadata, indent=2) + '\n')
    assert sum(path.stat().st_size for path in output.iterdir()) <= CONFIG['bytes']
    watchdog.cancel()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', required=True, type=Path)
    main(parser.parse_args().output_dir)
