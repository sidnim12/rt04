"""V2-P07-001 · Full-history calendar lift index, Tweedie objective, seed bagging and age-shape prior.

Control is the adopted season-by-subcategory CatBoost/LightGBM blend with fixed X3 (V2-P06-002).
Stage ``inner`` screens every arm on the two 2024 inner cohorts by raw weekly WAPE. Stage ``outer``
scores the control, every arm, the combination of inner-selected arms and the launch-quarter routed
variant on the calibration origin and the four historical origins, then writes incoming forecasts.

The lift index is fitted only on national weekly rows observed before each forecast origin. It is a
within-SKU (fixed-effect) ridge regression of log1p(units) on age-by-category, season-by-subcategory and
calendar-flag-by-subcategory terms, so product popularity does not leak into the calendar effects.
"""

import argparse
import hashlib
import importlib.util
import json
import platform
from importlib.metadata import version
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
from catboost import CatBoostRegressor
from lightgbm import LGBMRegressor

from research.src.data import ROOT, clean
from research.src.score import frame, resample
from research.src.uncertainty import bands

HERE = Path(__file__).parent
CONFIG = json.loads((HERE / 'configuration.json').read_text())
_spec = importlib.util.spec_from_file_location('run_screens', HERE.parent / 'V2-P06-001' / 'run_screens.py')
rs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rs)

FLAGS = CONFIG['lift_flags']
AGE_EDGES = CONFIG['age_bucket_upper_edges']
RIDGE = CONFIG['ridge']
WEEK = pd.Timedelta(days=7)
BASE = dict(lift=False, shape=False, tweedie=False, bag=1)
ARMS = {name: {**BASE, **entry} for name, entry in CONFIG['arms'].items()}
INNER = rs.INNER
CALIBRATION, OUTER, INCOMING = rs.CALIBRATION, rs.OUTER, rs.INCOMING
OCTOBER_QUARTER = set(CONFIG['routing']['control_launch_months'])


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class Unlimited:
    fits = 0

    def before_fit(self):
        self.fits += 1


class LiftIndex:
    """Pooled calendar and age effects from every complete national week, refitted per origin."""

    def __init__(self, calendar):
        attrs = pd.read_csv(ROOT / 'data/sku_attributes_history.csv', parse_dates=['launch_date']).set_index('sku_id')
        for column in ('category', 'sub_category'):
            attrs[column] = clean(attrs[column]).fillna('?')
        sales = pd.read_csv(ROOT / 'data/weekly_sales_history.csv', parse_dates=['week_start'])
        rows = sales.groupby(['sku_id', 'week_start']).units_sold.agg(['sum', 'size']).reset_index()
        rows = rows[rows['size'].eq(sales.cluster_id.nunique())].rename(columns={'sum': 'units'})
        rows['category'] = rows.sku_id.map(attrs.category)
        rows['sub_category'] = rows.sku_id.map(attrs.sub_category)
        rows['age'] = (rows.week_start - rows.sku_id.map(attrs.launch_date)).dt.days // 7 + 1
        assert rows.age.ge(1).all()
        for column in FLAGS + ['imd_season']:
            rows[column] = rows.week_start.map(calendar[column]).to_numpy()
        self.rows = rows.reset_index(drop=True)
        self.cache = {}

    @staticmethod
    def keys(table):
        bucket = np.searchsorted(AGE_EDGES, table.age.to_numpy())
        out = {'age': 'age' + pd.Series(bucket, index=table.index).astype(str) + '|' + table.category,
               'season': 'season:' + table.imd_season + '|' + table.sub_category}
        for flag in FLAGS:
            out[flag] = (flag + '|' + table.sub_category).where(table[flag].eq(1))
        return out

    def fit(self, origin):
        if origin in self.cache:
            return self.cache[origin]
        rows = self.rows[self.rows.week_start + WEEK <= pd.Timestamp(origin)]
        keys = self.keys(rows)
        design = pd.concat([pd.get_dummies(series, dtype=float) for series in keys.values()], axis=1)
        design = design.T.groupby(level=0).sum().T
        y = np.log1p(rows.units.to_numpy(float))
        groups = rows.sku_id.to_numpy()
        x = design.to_numpy() - design.groupby(groups).transform('mean').to_numpy()
        y = y - pd.Series(y).groupby(groups).transform('mean').to_numpy()
        beta = np.linalg.solve(x.T @ x + RIDGE * np.eye(x.shape[1]), x.T @ y)
        coefficients = pd.Series(beta, index=design.columns)
        self.cache[origin] = (coefficients, len(rows), rows.sku_id.nunique())
        return self.cache[origin]

    def apply(self, coefficients, table):
        keys = self.keys(table)
        lift = keys['season'].map(coefficients).fillna(0.0).to_numpy()
        for flag in FLAGS:
            lift = lift + keys[flag].map(coefficients).fillna(0.0).to_numpy()
        shape = keys['age'].map(coefficients).fillna(0.0).to_numpy()
        return lift, shape


