"""Regression checks against the independent, unchanged TNO optimiser."""
import copy
import os
import unittest
from unittest.mock import patch

import numpy as np

from Parameter_sensitivity import sens_common as engine
from Parameter_sensitivity.dv_optimizer import NLP_CONFIG, optimize_dense


class DenseOptimizerTests(unittest.TestCase):
    def test_rate_and_floor_agreement(self):
        # Includes short range, crossover, low-rate tail, floor and zero key.
        for distance in (0, 10, 59, 94, 200, 250, 277.4, 277.5, 277.6, 303, 320):
            with self.subTest(distance=distance):
                reference = engine.dv_rate(distance, optimizer_backend="upstream")
                actual = engine.dv_rate(distance, optimizer_backend="dense")
                np.testing.assert_allclose(actual, reference, rtol=1e-4, atol=1e-12)
                self.assertEqual(actual >= 256e-9, reference >= 256e-9)

    def test_default_uses_dense_backend(self):
        with (
            patch.dict(os.environ),
            patch.object(engine, "optimize_dense", wraps=optimize_dense) as dense,
        ):
            os.environ.pop("QKD_DV_OPTIMIZER", None)
            actual = engine.dv_rate(59)
            dense.assert_called_once()
            self.assertEqual(actual, engine.dv_rate(59, optimizer_backend="dense"))

    def test_upstream_environment_override(self):
        with (
            patch.dict(os.environ, {"QKD_DV_OPTIMIZER": "upstream"}),
            patch.object(engine, "optimize_dense") as dense,
        ):
            expected = engine.dv_rate(59, optimizer_backend="upstream")
            self.assertEqual(engine.dv_rate(59), expected)
            dense.assert_not_called()

    def test_invalid_backend_is_not_silently_zero(self):
        with self.assertRaisesRegex(ValueError, "dense.*upstream"):
            engine.dv_rate(59, optimizer_backend="typo")

    def test_environment_selection_and_explicit_override(self):
        with patch.dict(os.environ, {"QKD_DV_OPTIMIZER": "typo"}):
            with self.assertRaises(ValueError):
                engine.dv_rate(59)
            self.assertGreater(engine.dv_rate(59, optimizer_backend="dense"), 0)

    def test_does_not_mutate_upstream_configuration(self):
        before = copy.deepcopy(NLP_CONFIG["options"])
        engine.dv_rate(59, optimizer_backend="dense")
        self.assertEqual(before, NLP_CONFIG["options"])

    def test_objective_and_solver_settings(self):
        estimator = unittest.mock.Mock()
        estimator.compute_rate.return_value = 0.125
        with patch("Parameter_sensitivity.dv_optimizer.minimize") as minimize:
            minimize.return_value.fun = -0.125
            minimize.return_value.x = np.array([0.5])
            mu, rate = optimize_dense(estimator, 12.0)
            objective, start = minimize.call_args.args
            self.assertEqual(objective(np.array([0.5])), -0.125)
            self.assertEqual(start, [0.5])
            kwargs = minimize.call_args.kwargs
            self.assertEqual(kwargs["method"], NLP_CONFIG["method"])
            self.assertEqual(kwargs["jac"], NLP_CONFIG["jac"])
            expected = dict(NLP_CONFIG["options"], sparse_jacobian=False)
            self.assertEqual(kwargs["options"], expected)
            self.assertIsNot(kwargs["hess"], NLP_CONFIG["hess"])
            np.testing.assert_array_equal(kwargs["bounds"].lb, [0.1])
            np.testing.assert_array_equal(kwargs["bounds"].ub, [0.9])
            np.testing.assert_array_equal(mu["mu"], [0.5])
            self.assertEqual(rate, 0.125)

    def test_negative_rate_convention(self):
        with patch("Parameter_sensitivity.dv_optimizer.minimize") as minimize:
            minimize.return_value.fun = 0.1
            with self.assertRaisesRegex(ValueError, "negative key rate"):
                optimize_dense(unittest.mock.Mock(), 100.0)


if __name__ == "__main__":
    unittest.main()
