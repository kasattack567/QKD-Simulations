"""Finite-decoy count LPs; no phase-error or secure-key-rate calculation.

Attema et al. (2021), Appendix B equations 54/55. The returned outward bound
applies to the assembled floating-point LP, NOT an interval-certified physical
model. Inputs may be expected counts for controlled engineering benchmarks.
"""

from dataclasses import dataclass
from fractions import Fraction
from math import fsum, isfinite, log, sqrt
from typing import Literal

import numpy as np
from numpy.typing import NDArray
from scipy.optimize import linprog
from scipy.special import logsumexp
from scipy.stats import poisson

Array = NDArray[np.float64]


@dataclass(frozen=True)
class CountInput:
    """One basis; events are either detections or errors, never mixed.

    emitted_basis_pulses counts emitted, basis-compatible trials before loss.
    Intensities are photons/pulse; probabilities are conditional on that basis.
    All three epsilon inputs are elementary failure probabilities. Intensity
    probabilities within 1e-12 of unit sum are normalised explicitly.
    """

    emitted_basis_pulses: int
    intensities: tuple[float, ...]
    probabilities: tuple[float, ...]
    observed_events: tuple[float, ...]
    cutoff: int
    intensity_failure: float
    photon_failure: float
    tail_failure: float


@dataclass(frozen=True)
class CountLP:
    a_ub: Array
    b_ub: Array
    a_eq: Array
    b_eq: Array
    lower: Array
    upper: Array
    scale: float
    tail_probability: float
    tail_cap: float
    failure_union: float
    photon_variables: int


@dataclass(frozen=True)
class CountBound:
    direction: str
    bound_events: float
    primal_events: float
    gap_events: float
    max_normalised_violation: float
    failure_union: float


class CountSolverError(RuntimeError):
    """Infeasible, non-converged or numerically unacceptable count LP."""


def _chernoff(n: int, p: Array | float, epsilon: float) -> Array:
    a = -log(epsilon)
    return a * (1 + np.sqrt(1 + 2 * np.asarray(p) * n / a))


def build_count_lp(data: CountInput) -> CountLP:
    """Assemble equations 54/55 with signed intensity deviations.

    Variables are counts/scale, with scale=max(total observed events, 1).
    Emission concentration bounds always use emitted_basis_pulses.
    """
    n = data.emitted_basis_pulses
    if type(n) is not int or not 0 < n <= 2**53:
        raise ValueError("emitted_basis_pulses must be an integer in [1, 2**53]")
    if type(data.cutoff) is not int or not 1 <= data.cutoff <= 100:
        raise ValueError("cutoff must be an integer in [1,100]")
    mu, probs, obs = (
        np.asarray(v, dtype=float)
        for v in (data.intensities, data.probabilities, data.observed_events)
    )
    if any(
        a.ndim != 1 or not a.size or not np.isfinite(a).all() for a in (mu, probs, obs)
    ):
        raise ValueError("inputs must be nonempty finite vectors")
    if mu.shape != probs.shape or mu.shape != obs.shape:
        raise ValueError("intensity, probability and observation lengths must agree")
    if np.any(mu < 0) or np.any(mu > 10):
        raise ValueError("intensities must lie in [0,10] photons/pulse")
    if np.any(probs <= 0) or abs(fsum(probs) - 1) > 1e-12:
        raise ValueError("probabilities must be positive and sum to one")
    probs = probs / fsum(probs)
    total = fsum(obs)
    if np.any(obs < 0) or total > n:
        raise ValueError("events must be nonnegative with total <= emitted pulses")
    for value in (data.intensity_failure, data.photon_failure, data.tail_failure):
        if not isfinite(value) or not 0 < value < 1:
            raise ValueError("failure probabilities must lie in (0,1)")
    k, j = data.cutoff + 1, mu.size
    union = fsum(
        (k * data.photon_failure, j * data.intensity_failure, data.tail_failure)
    )
    if union >= 1:
        raise ValueError("statistical failure union must be below one")
    log_joint = poisson.logpmf(np.arange(k)[None, :], mu[:, None]) + np.log(
        probs[:, None]
    )
    log_p = logsumexp(log_joint, axis=0)
    p = np.exp(log_p)
    conditional = np.zeros((j, k))
    possible = np.isfinite(log_p)
    conditional[:, possible] = np.exp(log_joint[:, possible] - log_p[possible])
    tail = float(probs @ poisson.sf(data.cutoff, mu))
    tail_cap = min(total, float(n * tail + _chernoff(n, tail, data.tail_failure)))
    cap = np.minimum(total, n * p + _chernoff(n, p, data.photon_failure))
    cap[~possible] = 0  # An impossible photon number is exactly absent.
    h = sqrt((log(2) - log(data.intensity_failure)) * total / 2)
    scale = max(total, 1.0)
    # observed_j + delta_j - tail_cap <= sum_l P(j|l)n_l <= observed_j + delta_j
    rows = np.hstack((conditional, -np.eye(j)))
    return CountLP(
        a_ub=np.vstack((rows, -rows)),
        b_ub=np.r_[obs, tail_cap - obs] / scale,
        a_eq=np.atleast_2d(np.r_[np.zeros(k), np.ones(j)]),
        b_eq=np.zeros(1),
        lower=np.r_[np.zeros(k), np.full(j, -h)] / scale,
        upper=np.r_[cap, np.full(j, h)] / scale,
        scale=scale,
        tail_probability=tail,
        tail_cap=tail_cap,
        failure_union=union,
        photon_variables=k,
    )


