"""V2-P06-001 accuracy screens against the verified 50/50 CatBoost/LightGBM + fixed X3 candidate.

Stage ``inner`` scores every registered variant on the two 2024 inner cohorts only and freezes
one challenger per arm. Stage ``outer`` scores the control and the frozen challengers on the
calibration origin and the four rolling origins, applies the registered gates, evaluates the
pre-declared combination when two or more arms pass, and writes incoming forecasts for review.
"""

import argparse
import hashlib
import json
import platform
import re
import subprocess
from importlib.metadata import version
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
from catboost import CatBoostRegressor
from lightgbm import LGBMRegressor

from purchase import recommend
from research.src.config import COSTS, TREE
from research.src.data import eligible, features, read
from research.src.decisions import cost
from research.src.folds import DATES, ENDS
from research.src.score import evaluate, frame, resample
from research.src.uncertainty import bands

HERE = Path(__file__).parent
CONFIG = json.loads((HERE / 'configuration.json').read_text())
LGB = dict(n_estimators=160, num_leaves=15, learning_rate=.08, n_jobs=4, random_state=42, verbosity=-1)
INNER = [tuple(pair) for pair in CONFIG['inner_origins']]
INNER_SCALE_DONORS = [tuple(pair) for pair in CONFIG['inner_scale_donors']]
CALIBRATION = (DATES[1], ENDS[1])
OUTER = list(zip(DATES[2:6], ENDS[2:6]))
INCOMING = (DATES[6], ENDS[6])
RECENT = ('2026-01-05', '2026-04-06')
BASE = dict(leaf=None, alpha=None, mix=None, season_sub=False, price=False, name=False, scale=False)
VARIANTS = {
    'leaf40': dict(leaf=40), 'leaf80': dict(leaf=80),
    'weight05': dict(alpha=.5), 'weight10': dict(alpha=1.),
    'cluster_sum': dict(mix=1.), 'cluster_mix': dict(mix=.5),
    'season_sub': dict(season_sub=True), 'season_sub_price': dict(season_sub=True, price=True),
    'brand_gender': dict(name=True), 'log_slope': dict(scale=True),
}
ARMS = {arm: list(entry['variants']) for arm, entry in CONFIG['arms'].items()}
GENDER = re.compile(r"\b(Men's|Women's|Unisex|Boys'|Girls'|Kids')")


def spec_of(*names):
    spec = dict(BASE)
    for name in names:
        for key, value in VARIANTS[name].items():
            spec[key] = value
    return spec


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def name_parts(names):
    brands, genders = [], []
    for text in names:
        match = GENDER.search(text)
        if match:
            brands.append(text[:match.start()].strip())
            genders.append(match.group(1).lower())
        else:
            words = text.split()
            brands.append(' '.join(words[:2]) if words[0] == 'Saffron' else words[0])
            genders.append('none')
    return brands, genders


class Context:
    def __init__(self, budget):
        catalogue, truth, regions, calendar, clusters, *_ = read()
        catalogue['brand'], catalogue['gender'] = name_parts(catalogue.sku_name)
        self.catalogue, self.truth, self.regions = catalogue, truth, regions
        self.history = catalogue.loc[truth.index]
        self.weekly = features(catalogue, calendar)
        self.clusters = clusters.set_index('cluster_id')
        assert list(self.clusters.index) == sorted(self.clusters.index)
        self.cache = {}
        self.budget = budget

    def cohort(self, start, end):
        train = self.history.index[eligible(self.history, start)]
        target = self.catalogue.index[self.catalogue.launch_date.between(start, end, inclusive='left')]
        assert train.intersection(target).empty
        return train, target


def categorical(frame_):
    return [column for column in frame_ if not pd.api.types.is_numeric_dtype(frame_[column])]


def design(ctx, spec, train, target):
    source, query = ctx.weekly.loc[train].copy(), ctx.weekly.loc[target].copy()
    if spec['season_sub']:
        for table in (source, query):
            table['season_sub'] = table.imd_season + '_' + table.sub_category
    if spec['price']:
        median = ctx.history.loc[train].groupby('sub_category').price_inr.median()
        for table in (source, query):
            table['relative_price'] = (table.price_inr / table.sub_category.map(median)).fillna(1.0)
    if spec['name']:
        for table in (source, query):
            table['brand'] = table.index.map(ctx.catalogue.brand)
            table['gender'] = table.index.map(ctx.catalogue.gender)
    return source, query


