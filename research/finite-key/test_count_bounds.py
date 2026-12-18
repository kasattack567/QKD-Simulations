"""Analytic limits, known mixtures and numerical failure handling."""

import unittest
from dataclasses import replace
from fractions import Fraction
from unittest.mock import patch

import numpy as np
from count_bounds import (
    CountInput,
    CountLP,
    CountSolverError,
    _dual_lower,
    build_count_lp,
    solve_count_bound,
)
from scipy.optimize import OptimizeResult
from scipy.stats import poisson


def fixture(n=10**8, cutoff=10, factor=1.0):
    # Synthetic count fixture; vacuum errors are not a physical detector model.
    mu = np.array([0.6, 0.2, 0.0])
    probs = np.array([0.7, 0.2, 0.1])
    eta, dark = 0.1, 1e-6
    counts = n * probs * (1 - (1 - dark) * np.exp(-eta * mu)) * factor
    data = CountInput(
        n, tuple(mu), tuple(probs), tuple(counts), cutoff, 1e-12, 1e-12, 1e-12
    )
    pl = probs @ poisson.pmf(np.arange(cutoff + 1)[None, :], mu[:, None])
    truth = n * pl * (1 - (1 - dark) * (1 - eta) ** np.arange(cutoff + 1)) * factor
    return data, truth


