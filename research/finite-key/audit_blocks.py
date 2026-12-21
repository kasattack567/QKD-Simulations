"""Independent arithmetic references for the expected-data block models.

Decimal BB84 and closed-form two-mode symplectic invariants are deliberately
separate from the production float/eigenvalue implementations. These are
functional checks, not a substitute for protocol assumptions or a security proof.
"""

from decimal import ROUND_CEILING, ROUND_FLOOR, Decimal, localcontext
from math import floor as math_floor
from math import log2, sqrt


def decimal_bb84(
    n: int, distance: float, physical: dict, settings: dict, epsilon: float
) -> dict:
    """60-digit evaluation of the documented BB84 model, including bit rounding."""
    with localcontext() as ctx:
        ctx.prec = 60
        d = lambda value: Decimal(str(value))
        one, two, zero = d(1), d(2), d(0)
        mu = [d(v) for v in settings["intensities"]]
        probabilities = [d(v) for v in settings["probabilities"]]
        qx = d(settings["basis_x"])
        eps_cor = eps_sec = d(epsilon) / two
        element = eps_sec / d(21)
        transmission = (
            d(physical["dv_efficiency"])
            * (-d(physical["alpha_db_per_km"]) * d(distance) / d(10) * d(10).ln()).exp()
        )
        dark, error = d(physical["dv_dark_per_gate"]), d(physical["dv_misalignment"])
        gains = [one - (one - dark) ** 2 * (-m * transmission).exp() for m in mu]
        errors = [
            (
                one
                + (one - dark)
                * (
                    (-m * transmission * (one - error)).exp()
                    - (-m * transmission * error).exp()
                )
                - (one - dark) ** 2 * (-m * transmission).exp()
            )
            / two
            for m in mu
        ]
        x = [d(n) * qx * qx * p * g for p, g in zip(probabilities, gains, strict=True)]
        z = [
            d(n) * (one - qx) ** 2 * p * g
            for p, g in zip(probabilities, gains, strict=True)
        ]
        ez = [
            d(n) * (one - qx) ** 2 * p * e
            for p, e in zip(probabilities, errors, strict=True)
        ]
        tau0 = sum(p * (-m).exp() for p, m in zip(probabilities, mu, strict=True))
        tau1 = sum(p * m * (-m).exp() for p, m in zip(probabilities, mu, strict=True))

        def count_bounds(counts):
            delta = (sum(counts) * (-element.ln()) / two).sqrt()
            lower = [
                m.exp() / p * (c - delta)
                for m, p, c in zip(mu, probabilities, counts, strict=True)
            ]
            upper = [
                m.exp() / p * (c + delta)
                for m, p, c in zip(mu, probabilities, counts, strict=True)
            ]
            a, b, c = mu
            vac = max(zero, tau0 * (b * lower[2] - c * upper[1]) / (b - c))
            single = max(
                zero,
                tau1
                * a
                / (a * (b - c) - b * b + c * c)
                * (
                    lower[1]
                    - upper[2]
                    - (b * b - c * c) / (a * a) * (upper[0] - vac / tau0)
                ),
            )
            return vac, single

        vacuum, sx = count_bounds(x)
        _, sz = count_bounds(z)
        delta = (sum(ez) * (-element.ln()) / two).sqrt()
        vz = max(
            zero,
            tau1
            / (mu[1] - mu[2])
            * (
                mu[1].exp() / probabilities[1] * (ez[1] + delta)
                - mu[2].exp() / probabilities[2] * (ez[2] - delta)
            ),
        )
        x1 = sx.to_integral_value(rounding=ROUND_FLOOR)
        z1 = sz.to_integral_value(rounding=ROUND_FLOOR)
        phase = (
            one / two
            if not x1 or not z1
            else min(
                one / two,
                vz / z1
                + ((one / z1 + one / x1) * (one + one / x1) * (-element.ln())).sqrt(),
            )
        )

        def entropy(value):
            return (
                zero
                if value in (zero, one)
                else -(value * value.ln() + (one - value) * (one - value).ln())
                / two.ln()
            )

        nx = sum(x)
        qber = (
            sum(
                d(n) * qx * qx * p * e
                for p, e in zip(probabilities, errors, strict=True)
            )
            / nx
            if nx
            else one / two
        )
        leak = (
            d(physical["dv_f_ec"]) * nx * entropy(min(qber, one / two))
        ).to_integral_value(rounding=ROUND_CEILING)
        overhead = (d(6) * (d(21) / eps_sec).ln() + (two / eps_cor).ln()) / two.ln()
        raw = vacuum + sx * (one - entropy(phase)) - leak - overhead
        return {
            "key_bits": max(0, int(raw.to_integral_value(rounding=ROUND_FLOOR))),
            "phase_upper": float(phase),
            "leak_ec_bits": int(leak),
            "raw_key_bits": float(raw),
        }


def entropy_eigenvalue(nu: float) -> float:
    if nu < 1 - 1e-8:
        raise ArithmeticError("reference covariance is not physical")
    x = max(0, (nu - 1) / 2)
    return (x + 1) * log2(x + 1) - (x * log2(x) if x else 0)


def standard_form_entropy(a: float, b: float, c: float) -> float:
    """CM [[a I, c Z], [c Z, b I]]; no matrix eigenvalue routine."""
    # Equivalent to symplectic invariants; avoids subtracting nearly equal squares.
    root = sqrt((a + b) ** 2 - 4 * c * c)
    return sum(entropy_eigenvalue((root + sign * (a - b)) / 2) for sign in (-1, 1))


