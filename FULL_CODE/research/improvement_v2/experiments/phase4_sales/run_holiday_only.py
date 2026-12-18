"""Route the saved holiday forecasts only on named festive holiday weeks."""

import argparse
import json
import os
import subprocess
import sys
import threading
from pathlib import Path

import numpy as np
import pandas as pd

from . import run_screen as study
from purchase import recommend


ARCHIVE = Path('research/improvement_v2/results/runs/phase4_sales/screen-01')
EXPECTED = {
    'control.csv': 'b87e24626d2cb2b77aa189f497ddad954916b10827510ba94a625a0df2c6b909',
    'holiday.csv': 'b2b7c5e8718e050c387dbf69d9c2bf9eb44de63a5e52af16d19590ad7489018a',
    'control_scenarios.npz': '1db5e972990950d54b28cd1af64ea4600b30dd59925d154e4ebff9f8dbf62002',
    'holiday_scenarios.npz': 'bfdb602eadad039bb63322372a7c846ee7be4126328db2995fe48c0568f2f42d',
}


def holiday_weeks(attributes, calendar):
    dates = attributes.launch_date.to_numpy()[:, None] + np.arange(8) * np.timedelta64(7, 'D')
    by_week = calendar.loc[dates.ravel()]
    named = by_week.holidays_in_week.fillna('').str.strip().ne('')
    return (by_week.festive_sale_flag.eq(1) & named).to_numpy().reshape(-1, 8)


def route(control, holiday, active):
    routed = np.where(active[:, None, :], holiday, control)
    np.testing.assert_array_equal(routed.transpose(0, 2, 1)[~active], control.transpose(0, 2, 1)[~active])
    return routed


def restore(arm, ids):
    saved = pd.read_csv(ARCHIVE / f'{arm}.csv')
    assert saved.sku_id.tolist() == np.repeat(ids, 8).tolist()
    raw = saved.raw.to_numpy().reshape(-1, 8)
    with np.load(ARCHIVE / f'{arm}_scenarios.npz') as bank:
        assert np.array_equal(ids, bank['sku_ids'])
        ratios, donors = bank['ratios'], bank['calibration_sku_ids']
        paths = raw[:, None, :] * ratios
        np.testing.assert_allclose(paths.sum(2), bank['totals'], atol=1e-8, rtol=1e-7)
    expected = saved[['p10', 'p50', 'p90']].to_numpy().reshape(-1, 8, 3)
    np.testing.assert_allclose(study.bands(paths), expected, atol=1e-8, rtol=1e-7)
    return raw, paths, ratios, donors


