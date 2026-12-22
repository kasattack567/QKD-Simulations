"""Expected-data finite-block models, not experimental security certification.

BB84: Lim et al. arXiv:1311.7129v1 analytic decoy bounds with a conservative
Serfling replacement for the phase-sampling deviation. GG02: Pirandola 2021
finite-size terms with Gaussian-regression confidence bounds and an independent
trusted heterodyne covariance calculation benchmarked against QOSST. See WORKFLOW.md.
"""

from dataclasses import asdict, dataclass
from functools import lru_cache
from math import ceil, exp, floor, isfinite, log, log2, sqrt

import numpy as np
from scipy.stats import chi2, t


def trusted_heterodyne_information(va, transmission, xi, eta, vel):
    """Independent entangling-cloner covariance calculation, trusted receiver."""
    if not all(isfinite(x) for x in (va, transmission, xi, eta, vel)) or not (
        va > 0 and 0 < transmission < 1 and xi >= 0 and 0 < eta <= 1 and vel >= 0
    ):
        raise ValueError("invalid trusted-heterodyne covariance parameters")
    v = va + 1
    omega = 1 + transmission * xi / (1 - transmission)
    eye, z = np.eye(2), np.diag([1.0, -1.0])
    phi = np.sqrt(transmission * (omega * omega - 1))
    eve = np.block(
        [
            [omega * eye, phi * z],
            [phi * z, ((1 - transmission) * v + transmission * omega) * eye],
        ]
    )
    psi = np.sqrt(eta * (1 - transmission) * (omega * omega - 1))
    gamma = np.sqrt(eta * transmission * (1 - transmission)) * (omega - v)
    cross = np.vstack((psi * z, gamma * eye))
    bob = eta * (transmission * v + (1 - transmission) * omega) + 1 - eta + 2 * vel
    conditional = eve - cross @ cross.T / (bob + 1)
    symplectic = np.kron(np.eye(2), np.array([[0.0, 1.0], [-1.0, 0.0]]))

    def entropy_cm(cm):
        values = np.sort(np.abs(np.linalg.eigvals(1j * symplectic @ cm)))[::2]
        total = 0.0
        for nu in values:
            if nu < 1 - 1e-9:
                raise ArithmeticError("invalid covariance")
            x = max(0.0, (nu - 1) / 2)
            total += (x + 1) * np.log2(x + 1) - (x * np.log2(x) if x else 0.0)
        return total

    holevo = entropy_cm(eve) - entropy_cm(conditional)
    mutual = np.log2(
        1 + eta * transmission * va / (2 + 2 * vel + eta * transmission * xi)
    )
    return mutual, holevo


@dataclass(frozen=True)
class BlockResult:
    protocol: str
    emitted: int
    key_bits: int
    expected_bits_per_use: float
    status: str
    diagnostics: dict[str, float]

    def record(self) -> dict:
        return asdict(self)


def entropy(p: float) -> float:
    if not isfinite(p) or not 0 <= p <= 1:
        raise ValueError("entropy input must be a probability")
    return 0.0 if p in (0.0, 1.0) else -p * log2(p) - (1 - p) * log2(1 - p)


def _check_block(n: int, distance: float, epsilon: float) -> None:
    if type(n) is not int or not 100 <= n <= 2**53:
        raise ValueError("emitted block must be an integer in [100,2**53]")
    if not isfinite(distance) or distance < 0 or not 0 < epsilon < 1:
        raise ValueError("invalid distance or total failure target")


def _check_physical(physical: dict, protocol: str) -> None:
    keys = (
        ("dv_efficiency", "dv_dark_per_gate", "dv_misalignment", "dv_f_ec")
        if protocol == "BB84"
        else (
            "cv_efficiency",
            "cv_electronic_noise_snu",
            "cv_beta",
            "cv_xi_constant",
            "cv_xi_distance_term",
        )
    )
    if not all(isfinite(physical[k]) for k in ("alpha_db_per_km", *keys)):
        raise ValueError("physical parameters must be finite")
    if physical["alpha_db_per_km"] < 0:
        raise ValueError("attenuation must be nonnegative")
    if protocol == "BB84":
        valid = (
            0 < physical["dv_efficiency"] <= 1
            and 0 <= physical["dv_dark_per_gate"] < 1
            and 0 <= physical["dv_misalignment"] <= 0.5
            and physical["dv_f_ec"] >= 1
        )
    else:
        valid = (
            0 < physical["cv_efficiency"] <= 1
            and 0 < physical["cv_beta"] <= 1
            and physical["cv_electronic_noise_snu"] >= 0
            and physical["cv_xi_constant"] >= 0
            and physical["cv_xi_distance_term"] >= 0
        )
    if not valid:
        raise ValueError(f"invalid {protocol} physical parameters")


