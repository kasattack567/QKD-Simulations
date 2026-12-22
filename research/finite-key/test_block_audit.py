"""Independent whole-block references and input-capacity regression tests."""

import csv
import json
import math
import unittest
from pathlib import Path

import numpy as np
from audit_blocks import decimal_bb84, paper_information, reference_gg02
from block_models import (
    bb84_block,
    cv_penalties,
    gg02_block,
    trusted_heterodyne_information,
)

DIRECTORY = Path(__file__).resolve().parent


class BlockAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = json.loads((DIRECTORY / "workflow_config.json").read_text())
        with (DIRECTORY / "workflow_results/links.csv").open() as stream:
            cls.rows = list(csv.DictReader(stream))

    def test_whole_bb84_against_decimal(self):
        for row in self.rows:
            if row["protocol"] != "BB84":
                continue
            n, distance = int(row["N"]), float(row["distance_km"])
            settings = json.loads(row["settings"])
            result = bb84_block(n, distance, self.config["physical"], settings, 1e-10)
            reference = decimal_bb84(
                n, distance, self.config["physical"], settings, 1e-10
            )
            # Predeclared absolute arithmetic tolerance; no rate-relative loosening
            # at large blocks. A final floor can straddle an integer within it.
            self.assertLess(
                abs(result.diagnostics["raw_key_bits"] - reference["raw_key_bits"]),
                0.01,
            )
            self.assertLessEqual(abs(result.key_bits - reference["key_bits"]), 1)
            self.assertAlmostEqual(
                result.diagnostics["phase_upper"], reference["phase_upper"], places=9
            )

    def test_whole_gg02_against_scalar_reference(self):
        for row in self.rows:
            if row["protocol"] != "GG02":
                continue
            n, distance = int(row["N"]), float(row["distance_km"])
            settings = json.loads(row["settings"])
            result = gg02_block(n, distance, self.config["physical"], settings, 1e-10)
            ref = reference_gg02(n, distance, self.config["physical"], settings, 1e-10)
            self.assertLess(
                abs(result.diagnostics["raw_key_bits"] - ref["raw_key_bits"]), 1.0
            )
            self.assertLessEqual(abs(result.key_bits - ref["key_bits"]), 1)

    def test_covariance_against_paper_standard_form(self):
        for va in (0.1, 1, 10):
            for transmission in (0.01, 0.1, 0.5, 0.9):
                for eta in (0.6, 1.0):
                    xi, vel = 0.01, 0.1
                    tau = eta * transmission
                    actual = trusted_heterodyne_information(
                        va, transmission, xi, eta, vel
                    )
                    reference = paper_information(
                        va,
                        tau,
                        vel + tau * xi / 2,
                        transmission * xi / 2,
                        eta,
                        "loss_and_noise",
                    )
                    np.testing.assert_allclose(actual, reference, rtol=1e-9, atol=1e-10)

    def test_trust_models_coincide_in_declared_limits(self):
        for va in (0.1, 1, 10):
            for tau in (0.1, 0.5, 0.9):
                rates = [
                    paper_information(va, tau, 0.01, 0.01, 1.0, model)
                    for model in ("loss_and_noise", "noise_only", "untrusted")
                ]
                np.testing.assert_allclose(rates, np.tile(rates[0], (3, 1)), atol=1e-12)

    def test_finite_terms_direct_paper_expression(self):
        n, d, success, eps = 9_000_000, 32, 0.9, 2**-33
        actual = cv_penalties(n, d, success, eps, eps)
        expected = (
            math.sqrt(n)
            * 4
            * math.log2(2 * math.sqrt(d) + 1)
            * math.sqrt(math.log2(18 / (success**2 * eps**4))),
            math.log2(success * (1 - eps**2 / 3)) + 2 * math.log2(math.sqrt(2) * eps),
        )
        np.testing.assert_allclose(actual, expected, rtol=1e-14)

    def test_incompatible_alphabet_and_reconciliation_rejected(self):
        with self.assertRaisesRegex(ValueError, "alphabet"):
            gg02_block(
                10**12,
                0,
                self.config["physical"],
                {
                    "modulation_snu": 10.0,
                    "pe_fraction": 0.1,
                    "success_probability": 0.9,
                    "alphabet_size": 2,
                },
                1e-10,
            )

    def test_original_link_key_lengths_unchanged(self):
        for row in self.rows:
            model = bb84_block if row["protocol"] == "BB84" else gg02_block
            result = model(
                int(row["N"]),
                float(row["distance_km"]),
                self.config["physical"],
                json.loads(row["settings"]),
                1e-10,
            )
            self.assertEqual(result.key_bits, int(row["key_bits"]))
            self.assertEqual(
                result.expected_bits_per_use, float(row["expected_bits_per_use"])
            )


if __name__ == "__main__":
    unittest.main()