def paper_information(
    va: float,
    tau: float,
    noise_photons: float,
    background_photons: float,
    eta: float,
    trust: str,
) -> tuple[float, float]:
    """Pirandola Eqs 7,19–33; total tau and output thermal-photon conventions."""
    v = va + 1
    if trust not in ("loss_and_noise", "noise_only", "untrusted"):
        raise ValueError("unknown receiver trust model")
    channel = tau / eta if trust == "loss_and_noise" else tau
    omega = 1 + 2 * (
        background_photons
        if trust == "loss_and_noise"
        else eta * background_photons
        if trust == "noise_only"
        else noise_photons
    ) / (1 - channel)
    phi = channel * omega + (1 - channel) * v
    psi = sqrt(channel * (omega * omega - 1))
    gamma = sqrt(
        (eta if trust == "loss_and_noise" else 1) * (1 - channel) * (omega * omega - 1)
    )
    theta = sqrt(tau * (1 - channel)) * (omega - v)
    bob = tau * va + 2 * noise_photons + 1
    holevo = standard_form_entropy(phi, omega, psi) - standard_form_entropy(
        phi - theta * theta / (bob + 1),
        omega - gamma * gamma / (bob + 1),
        psi - theta * gamma / (bob + 1),
    )
    mutual = log2(1 + tau * va / (2 * noise_photons + 2))
    return mutual, holevo


def reference_gg02(
    n: int, distance: float, physical: dict, settings: dict, epsilon: float
) -> dict:
    """Whole CV expected-data calculation using scalar standard-form covariance.

    Special-function inverse CDFs directly replace scipy.stats wrappers. This
    validates assembly/conventions; it is not a second implementation of the
    underlying special-function library or a proof of its extreme-tail accuracy.
    """
    from scipy.special import gammaincinv, stdtrit

    va = settings["modulation_snu"]
    success = settings["success_probability"]
    m = int(n * settings["pe_fraction"])
    retained = n - m
    samples = 2 * m
    df = samples - 1
    eps = epsilon / (2 * success + 3)
    channel = 10 ** (-physical["alpha_db_per_km"] * distance / 10)
    eta = physical["cv_efficiency"]
    tau = eta * channel
    photons = (
        physical["cv_electronic_noise_snu"]
        + (tau * physical["cv_xi_constant"] + physical["cv_xi_distance_term"]) / 2
    )
    variance = 2 * (1 + photons)
    slope_lower = max(0, sqrt(tau) + stdtrit(df, eps) * sqrt(variance / (samples * va)))
    tau_lower = slope_lower**2
    variance_upper = df * variance / (2 * gammaincinv(df / 2, eps))
    rate = 0.0
    if tau_lower / eta > 1e-14:
        noise_upper = (variance_upper - 2) / 2
        background_upper = max(
            0, (noise_upper - physical["cv_electronic_noise_snu"]) / eta
        )
        mi, chi = decimal_information(va, tau_lower, noise_upper, background_upper, eta)
        rate = max(0, physical["cv_beta"] * mi - chi)
    aep = (
        4
        * log2(2 * sqrt(settings["alphabet_size"]) + 1)
        * sqrt(log2(18) - 2 * log2(success) - 4 * log2(eps))
    )
    theta = log2(success * (1 - eps * eps / 3)) + 1 + 2 * log2(eps)
    raw = retained * rate - sqrt(retained) * aep + theta
    return {
        "key_bits": max(0, math_floor(raw)),
        "raw_key_bits": float(raw),
        "pe_rate": float(rate),
    }


def decimal_information(
    va: float, tau: float, noise_photons: float, background_photons: float, eta: float
) -> tuple[float, float]:
    """60-digit trusted-receiver standard-form covariance, for ill-conditioned limits."""
    with localcontext() as ctx:
        ctx.prec = 60
        va, tau, noise, bg, eta = (
            Decimal(str(x)) for x in (va, tau, noise_photons, background_photons, eta)
        )
        one, two = Decimal(1), Decimal(2)
        channel = tau / eta
        omega = one + two * bg / (one - channel)
        phi = channel * omega + (one - channel) * (va + one)
        psi = (channel * (omega * omega - one)).sqrt()
        gamma = (eta * (one - channel) * (omega * omega - one)).sqrt()
        theta = (tau * (one - channel)).sqrt() * (omega - va - one)
        bob = tau * va + two * noise + one

        def entropy(a, b, c):
            root = ((a + b) ** 2 - 4 * c * c).sqrt()
            total = Decimal(0)
            for sign in (-1, 1):
                x = ((root + sign * (a - b)) / two - one) / two
                if x < Decimal("-1e-40"):
                    raise ArithmeticError("nonphysical decimal reference covariance")
                x = max(Decimal(0), x)
                total += (
                    (x + one) * (x + one).ln() - (x * x.ln() if x else 0)
                ) / two.ln()
            return total

        chi = entropy(phi, omega, psi) - entropy(
            phi - theta * theta / (bob + one),
            omega - gamma * gamma / (bob + one),
            psi - theta * gamma / (bob + one),
        )
        mi = (one + tau * va / (two * noise + two)).ln() / two.ln()
        return float(mi), float(chi)
