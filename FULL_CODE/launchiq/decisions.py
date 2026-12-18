"""Decision and historical evidence adapters. No learner imports or fitting."""

from dataclasses import asdict
from pathlib import Path
from typing import Annotated

import numpy as np
import pandas as pd
from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict, Field

from purchase import recommend
from research.src import data, gower
from research.src.config import DATES

Cost = Annotated[float, Field(gt=0, le=1e12, allow_inf_nan=False, strict=True)]
Quantity = Annotated[int, Field(ge=0, le=10000000, strict=True)]


class Policy(BaseModel):
    model_config = ConfigDict(extra="forbid")
    snapshot: str
    shortage: Cost
    leftover: Cost
    skus: list[str] = Field(min_length=1, max_length=150)
    overrides: dict[str, Quantity] = Field(default_factory=dict, max_length=150)


ROOT = Path(__file__).resolve().parents[1]


def history(products, root=ROOT):
    attrs, y, regions, _, clusters, _, ids = data.read(root)
    h = attrs.loc[y.index]
    h = h[data.eligible(h, DATES["new"])]
    t = attrs.loc[ids]
    if len(h) != 1050 or list(ids) != [p["sku_id"] for p in products]:
        raise ValueError("Inconsistent history")
    volumes = (
        pd.DataFrame(regions[y.index.get_indexer(h.index)].sum(1), index=h.index)
        .groupby(h.sub_category)
        .sum()
    )
    shares = volumes.reindex(t.sub_category).fillna(volumes.sum()).to_numpy()
    shares = shares / shares.sum(1, keepdims=True)
    unseen = (~t.material.isin(h.material)) | (~t.colour.isin(h.colour))
    for p in products:
        p["unseen"] = bool(unseen.loc[p["sku_id"]])
    distances, _, _ = gower.gower(t, h)
    ix, _ = gower.nearest(distances, k=12)
    matches = {}
    for i, sku in enumerate(ids):
        matches[sku] = [
            (h.index[j], float(distances[i, j]))
            for j in ix[i]
            if np.isfinite(distances[i, j])
        ]
    for product in products:
        product["analogueDistance"] = matches[product["sku_id"]][0][1]
    return {
        "attrs": attrs,
        "known": set(pd.read_csv(Path(root) / "data/sku_attributes_history.csv").sku_id),
        "sales": y,
        "matches": matches,
        "shares": dict(zip(ids, shares, strict=True)),
        "subcategory_shares": volumes.div(volumes.sum(axis=1), axis=0),
        "clusters": clusters[["cluster_id", "cluster_name"]].to_dict("records"),
    }


def _known(value):
    return pd.notna(value) and str(value) != "?"


def neighbours(hist, sku):
    attrs = hist["attrs"]
    target = attrs.loc[sku]
    rows = []
    for key, distance in hist["matches"][sku]:
        donor = attrs.loc[key]
        same = []
        differences = {}
        missing = []
        for k in gower.FIELDS:
            tv, dv = target[k], donor[k]
            if not (_known(tv) and _known(dv)):
                missing.append(k)
            elif tv == dv:
                same.append(k)
            else:
                differences[k] = str(dv)
        rows.append(
            {
                "sku": key,
                "name": donor.sku_name,
                "launch": str(donor.launch_date.date()),
                "distance": distance,
                "curve": hist["sales"].loc[key].tolist(),
                "differences": differences,
                "same": same,
                "missing": missing,
            }
        )
    return rows


def allocation(hist, sku, units):
    # The research module imports the official evaluator. Import only after pack validation.
    from research.src.decisions import allocate

    shares = hist["shares"][sku]
    qty = allocate(np.array([units]), shares[None, :])[0]
    if qty.sum() != units or qty.min() < 0:
        raise ValueError("Allocation mismatch")
    return [
        {**cluster, "share": float(s), "buy_qty": int(n)}
        for cluster, s, n in zip(hist["clusters"], shares, qty, strict=True)
    ]


def plan(snapshot, policy):
    skus = policy.skus
    if len(set(skus)) != len(skus) or not set(policy.overrides) <= set(skus):
        raise HTTPException(
            422, "Select each SKU once and override selected products only."
        )
    if not set(skus) <= snapshot["totals"].keys():
        raise HTTPException(404, "Unknown SKU")
    u, o = policy.shortage, policy.leftover
    orders = []
    for sku in skus:
        demand = snapshot["totals"][sku]
        best = recommend(demand, u, o)
        chosen = policy.overrides.get(sku, best.units)
        metrics = asdict(best)
        if chosen != best.units:
            short = float(np.maximum(demand - chosen, 0).mean())
            left = float(np.maximum(chosen - demand, 0).mean())
            metrics.update(
                units=chosen,
                expected_shortage=short,
                expected_leftover=left,
                shortage_probability=float((demand > chosen).mean()),
                expected_loss=u * short + o * left,
            )
        row = {
            "sku": sku,
            "recommended": best.units,
            "critical_fractile": u/(u+o),
            "probability_no_stockout": 1-metrics["shortage_probability"],
            "recommended_loss": float(best.expected_loss),
            "recommended_shortage": float(best.expected_shortage),
            "recommended_leftover": float(best.expected_leftover),
            "shortage": u,
            "leftover": o,
            **metrics,
        }
        if len(skus) == 1:
            demand_mean = float(demand.mean())
            row["allocation"] = allocation(snapshot["history"], sku, chosen)
            row["totals"] = demand.tolist()
            row["fill_rate"] = (
                1.0
                if demand_mean <= 0
                else float(1 - metrics["expected_shortage"] / demand_mean)
            )
            row["comparison"] = []
            for a, b in [(1, 1), (3, 1), (1, 3)]:
                alternative = recommend(demand, a, b)
                row["comparison"].append(
                    {
                        "policy": f"{a}:{b}",
                        "units": alternative.units,
                        "short": float(alternative.expected_shortage),
                        "left": float(alternative.expected_leftover),
                        "loss": float(
                            u * alternative.expected_shortage
                            + o * alternative.expected_leftover
                        ),
                    }
                )
        orders.append(row)
    return {"snapshot": policy.snapshot, "orders": orders}
