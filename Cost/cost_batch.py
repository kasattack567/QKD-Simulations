"""Reuse feasible integer provisioning choices across nonnegative cost sweeps.

The search bounds, interpolation and tie rule match cost_common.provision_edge.
Only dominated choices are removed: a later (more-relay) choice cannot win if
an earlier choice uses no more systems. No rate or physical model is changed.
"""
import math

import numpy as np
from cost_common import CostModel
from topo_loader import edge_lengths


def edge_choices(length: float, table, demand: float, floor: float) -> np.ndarray:
    """Return nondominated (systems, relays) in increasing relay order."""
    if not all(np.isfinite(v) for v in (length, demand, floor)):
        raise ValueError("Length, demand and floor must be finite")
    if length < 0 or demand <= 0 or floor <= 0:
        raise ValueError("Require nonnegative length and positive demand/floor")
    if length == 0:
        return np.array([[0.0, 0.0]])
    if table.span_floor(floor) <= 0:
        raise ValueError("No feasible hop at this floor")
    parallel_min = max(1, math.ceil(demand / table.rmax_bps))
    span = table.l_at_rate(max(demand / parallel_min, floor))
    if span <= 0:
        raise ValueError("No finite provisioning search bound")
    hops = np.arange(1, math.ceil(length / span) + 2, dtype=float)
    rates = table.batch(length / hops)
    valid = rates >= floor
    hops, rates = hops[valid], rates[valid]
    systems = hops * np.ceil(demand / rates)
    # Strict record minima retain the original lowest-hop tie winner at q=0.
    keep = systems < np.minimum.accumulate(np.r_[np.inf, systems[:-1]])
    return np.column_stack((systems[keep], hops[keep] - 1))


class BatchCostModel(CostModel):
    """CostModel API with cached choices, not rounded cost-ratio cache keys."""

    def __init__(self, tables, cv_key, floor_bps=256.0, *, topologies):
        super().__init__(tables, cv_key, floor_bps, topologies=topologies)
        self._choices: dict[tuple, tuple[np.ndarray, np.ndarray]] = {}

    def provision(self, name, proto, cmin_bps, q):
        if not np.isfinite(q) or q < 0:
            raise ValueError("Site/system cost ratio must be finite and nonnegative")
        key = (name, proto, float(cmin_bps))
        if key not in self._choices:
            choices = [edge_choices(float(length), self.rt[proto], cmin_bps,
                                    self.floor)
                       for length in edge_lengths(self.topos[name], "real")]
            if not choices:
                raise ValueError(f"{name}: no edges to provision")
            width = max(map(len, choices))
            systems = np.full((len(choices), width), np.inf)
            relays = np.zeros_like(systems)
            for i, values in enumerate(choices):
                systems[i, :len(values)] = values[:, 0]
                relays[i, :len(values)] = values[:, 1]
            self._choices[key] = systems, relays
        systems, relays = self._choices[key]
        costs = systems + q * relays
        index = (np.arange(len(systems)), np.argmin(costs, axis=1))
        return int(systems[index].sum()), int(relays[index].sum()), float(costs[index].sum())
