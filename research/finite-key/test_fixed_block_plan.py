"""Acceptance contract and conservative theorem mapping for nominal BB84 plans."""

import csv
import json
import math
import tempfile
import unittest
from dataclasses import FrozenInstanceError, replace
from pathlib import Path

from author_reference import load_reference
from block_models import bb84_block
from fixed_block_plan import ObservedBounds, make_bb84_plan

DIRECTORY = Path(__file__).resolve().parent


class FixedPlanTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = json.loads((DIRECTORY / "workflow_config.json").read_text())
        with (DIRECTORY / "workflow_results/links.csv").open() as stream:
            cls.rows = [
                row for row in csv.DictReader(stream) if row["protocol"] == "BB84"
            ]
        row = next(
            row
            for row in cls.rows
            if int(row["N"]) == 10**10 and float(row["distance_km"]) == 10
        )
        cls.settings = json.loads(row["settings"])
        cls.plan = make_bb84_plan(
            10**10, 10, cls.config["physical"], cls.settings, 1e-10
        )
        p = cls.plan
        cls.good = ObservedBounds(
            p.key_subset_size,
            p.test_subset_size,
            p.vacuum_lower,
            p.key_single_lower,
            p.test_single_lower,
            0.5 * p.test_error_rate_upper * p.test_single_lower,
            p.disclosed_ec_limit,
        )

    def test_all_recorded_plans_respect_fixed_theorem_cap(self):
        for row in self.rows:
            p = make_bb84_plan(
                int(row["N"]),
                float(row["distance_km"]),
                self.config["physical"],
                json.loads(row["settings"]),
                1e-10,
            )
            self.assertEqual(p.key_bits, int(row["key_bits"]))
            self.assertLessEqual(p.key_bits, p.theorem_key_cap)
            self.assertLessEqual(p.secrecy_allocation, p.secrecy_target)
            self.assertLessEqual(p.correctness + p.secrecy_allocation, 1e-10)
            if p.key_bits:
                self.assertGreaterEqual(p.theorem_key_cap - p.key_bits, 78)

    def test_key_is_fixed_for_every_accepted_bound_set(self):
        p = self.plan
        self.assertGreater(p.key_bits, 0)
        stronger = replace(
            self.good,
            key_single_lower=self.good.key_single_lower + 1,
            test_single_lower=self.good.test_single_lower + 1,
            disclosed_ec_bits=self.good.disclosed_ec_bits - 1,
        )
        for observed in (self.good, stronger):
            self.assertEqual(
                p.accepted_key_bits(observed, verification_passed=True), p.key_bits
            )
        with self.assertRaises(FrozenInstanceError):
            p.key_bits = 1

    def test_abort_on_failed_bounds_verification_or_leakage(self):
        p = self.plan
        failures = [
            replace(self.good, key_subset_size=p.key_subset_size + 1),
            replace(self.good, test_subset_size=p.test_subset_size + 1),
            replace(self.good, key_single_lower=p.key_single_lower - 1),
            replace(self.good, test_single_lower=p.test_single_lower - 1),
            replace(self.good, disclosed_ec_bits=p.disclosed_ec_limit + 1),
            replace(
                self.good,
                test_single_error_upper=(p.test_error_rate_upper + 0.001)
                * p.test_single_lower,
            ),
        ]
        for observed in failures:
            self.assertEqual(p.accepted_key_bits(observed, verification_passed=True), 0)
        self.assertEqual(p.accepted_key_bits(self.good, verification_passed=False), 0)

    def test_invalid_observed_bounds_rejected(self):
        for observed in (
            replace(self.good, key_single_lower=float("nan")),
            replace(self.good, vacuum_lower=-1),
            replace(self.good, test_single_lower=self.plan.test_subset_size + 1),
        ):
            with self.assertRaises(ValueError):
                self.plan.accepted_key_bits(observed, verification_passed=True)

    def test_phase_margin_has_squared_failure_allocation(self):
        # Independently evaluate the Serfling tail exponent for the production
        # margin on its homogeneous single-photon population, not all detections.
        for row in self.rows:
            r = bb84_block(
                int(row["N"]),
                float(row["distance_km"]),
                self.config["physical"],
                json.loads(row["settings"]),
                1e-10,
            )
            d = r.diagnostics
            x, z = math.floor(d["single_x_lower"]), math.floor(d["single_z_lower"])
            if x == 0 or z == 0:
                continue
            exponent = -2 * z * x * x * d["phase_deviation"] ** 2 / ((x + z) * (x + 1))
            self.assertAlmostEqual(exponent, 2 * math.log(1e-10 / 2 / 21), places=10)

    def test_modified_reference_source_is_rejected_before_execution(self):
        config = json.loads((DIRECTORY / "task2_validation_config.json").read_text())
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            (path / "gg02.py").write_text("raise RuntimeError('must not execute')\n")
            with self.assertRaisesRegex(ValueError, "fingerprint mismatch"):
                load_reference(path, config)


if __name__ == "__main__":
    unittest.main()
