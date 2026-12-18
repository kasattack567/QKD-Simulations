"""Checked arithmetic primitives, NOT a finite-key security certification.

Attema et al. (2021), equations 20, 21 and 39. Sampling sizes must describe
one homogeneous randomly partitioned population; connecting decoy bounds to
that population is deliberately outside this module.
"""

from dataclasses import dataclass
from math import fsum, isfinite, log, log2, sqrt


def _probability(name: str, value: float, *, zero: bool = False) -> None:
    if not isfinite(value) or not (0 <= value < 1 if zero else 0 < value < 1):
        raise ValueError(f"{name} must be finite and in {'[0,1)' if zero else '(0,1)'}")


@dataclass(frozen=True)
class SecurityBudget:
    """Explicit aggregate terms from equation 39; caller must justify each bound.

    epsilon_e/X include all constituent statistical failures. Truncation terms
    remain separate. Correctness is additional to secrecy, not part of residual.
    Zero statistical terms are allowed only for exact-count controlled cases.
    """

    secrecy: float
    correctness: float
    epsilon_1: float
    epsilon_2: float
    epsilon_3: float
    epsilon_e: float
    epsilon_x: float
    truncation_x: float
    truncation_z: float

    def __post_init__(self) -> None:
        for name in ("secrecy", "correctness", "epsilon_1", "epsilon_2", "epsilon_3"):
            _probability(name, getattr(self, name))
        for name in ("epsilon_e", "epsilon_x", "truncation_x", "truncation_z"):
            _probability(name, getattr(self, name), zero=True)
        if self.residual <= 0:
            raise ValueError("secrecy budget exhausted: residual must be positive")
        if self.total_failure >= 1:
            raise ValueError("combined correctness and secrecy must be below one")

    @property
    def allocated(self) -> float:
        return fsum(
            (
                2 * self.epsilon_1,
                self.epsilon_2,
                self.epsilon_3,
                self.epsilon_e,
                self.epsilon_x,
                self.truncation_x,
                self.truncation_z,
            )
        )

    @property
    def residual(self) -> float:
        return self.secrecy - self.allocated

    @property
    def total_failure(self) -> float:
        """Per-block secrecy + correctness; excludes authentication/network use."""
        return self.secrecy + self.correctness

    @property
    def privacy_verification_bits(self) -> float:
        """Equation 39 overhead, evaluated in log space to avoid underflow."""
        return (
            1
            - log2(self.correctness)
            - 2
            * fsum((log2(self.epsilon_2), log2(self.epsilon_3), log2(self.residual)))
        )


def serfling_deviation(*, retained: int, sampled: int, failure: float) -> float:
    """One-sided deviation for sampling without replacement (equation 20).

    Counts are actual subset sizes, not emitted pulses or error counts. A
    bound exceeding one is valid but uninformative; do not silently shrink it.
    """
    for name, value in (("retained", retained), ("sampled", sampled)):
        if type(value) is not int or not 0 < value <= 2**53:
            raise ValueError(f"{name} must be a positive integer <= 2**53")
    _probability("failure", failure)
    # Algebraic rearrangement avoids products of large counts.
    return sqrt((1 / sampled + 1 / retained) * (1 + 1 / retained) * (-log(failure)) / 2)


def phase_entropy(*, error_rate_upper: float, deviation: float) -> float:
    """Worst-case binary entropy for an upper probability bound (equation 21).

    Taking h(p) directly above 1/2 would spuriously restore extractable bits.
    """
    if not isfinite(error_rate_upper) or not 0 <= error_rate_upper <= 1:
        raise ValueError("error_rate_upper must be a probability in [0,1]")
    if not isfinite(deviation) or deviation < 0:
        raise ValueError("deviation must be finite and nonnegative")
    p = min(error_rate_upper + deviation, 0.5)
    return 0.0 if p == 0 else -p * log2(p) - (1 - p) * log2(1 - p)