def blend(ctx, source, labels, query, spec, weight=None):
    log = np.log1p(labels)
    ctx.budget.before_fit()
    cat = CatBoostRegressor(**TREE).fit(source, log, cat_features=categorical(source), sample_weight=weight)
    encoded = pd.get_dummies(source, dtype=float)
    params = {**LGB, **({'min_child_samples': spec['leaf']} if spec['leaf'] else {})}
    ctx.budget.before_fit()
    light = LGBMRegressor(**params).fit(encoded, log, sample_weight=weight)
    encoded_query = pd.get_dummies(query, dtype=float).reindex(columns=encoded.columns, fill_value=0)
    points = [np.expm1(p).clip(0) for p in (cat.predict(query), light.predict(encoded_query))]
    return np.average(points, axis=0, weights=[.5, .5])


def cluster_blend(ctx, spec, source, query, train, weight):
    positions = ctx.truth.index.get_indexer(train)
    assert (positions >= 0).all()
    sources, queries, labels = [], [], []
    for index, (cluster, row) in enumerate(ctx.clusters.iterrows()):
        extra = dict(cluster_id=cluster, city_tiers=row.city_tiers, climate_zone=row.climate_zone,
                     region=row.region, n_stores=float(row.n_stores), avg_store_sqft=float(row.avg_store_sqft))
        sources.append(source.assign(**extra))
        queries.append(query.assign(**extra))
        labels.append(ctx.regions[positions, :, index].ravel())
    weights = None if weight is None else np.tile(weight, len(sources))
    points = blend(ctx, pd.concat(sources), np.concatenate(labels), pd.concat(queries), spec, weights)
    return points.reshape(len(sources), len(query) // 8, 8).sum(axis=0)


def raw_forecast(ctx, spec, start, end):
    key = (json.dumps({k: v for k, v in spec.items() if k != 'scale'}, sort_keys=True), start, end)
    if key not in ctx.cache:
        train, target = ctx.cohort(start, end)
        source, query = design(ctx, spec, train, target)
        labels = ctx.truth.loc[train].to_numpy().ravel()
        weight = None
        if spec['alpha']:
            totals = ctx.truth.loc[train].sum(axis=1).to_numpy().clip(1)
            weight = np.repeat(totals ** spec['alpha'], 8)
            weight = weight / weight.mean()
        began = perf_counter()
        national = blend(ctx, source, labels, query, spec, weight).reshape(-1, 8)
        if spec['mix']:
            regional = cluster_blend(ctx, spec, source, query, train, weight)
            national = spec['mix'] * regional + (1 - spec['mix']) * national
        ctx.cache[key] = (target, national, perf_counter() - began)
    return ctx.cache[key]


def fit_slope(ctx, spec, cohorts, cutoff):
    x, y = [], []
    for start, end in cohorts:
        target, raw, _ = raw_forecast(ctx, spec, start, end)
        assert len(target) >= 20 and eligible(ctx.history.loc[target], cutoff).all()
        x.append(np.log1p(raw.sum(axis=1)))
        y.append(np.log1p(ctx.truth.loc[target].to_numpy().sum(axis=1)))
    slope, intercept = np.polyfit(np.concatenate(x), np.concatenate(y), 1)
    return intercept, slope


def rescale(raw, coefficients):
    intercept, slope = coefficients
    total = raw.sum(axis=1)
    adjusted = np.expm1(intercept + slope * np.log1p(total)).clip(0)
    factor = np.divide(adjusted, total, out=np.ones_like(total), where=total > 0)
    return raw * factor[:, None]


def forecast(ctx, spec, start, end, coefficients=None):
    target, raw, seconds = raw_forecast(ctx, spec, start, end)
    if spec['scale']:
        raw = rescale(raw, coefficients)
    return target, raw, seconds


def wape(raw, truth):
    return np.abs(raw - truth).sum() / truth.sum()


def run_inner(output, budget):
    ctx = Context(budget)
    rows = []
    for name in ['control', *VARIANTS]:
        spec = spec_of() if name == 'control' else spec_of(name)
        coefficients = fit_slope(ctx, spec, INNER_SCALE_DONORS, INNER[0][0]) if spec['scale'] else None
        per = {}
        for index, (start, end) in enumerate(INNER):
            target, raw, seconds = forecast(ctx, spec, start, end, coefficients)
            assert len(target) == (70, 151)[index]
            observed = ctx.truth.loc[target].to_numpy()
            per[start] = (np.abs(raw - observed).sum(), observed.sum(), len(target))
            rows.append(dict(variant=name, cohort=start, skus=len(target), raw_wape=per[start][0] / per[start][1],
                             seconds=seconds))
        rows.append(dict(variant=name, cohort='pooled', skus=sum(v[2] for v in per.values()),
                         raw_wape=sum(v[0] for v in per.values()) / sum(v[1] for v in per.values())))
        print('inner', name, round(rows[-1]['raw_wape'], 6), flush=True)
    table = pd.DataFrame(rows)
    table.to_csv(output / 'inner.csv', index=False)
    wide = table.pivot(index='variant', columns='cohort', values='raw_wape')
    control = wide.loc['control']
    selection = {}
    for arm, names in ARMS.items():
        eligible_ = [name for name in names
                     if control['pooled'] - wide.loc[name, 'pooled'] >= CONFIG['inner_min_wape_gain']
                     and all(wide.loc[name, start] <= control[start] for start, _ in INNER)]
        best = min(eligible_, key=lambda name: wide.loc[name, 'pooled']) if eligible_ else None
        selection[arm] = dict(selected=best, pooled_gain=None if best is None else float(control['pooled'] - wide.loc[best, 'pooled']),
                              candidates={name: float(wide.loc[name, 'pooled']) for name in names})
    record = dict(control_pooled=float(control['pooled']), selection=selection,
                  inner_sha256=digest(output / 'inner.csv'), config_sha256=digest(HERE / 'configuration.json'))
    (output / 'selection.json').write_text(json.dumps(record, indent=2) + '\n')
    return record


def measure(label, ids, truth, raw, quantiles, draws):
    report = evaluate(label, '', ids, quantiles, truth, draws)
    report.pop('split')
    report.pop('model')
    mid = quantiles[:, :, 1]
    totals = draws.sum(axis=2)
    report.update(skus=len(ids), bias=(mid - truth).sum() / truth.sum(), raw_wape=wape(raw, truth))
    for under, over in COSTS:
        order = [recommend(scenarios, under, over).units for scenarios in totals]
        report[f'cost_{under}_{over}'] = cost(truth.sum(axis=1), order, under, over).mean()
    return report


def score_arm(ctx, name, spec):
    coefficients = fit_slope(ctx, spec, INNER, CALIBRATION[0]) if spec['scale'] else None
    calibration_ids, calibration_raw, _ = forecast(ctx, spec, *CALIBRATION, coefficients)
    assert len(calibration_ids) == 123
    library = ctx.truth.loc[calibration_ids].to_numpy() / calibration_raw.clip(1)
    ids, raws, origins = [], [], []
    for start, end in OUTER:
        target, raw, _ = forecast(ctx, spec, start, end, coefficients)
        ids.append(target)
        raws.append(raw)
        origins.extend([start] * len(target))
    ids = ids[0].append(ids[1:])
    assert len(ids) == 338 and ids.is_unique
    raw = np.concatenate(raws)
    origins = np.array(origins)
    observed = ctx.truth.loc[ids].to_numpy()
    draws = raw[:, None, :] * library
    quantiles = bands(draws)
    metrics = [dict(arm=name, split='pooled', **measure('pooled', ids, observed, raw, quantiles, draws))]
    for start, _ in OUTER:
        mask = origins == start
        metrics.append(dict(arm=name, split=start, **measure(start, ids[mask], observed[mask], raw[mask],
                                                             quantiles[mask], draws[mask])))
    quartile = pd.qcut(observed.sum(axis=1), 4, labels=False) + 1
    for q in range(1, 5):
        mask = quartile == q
        metrics.append(dict(arm=name, split=f'actual_q{q}', skus=int(mask.sum()),
                            bias=(quantiles[mask][:, :, 1] - observed[mask]).sum() / observed[mask].sum(),
                            wape=np.abs(quantiles[mask][:, :, 1] - observed[mask]).sum() / observed[mask].sum(),
                            raw_bias=(raw[mask] - observed[mask]).sum() / observed[mask].sum()))
    scores = resample(observed, quantiles, ctx.catalogue.loc[ids].launch_date)
    assert abs(scores[0] - metrics[0]['primary']) <= 1e-6
    incoming_ids, incoming_raw, _ = forecast(ctx, spec, *INCOMING, coefficients)
    incoming_draws = incoming_raw[:, None, :] * library
    return dict(metrics=metrics, scores=scores, ids=ids, quantiles=quantiles, raw=raw, coefficients=coefficients,
                incoming=(incoming_ids, incoming_raw, incoming_draws), library=library, calibration_ids=calibration_ids)


def gates(control, challenger):
    assert control['ids'].equals(challenger['ids'])
    g = CONFIG['gates']
    c = {row['split']: row for row in control['metrics']}
    t = {row['split']: row for row in challenger['metrics']}
    delta = challenger['scores'] - control['scores']
    low, high = np.quantile(delta[1:], [.025, .975])
    checks = dict(
        primary_gain=delta[0] >= g['min_primary_gain'],
        primary_ci_low=low > g['primary_ci_low_above'],
        pooled_wape=t['pooled']['wape'] - c['pooled']['wape'] <= g['max_pooled_wape_increase'],
        recent_wape=all(t[r]['wape'] - c[r]['wape'] <= g['max_recent_wape_increase'] for r in RECENT),
        coverage=abs(t['pooled']['coverage'] - .8) - abs(c['pooled']['coverage'] - .8) <= g['max_coverage_distance_increase'],
        sis=t['pooled']['sis'] - c['pooled']['sis'] <= g['max_sis_increase'],
        q4_bias=abs(t['actual_q4']['bias']) - abs(c['actual_q4']['bias']) <= g['max_q4_abs_bias_increase'],
        cost_3_1_pooled=t['pooled']['cost_3_1'] - c['pooled']['cost_3_1'] <= g['max_pooled_cost_3_1_increase'],
        cost_3_1_origins=all(t[s]['cost_3_1'] <= c[s]['cost_3_1'] * (1 + g['max_origin_cost_3_1_relative_increase'])
                             for s, _ in OUTER),
        cost_other=all(t['pooled'][k] <= c['pooled'][k] * (1 + g['max_pooled_cost_other_relative_increase'])
                       for k in ('cost_1_1', 'cost_1_3')),
    )
    return dict(score_delta=float(delta[0]), ci_low=float(low), ci_high=float(high),
                passed=bool(all(checks.values())), **{k: bool(v) for k, v in checks.items()})


def verify_control(result):
    tracked = pd.read_csv('research/improvement_v2/MODEL_COMPARISON.csv')
    tracked = tracked[tracked.model == 'team_catboost_lightgbm_x3'].set_index('origin')
    rows = {row['split']: row for row in result['metrics']}
    for split, row in tracked.iterrows():
        mine = rows[split]
        for column, ours in [('primary', 'primary'), ('wape', 'wape'), ('coverage', 'coverage'), ('sis', 'sis')]:
            assert abs(mine[ours] - row[column]) <= 1.5e-6, (split, column, mine[ours], row[column])
    archived = pd.read_csv('research/outputs/accuracy/inner_blend_incoming.csv')
    ids, raw, draws = result['incoming']
    mine = frame(ids, bands(draws))
    merged = archived.merge(mine, on=['sku_id', 'week_number'], suffixes=('_archived', ''), validate='1:1')
    assert len(merged) == len(archived) == len(mine)
    for column in ('p10', 'p50', 'p90'):
        assert np.allclose(merged[column], merged[f'{column}_archived'], atol=1e-4, rtol=1e-6), column


def save_arm(output, name, result):
    ids, raw, draws = result['incoming']
    frame(ids, bands(draws)).to_csv(output / f'incoming_{name}.csv', index=False)
    frame(result['ids'], result['quantiles']).assign(raw=result['raw'].ravel()).to_csv(output / f'historical_{name}.csv', index=False)
    np.savez_compressed(output / f'{name}_scenarios.npz', sku_ids=ids.to_numpy(str), totals=draws.sum(axis=2),
                        calibration_sku_ids=result['calibration_ids'].to_numpy(str), ratios=result['library'])


def run_outer(output, budget):
    record = json.loads((output / 'selection.json').read_text())
    assert record['inner_sha256'] == digest(output / 'inner.csv')
    assert record['config_sha256'] == digest(HERE / 'configuration.json')
    ctx = Context(budget)
    results = {'control': score_arm(ctx, 'control', spec_of())}
    verify_control(results['control'])
    print('control parity passed', flush=True)
    chosen = {arm: entry['selected'] for arm, entry in record['selection'].items() if entry['selected']}
    for arm, name in chosen.items():
        results[name] = score_arm(ctx, name, spec_of(name))
        print('outer', name, flush=True)
    decisions = {name: gates(results['control'], results[name]) for name in chosen.values()}
    passing = [name for name, decision in decisions.items() if decision['passed']]
    adopted = None
    if len(passing) >= 2:
        name = '+'.join(passing)
        results[name] = score_arm(ctx, name, spec_of(*passing))
        decisions[name] = gates(results['control'], results[name])
        best = max(passing, key=lambda n: decisions[n]['score_delta'])
        combined_better = decisions[name]['passed'] and decisions[name]['score_delta'] > decisions[best]['score_delta']
        adopted = name if combined_better else best
    elif passing:
        adopted = passing[0]
    metrics = pd.DataFrame([row for result in results.values() for row in result['metrics']])
    metrics.to_csv(output / 'metrics.csv', index=False)
    if decisions:
        pd.DataFrame([dict(arm=name, **decision) for name, decision in decisions.items()]).to_csv(output / 'gates.csv', index=False)
    for name, result in results.items():
        save_arm(output, name.replace('+', '_'), result)
    coefficients = {name: result['coefficients'] for name, result in results.items() if result['coefficients']}
    summary = dict(selection=chosen, passing=passing, adopted=adopted,
                   slope_coefficients={k: [float(x) for x in v] for k, v in coefficients.items()})
    (output / 'decision.json').write_text(json.dumps(summary, indent=2) + '\n')
    return summary


class Budget:
    def __init__(self, stage, elapsed):
        self.began = perf_counter()
        self.remaining = CONFIG['seconds'] - elapsed
        self.max_fits = CONFIG['max_fits'][stage]
        self.fits = 0

    def check_time(self):
        if perf_counter() - self.began > self.remaining:
            raise TimeoutError('Registered wall-time limit reached')

    def before_fit(self):
        self.check_time()
        if self.fits >= self.max_fits:
            raise RuntimeError('Registered fit limit reached')
        self.fits += 1


def main(stage, output):
    packages = {name: version(name) for name in CONFIG['dependencies']}
    if packages != CONFIG['dependencies']:
        raise RuntimeError(f'Run with the registered dependencies. Found {packages}')
    previous_seconds = 0
    if stage == 'inner':
        output.mkdir(parents=True, exist_ok=False)
    else:
        if (output / 'metrics.csv').exists():
            raise FileExistsError('Outer results already exist in this run directory')
        previous = json.loads((output / 'metadata_inner.json').read_text())
        assert previous['source_sha256'] == digest(__file__)
        previous_seconds = previous['seconds']
    inputs = dict(line.split('  ', 1)[::-1] for line in Path('research/outputs/inputs.sha256').read_text().splitlines())
    for path, expected in inputs.items():
        assert digest(path) == expected, path
    budget = Budget(stage, previous_seconds)
    result = run_inner(output, budget) if stage == 'inner' else run_outer(output, budget)
    budget.check_time()
    assert sum(path.stat().st_size for path in output.iterdir() if path.is_file()) <= CONFIG['max_output_bytes']
    metadata = dict(stage=stage, revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
                    platform=platform.platform(), python=platform.python_version(),
                    packages=packages, inputs_sha256=inputs,
                    source_sha256=digest(__file__), config_sha256=digest(HERE / 'configuration.json'),
                    fits=budget.fits, seconds=perf_counter() - budget.began)
    (output / f'metadata_{stage}.json').write_text(json.dumps(metadata, indent=2) + '\n')
    print(json.dumps(result, indent=2, default=str))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=['inner', 'outer'])
    parser.add_argument('--output-dir', required=True, type=Path)
    arguments = parser.parse_args()
    main(arguments.stage, arguments.output_dir)
