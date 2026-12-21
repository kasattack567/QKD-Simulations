"""Close Task 2's conditional-model validation with explicit independent evidence.

Preserves the earlier figure mismatch as an external reproducibility limitation;
no fitting or alteration of published data is used to turn it into a pass.
"""

import argparse
import csv
import hashlib
import importlib.metadata
import json
import math
import platform
import subprocess
import time
from dataclasses import asdict
from pathlib import Path

from author_reference import load_reference, theoretical_rate
from block_models import gg02_block
from fixed_block_plan import make_bb84_plan

DIRECTORY = Path(__file__).resolve().parent
ROOT = DIRECTORY.parents[1]


def write_rows(path: Path, rows: list[dict]) -> None:
    with path.open("x", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    started = time.monotonic()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference_directory", type=Path)
    parser.add_argument("output_directory", type=Path)
    args = parser.parse_args()
    config = json.loads((DIRECTORY / "task2_validation_config.json").read_text())
    model_config = json.loads((DIRECTORY / "workflow_config.json").read_text())
    reference = load_reference(args.reference_directory, config)
    args.output_directory.mkdir(parents=True, exist_ok=False)
    with (DIRECTORY / "workflow_results/links.csv").open() as stream:
        old = list(csv.DictReader(stream))
    plans, rows = [], []
    eps_total = config["total_failure_target"]
    for row in old:
        n, distance = int(row["N"]), float(row["distance_km"])
        settings = json.loads(row["settings"])
        physical = model_config["physical"]
        if row["protocol"] == "BB84":
            plan = make_bb84_plan(n, distance, physical, settings, eps_total)
            if plan.key_bits != int(row["key_bits"]):
                raise AssertionError("Fixed plan changes nominal BB84 key length")
            if (
                plan.secrecy_allocation > plan.secrecy_target
                or plan.key_bits > plan.theorem_key_cap
            ):
                raise AssertionError(
                    "Fixed-plan proof mapping exceeds budget or key cap"
                )
            plans.append(
                {
                    "distance_km": distance,
                    **asdict(plan),
                    "statistical_union": plan.statistical_union,
                    "secrecy_allocation": plan.secrecy_allocation,
                    "theorem_cap_margin_bits": plan.theorem_key_cap - plan.key_bits,
                }
            )
            continue
        if int(row["key_bits"]) == 0:
            continue
        result = gg02_block(n, distance, physical, settings, eps_total)
        diagnostics = result.diagnostics
        success = settings["success_probability"]
        eps = eps_total / (2 * success + 3)
        retained = int(diagnostics["retained_symbols"])
        alphabet = settings["alphabet_size"]
        p = int(math.log2(alphabet) / 2)
        if 2 ** (2 * p) != alphabet:
            raise ValueError(
                "Author benchmark requires a power-of-two quadrature alphabet"
            )
        _mutual, _holevo, pe_rate = reference.information(
            settings["modulation_snu"] + 1,
            diagnostics["channel_T_lower"],
            physical["cv_efficiency"],
            diagnostics["xi_input_upper"],
            2 * physical["cv_electronic_noise_snu"],
            physical["cv_beta"],
        )
        native, security = theoretical_rate(
            reference,
            emitted=n,
            retained=retained,
            quadrature_bits=p,
            pe_rate=pe_rate,
            success=success,
            epsilon=eps,
        )
        # The original study intentionally retains Pirandola's older, larger AEP.
        # This analytic difference is specified before evaluating comparisons.
        aep_gap = (
            4
            * math.log2((2 * math.sqrt(alphabet) + 1) / (math.sqrt(alphabet) + 2))
            * math.sqrt(math.log2(18) - 2 * math.log2(success) - 4 * math.log2(eps))
        )
        conservative_gap = success * math.sqrt(retained) * aep_gap / n
        mapped = max(0, native - conservative_gap)
        difference = abs(mapped - result.expected_bits_per_use)
        if difference > config["absolute_rate_tolerance_bits_per_use"]:
            raise AssertionError(
                "Author finite-rate benchmark exceeds recorded tolerance"
            )
        if not math.isclose(security, eps_total, rel_tol=1e-14):
            raise AssertionError("Author failure-budget mapping differs")
        if result.key_bits != int(row["key_bits"]):
            raise AssertionError("Current GG02 output differs from stored result")
        rows.append(
            {
                "N": n,
                "distance_km": distance,
                "production_bits_per_use": result.expected_bits_per_use,
                "author_native_theoretical_bits_per_use": float(native),
                "documented_conservative_AEP_difference": conservative_gap,
                "author_mapped_bits_per_use": float(mapped),
                "absolute_difference": float(difference),
                "author_budget_total": security,
            }
        )
    write_rows(args.output_directory / "bb84_fixed_plans.csv", plans)
    write_rows(args.output_directory / "gg02_author_benchmark.csv", rows)
    zero_rate, _ = theoretical_rate(
        reference,
        emitted=10**8,
        retained=9 * 10**7,
        quadrature_bits=5,
        pe_rate=0,
        success=0.9,
        epsilon=eps_total / 4.8,
    )
    if max(0, zero_rate) != 0:
        raise AssertionError("Zero-information control produced key")
    positive_plans = [plan for plan in plans if plan["key_bits"] > 0]
    summary = {
        "bb84_plans": len(plans),
        "positive_bb84_plans": len(positive_plans),
        "minimum_positive_plan_cap_margin_bits": min(
            p["theorem_cap_margin_bits"] for p in positive_plans
        ),
        "bb84_secrecy_allocation_fraction": 17 / 21,
        "gg02_positive_author_cases": len(rows),
        "max_author_rate_absolute_difference": max(
            r["absolute_difference"] for r in rows
        ),
        "tolerance_bits_per_use": config["absolute_rate_tolerance_bits_per_use"],
        "author_zero_information_control": True,
        "prior_figure_mismatch": "retained; no match or cause claimed; not used as validation evidence",
        "scope": "conditional expected-data simulation, not device or measured-transcript certification",
        "nominal_acceptance_probability": "not simulated; nominal rates are not unconditional realised throughput",
        "seed": None,
        "repetitions": 1,
        "statistical_method": "deterministic cross-implementation benchmark",
    }
    (args.output_directory / "summary.json").write_text(
        json.dumps(summary, indent=2) + "\n"
    )
    source_names = (
        "fixed_block_plan.py",
        "author_reference.py",
        "run_task2_validation.py",
        "block_models.py",
        "task2_validation_config.json",
        "workflow_config.json",
        "workflow_results/links.csv",
    )
    manifest = {
        "parent_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "config": config,
        "python": platform.python_version(),
        "platform": platform.platform(),
        "versions": {
            name: importlib.metadata.version(name) for name in ("numpy", "scipy")
        },
        "elapsed_seconds": time.monotonic() - started,
        "source_sha256": {
            name: hashlib.sha256((DIRECTORY / name).read_bytes()).hexdigest()
            for name in source_names
        },
        "output_sha256": {
            p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in args.output_directory.iterdir()
        },
    }
    (args.output_directory / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n"
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
