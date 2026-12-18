"""Single-period purchase decisions from the team's eight-week scenario totals."""
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Purchase:
    units: int
    expected_loss: float
    expected_shortage: float
    expected_leftover: float
    shortage_probability: float


def recommend(totals, shortage_cost, leftover_cost):
    demand = np.asarray(totals, dtype=float)
    costs = np.array([shortage_cost, leftover_cost], dtype=float)
    if demand.ndim != 1 or not demand.size or not np.isfinite(demand).all() or (demand < 0).any():
        raise ValueError("Supply a nonempty set of finite, nonnegative scenario totals.")
    if not np.isfinite(costs).all() or (costs <= 0).any():
        raise ValueError("Both costs must be finite and positive.")

    relative = costs / costs.max()
    fractile = relative[0] / relative.sum()
    index = max(0, int(np.ceil(fractile * demand.size)) - 1)
    target = np.partition(demand, index)[index]

    def assess(quantity):
        short = np.maximum(demand - quantity, 0).mean()
        excess = np.maximum(quantity - demand, 0).mean()
        return Purchase(
            quantity, shortage_cost * short + leftover_cost * excess,
            short, excess, (demand > quantity).mean(),
        )

    return min(
        (assess(int(np.floor(target))), assess(int(np.ceil(target)))),
        key=lambda order: order.expected_loss,
    )