def gain_and_error(
    mu: np.ndarray, transmission: float, dark: float, misalignment: float
) -> tuple[np.ndarray, np.ndarray]:
    """Original TNO optical-rotation gain/error model, without its rate solver."""
    q = 1 - (1 - dark) ** 2 * np.exp(-mu * transmission)
    error_counts = 0.5 * (
        1
        + (1 - dark)
        * (
            np.exp(-mu * transmission * (1 - misalignment))
            - np.exp(-mu * transmission * misalignment)
        )
        - (1 - dark) ** 2 * np.exp(-mu * transmission)
    )
    return q, np.maximum(error_counts, 0.0)


def decoy_lower(
    observations: np.ndarray, mu: np.ndarray, p: np.ndarray, epsilon: float
) -> tuple[float, float]:
    """Lim v1 equations 2/3, eps_sec/21 elementary one-sided allocation."""
    total = float(np.sum(observations))
    delta = sqrt(total * log(1 / epsilon) / 2)
    minus = np.exp(mu) / p * (observations - delta)
    plus = np.exp(mu) / p * (observations + delta)
    tau0, tau1 = float(p @ np.exp(-mu)), float(p @ (mu * np.exp(-mu)))
    a, b, c = mu
    vacuum = max(0.0, tau0 * (b * minus[2] - c * plus[1]) / (b - c))
    single = max(
        0.0,
        tau1
        * a
        / (a * (b - c) - b * b + c * c)
        * (minus[1] - plus[2] - (b * b - c * c) / (a * a) * (plus[0] - vacuum / tau0)),
    )
    if vacuum + single > total + 1e-6:
        raise ArithmeticError("inconsistent analytic count bounds")
    return vacuum, single


def bb84_block(
    n: int, distance: float, physical: dict, settings: dict, epsilon_total: float
) -> BlockResult:
    _check_block(n, distance, epsilon_total)
    _check_physical(physical, "BB84")
    mu = np.array(settings["intensities"], dtype=float)
    p = np.array(settings["probabilities"], dtype=float)
    qx = float(settings["basis_x"])
    success = float(settings["success_probability"])
    if (
        mu.shape != (3,)
        or p.shape != (3,)
        or not np.isfinite(mu).all()
        or not np.isfinite(p).all()
    ):
        raise ValueError("BB84 needs three finite intensities and probabilities")
    if not (mu[0] > mu[1] + mu[2] and mu[1] > mu[2] >= 0):
        raise ValueError("BB84 intensities must obey mu1>mu2+mu3, mu2>mu3>=0")
    if (
        np.any(p <= 0)
        or abs(float(p.sum()) - 1) > 1e-12
        or not 0 < qx < 1
        or not 0 < success <= 1
    ):
        raise ValueError("invalid BB84 probabilities")
    eps_cor = epsilon_total / 2
    eps_sec = epsilon_total / 2
    elementary = eps_sec / 21  # Explicit v1 convention; not the later 19-term formula.
    trans = physical["dv_efficiency"] * 10 ** (
        -physical["alpha_db_per_km"] * distance / 10
    )
    gain, errors = gain_and_error(
        mu, trans, physical["dv_dark_per_gate"], physical["dv_misalignment"]
    )
    x = n * qx * qx * p * gain
    z = n * (1 - qx) ** 2 * p * gain
    ez = n * (1 - qx) ** 2 * p * errors
    nx, nz = float(x.sum()), float(z.sum())
    vac, sx = decoy_lower(x, mu, p, elementary)
    _, sz = decoy_lower(z, mu, p, elementary)
    de = sqrt(float(ez.sum()) * log(1 / elementary) / 2)
    tau1 = float(p @ (mu * np.exp(-mu)))
    vz = max(
        0.0,
        tau1
        / (mu[1] - mu[2])
        * (exp(mu[1]) / p[1] * (ez[1] + de) - exp(mu[2]) / p[2] * (ez[2] - de)),
    )
    # Serfling is monotone decreasing in both subset sizes. Integer floors
    # of lower bounds therefore conservatively replace actual single counts.
    x1, z1 = floor(sx), floor(sz)
    if x1 == 0 or z1 == 0:
        phase = 0.5
        deviation = 1.0
    else:
        # Squared allocation yields probability <= elementary^2; conservative
        # relative to the v1 phase-failure allocation and smoothing convention.
        deviation = sqrt((1 / z1 + 1 / x1) * (1 + 1 / x1) * (-2 * log(elementary)) / 2)
        phase = min(0.5, vz / z1 + deviation)
    qber = float((n * qx * qx * p * errors).sum() / nx) if nx > 0 else 0.5
    leak = ceil(physical["dv_f_ec"] * nx * entropy(min(qber, 0.5)))
    overhead = 6 * log2(21 / eps_sec) + log2(2 / eps_cor)
    raw = vac + sx * (1 - entropy(phase)) - leak - overhead
    bits = max(0, floor(raw))
    return BlockResult(
        "BB84",
        n,
        bits,
        success * bits / n,
        "positive" if bits else "zero_key",
        {
            "n_x": nx,
            "n_z": nz,
            "vacuum_lower": vac,
            "single_x_lower": sx,
            "single_z_lower": sz,
            "single_z_error_upper": vz,
            "phase_upper": phase,
            "phase_deviation": deviation,
            "leak_ec_bits": float(leak),
            "privacy_verification_bits": overhead,
            "success_probability": success,
            "total_failure_target": epsilon_total,
            "raw_key_bits": raw,
        },
    )