class Study:
    def __init__(self):
        self.ctx = rs.Context(Unlimited())
        _, _, _, calendar, *_ = rs.read()
        self.index = LiftIndex(calendar)
        self.cache = {}

    def design(self, spec, start, train, target):
        source, query = rs.design(self.ctx, rs.spec_of('season_sub'), train, target)
        if spec['lift'] or spec['shape']:
            coefficients = self.index.fit(start)[0]
            for table in (source, query):
                lift, shape = self.index.apply(coefficients, table)
                if spec['lift']:
                    table['calendar_lift'] = lift
                if spec['shape']:
                    table['age_shape'] = shape
        return source, query

    def raw(self, spec, start, end):
        key = (json.dumps(spec, sort_keys=True), start, end)
        if key not in self.cache:
            train, target = self.ctx.cohort(start, end)
            source, query = self.design(spec, start, train, target)
            labels = self.ctx.truth.loc[train].to_numpy().ravel()
            self.cache[key] = (target, fit_predict(spec, source, labels, query).reshape(-1, 8))
        return self.cache[key]


def fit_predict(spec, source, labels, query, return_models=False):
    categorical = rs.categorical(source)
    encoded = pd.get_dummies(source, dtype=float)
    encoded_query = pd.get_dummies(query, dtype=float).reindex(columns=encoded.columns, fill_value=0)
    components, models = [], []
    for learner in ('catboost', 'lightgbm'):
        runs = []
        for seed in range(spec['bag']):
            if learner == 'catboost':
                params = dict(rs.TREE, random_seed=rs.TREE['random_seed'] + seed)
                if spec['tweedie']:
                    model = CatBoostRegressor(**params, loss_function=CONFIG['catboost_tweedie']).fit(
                        source, labels, cat_features=categorical)
                    runs.append(model.predict(query, prediction_type='Exponent'))
                else:
                    model = CatBoostRegressor(**params).fit(source, np.log1p(labels), cat_features=categorical)
                    runs.append(np.expm1(model.predict(query)).clip(0))
            else:
                params = dict(rs.LGB, random_state=rs.LGB['random_state'] + seed)
                if spec['bag'] > 1:
                    params.update(CONFIG['lightgbm_bagging'])
                if spec['tweedie']:
                    model = LGBMRegressor(**params, objective='tweedie',
                                          tweedie_variance_power=CONFIG['tweedie_power']).fit(encoded, labels)
                    runs.append(model.predict(encoded_query).clip(0))
                else:
                    model = LGBMRegressor(**params).fit(encoded, np.log1p(labels))
                    runs.append(np.expm1(model.predict(encoded_query)).clip(0))
            models.append((learner, model))
        components.append(np.mean(runs, axis=0))
    point = np.mean(components, axis=0)
    if return_models:
        return point, components, models, categorical, encoded_query
    return point


def wape(raw, truth):
    return np.abs(raw - truth).sum() / truth.sum()


def run_inner(study, output):
    rows = []
    for name, spec in ARMS.items():
        per = []
        for start, end in INNER:
            began = perf_counter()
            target, raw = study.raw(spec, start, end)
            observed = study.ctx.truth.loc[target].to_numpy()
            per.append((np.abs(raw - observed).sum(), observed.sum()))
            rows.append(dict(arm=name, cohort=start, skus=len(target), raw_wape=per[-1][0] / per[-1][1],
                             seconds=perf_counter() - began))
        rows.append(dict(arm=name, cohort='pooled', raw_wape=sum(a for a, _ in per) / sum(b for _, b in per)))
        print('inner', name, round(rows[-1]['raw_wape'], 6), flush=True)
    table = pd.DataFrame(rows)
    table.to_csv(output / 'inner.csv', index=False)
    wide = table.pivot(index='arm', columns='cohort', values='raw_wape')
    control = wide.loc['control']
    selected = [name for name in ARMS if name != 'control'
                and control['pooled'] - wide.loc[name, 'pooled'] >= CONFIG['inner_min_wape_gain']]
    return wide, selected