def main(output):
    watchdog = threading.Timer(120, lambda: os._exit(124))
    watchdog.daemon = True
    watchdog.start()
    metadata = json.loads((ARCHIVE / 'metadata.json').read_text())
    for path, expected in metadata['inputs'].items():
        assert study.digest(path) == expected, path
    for path, expected in EXPECTED.items():
        assert study.digest(ARCHIVE / path) == expected, path
    assert study.digest(study.__file__) == metadata['source_sha256']
    assert subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip() == metadata['revision']
    output.mkdir(parents=True)
    attrs, y, _, calendar, clusters, _, incoming = study.read()
    history = attrs.loc[y.index]
    targets = [history[history.launch_date.between(start, end, inclusive='left')]
               for start, end in zip(study.DATES[2:6], study.ENDS[2:6])]
    panel = pd.concat(targets)
    active = holiday_weeks(panel, calendar)
    assert active.sum() >= 20
    actual = y.loc[panel.index].to_numpy()
    control_raw, control, control_ratios, donors = restore('control', panel.index.to_numpy())
    holiday_raw, holiday, holiday_ratios, holiday_donors = restore('holiday', panel.index.to_numpy())
    np.testing.assert_array_equal(donors, holiday_donors)
    expected_donors = history[history.launch_date.between(study.DATES[1], study.ENDS[1], inclusive='left')]
    np.testing.assert_array_equal(donors, expected_donors.index.to_numpy())
    assert study.eligible(expected_donors, study.DATES[2]).all()
    overlay = route(control, holiday, active)
    routed_raw = np.where(active, holiday_raw, control_raw)
    results, segments, scores = [], [], {}
    for arm, raw, paths in [('control', control_raw, control), ('holiday_only', routed_raw, overlay)]:
        q = study.bands(paths)
        results.append(study.measure(arm, 'pooled', panel.index, actual, raw, q, paths))
        for start, group in zip(study.DATES[2:6], targets):
            keep = panel.index.isin(group.index)
            results.append(study.measure(arm, start, group.index, actual[keep], raw[keep], q[keep], paths[keep]))
        segments.extend(study.slices(arm, {'named_festive_holiday': active}, actual, q))
        scores[arm] = study.resample(actual, q, panel.launch_date)
    delta = scores['holiday_only'] - scores['control']
    low, high = np.quantile(delta[1:], [.025, .975])
    pd.DataFrame(results).to_csv(output / 'metrics.csv', index=False)
    pd.DataFrame(segments).to_csv(output / 'holiday_slices.csv', index=False)
    study.frame(panel.index, study.bands(overlay)).assign(holiday_adjusted=active.ravel()).to_csv(
        output / 'backtest.csv', index=False)

    origin = pd.Timestamp(study.DATES[6])
    query = attrs[attrs.index.isin(incoming)]
    train = history[study.eligible(history, origin)]
    assert query.launch_date.ge(origin).all() and train.index.intersection(query.index).empty
    weekly = study.features(attrs, calendar)
    # Use the full catalogue for older-week donors, including left-censored launches.
    full = pd.read_csv('data/sku_attributes_history.csv', parse_dates=['launch_date']).set_index('sku_id')
    full['category'] = study.clean(full.category).fillna('?')
    sales = study.national_sales(full, calendar, clusters)
    pairs = study.holiday_pairs(sales, calendar)
    train_holiday = pd.concat([study.holiday_feature(weekly.loc[group.index], group, date, pairs)[0]
                               for date, group in train.groupby('launch_date')]).loc[train.index]
    query_holiday = study.holiday_feature(weekly.loc[query.index], query, origin, pairs)[0]
    labels = y.loc[train.index].to_numpy().ravel()
    plain_raw, plain_fit, plain_pred = study.fit_blend(weekly.loc[train.index], weekly.loc[query.index], labels)
    event_raw, event_fit, event_pred = study.fit_blend(train_holiday, query_holiday, labels)
    plain_paths = plain_raw[:, None, :] * control_ratios
    archive_incoming = pd.read_csv('research/outputs/accuracy/inner_blend_incoming.csv')
    pd.testing.assert_frame_equal(study.frame(query.index, study.bands(plain_paths)), archive_incoming,
                                  rtol=1e-7, atol=1e-8)
    incoming_active = holiday_weeks(query, calendar)
    preview = route(plain_paths, event_raw[:, None, :] * holiday_ratios, incoming_active)
    forecast = study.frame(query.index, study.bands(preview))
    inactive_keys = forecast.merge(archive_incoming, on=study.KEY, suffixes=('', '_base'))
    inactive_keys = inactive_keys.loc[~incoming_active.ravel()]
    np.testing.assert_allclose(inactive_keys[['p10', 'p50', 'p90']],
                               inactive_keys[['p10_base', 'p50_base', 'p90_base']], rtol=1e-7, atol=1e-8)
    forecast.to_csv(output / 'incoming_preview.csv', index=False)
    subprocess.run([sys.executable, '-B', 'evaluate.py', '--submission', str(output / 'incoming_preview.csv'),
                    '--check-only'], check=True)
    totals = preview.sum(2)
    np.savez_compressed(output / 'incoming_scenarios.npz', sku_ids=query.index.to_numpy(str), totals=totals,
                        holiday_mask=incoming_active, donor_skus=donors)
    pd.DataFrame([dict(sku_id=sku, shortage_cost=u, leftover_cost=o, buy_qty=recommend(paths, u, o).units)
                  for sku, paths in zip(query.index, totals) for u, o in study.COSTS]).to_csv(
                      output / 'incoming_orders.csv', index=False)
    metadata.update(overlay_source_sha256=study.digest(__file__), incoming_archive_sha256=study.digest(
        'research/outputs/accuracy/inner_blend_incoming.csv'), overlay_inputs=EXPECTED,
        historical_holiday_rows=int(active.sum()), historical_holiday_skus=int(active.any(1).sum()),
        incoming_holiday_rows=int(incoming_active.sum()), incoming_holiday_skus=int(incoming_active.any(1).sum()),
        score_delta=float(delta[0]), ci_low=float(low), ci_high=float(high),
        fit_seconds=plain_fit + event_fit, predict_seconds=plain_pred + event_pred)
    (output / 'metadata.json').write_text(json.dumps(metadata, indent=2) + '\n')
    assert sum(path.stat().st_size for path in output.iterdir()) <= 10 * 1024**2
    watchdog.cancel()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', required=True, type=Path)
    main(parser.parse_args().output_dir)
