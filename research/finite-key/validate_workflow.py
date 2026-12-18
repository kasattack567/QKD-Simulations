"""Seeded regression coverage, analytic decoy checks and grid sensitivity.

These checks validate numerical components, not a complete security proof.
"""

import argparse
import copy
import hashlib
import json
from pathlib import Path

import numpy as np
from block_models import decoy_lower, gaussian_quantiles, trusted_heterodyne_information
from run_workflow import optimise, write_csv
from scipy.stats import beta


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output_directory", type=Path)
    args = parser.parse_args()
    output = args.output_directory
    output.mkdir(parents=True, exist_ok=False)
    directory = Path(__file__).resolve().parent
    config = json.loads((directory / "workflow_config.json").read_text())
    validation = json.loads((directory / "validation_config.json").read_text())
    seed, repetitions, samples, epsilon = (
        validation[k] for k in ("seed", "repetitions", "regression_samples", "epsilon")
    )
    rng = np.random.default_rng(seed)
    # Conditional on a fixed nonzero modulation design, the zero-intercept
    # Gaussian regression has one fitted parameter: df = samples - 1.
    # Generate its exact independent sufficient-statistic distributions.
    slope, variance = validation["slope"], validation["variance"]
    sxx = samples * validation["modulation_snu"]
    estimate = slope + np.sqrt(variance / sxx) * rng.standard_normal(repetitions)
    residual = variance * rng.chisquare(samples - 1, repetitions) / (samples - 1)
    tq, cq = gaussian_quantiles(samples, epsilon)
    lower = estimate - tq * np.sqrt(residual / sxx)
    upper = (samples - 1) * residual / cq
    coverage = []
    for name, failure, target in (
        ("slope_lower", lower > slope, epsilon),
        ("variance_upper", upper < variance, epsilon),
        ("union", (lower > slope) | (upper < variance), 2 * epsilon),
    ):
        k = int(failure.sum())
        lo = float(beta.ppf(0.025, k, repetitions - k + 1)) if k else 0.0
        hi = float(beta.ppf(0.975, k + 1, repetitions - k)) if k < repetitions else 1.0
        coverage.append(
            {
                "bound": name,
                "failures": k,
                "repetitions": repetitions,
                "failure_fraction": k / repetitions,
                "ci95_lower": lo,
                "ci95_upper": hi,
                "analytic_bound": target,
            }
        )
        if lo > target:
            raise AssertionError("coverage experiment rejects analytic failure bound")
    write_csv(output / "regression_coverage.csv", coverage)
    # Independent photon-yield channel with exactly known vacuum/single counts.
    mu, probabilities = np.array([0.6, 0.2, 0.0]), np.array([0.7, 0.2, 0.1])
    decoy_cases = []
    for emitted in validation["blocks"]:
        for transmission in validation["decoy_transmissions"]:
            dark = 6e-8
            gain = 1 - (1 - dark) * np.exp(-mu * transmission)
            observations = emitted * probabilities * gain
            vac, single = decoy_lower(observations, mu, probabilities, 1e-12)
            true_vac = emitted * float(probabilities @ np.exp(-mu)) * dark
            true_single = (
                emitted
                * float(probabilities @ (mu * np.exp(-mu)))
                * (1 - (1 - dark) * (1 - transmission))
            )
            if vac > true_vac + 1e-5 or single > true_single + 1e-5:
                raise AssertionError("analytic decoy lower bound exceeds known count")
            decoy_cases.append(
                {
                    "emitted_basis_pulses": emitted,
                    "transmission": transmission,
                    "vacuum_lower": vac,
                    "vacuum_truth": true_vac,
                    "single_lower": single,
                    "single_truth": true_single,
                }
            )
    write_csv(output / "analytic_decoy.csv", decoy_cases)
    # Predeclared denser nested grids, including endpoints beyond original bounds.
    refined = copy.deepcopy(config)
    refined["bb84_search"].update(validation["bb84_refinement"])
    refined["cv_search"]["modulation_snu"] = sorted(
        set(
            config["cv_search"]["modulation_snu"]
            + np.geomspace(*validation["cv_modulation_geomspace"]).tolist()
        )
    )
    refined["cv_search"]["pe_fractions"] = validation["cv_pe_fractions"]
    grids = []
    for protocol in ("BB84", "GG02"):
        for n in validation["blocks"]:
            for distance in validation["grid_distances_km"]:
                base, base_settings = optimise(protocol, n, distance, 1e-10, config)
                dense, dense_settings = optimise(protocol, n, distance, 1e-10, refined)
                gain = dense.expected_bits_per_use - base.expected_bits_per_use
                if gain < -1e-15:
                    raise AssertionError("nested grid made optimum worse")
                grids.append(
                    {
                        "protocol": protocol,
                        "N": n,
                        "distance_km": distance,
                        "base_rate": base.expected_bits_per_use,
                        "refined_rate": dense.expected_bits_per_use,
                        "absolute_gain": gain,
                        "base_settings": base_settings,
                        "refined_settings": dense_settings,
                    }
                )
    write_csv(output / "grid_sensitivity.csv", grids)
    # Check the lower-transmission / upper-output-noise corner on sampled
    # physical rectangles. This is evidence, not a global monotonicity proof.
    corner_cases = []
    for va in validation["corner_modulations_snu"]:
        for trans in validation["corner_transmissions"]:
            eta, vel, excess = 0.6, 0.1, 0.01
            lo, hi = trans * 0.95, trans
            worst_output = eta * trans * excess + 0.001

            def rate(t, output_noise, va=va, eta=eta, vel=vel):
                mi, holevo = trusted_heterodyne_information(
                    va, t, output_noise / (eta * t), eta, vel
                )
                return max(0.0, 0.95 * mi - holevo)

            corner = rate(lo, worst_output)
            minimum = min(
                rate(t, noise)
                for t in np.linspace(lo, hi, 5)
                for noise in np.linspace(eta * trans * excess, worst_output, 5)
            )
            if corner > minimum + 1e-10:
                raise AssertionError("assumed PE corner not worst in checked rectangle")
            corner_cases.append(
                {
                    "VA_snu": va,
                    "T_true": trans,
                    "corner_rate": corner,
                    "grid_minimum": minimum,
                }
            )
    write_csv(output / "pe_corner.csv", corner_cases)
    manifest = {
        "validation_config": validation,
        "seed": seed,
        "repetitions": repetitions,
        "regression_samples": samples,
        "test_epsilon": epsilon,
        "statistical_method": "exact Gaussian sufficient statistics; Clopper-Pearson 95% intervals",
        "does_not_validate_rare_security_tails_by_monte_carlo": True,
        "refined_search_config": refined,
        "source_sha256": {
            p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in (
                Path(__file__),
                directory / "validation_config.json",
                directory / "block_models.py",
                directory / "run_workflow.py",
            )
        },
        "output_sha256": {
            p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in output.glob("*.csv")
        },
    }
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(
        json.dumps(
            {
                "coverage": coverage,
                "decoy_cases": len(decoy_cases),
                "grid_cases": len(grids),
                "corner_cases": len(corner_cases),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
