"""Regression evidence for known pinned-library defects, not correctness approval."""

import json
import math
import unittest
from pathlib import Path

from audit_lp import run_audit


class LPAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = json.loads(
            Path(__file__).with_name("lp_audit_config.json").read_text()
        )
        cls.report = run_audit(cls.config)

    def test_error_bound_requires_maximum(self):
        extrema = self.report["same_constraints_single_error_extrema"]
        self.assertAlmostEqual(extrema["minimum"], 0)
        self.assertAlmostEqual(
            extrema["maximum"], self.config["error_events_for_direction_check"]
        )
        error_call = next(
            c
            for c in self.report["compute_rate_lp_call_sites"]
            if c["observed_count"] == "number_of_errors_per_intensity_basis_Z"
        )
        self.assertEqual(error_call["target_single"], "1")

    def test_poisson_tail_off_by_one(self):
        for row in self.report["cutoff_cases"]:
            missing = math.exp(-1) / math.factorial(row["cutoff"] + 1)
            self.assertAlmostEqual(
                (row["true_omitted_probability"] - row["installed_omitted_probability"])
                / missing,
                1,
                places=12,
            )

    def test_omitted_mass_interval_and_witness(self):
        row = self.report["cutoff_cases"][0]
        self.assertGreater(row["installed_witness_max_violation_counts"], 260000)
        self.assertTrue(row["reference_intensity_witness_feasible"])
        self.assertLess(
            row["reference_intensity_interval_counts"][0],
            row["unit_yield_truncated_count"],
        )
        self.assertGreater(
            row["installed_intensity_interval_counts"][0],
            row["unit_yield_truncated_count"],
        )

    def test_chernoff_count_cap_extra_factor(self):
        row = self.report["cutoff_cases"][0]
        self.assertEqual(
            row["installed_zero_photon_cap"], self.config["emitted_basis_pulses"]
        )
        self.assertLess(row["reference_zero_photon_cap"], 380000)
        self.assertGreater(row["reference_zero_photon_cap"], 367879)

    def test_observed_counts_passed_as_emitted_counts(self):
        self.assertEqual(
            [c["number_of_pulses"] for c in self.report["compute_rate_lp_call_sites"]],
            ["n_Z_observed", "n_Z_observed", "n_X_observed"],
        )

    def test_changed_source_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "source changed"):
            run_audit({**self.config, "required_source_sha256": "wrong"})


if __name__ == "__main__":
    unittest.main()
