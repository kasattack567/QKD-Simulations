"""Independent optical/covariance checks and finite-block limits."""

import json
import unittest
from itertools import pairwise
from pathlib import Path

import numpy as np
from block_models import (
    bb84_block,
    cv_penalties,
    gain_and_error,
    gg02_block,
    trusted_heterodyne_information,
)
from qosst_skr.gaussian_trusted_heterodyne_asymptotic import (
    GaussianTrustedHeterodyneAsymptotic as Qosst,
)
from tno.quantum.communication.qkd_key_rate.quantum import bb84, standard_detector


class BlockTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = json.loads(
            Path(__file__).with_name("workflow_config.json").read_text()
        )
        cls.physical = cls.config["physical"]
        cls.dv = {
            "intensities": [0.6, 0.2, 0.0],
            "probabilities": [0.7, 0.2, 0.1],
            "basis_x": 0.85,
            "success_probability": 0.9,
        }
        cls.cv = {
            "modulation_snu": 3.0,
            "pe_fraction": 0.1,
            "success_probability": 0.9,
            "alphabet_size": 1024,
        }

    def test_optical_gain_matches_original_tno(self):
        p = self.physical
        det = standard_detector.customise(
            efficiency_party=p["dv_efficiency"],
            dark_count_rate=p["dv_dark_per_gate"],
            polarization_drift=float(np.arcsin(np.sqrt(p["dv_misalignment"]))),
        )
        mu = np.array(self.dv["intensities"])
        for distance in (0, 25, 100, 250):
            gain, error_rate = bb84.compute_gain_and_error_rate(det, mu, 0.2 * distance)
            q, e = gain_and_error(
                mu,
                p["dv_efficiency"] * 10 ** (-0.02 * distance),
                p["dv_dark_per_gate"],
                p["dv_misalignment"],
            )
            np.testing.assert_allclose(q, gain, rtol=1e-12, atol=1e-15)
            np.testing.assert_allclose(e, gain * error_rate, rtol=1e-10, atol=1e-15)

    def test_covariance_matches_qosst(self):
        for va in (0.1, 1.0, 10.0):
            for transmission in (0.01, 0.1, 0.5, 0.9):
                for xi in (0.001, 0.01, 0.1):
                    mutual, holevo = trusted_heterodyne_information(
                        va, transmission, xi, 0.6, 0.1
                    )
                    expected = max(0.0, 0.95 * mutual - holevo)
                    actual = Qosst.skr(
                        Va=va, T=transmission, xi=xi, eta=0.6, Vel=0.1, beta=0.95
                    )
                    self.assertAlmostEqual(expected, actual, places=9)

    def test_pure_loss_covariance_analytic_limit(self):
        def g(x):
            return (x + 1) * np.log2(x + 1) - (x * np.log2(x) if x else 0.0)

        for va in (0.1, 1.0, 10.0):
            for transmission in (0.01, 0.1, 0.5, 0.9):
                _, actual = trusted_heterodyne_information(
                    va, transmission, 0.0, 0.6, 0.1
                )
                ev = 1 + (1 - transmission) * va
                cond = ev - 0.6 * transmission * (1 - transmission) * va * va / (
                    2 + 0.6 * transmission * va + 0.2
                )
                self.assertAlmostEqual(
                    actual, g((ev - 1) / 2) - g((cond - 1) / 2), places=10
                )

    def test_finite_penalty_and_long_block_limit(self):
        for model, settings in ((bb84_block, self.dv), (gg02_block, self.cv)):
            rates = [
                model(n, 10, self.physical, settings, 1e-10).expected_bits_per_use
                for n in (10**8, 10**10, 10**12)
            ]
            self.assertTrue(all(b >= a for a, b in pairwise(rates)))
            self.assertGreater(rates[-1], 0)
        result = gg02_block(10**15, 10, self.physical, self.cv, 1e-10)
        trans = 10 ** (-0.2)
        xi = 0.005 + 0.0005 / (0.6 * trans)
        asymptotic = (
            Qosst.skr(Va=3.0, T=trans, xi=xi, eta=0.6, Vel=0.1, beta=0.95) * 0.9 * 0.9
        )
        self.assertLess(result.expected_bits_per_use, asymptotic)
        self.assertLess(asymptotic - result.expected_bits_per_use, 1e-4)

    def test_high_loss_zero_and_probability_domains(self):
        for model, settings in ((bb84_block, self.dv), (gg02_block, self.cv)):
            result = model(10**8, 400, self.physical, settings, 1e-10)
            self.assertEqual(result.key_bits, 0)
            self.assertEqual(result.status, "zero_key")
            with self.assertRaises(ValueError):
                model(0, 10, self.physical, settings, 1e-10)
            with self.assertRaises(ValueError):
                model(10**8, -1, self.physical, settings, 1e-10)

    def test_invalid_physical_parameters(self):
        for model, settings, name, value in (
            (bb84_block, self.dv, "dv_efficiency", 1.1),
            (bb84_block, self.dv, "dv_dark_per_gate", -1e-8),
            (bb84_block, self.dv, "dv_f_ec", 0.9),
            (gg02_block, self.cv, "cv_efficiency", 0.0),
            (gg02_block, self.cv, "cv_beta", 1.1),
            (gg02_block, self.cv, "cv_xi_constant", float("nan")),
        ):
            with self.assertRaises(ValueError):
                model(10**8, 10, {**self.physical, name: value}, settings, 1e-10)
        with self.assertRaises(ValueError):
            trusted_heterodyne_information(1, 1, 0.01, 0.6, 0.1)

    def test_security_and_digitisation_penalties(self):
        loose = gg02_block(10**10, 25, self.physical, self.cv, 1e-8)
        strict = gg02_block(10**10, 25, self.physical, self.cv, 1e-12)
        self.assertGreaterEqual(loose.key_bits, strict.key_bits)
        self.assertGreater(
            cv_penalties(1000000, 1024, 0.9, 1e-10, 1e-10)[0],
            cv_penalties(1000000, 256, 0.9, 1e-10, 1e-10)[0],
        )
        for model, settings in ((bb84_block, self.dv), (gg02_block, self.cv)):
            r = model(10**10, 25, self.physical, settings, 1e-10)
            self.assertIsInstance(r.key_bits, int)
            self.assertAlmostEqual(
                r.expected_bits_per_use, 0.9 * r.key_bits / r.emitted
            )


if __name__ == "__main__":
    unittest.main()
