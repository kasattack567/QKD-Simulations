"""Deterministic known-count sweep; outputs are not secure-key rates."""

import argparse
import csv
import hashlib
import importlib.metadata
import json
import platform
import subprocess
from dataclasses import asdict
from pathlib import Path

import numpy as np
from count_bounds import CountInput, build_count_lp, solve_count_bound
from scipy.stats import poisson


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output_directory", type=Path)
    args = parser.parse_args()
    directory = Path(__file__).resolve().parent
    config = json.loads((directory / "count_experiment_config.json").read_text())
    args.output_directory.mkdir(parents=True, exist_ok=False)
    mu = np.array(config["intensities"])
    probs = np.array(config["probabilities"])
    eta, vacuum = (
        config["synthetic_yield_transmission"],
        config["synthetic_vacuum_yield"],
    )
    # Exact Poisson-generating-function mean for Y_l=1-(1-vacuum)*(1-eta)**l.
    gain = 1 - (1 - vacuum) * np.exp(-eta * mu)
    single_probability = float(probs @ poisson.pmf(1, mu))
    rows = []
    for n in config["emitted_basis_pulses"]:
        for cutoff in config["cutoffs"]:
            for event, factor in config["event_factors"].items():
                data = CountInput(
                    n,
                    tuple(mu),
                    tuple(probs),
                    tuple(n * probs * gain * factor),
                    cutoff,
                    config["intensity_failure"],
                    config["photon_failure"],
                    config["tail_failure"],
                )
                lp = build_count_lp(data)
                truth = n * single_probability * (1 - (1 - vacuum) * (1 - eta)) * factor
                weights = (0.0, 1.0) + (0.0,) * (cutoff - 1)
                lower = solve_count_bound(lp, weights, direction="min")
                upper = solve_count_bound(lp, weights, direction="max")
                if not lower.bound_events <= truth <= upper.bound_events:
                    raise AssertionError(
                        "Known single-photon count lies outside estimated bounds"
                    )
                rows.append(
                    {
                        "N_basis": n,
                        "cutoff": cutoff,
                        "event": event,
                        "known_single_events": truth,
                        "lower_events": lower.bound_events,
                        "upper_events": upper.bound_events,
                        "width_per_emitted_basis_pulse": (
                            upper.bound_events - lower.bound_events
                        )
                        / n,
                        "tail_probability": lp.tail_probability,
                        "tail_cap_events": lp.tail_cap,
                        "failure_union_for_this_lp": lp.failure_union,
                        "max_primal_dual_gap_events": max(
                            lower.gap_events, upper.gap_events
                        ),
                        "max_normalised_violation": max(
                            lower.max_normalised_violation,
                            upper.max_normalised_violation,
                        ),
                    }
                )
    with (args.output_directory / "counts.csv").open("x", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    report = {
        "purpose": config["purpose"],
        "config": config,
        "cases": len(rows),
        "known_counts_contained": len(rows),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "versions": {
            name: importlib.metadata.version(name) for name in ("numpy", "scipy")
        },
        "parent_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=directory, text=True
        ).strip(),
        "last_bound_diagnostics": asdict(upper),
        "sha256": {
            name: hashlib.sha256((directory / name).read_bytes()).hexdigest()
            for name in (
                "count_bounds.py",
                "test_count_bounds.py",
                "run_count_experiment.py",
                "count_experiment_config.json",
            )
        },
    }
    with (args.output_directory / "manifest.json").open("x") as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(f"{len(rows)} cases contained known counts; outputs: {args.output_directory}")


if __name__ == "__main__":
    main()