def _dual_lower(
    lp: CountLP, c: Array, inequality_duals: Array, equality_duals: Array
) -> Fraction:
    """Exact rational lower bound for the binary-float LP coefficients.

    Any y<=0, unrestricted z give a lower bound by minimising the Lagrangian
    over finite variable bounds. Stationarity need not hold exactly. Rational
    arithmetic avoids rounding an approximate dual into an optimistic bound.
    """
    q = Fraction.from_float
    y = [q(float(min(v, 0))) for v in inequality_duals]
    z = [q(float(v)) for v in equality_duals]
    value = sum((v * q(float(b)) for v, b in zip(y, lp.b_ub, strict=True)), Fraction())
    value += sum((v * q(float(b)) for v, b in zip(z, lp.b_eq, strict=True)), Fraction())
    for i, coefficient in enumerate(c):
        residual = q(float(coefficient))
        residual -= sum(
            (v * q(float(a)) for v, a in zip(y, lp.a_ub[:, i], strict=True)), Fraction()
        )
        residual -= sum(
            (v * q(float(a)) for v, a in zip(z, lp.a_eq[:, i], strict=True)), Fraction()
        )
        value += min(residual * q(float(lp.lower[i])), residual * q(float(lp.upper[i])))
    return value


def solve_count_bound(
    lp: CountLP, weights: tuple[float, ...], *, direction: Literal["min", "max"]
) -> CountBound:
    """Bound a nonnegative weighted photon-event count; failures raise.

    The dual bound covers numerical optimisation of this LP. Rounding in the
    assembled Poisson/confidence coefficients is NOT formally interval-bounded.
    """
    if direction not in ("min", "max"):
        raise ValueError("direction must be min or max")
    w = np.asarray(weights, dtype=float)
    if w.shape != (lp.photon_variables,) or not np.isfinite(w).all() or np.any(w < 0):
        raise ValueError(
            "one finite nonnegative weight per retained photon number required"
        )
    sign = 1 if direction == "min" else -1
    c = sign * np.r_[w, np.zeros(lp.lower.size - lp.photon_variables)]
    result = linprog(
        c,
        A_ub=lp.a_ub,
        b_ub=lp.b_ub,
        A_eq=lp.a_eq,
        b_eq=lp.b_eq,
        bounds=list(zip(lp.lower, lp.upper, strict=True)),
        method="highs",
        options={
            "primal_feasibility_tolerance": 1e-9,
            "dual_feasibility_tolerance": 1e-9,
        },
    )
    if not result.success or result.x is None:
        raise CountSolverError(f"HiGHS status {result.status}: {result.message}")
    if not all(
        np.isfinite(a).all()
        for a in (
            result.x,
            result.fun,
            result.ineqlin.marginals,
            result.eqlin.marginals,
        )
    ):
        raise CountSolverError("nonfinite primal or dual solution")
    violation = max(
        0.0,
        float(np.max(lp.a_ub @ result.x - lp.b_ub)),
        float(np.max(np.abs(lp.a_eq @ result.x - lp.b_eq))),
        float(np.max(lp.lower - result.x)),
        float(np.max(result.x - lp.upper)),
    )
    if violation > 1e-8:
        raise CountSolverError(f"normalised primal violation {violation} exceeds 1e-8")
    lower = _dual_lower(lp, c, result.ineqlin.marginals, result.eqlin.marginals)
    lower *= Fraction.from_float(lp.scale)
    # Round outward after exact rational scaling into events.
    outward = float(lower)
    if Fraction.from_float(outward) > lower:
        outward = float(np.nextafter(outward, -np.inf))
    bound = max(0.0, outward) if direction == "min" else -outward
    primal = float(sign * result.fun * lp.scale)
    gap = abs(primal - bound)
    if gap > 1e-7 * lp.scale:
        raise CountSolverError(f"primal/dual gap {gap} events exceeds numerical budget")
    return CountBound(direction, bound, primal, gap, violation, lp.failure_union)
