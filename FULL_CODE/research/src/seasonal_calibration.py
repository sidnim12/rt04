"""Audit seasonal weekly intervals without changing the median forecasts."""
import numpy as np
import pandas as pd
import evaluate as ev
from .advanced import loadfold
from .data import OUT, eligible, read
from .folds import LOCAL, DATES
from .score import frame
from .uncertainty import bands, paths

GROUPS = ("winterwear", "rainwear")
MODEL = "G_price_calendar_selected"


def summarize(ids, q, y):
    sub = frame(ids, q)
    r = ev.score(sub, sub.iloc[:, :2].assign(actual_units=y.ravel()))
    return dict(n=len(ids), score=r["primary_score"], width=(q[:, :, 2]-q[:, :, 0]).mean(),
                coverage=r["components"]["coverage_p10_p90"],
                wape=r["components"]["wape"], sis=r["components"]["scaled_interval_score"],
                below=(y < q[:, :, 0]).mean(), above=(y > q[:, :, 2]).mean())


def run():
    a, y, *_ = read()
    cache = LOCAL / "accuracy"
    def pred(i):
        return np.load(cache / f"{MODEL}_{i}.npy")

    cal = loadfold(0, 1)["ids"]
    yc = y.loc[cal].to_numpy()
    cal_raw = pred(1)
    loo = paths(cal_raw, cal_raw, yc)
    loo[np.arange(len(cal)), np.arange(len(cal))] = np.nan
    qc = np.nanquantile(loo, [.1, .5, .9], axis=1).transpose(1, 2, 0)
    pool = [(cal, qc)]
    folds, fits, batches = [], [], []
    for i in range(2, 6):
        ids = loadfold(0, i)["ids"]
        actual = y.loc[ids].to_numpy()
        q = bands(paths(pred(i), cal_raw, yc))
        hist_ids = np.concatenate([p[0] for p in pool])
        past = np.concatenate([p[1] for p in pool])
        mature = eligible(a.loc[hist_ids], DATES[i]).to_numpy()
        assert not set(hist_ids[mature]) & set(ids)
        truth = y.loc[hist_ids].to_numpy()
        scale = past[:, :, 1].clip(1)
        errors = np.stack([(past[:, :, 0] - truth) / scale,
                           (truth - past[:, :, 2]) / scale], axis=2)
        variants = {k:q.copy() for k in ("base","fixed10","adaptive","shrunk")}
        for name in GROUPS:
            train = mature & a.loc[hist_ids].sub_category.eq(name).to_numpy()
            chosen = a.loc[ids].sub_category.eq(name).to_numpy()
            slices = q[chosen]
            n = int(train.sum())
            extra = np.quantile(errors[train].reshape(-1,2), .9, axis=0).clip(0) if n >= 8 else np.zeros(2)
            fits.append(dict(origin=DATES[i], group=name, support=n, lower=extra[0], upper=extra[1]))
            mid = slices[:,:,1]
            for variant, strength in [("fixed10",1),("adaptive",1),("shrunk",n/(n+20))]:
                delta = ((mid-slices[:,:,0])*.1,(slices[:,:,2]-mid)*.1) if variant=="fixed10" else (mid.clip(1)*extra[0]*strength,mid.clip(1)*extra[1]*strength)
                variants[variant][chosen,:,0] = (slices[:,:,0]-delta[0]).clip(0)
                variants[variant][chosen,:,2] = slices[:,:,2]+delta[1]
        for key, v in variants.items():
            assert np.array_equal(v[:,:,1], q[:,:,1])
            for group in ("all", *GROUPS):
                m = np.ones(len(ids), bool) if group == "all" else a.loc[ids].sub_category.eq(group).to_numpy()
                if m.any():
                    folds.append(dict(origin=DATES[i],group=group,method=key,**summarize(ids[m],v[m],actual[m])))
        batches.append((ids, actual, variants))
        pool.append((ids, q))

    ids = np.concatenate([b[0] for b in batches])
    actual = np.concatenate([b[1] for b in batches])
    baseline = np.concatenate([b[2]["base"] for b in batches])
    saved = pd.read_csv(OUT / "accuracy" / "frozen_reference.csv")
    assert frame(ids,baseline).iloc[:,:2].equals(saved.iloc[:,:2])
    np.testing.assert_allclose(baseline.reshape(-1,3),saved.iloc[:,2:5],atol=1e-6)
    rows = []
    for method in batches[0][2]:
        q = np.concatenate([b[2][method] for b in batches])
        for group in ("all", *GROUPS):
            m = np.ones(len(ids), bool) if group == "all" else a.loc[ids].sub_category.eq(group).to_numpy()
            hit = lambda b: ((actual[m]>=b[m,:,0]) & (actual[m]<=b[m,:,2])).mean(1)
            delta = pd.DataFrame({"gain":hit(q)-hit(baseline),"n":1},index=a.loc[ids[m]].launch_date).groupby(level=0).sum().to_numpy()
            ix = np.random.default_rng(42).integers(len(delta),size=(4000,len(delta)))
            gain,n = delta[ix].sum(1).T
            lo,hi = np.quantile(gain/n,[.025,.975])
            rows.append(dict(group=group,method=method,lo=lo,hi=hi,**summarize(ids[m],q[m],actual[m])))
    dest = OUT / "accuracy"
    for label, records in [("seasonal_metrics",rows),("seasonal_folds",folds),("seasonal_support",fits)]:
        pd.DataFrame(records).to_csv(dest / (label + ".csv"),index=False)
    print(pd.DataFrame(rows).round(4).to_string(index=False))
    print(pd.DataFrame(fits).round(3).to_string(index=False))


if __name__ == "__main__":
    run()