def components(study, spec):
    truth = study.ctx.truth
    cal_ids, cal_raw = study.raw(spec, *CALIBRATION)
    assert len(cal_ids) == 123
    library = truth.loc[cal_ids].to_numpy() / cal_raw.clip(1)
    ids, raws, origins = [], [], []
    for start, end in OUTER:
        target, raw = study.raw(spec, start, end)
        ids.append(target)
        raws.append(raw)
        origins.extend([start] * len(target))
    incoming = study.raw(spec, *INCOMING)
    return dict(library=library, ids=ids[0].append(ids[1:]), raw=np.concatenate(raws), origins=np.array(origins),
                incoming=incoming, cal_ids=cal_ids)


def assemble(study, parts, route):
    """route(launch_month) -> arm name. Returns ids, raw, draws, origins, incoming (ids, raw, draws)."""
    first = next(iter(parts.values()))
    ids, origins = first['ids'], first['origins']
    months = study.ctx.catalogue.loc[ids].launch_date.dt.month.to_numpy()
    raw = np.empty_like(first['raw'])
    draws = np.empty((len(ids), 123, 8))
    for name, part in parts.items():
        assert part['ids'].equals(ids)
        mask = np.array([route(m) == name for m in months])
        raw[mask] = part['raw'][mask]
        draws[mask] = part['raw'][mask][:, None, :] * part['library']
    incoming_ids = first['incoming'][0]
    incoming_months = study.ctx.catalogue.loc[incoming_ids].launch_date.dt.month.to_numpy()
    incoming_raw = np.empty_like(first['incoming'][1])
    incoming_draws = np.empty((len(incoming_ids), 123, 8))
    for name, part in parts.items():
        mask = np.array([route(m) == name for m in incoming_months])
        incoming_raw[mask] = part['incoming'][1][mask]
        incoming_draws[mask] = part['incoming'][1][mask][:, None, :] * part['library']
    return dict(ids=ids, raw=raw, draws=draws, origins=origins, incoming=(incoming_ids, incoming_raw, incoming_draws),
                routes={name: int(sum(route(m) == name for m in incoming_months)) for name in parts})


def score(study, name, assembled):
    ids, raw, draws, origins = (assembled[k] for k in ('ids', 'raw', 'draws', 'origins'))
    observed = study.ctx.truth.loc[ids].to_numpy()
    quantiles = bands(draws)
    metrics = [dict(arm=name, split='pooled', **rs.measure('pooled', ids, observed, raw, quantiles, draws))]
    for start, _ in OUTER:
        mask = origins == start
        metrics.append(dict(arm=name, split=start, **rs.measure(start, ids[mask], observed[mask], raw[mask],
                                                                quantiles[mask], draws[mask])))
    quartile = pd.qcut(observed.sum(axis=1), 4, labels=False) + 1
    mask = quartile == 4
    metrics.append(dict(arm=name, split='actual_q4', skus=int(mask.sum()),
                        bias=(quantiles[mask][:, :, 1] - observed[mask]).sum() / observed[mask].sum(),
                        wape=np.abs(quantiles[mask][:, :, 1] - observed[mask]).sum() / observed[mask].sum()))
    scores = resample(observed, quantiles, study.ctx.catalogue.loc[ids].launch_date)
    assert abs(scores[0] - metrics[0]['primary']) <= 1e-6
    return metrics, scores, quantiles


