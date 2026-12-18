"""Read-only predictions from the independently verified Phase 6 candidate."""
import hashlib
import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from catboost import CatBoostRegressor
from lightgbm import Booster

from purchase import recommend
from research.src.data import CAT, ROOT, clean, features
from research.src.decisions import allocate
from research.src.gower import gower, nearest
from research.src.uncertainty import bands


class Model:
    def __init__(self, path):
        self.cat = CatBoostRegressor().load_model(str(path / "cat.cbm"))
        self.light = Booster(model_file=str(path / "light.txt"))
        self.columns = json.loads((path / "schema.json").read_text())["columns"]
        self.ratios = np.load(path / "ratios.npy", allow_pickle=False)
        self.calendar = pd.read_csv(ROOT / "data/holiday_calendar.csv")
        self.calendar.index = pd.to_datetime(self.calendar.week_start)

    def point(self, query):
        encoded = pd.get_dummies(query, dtype=float).reindex(columns=self.columns, fill_value=0)
        cat = np.expm1(self.cat.predict(query, thread_count=1)).clip(0)
        light = np.expm1(self.light.predict(encoded, num_threads=1)).clip(0)
        return ((cat + light) / 2).reshape(-1, 8), cat.reshape(-1, 8), light.reshape(-1, 8)

    def predict(self, products, history, under, over):
        attrs = products.set_index("sku_id").copy()
        for col in CAT:
            attrs[col] = clean(attrs[col]).fillna("?")
        attrs.launch_date = pd.to_datetime(attrs.launch_date)
        attrs["season"] = attrs.launch_date.map(self.calendar.imd_season)
        attrs["trend"] = (attrs.launch_date - pd.Timestamp("2023-07-03")).dt.days / 365
        query = features(attrs, self.calendar)
        query["season_sub"] = query.imd_season + "_" + query.sub_category
        raw, cat, light = self.point(query)
        paths = raw[:, None, :] * self.ratios
        quantiles = bands(paths)
        bank = history["attrs"].loc[history["sales"].index]
        distances, _, _ = gower(attrs, bank)
        indices, _ = nearest(distances)
        result = []
        for i, (sku, product) in enumerate(attrs.iterrows()):
            totals = paths[i].sum(axis=1)
            order = recommend(totals, under, over)
            mix = history["subcategory_shares"].loc[product.sub_category].to_numpy()
            allocation = allocate(np.array([order.units]), np.array([mix]))[0]
            result.append(dict(sku_id=sku, weeks=quantiles[i].tolist(), scenario_totals=totals.tolist(),
                buy=order.units, expected_loss=order.expected_loss, expected_shortage=order.expected_shortage,
                expected_leftover=order.expected_leftover, shortage_probability=order.shortage_probability,
                critical_fractile=under/(under+over), fill_rate=1-order.expected_shortage/max(totals.mean(),1e-12),
                allocation=dict(zip([c["cluster_id"] for c in history["clusters"]], allocation.tolist())),
                comparables=bank.index[indices[i]].tolist(), nearest_distance=float(distances[i, indices[i,0]]),
                catboost=cat[i].tolist(), lightgbm=light[i].tolist(), base=raw[i].tolist(),
                calibration_delta=(quantiles[i,:,1]-raw[i]).tolist()))
        return result


@lru_cache(maxsize=1)
def fitted():
    path = ROOT / "models/season_sub"
    manifest = json.loads((path / "manifest.json").read_text())
    for name in ["cat.cbm", "light.txt", "ratios.npy", "schema.json"]:
        if hashlib.sha256((path / name).read_bytes()).hexdigest() != manifest[name]:
            raise ValueError("Candidate artifact checksum mismatch")
    return Model(path)
