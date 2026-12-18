"""Inspect and exercise the pinned TNO finite LP without modifying its source.

The one-intensity, unit-yield fixture exposes constraint geometry. It is not a
thesis operating point and supplies no finite-key security certification.
"""

import argparse
import ast
import hashlib
import importlib.metadata
import inspect
import json
import platform
import subprocess
import textwrap
from pathlib import Path
from unittest.mock import patch

import numpy as np
from scipy.optimize import OptimizeResult
from scipy.stats import poisson
from tno.quantum.communication.qkd_key_rate.quantum import bb84


def lp_arguments(config: dict, cutoff: int, observed: float) -> dict:
    return {
        "target_vacuum": 0,
        "target_single": 1,
        "probabilities_intensity_j": np.array(config["intensity_probabilities"]),
        "mu": np.array(config["mu"]),
        "max_num_photons": cutoff,
        "number_of_pulses": config["emitted_basis_pulses"],
        "observed_count": np.array([observed]),
        "epsilon_mu_j": np.array([config["elementary_failure"]]),
        "epsilon_num_photons_M": np.full(cutoff + 1, config["elementary_failure"]),
        "epsilon_num_photons_M_in_basis_B": np.array([config["elementary_failure"]]),
    }


def capture_constraints(arguments: dict) -> dict:
    """Capture actual assembled arrays; dummy return is never a solved LP."""
    captured = {}

    def capture(**kwargs):
        captured.update(kwargs)
        return OptimizeResult(status=0, x=np.zeros(len(kwargs["c"])), fun=0.0)

    with patch.object(bb84.scipy.optimize, "linprog", side_effect=capture):
        bb84.solve_finite_lp(**arguments)
    return captured


def run_audit(config: dict) -> dict:
    version = importlib.metadata.version("tno.quantum.communication.qkd_key_rate")
    source_file = Path(inspect.getfile(bb84))
    digest = hashlib.sha256(source_file.read_bytes()).hexdigest()
    if (
        version != config["required_tno_version"]
        or digest != config["required_source_sha256"]
    ):
        raise ValueError(
            "TNO version/source changed; re-audit before interpreting matrix offsets"
        )
    if config["mu"] != [1.0] or config["intensity_probabilities"] != [1.0]:
        raise ValueError(
            "This controlled fixture requires one intensity mu=1 with probability 1"
        )
    n = config["emitted_basis_pulses"]
    cases = []
    for cutoff in config["cutoffs"]:
        args = lp_arguments(config, cutoff, n)
        matrices = capture_constraints(args)
        # Unit-yield expected counts with zero intensity deviation.
        # Normalised decision variables: n_l/N, delta_j/N.
        witness = np.r_[poisson.pmf(np.arange(cutoff + 1), 1.0), 0.0]
        truncated = float(witness[:-1].sum())
        true_tail = float(poisson.sf(cutoff, 1.0))
        used_tail = float(poisson.sf(cutoff + 1, 1.0))
        # First two rows bound the one intensity; no inversion of normalisation.
        lower_installed = float(-matrices["b_ub"][0] * n)
        upper_installed = float(matrices["b_ub"][1] * n)
        expected_tail_cap = float(
            true_tail * n
            + bb84.bound_f(n, true_tail, np.array([config["elementary_failure"]]))[0]
        )
        # For one intensity, Bayes P(intensity | photons)=1 and delta=0.
        lower_expected = n - expected_tail_cap
        upper_expected = n
        cap_row = 2 + cutoff + 1
        correct_zero_cap = min(
            n,
            float(
                poisson.pmf(0, 1) * n
                + bb84.bound_f(
                    n,
                    float(poisson.pmf(0, 1)),
                    np.array([config["elementary_failure"]]),
                )[0]
            ),
        )
        cases.append(
            {
                "cutoff": cutoff,
                "true_omitted_probability": true_tail,
                "installed_omitted_probability": used_tail,
                "missing_probability_mass": float(poisson.pmf(cutoff + 1, 1)),
                "installed_intensity_interval_counts": [
                    lower_installed,
                    upper_installed,
                ],
                "reference_intensity_interval_counts": [lower_expected, upper_expected],
                "unit_yield_truncated_count": truncated * n,
                "installed_witness_max_violation_counts": float(
                    np.max(matrices["A_ub"] @ witness - matrices["b_ub"]) * n
                ),
                "reference_intensity_witness_feasible": bool(
                    lower_expected <= truncated * n <= upper_expected
                ),
                "installed_zero_photon_cap": float(matrices["b_ub"][cap_row] * n),
                "reference_zero_photon_cap": correct_zero_cap,
            }
        )
    direction_args = lp_arguments(
        config, config["cutoffs"][0], config["error_events_for_direction_check"]
    )
    extrema = {}
    for label, sign in [("minimum", 1), ("maximum", -1)]:
        solution = bb84.solve_finite_lp(**{**direction_args, "target_single": sign})
        extrema[label] = float(solution.x[1] * n)
    tree = ast.parse(
        textwrap.dedent(inspect.getsource(bb84.BB84FiniteKeyRateEstimate.compute_rate))
    )
    call_sites = []
    for node in sorted(ast.walk(tree), key=lambda node: getattr(node, "lineno", -1)):
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "solve_finite_lp"
        ):
            keywords = {k.arg: ast.unparse(k.value) for k in node.keywords}
            call_sites.append(
                {
                    key: keywords[key]
                    for key in ("target_single", "number_of_pulses", "observed_count")
                }
            )
    return {
        "purpose": config["purpose"],
        "tno_version": version,
        "solver_config": bb84.LP_CONFIG,
        "tno_source_sha256": digest,
        "cutoff_cases": cases,
        "same_constraints_single_error_extrema": extrema,
        "compute_rate_lp_call_sites": call_sites,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    directory = Path(__file__).resolve().parent
    config = json.loads((directory / "lp_audit_config.json").read_text())
    report = run_audit(config)
    report.update(
        python=platform.python_version(),
        platform=platform.platform(),
        versions={
            name: importlib.metadata.version(name) for name in ("numpy", "scipy")
        },
        parent_commit=subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=directory, text=True
        ).strip(),
        sha256={
            name: hashlib.sha256((directory / name).read_bytes()).hexdigest()
            for name in ("audit_lp.py", "lp_audit_config.json", "test_lp_audit.py")
        },
    )
    with args.output.open("x") as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
        stream.write("\n")


if __name__ == "__main__":
    main()
