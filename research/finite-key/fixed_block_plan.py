"""Fixed, pre-run BB84 acceptance design for the nominal block calculator.

Mapping: Wiesemann et al., arXiv:2405.16578v3, Theorem 2 and Appendix A.2.
The existing conservative privacy penalty is retained. This is a planning and
acceptance-bound interface, not an implementation of quantum transmission,
sifting, authentication, decoding or a measured success-probability estimator.
"""

from dataclasses import dataclass
from math import ceil, floor, isfinite, log2

from block_models import bb84_block, entropy


@dataclass(frozen=True)
class ObservedBounds:
    """Bounds computed on the uniformly selected fixed-size sifted subsets."""

    key_subset_size: int
    test_subset_size: int
    vacuum_lower: float
    key_single_lower: float
    test_single_lower: float
    test_single_error_upper: float
    disclosed_ec_bits: int


@dataclass(frozen=True)
class BB84AcceptancePlan:
    """All fields are selected before a run; acceptance cannot enlarge the key."""

    emitted: int
    key_subset_size: int
    test_subset_size: int
    vacuum_lower: float
    key_single_lower: float
    test_single_lower: float
    test_error_rate_upper: float
    phase_upper: float
    disclosed_ec_limit: int
    key_bits: int
    elementary: float
    correctness: float
    secrecy_target: float
    theorem_key_cap: int

    @property
    def statistical_union(self) -> float:
        """Twelve distinct one-sided concentration events, Appendix A.2."""
        return 12 * self.elementary

    @property
    def secrecy_allocation(self) -> float:
        """2 nu + 2 alpha_2 + Delta_ci + Delta_PA, each primitive <= e."""
        return 17 * self.elementary

    def accepted_key_bits(
        self, observed: ObservedBounds, *, verification_passed: bool
    ) -> int:
        """Return the predeclared key length or zero; never adapt it to a transcript.

        The caller must compute valid decoy bounds on uniformly selected subsets
        and implement authenticated sifting and verification. This function only
        enforces the acceptance inequalities and the disclosure budget.
        """
        if type(verification_passed) is not bool:
            raise ValueError("verification_passed must be boolean")
        for name in ("key_subset_size", "test_subset_size", "disclosed_ec_bits"):
            value = getattr(observed, name)
            if type(value) is not int or value < 0:
                raise ValueError(f"{name} must be a nonnegative integer")
        values = (
            observed.vacuum_lower,
            observed.key_single_lower,
            observed.test_single_lower,
            observed.test_single_error_upper,
        )
        if not all(isfinite(value) and value >= 0 for value in values):
            raise ValueError("observed bounds must be finite and nonnegative")
        if observed.vacuum_lower + observed.key_single_lower > observed.key_subset_size:
            raise ValueError("vacuum and single lower bounds exceed key subset size")
        if observed.test_single_lower > observed.test_subset_size:
            raise ValueError("single lower bound exceeds test subset size")
        if not verification_passed or self.key_bits == 0:
            return 0
        if (
            observed.key_subset_size != self.key_subset_size
            or observed.test_subset_size != self.test_subset_size
            or observed.disclosed_ec_bits > self.disclosed_ec_limit
            or observed.vacuum_lower < self.vacuum_lower
            or observed.key_single_lower < self.key_single_lower
            or observed.test_single_lower < self.test_single_lower
            or observed.test_single_lower == 0
        ):
            return 0
        if (
            observed.test_single_error_upper / observed.test_single_lower
            > self.test_error_rate_upper
        ):
            return 0
        return self.key_bits


def make_bb84_plan(
    n: int, distance: float, physical: dict, settings: dict, epsilon_total: float
) -> BB84AcceptancePlan:
    """Choose fixed acceptance thresholds from a nominal prediction, before a run.

    Choosing thresholds near mean statistics does not imply high acceptance.
    That probability and the expected realised throughput are not computed here.
    """
    prediction = bb84_block(n, distance, physical, settings, epsilon_total)
    d = prediction.diagnostics
    key_quota, test_quota = ceil(d["n_x"]), ceil(d["n_z"])
    if key_quota + test_quota > n:
        raise ValueError("nominal sifted quotas exceed emitted block")
    x, z = floor(d["single_x_lower"]), floor(d["single_z_lower"])
    if prediction.key_bits and (x == 0 or z == 0):
        raise ValueError("positive plan requires positive single-photon subset bounds")
    test_rate = d["single_z_error_upper"] / z if z else 1.0
    elementary = epsilon_total / 2 / 21
    correctness = secrecy = epsilon_total / 2
    # Theorem 2 at alpha_2=nu=Delta_PA=e and Delta_ci<=12e:
    # H_new = log2(1/epsilon_cor) + 4 log2(1/e).
    # Existing H_old exceeds it by 1 + 2 log2(1/e), without retuning.
    theorem_overhead = -log2(correctness) - 4 * log2(elementary)
    cap = max(
        0,
        floor(
            ceil(d["vacuum_lower"])
            + ceil(d["single_x_lower"]) * (1 - entropy(d["phase_upper"]))
            - d["leak_ec_bits"]
            - theorem_overhead
        ),
    )
    if prediction.key_bits > cap:
        raise ArithmeticError("nominal key exceeds mapped theorem cap")
    return BB84AcceptancePlan(
        n,
        key_quota,
        test_quota,
        d["vacuum_lower"],
        d["single_x_lower"],
        d["single_z_lower"],
        test_rate,
        d["phase_upper"],
        int(d["leak_ec_bits"]),
        prediction.key_bits,
        elementary,
        correctness,
        secrecy,
        cap,
    )