@lru_cache(maxsize=4096)
def gaussian_quantiles(samples: int, epsilon: float) -> tuple[float, float]:
    """One-sided regression t quantile and residual-variance chi-square quantile."""
    df = samples - 1
    return float(t.isf(epsilon, df)), float(chi2.ppf(epsilon, df))


def cv_penalties(
    retained: int, alphabet: int, success: float, epsilon_s: float, epsilon_h: float
) -> tuple[float, float]:
    """Pirandola equations 57/58 (original, larger AEP prefactor)."""
    if retained <= 0 or alphabet < 2 or not 0 < success <= 1:
        raise ValueError("invalid CV retained count, alphabet or success probability")
    if not 0 < epsilon_s < 1 or not 0 < epsilon_h < 1:
        raise ValueError("invalid CV secrecy allocation")
    aep = (
        4
        * log2(2 * sqrt(alphabet) + 1)
        * sqrt(log2(18) - 2 * log2(success) - 4 * log2(epsilon_s))
    )
    theta = log2(success) + log2(1 - epsilon_s**2 / 3) + 1 + 2 * log2(epsilon_h)
    return sqrt(retained) * aep, theta


def gg02_block(
    n: int, distance: float, physical: dict, settings: dict, epsilon_total: float
) -> BlockResult:
    _check_block(n, distance, epsilon_total)
    _check_physical(physical, "GG02")
    va, fraction, success = (
        float(settings[k])
        for k in ("modulation_snu", "pe_fraction", "success_probability")
    )
    alphabet = settings["alphabet_size"]
    if not 0 < va <= 100 or not 0 < fraction < 1 or not 0 < success <= 1:
        raise ValueError("invalid CV modulation, PE fraction or success probability")
    if type(alphabet) is not int or alphabet < 2:
        raise ValueError("CV alphabet_size must be an integer >=2")
    m = floor(n * fraction)
    retained = n - m
    if m < 2:
        raise ValueError("at least two PE optical symbols required")
    # 2 PE failures weighted by p_ec, plus correctness, smoothing, hashing.
    eps = epsilon_total / (2 * success + 3)
    transmission = 10 ** (-physical["alpha_db_per_km"] * distance / 10)
    eta, vel = physical["cv_efficiency"], physical["cv_electronic_noise_snu"]
    if transmission == 0:
        raise ValueError(
            "channel transmission underflows; distance is outside model range"
        )
    xi = physical["cv_xi_constant"] + physical["cv_xi_distance_term"] / (
        eta * transmission
    )
    tau = eta * transmission
    noise = 2 + 2 * vel + tau * xi  # Rescaled heterodyne quadrature units.
    # A D-symbol raw variable cannot carry more than log2(D) reconciled bits.
    # This necessary consistency check does not model an actual ADC or establish
    # that the assumed beta is achievable after quantisation.
    reconciled_information = physical["cv_beta"] * log2(1 + tau * va / noise)
    if reconciled_information > log2(alphabet):
        raise ValueError(
            "CV alphabet is too small for the assumed reconciliation information"
        )
    samples = 2 * m
    tq, cq = gaussian_quantiles(samples, eps)
    # Expected-data residual SSE=(samples-1)*noise; no random transcript claimed.
    t_lower = max(0.0, sqrt(tau) - tq * sqrt(noise / (samples * va)))
    noise_upper = (samples - 1) * noise / cq
    t_channel_lower = t_lower * t_lower / eta
    pe_rate = 0.0
    xi_upper = 0.0
    if t_channel_lower > 1e-14:
        xi_upper = max(0.0, (noise_upper - 2 - 2 * vel) / (eta * t_channel_lower))
        mutual, holevo = trusted_heterodyne_information(
            va, t_channel_lower, xi_upper, eta, vel
        )
        pe_rate = max(0.0, physical["cv_beta"] * mutual - holevo)
        if not isfinite(pe_rate):
            raise ArithmeticError("nonfinite covariance information rate")
    aep, theta = cv_penalties(retained, alphabet, success, eps, eps)
    raw = retained * pe_rate - aep + theta
    bits = max(0, floor(raw))
    return BlockResult(
        "GG02",
        n,
        bits,
        success * bits / n,
        "positive" if bits else "zero_key",
        {
            "retained_symbols": float(retained),
            "pe_symbols": float(m),
            "pe_quadrature_pairs": float(samples),
            "channel_T_lower": t_channel_lower,
            "xi_input_upper": xi_upper,
            "noise_variance_upper": noise_upper,
            "pe_bits_per_retained_symbol": pe_rate,
            "aep_bits": aep,
            "theta_bits": theta,
            "success_probability": success,
            "total_failure_target": epsilon_total,
            "raw_key_bits": raw,
        },
    )
