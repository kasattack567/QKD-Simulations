"""Direct finite-block capacities and exact integer provisioning for a design policy.

Settings (not rates) interpolate between bounded-search designs. Exhaustive hop
counts are finitely bounded by a feasible incumbent: n > its system count has
both more systems and more sites and cannot win for positive system/nonnegative
site prices. No interpolation of capacity, clipping of demand or epsilon reuse
that ignores parallel systems is permitted.
"""

import math
from dataclasses import dataclass

import numpy as np
from block_models import bb84_block, gg02_block
from optimisation import Search


@dataclass
class DesignPolicy:
    protocol: str
    emitted: int
    clock_hz: float
    epsilon: float
    physical_config: dict
    distances: np.ndarray
    coordinates: np.ndarray

    def __post_init__(self):
        if (
            len(self.distances) < 2
            or self.distances[0] != 0
            or np.any(np.diff(self.distances) <= 0)
        ):
            raise ValueError("design distances must increase from zero")
        self.search = Search(
            self.protocol, self.emitted, 0, self.epsilon, self.physical_config
        )
        if (
            self.coordinates.shape != (len(self.distances), len(self.search.bounds))
            or not np.isfinite(self.coordinates).all()
        ):
            raise ValueError("invalid design coordinates")
        if np.any(self.coordinates < 0) or np.any(self.coordinates > 1):
            raise ValueError("design outside fixed operating domain")
        self.model = bb84_block if self.protocol == "BB84" else gg02_block

    def settings(self, distance: float) -> dict:
        if not math.isfinite(distance) or distance < 0 or distance > self.distances[-1]:
            raise ValueError("distance outside declared design domain")
        x = np.array(
            [
                np.interp(distance, self.distances, self.coordinates[:, j])
                for j in range(self.coordinates.shape[1])
            ]
        )
        return self.search.decode(x)

    def rate(self, distance: float) -> float:
        result = self.model(
            self.emitted,
            distance,
            self.physical_config["physical"],
            self.settings(distance),
            self.epsilon,
        )
        return result.expected_bits_per_use * self.clock_hz


def parallel_count(demand: float, rate: float) -> int:
    if not math.isfinite(demand) or demand <= 0 or not math.isfinite(rate) or rate <= 0:
        raise ValueError("demand and capacity must be positive and finite")
    count = max(1, math.ceil(demand / rate))
    # Never round a tiny shortfall away at an integer threshold.
    while count * rate < demand:
        count += 1
    return count


def frontier(
    hops: np.ndarray, rates: np.ndarray, demand: float, floor: float, cap: int = 0
) -> np.ndarray:
    """Rows: hops, parallel, systems, sites, exact nominal capacity per system."""
    if (
        hops.ndim != 1
        or rates.shape != hops.shape
        or np.any(np.diff(hops) <= 0)
        or np.any(hops < 1)
    ):
        raise ValueError("hops must be distinct positive integers in ascending order")
    if not np.isfinite(rates).all() or np.any(rates < 0) or cap < 0 or floor <= 0:
        raise ValueError("invalid capacity/floor/parallel cap")
    if not math.isfinite(demand) or demand <= 0 or np.any(hops != np.floor(hops)):
        raise ValueError("positive finite demand and integer hops required")
    valid = rates >= floor
    n, r = hops[valid], rates[valid]
    m = np.maximum(1, np.ceil(demand / r)).astype(np.int64)
    m += (m * r < demand).astype(np.int64)
    if cap:
        keep = m <= cap
        n, r, m = n[keep], r[keep], m[keep]
    systems = n * m
    if not len(n):
        raise ValueError("no feasible design in the enumerated hop domain")
    keep = np.r_[True, systems[1:] < np.minimum.accumulate(systems)[:-1]]
    return np.column_stack((n[keep], m[keep], systems[keep], n[keep] - 1, r[keep]))


def choose(options: np.ndarray, system_price: float, site_price: float) -> np.ndarray:
    if (
        not math.isfinite(system_price)
        or system_price <= 0
        or not math.isfinite(site_price)
        or site_price < 0
    ):
        raise ValueError("system price must be positive and site price nonnegative")
    # Ordered frontier preserves the thesis's lowest-hop exact-tie rule.
    return options[
        int(np.argmin(system_price * options[:, 2] + site_price * options[:, 3]))
    ]


def enumerate_edge(
    length: float,
    policies: list[DesignPolicy],
    maximum_demand: float,
    floor: float,
    parallel_cap: int,
    incumbent_spans: list[float],
) -> tuple[np.ndarray, list[np.ndarray]]:
    """Exhaustive integer n, bounded by direct, feasible seed designs.

    An incumbent satisfying the tightest channel cap and largest demand also
    supplies a valid upper n bound for every weaker demand/cap in this study.
    The proof does not require a monotone rate function.
    """
    if not math.isfinite(length) or length <= 0 or parallel_cap < 1:
        raise ValueError("positive edge length and finite seed cap required")
    cap = 0
    for policy in policies:
        candidates = sorted(
            {
                max(1, math.ceil(length / d))
                for d in incumbent_spans
                if 0 < d <= policy.distances[-1]
            }
        )
        best = math.inf
        for n in candidates:
            rate = policy.rate(length / n)
            if rate >= floor:
                m = parallel_count(maximum_demand, rate)
                if m <= parallel_cap:
                    best = min(best, n * m)
        if not math.isfinite(best):
            raise ValueError("no incumbent at maximum demand and tightest parallel cap")
        cap = max(cap, int(best))
    start = max(1, math.ceil(length / min(p.distances[-1] for p in policies)))
    hops = np.arange(start, cap + 1, dtype=int)
    rates = [np.array([p.rate(length / int(n)) for n in hops]) for p in policies]
    return hops, rates


def bill(
    options_by_edge: list[np.ndarray],
    system_price: float,
    site_price: float,
    lengths: list[float],
    epsilon: float,
    reserve: int,
) -> dict:
    choices = [choose(f, system_price, site_price) for f in options_by_edge]
    systems = sum(int(x[2]) for x in choices)
    sites = sum(int(x[3]) for x in choices)
    return {
        "systems": systems,
        "inserted_sites": sites,
        "cost": system_price * systems + site_price * sites,
        "quantum_fibre_km": sum(
            float(d) * int(x[1]) for d, x in zip(lengths, choices, strict=True)
        ),
        "maximum_parallel": max(int(x[1]) for x in choices),
        "minimum_nominal_capacity_bps": min(float(x[4]) * int(x[1]) for x in choices),
        "model_failure_union": systems * epsilon,
        "within_block_reserve": systems <= reserve,
    }


def break_even(
    dv: list[np.ndarray],
    cv_cost: float,
    site_price: float,
    bracket: list[float],
    relative_tolerance: float,
) -> tuple[float, float, str]:
    """Bracket crossing of positive monotone piecewise-linear hardware costs."""

    def difference(price):
        return (
            sum(
                price * x[2] + site_price * x[3]
                for x in (choose(f, price, site_price) for f in dv)
            )
            - cv_cost
        )

    lo, hi = bracket
    if not 0 < lo < hi or relative_tolerance <= 0:
        raise ValueError("invalid break-even bracket or tolerance")
    if difference(lo) > 0:
        return lo, lo, "below_bracket"
    if difference(hi) < 0:
        return hi, hi, "above_bracket"
    while hi - lo > relative_tolerance * ((lo + hi) / 2):
        mid = (lo + hi) / 2
        if difference(mid) > 0:
            hi = mid
        else:
            lo = mid
    return lo, hi, "bracketed"
