"""Independent arithmetic and exact finite-population checks; no rate claims."""

import unittest
from dataclasses import replace
from decimal import Decimal, localcontext
from fractions import Fraction
from math import comb

from reference import SecurityBudget, phase_entropy, serfling_deviation


def budget() -> SecurityBudget:
    return SecurityBudget(
        2**-50, 2**-50, 2**-55, 2**-55, 2**-55, 2**-54, 2**-55, 2**-60, 2**-60
    )


class ReferenceTests(unittest.TestCase):
    def test_budget_exact_rational(self):
        b = budget()
        allocated = 2 * Fraction(2) ** -55 + 2 * Fraction(2) ** -55
        allocated += Fraction(2) ** -54 + Fraction(2) ** -55 + 2 * Fraction(2) ** -60
        self.assertEqual(b.allocated, float(allocated))
        self.assertEqual(b.residual, float(Fraction(2) ** -50 - allocated))

    def test_invalid_budget_and_nonfinite(self):
        for change in (
            {"secrecy": 2e-50, "epsilon_e": 1e-7},
            {"secrecy": budget().allocated},
            {"epsilon_1": 0},
            {"truncation_z": -1e-9},
            {"epsilon_x": float("nan")},
            {"correctness": float("inf")},
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                replace(budget(), **change)

    def test_log_space_against_decimal(self):
        for b in (
            budget(),
            SecurityBudget(1e-150, 1e-150, *([1e-155] * 3), *([0.0] * 4)),
        ):
            with localcontext() as ctx:
                ctx.prec = 80
                d = Decimal.from_float
                product = (
                    d(b.correctness)
                    * (d(b.epsilon_2) * d(b.epsilon_3) * d(b.residual)) ** 2
                )
                expected = (Decimal(2) / product).ln() / Decimal(2).ln()
                self.assertAlmostEqual(
                    b.privacy_verification_bits, float(expected), places=10
                )
        self.assertGreater(
            replace(budget(), correctness=2**-60).privacy_verification_bits,
            budget().privacy_verification_bits,
        )

    def test_deviation_decimal(self):
        with localcontext() as ctx:
            ctx.prec = 80
            x, z, e = Decimal(1_000_000), Decimal(100_000), Decimal(2) ** -55
            expected = (((x + z) * (x + 1) / (2 * x * x * z)) * (1 / e).ln()).sqrt()
            self.assertAlmostEqual(
                serfling_deviation(retained=int(x), sampled=int(z), failure=float(e)),
                float(expected),
                places=15,
            )

    def test_exact_hypergeometric_tails(self):
        # Exhaust every possible error population for these unequal/equal splits.
        for x, z in ((5, 5), (10, 5), (5, 10), (30, 20)):
            for failure in (0.1, 0.01):
                delta = serfling_deviation(retained=x, sampled=z, failure=failure)
                for errors in range(x + z + 1):
                    tail = Fraction(0)
                    for observed in range(max(0, errors - x), min(z, errors) + 1):
                        if (errors - observed) / x - observed / z >= delta:
                            tail += Fraction(
                                comb(errors, observed)
                                * comb(x + z - errors, z - observed),
                                comb(x + z, z),
                            )
                    self.assertLessEqual(tail, Fraction.from_float(failure))

    def test_sample_sizes_and_scaling(self):
        for value in (0, -1, 1.5, True, 2**53 + 1):
            with self.assertRaises(ValueError):
                serfling_deviation(retained=value, sampled=10, failure=0.01)
        small = serfling_deviation(retained=100, sampled=10, failure=1e-10)
        big = serfling_deviation(retained=10000, sampled=1000, failure=1e-10)
        self.assertGreater(small, big)
        with self.assertRaises(ValueError):
            serfling_deviation(retained=10, sampled=10, failure=0)

    def test_entropy_domain_and_saturation(self):
        self.assertEqual(phase_entropy(error_rate_upper=0, deviation=0), 0)
        for upper, delta in ((0.5, 0), (0.9, 0), (0.01, 2)):
            self.assertEqual(phase_entropy(error_rate_upper=upper, deviation=delta), 1)
        for upper, delta in ((20, 0), (-0.1, 0), (0.1, -1), (0.1, float("nan"))):
            with self.assertRaises(ValueError):
                phase_entropy(error_rate_upper=upper, deviation=delta)


if __name__ == "__main__":
    unittest.main()