class CountBoundsTests(unittest.TestCase):
    def test_known_multi_intensity_counts_are_inside_bounds(self):
        for factor in (1, 0.01):
            for cutoff in (5, 10, 20):
                data, truth = fixture(cutoff=cutoff, factor=factor)
                lp = build_count_lp(data)
                witness = np.r_[truth, np.zeros(3)] / lp.scale
                self.assertLessEqual(np.max(lp.a_ub @ witness - lp.b_ub), 1e-12)
                self.assertLessEqual(np.max(witness - lp.upper), 1e-12)
                weights = tuple(float(i == 1) for i in range(cutoff + 1))
                lower = solve_count_bound(lp, weights, direction="min")
                upper = solve_count_bound(lp, weights, direction="max")
                self.assertLessEqual(lower.bound_events, truth[1] + 1e-7)
                self.assertGreaterEqual(upper.bound_events, truth[1] - 1e-7)
                self.assertLessEqual(lower.max_normalised_violation, 1e-8)

    def test_analytic_unidentified_single_intensity(self):
        data = CountInput(10**6, (1.0,), (1.0,), (1000.0,), 1, 1e-8, 1e-8, 1e-8)
        lp = build_count_lp(data)
        self.assertAlmostEqual(
            solve_count_bound(lp, (0, 1), direction="min").bound_events, 0
        )
        self.assertAlmostEqual(
            solve_count_bound(lp, (0, 1), direction="max").bound_events, 1000
        )

    def test_zero_events_and_impossible_photon_numbers(self):
        data = CountInput(10**6, (0.0,), (1.0,), (1000.0,), 5, 1e-8, 1e-8, 1e-8)
        lp = build_count_lp(data)
        weights = (0, 1, 0, 0, 0, 0)
        self.assertEqual(
            solve_count_bound(lp, weights, direction="max").bound_events, 0
        )
        lp = build_count_lp(replace(data, observed_events=(0.0,)))
        self.assertEqual(
            solve_count_bound(lp, weights, direction="min").bound_events, 0
        )
        self.assertEqual(
            solve_count_bound(lp, weights, direction="max").bound_events, 0
        )

    def test_correct_truncation_includes_old_rejected_witness(self):
        data = CountInput(10**6, (1.0,), (1.0,), (10**6.0,), 1, 1e-8, 1e-8, 1e-8)
        lp = build_count_lp(data)
        witness = np.r_[poisson.pmf([0, 1], 1), 0.0]
        self.assertLessEqual(np.max(lp.a_ub @ witness - lp.b_ub), 0)
        self.assertAlmostEqual(lp.tail_probability, 1 - 2 / np.e)
        self.assertAlmostEqual(lp.upper[0] * lp.scale, 371579.37224842916)

    def test_large_blocks_tighten_fixed_fraction_bounds(self):
        relative_widths = []
        for n in (10**6, 10**8, 10**10):
            data, _ = fixture(n=n)
            lp = build_count_lp(data)
            w = (0.0, 1.0) + (0.0,) * 9
            low = solve_count_bound(lp, w, direction="min").bound_events
            high = solve_count_bound(lp, w, direction="max").bound_events
            relative_widths.append((high - low) / n)
        self.assertGreater(relative_widths[0], relative_widths[1])
        self.assertGreater(relative_widths[1], relative_widths[2])

    def test_emitted_count_affects_only_emission_bounds(self):
        data, _ = fixture()
        low = build_count_lp(data)
        high = build_count_lp(
            replace(data, emitted_basis_pulses=2 * data.emitted_basis_pulses)
        )
        self.assertEqual(low.scale, high.scale)
        np.testing.assert_allclose(low.lower, high.lower)
        self.assertGreater(high.tail_cap, low.tail_cap)
        self.assertTrue(np.all(high.upper >= low.upper))

    def test_invalid_inputs(self):
        data, _ = fixture()
        for kwargs in (
            {"emitted_basis_pulses": 0},
            {"emitted_basis_pulses": True},
            {"cutoff": 0},
            {"intensity_failure": 0},
            {"photon_failure": 0.5},
            {"probabilities": (0.5, 0.5)},
            {"probabilities": (1.0, 0.0, 0.0)},
            {"intensities": (float("nan"), 0.2, 0.0)},
            {"observed_events": (-1.0, 0.0, 0.0)},
            {"observed_events": (1e12, 0.0, 0.0)},
        ):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                build_count_lp(replace(data, **kwargs))
        lp = build_count_lp(data)
        with self.assertRaises(ValueError):
            solve_count_bound(lp, (1.0,), direction="min")
        with self.assertRaises(ValueError):
            solve_count_bound(lp, (1.0,) * 11, direction="invalid")

    def test_infeasibility_and_solver_failure_are_not_zero(self):
        data = CountInput(
            10**6, (0.0, 0.0), (0.5, 0.5), (0.0, 10**6.0), 1, 1e-12, 1e-12, 1e-12
        )
        with self.assertRaises(CountSolverError):
            solve_count_bound(build_count_lp(data), (0.0, 1.0), direction="min")
        data, _ = fixture()
        with (
            patch(
                "count_bounds.linprog",
                return_value=OptimizeResult(
                    success=False, status=1, message="iteration limit"
                ),
            ),
            self.assertRaisesRegex(CountSolverError, "iteration limit"),
        ):
            solve_count_bound(
                build_count_lp(data), (0.0, 1.0) + (0.0,) * 9, direction="min"
            )

    def test_bad_successful_solver_output_is_rejected(self):
        data, _ = fixture()
        lp = build_count_lp(data)
        for bad_x in (np.full(lp.lower.size, 100.0), np.full(lp.lower.size, np.nan)):
            result = OptimizeResult(
                success=True,
                status=0,
                x=bad_x,
                fun=0.0,
                ineqlin=OptimizeResult(marginals=np.zeros(lp.b_ub.size)),
                eqlin=OptimizeResult(marginals=np.zeros(lp.b_eq.size)),
            )
            with (
                patch("count_bounds.linprog", return_value=result),
                self.assertRaises(CountSolverError),
            ):
                solve_count_bound(lp, (0.0, 1.0) + (0.0,) * 9, direction="min")

    def test_rational_dual_bound_with_inexact_stationarity(self):
        # min x, x>=1, 0<=x<=2 has exact optimum 1. A deliberately imperfect
        # dual y=-0.9 gives a valid lower bound of exactly that binary float.
        lp = CountLP(
            np.array([[-1.0]]),
            np.array([-1.0]),
            np.zeros((1, 1)),
            np.zeros(1),
            np.zeros(1),
            np.array([2.0]),
            1.0,
            0.0,
            0.0,
            0.0,
            1,
        )
        result = _dual_lower(lp, np.array([1.0]), np.array([-0.9]), np.zeros(1))
        self.assertEqual(result, Fraction.from_float(0.9))
        self.assertLess(result, 1)
        self.assertEqual(
            _dual_lower(lp, np.array([1.0]), np.array([0.9]), np.zeros(1)), 0
        )


if __name__ == "__main__":
    unittest.main()
