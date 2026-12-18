"""Generate compact, deterministic reference evidence; requires only Python 3.10+."""

import argparse
import hashlib
import json
import platform
import subprocess
from fractions import Fraction
from math import comb
from pathlib import Path

from reference import SecurityBudget, phase_entropy, serfling_deviation


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    directory = Path(__file__).resolve().parent
    config = json.loads((directory / "reference_config.json").read_text())
    b = SecurityBudget(**config["security"])
    rows = []
    for case in config["sampling_cases"]:
        delta = serfling_deviation(
            retained=case["retained"], sampled=case["sampled"], failure=b.epsilon_1
        )
        rows.append(
            {
                **case,
                "deviation": delta,
                "phase_entropy": phase_entropy(
                    error_rate_upper=config["error_rate_upper"], deviation=delta
                ),
            }
        )
    tails = []
    checked = 0
    for x, z in config["exact_splits"]:
        for failure in config["exact_failures"]:
            delta = serfling_deviation(retained=x, sampled=z, failure=failure)
            maximum = Fraction(0)
            for errors in range(x + z + 1):
                tail = sum(
                    (
                        Fraction(
                            comb(errors, observed) * comb(x + z - errors, z - observed),
                            comb(x + z, z),
                        )
                        for observed in range(max(0, errors - x), min(z, errors) + 1)
                        if (errors - observed) / x - observed / z >= delta
                    ),
                    Fraction(0),
                )
                if tail > Fraction.from_float(failure):
                    raise AssertionError(
                        "Exact sampling tail exceeds allocated failure"
                    )
                maximum = max(maximum, tail)
                checked += 1
            tails.append(
                {
                    "retained": x,
                    "sampled": z,
                    "failure": failure,
                    "maximum_exact_tail": str(maximum),
                }
            )
    report = {
        "purpose": config["purpose"],
        "python": platform.python_version(),
        "platform": platform.platform(),
        "parent_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=directory, text=True
        ).strip(),
        "sha256": {
            name: hashlib.sha256((directory / name).read_bytes()).hexdigest()
            for name in (
                "reference.py",
                "audit_reference.py",
                "reference_config.json",
                "test_reference.py",
            )
        },
        "allocated": b.allocated,
        "residual": b.residual,
        "total_failure_excluding_authentication": b.total_failure,
        "privacy_verification_bits": b.privacy_verification_bits,
        "sampling_cases": rows,
        "exact_population_cases_checked": checked,
        "exact_tails": tails,
    }
    with args.output.open("x") as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
        stream.write("\n")


if __name__ == "__main__":
    main()