def verify_control(study, part):
    saved = pd.read_csv(CONFIG['control_historical'])
    mine = frame(part['ids'], bands(part['raw'][:, None, :] * part['library'])).assign(raw=part['raw'].ravel())
    merged = saved.merge(mine, on=['sku_id', 'week_number'], suffixes=('_saved', ''), validate='1:1')
    assert len(merged) == len(saved) == 2704
    for column in ('raw', 'p10', 'p50', 'p90'):
        assert np.allclose(merged[column], merged[f'{column}_saved'], atol=1e-4, rtol=1e-6), column
    incoming = pd.read_csv('submission/R4_predictions.csv')
    ids, raw = part['incoming']
    mine = frame(ids, bands(raw[:, None, :] * part['library']))
    merged = incoming.merge(mine, on=['sku_id', 'week_number'], suffixes=('_saved', ''), validate='1:1')
    assert len(merged) == 1200
    for column in ('p10', 'p50', 'p90'):
        assert np.allclose(merged[column], merged[f'{column}_saved'], atol=1e-4, rtol=1e-6), column


def main(output):
    packages = {name: version(name) for name in CONFIG['dependencies']}
    if packages != CONFIG['dependencies']:
        raise RuntimeError(f'Run with the registered dependencies. Found {packages}')
    inputs = dict(line.split('  ', 1)[::-1] for line in Path('research/outputs/inputs.sha256').read_text().splitlines())
    for path, expected in inputs.items():
        assert digest(path) == expected, path
    output.mkdir(parents=True, exist_ok=False)
    began = perf_counter()
    study = Study()

    wide, selected = run_inner(study, output)
    print('inner selected', selected, flush=True)

    parts = {name: components(study, spec) for name, spec in ARMS.items()}
    verify_control(study, parts['control'])
    print('control parity passed', flush=True)
    candidates = {name: assemble(study, {name: parts[name]}, lambda m, n=name: n) for name in ARMS}
    if len(selected) >= 2:
        spec = dict(BASE)
        for name in selected:
            for key, value in CONFIG['arms'][name].items():
                spec[key] = max(spec[key], value) if key == 'bag' else (spec[key] or value)
        ARMS['combined'] = spec
        parts['combined'] = components(study, spec)
        candidates['combined'] = assemble(study, {'combined': parts['combined']}, lambda m: 'combined')
    best_single = selected and min(selected, key=lambda n: wide.loc[n, 'pooled'])
    routed_source = 'combined' if 'combined' in parts else best_single
    if routed_source:
        candidates['routed'] = assemble(study, {'control': parts['control'], routed_source: parts[routed_source]},
                                        lambda m: 'control' if m in OCTOBER_QUARTER else routed_source)

    results, rows, paired = {}, [], []
    for name, assembled in candidates.items():
        metrics, scores, quantiles = score(study, name, assembled)
        results[name] = (metrics, scores, assembled)
        rows.extend(metrics)
        print('outer', name, round(metrics[0]['primary'], 6), flush=True)
    control_scores = results['control'][1]
    for name, (metrics, scores, assembled) in results.items():
        delta = scores - control_scores
        low, high = np.quantile(delta[1:], [.025, .975])
        paired.append(dict(arm=name, score_delta=float(delta[0]), ci_low=float(low), ci_high=float(high),
                           incoming_routes=json.dumps(assembled.get('routes', {}))))
        ids, raw, draws = assembled['incoming']
        frame(ids, bands(draws)).to_csv(output / f'incoming_{name}.csv', index=False)
        frame(assembled['ids'], bands(assembled['draws'])).assign(raw=assembled['raw'].ravel()).to_csv(
            output / f'historical_{name}.csv', index=False)
    pd.DataFrame(rows).to_csv(output / 'metrics.csv', index=False)
    pd.DataFrame(paired).to_csv(output / 'paired.csv', index=False)
    index_support = [dict(origin=origin, rows=n, skus=s) for origin, (_, n, s) in study.index.cache.items()]
    pd.DataFrame(index_support).to_csv(output / 'index_support.csv', index=False)
    coefficients = study.index.fit(INCOMING[0])[0]
    coefficients.rename('coefficient').to_csv(output / 'incoming_index_coefficients.csv')
    metadata = dict(experiment=CONFIG['experiment'], selected=selected, arms=ARMS, platform=platform.platform(),
                    python=platform.python_version(), packages=packages, inputs_sha256=inputs,
                    source_sha256=digest(__file__), config_sha256=digest(HERE / 'configuration.json'),
                    fits=study.ctx.budget.fits, seconds=perf_counter() - began)
    (output / 'metadata.json').write_text(json.dumps(metadata, indent=2) + '\n')
    print(pd.DataFrame(paired).to_string())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', required=True, type=Path)
    main(parser.parse_args().output_dir)
