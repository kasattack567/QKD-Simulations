"""Dense linear algebra for TNO's one-intensity asymptotic optimisation.

The objective is still evaluated by TNO. The bounds, start, finite differences,
stopping tolerances and trust-constr algorithm match TNO 2.0.4. Only constraint
Jacobian storage changes. No global TNO/SciPy settings are mutated.
"""

from copy import deepcopy

import numpy as np
from scipy.optimize import Bounds, minimize
from tno.quantum.communication.qkd_key_rate.quantum.bb84 import (
    NLP_CONFIG,
    BB84FullyAsymptoticKeyRateEstimate,
)


def optimize_dense(
    estimator: BB84FullyAsymptoticKeyRateEstimate, attenuation: float
) -> tuple[dict[str, np.ndarray], float]:
    """Return optimised intensity and bits/pulse, using a private solver config.

Keep TNO's negative-rate exception convention. This deliberately does not add
new convergence criteria; numerical equivalence is measured against upstream.
"""
    config = deepcopy(NLP_CONFIG)
    config["options"]["sparse_jacobian"] = False
    result = minimize(
        lambda mu: -estimator.compute_rate(mu=mu, attenuation=attenuation),
        [0.5],
        bounds=Bounds(np.array([0.1]), np.array([0.9])),
        **config,
    )
    rate = float(-result.fun)
    if rate < 0:
        raise ValueError("Optimization resulted in a negative key rate.")
    return {"mu": result.x}, rate
