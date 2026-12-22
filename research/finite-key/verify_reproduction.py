"""Compare a completed fresh run with the frozen numerical evidence, exactly."""

import argparse
import csv
import gzip
import hashlib
import json
from collections import Counter
from pathlib import Path


def file_hash(path: Path, mode: str = "bytes") -> str:
    if mode not in ("bytes", "gzip_payload"):
        raise ValueError(f"unknown comparison mode: {mode}")
    opener = gzip.open if mode == "gzip_payload" else open
    with opener(path, "rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("run", type=Path)
    parser.add_argument("evidence", type=Path)
    args = parser.parse_args()
    here = Path(__file__).resolve().parent
    scientific = args.source / "research/finite-key"
    targets = json.loads((here / "reproduction_targets.json").read_text())
    execution = json.loads((args.run / "execution.json").read_text())
    require(execution["status"] == "executed", "pipeline did not complete")
    require(
        execution["source_commit"] == targets["source_commit"], "source commit differs"
    )
    require(execution["source_clean_after"], "scientific checkout changed")
    for key, name in (
        ("harness_sha256", "run_reproduction.py"),
        ("config_sha256", "reproduction_config.json"),
        ("dependency_lock_sha256", "requirements-reproduction.lock"),
    ):
        require(execution[key] == file_hash(here / name), f"executed {name} changed")
    labels = [
        "tests",
        "lint",
        "seeded_validation",
        "task2",
        "task3",
        "task4_run",
        "task4_analysis",
        "task4_verify",
        "task5_run",
        "task5_analysis",
        "task5_verify_package",
    ]
    require([s["label"] for s in execution["commands"]] == labels, "stage list differs")
    for step in execution["commands"]:
        require(step["exit_code"] == 0, f"stage failed: {step['label']}")
        require(
            file_hash(args.run / f"{step['label']}.log") == step["log_sha256"],
            "execution log changed",
        )
    comparisons = []
    for name, target in targets["targets"].items():
        require(
            file_hash(scientific / target["reference_receipt"])
            == target["reference_receipt_sha256"],
            f"reference receipt changed: {name}",
        )
        path = args.run / name
        actual = file_hash(path, target["mode"])
        comparisons.append(
            {
                "output": name,
                "mode": target["mode"],
                "expected_sha256": target["sha256"],
                "actual_sha256": actual,
                "actual_file_sha256": file_hash(path),
                "matches": actual == target["sha256"],
                "rows": len(rows(path)) if path.suffix == ".csv" else "",
            }
        )
    args.evidence.mkdir(parents=True, exist_ok=False)
    with (args.evidence / "comparisons.csv").open("x", newline="") as stream:
        writer = csv.DictWriter(
            stream, fieldnames=list(comparisons[0]), lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(comparisons)
    mismatches = [r["output"] for r in comparisons if not r["matches"]]
    # Write mismatch evidence before raising; no deletion, filtering or tolerance adjustment.
    status = {
        "status": "mismatch" if mismatches else "reproduced",
        "outputs": len(comparisons),
        "mismatches": mismatches,
    }
    (args.evidence / "status.json").write_text(json.dumps(status, indent=2) + "\n")
    require(not mismatches, f"numerical output differs: {mismatches}")
    links = rows(args.run / "task4/links.csv")
    networks = rows(args.run / "task4/networks.csv")
    costs = rows(args.run / "task5-analysis/costs.csv")
    prices = rows(args.run / "task5-analysis/price_sensitivity.csv")
    coverage = rows(args.run / "validation/regression_coverage.csv")
    numerics = json.loads((args.run / "task4/summary.json").read_text())
    validation = json.loads((args.run / "validation/manifest.json").read_text())
    retained = {
        **status,
        "source_commit": targets["source_commit"],
        "topologies": len({r["topology"] for r in networks}),
        "link_rows": len(links),
        "zero_key_link_rows_by_protocol": dict(
            Counter(r["protocol"] for r in links if int(r["key_bits"]) == 0)
        ),
        "tight_zero_key_link_rows_by_protocol": dict(
            Counter(
                r["protocol"]
                for r in links
                if r["method"] == "tight" and int(r["key_bits"]) == 0
            )
        ),
        "network_rows": len(networks),
        "zero_mean_network_rows": sum(
            float(r["mean_pair_bps_including_zero"]) == 0 for r in networks
        ),
        "partial_or_zero_pair_coverage_rows": sum(
            float(r["pair_coverage"]) < 1 for r in networks
        ),
        "solver_status_records": numerics["solver_status_records"],
        "solver_failures": numerics["solver_failures"],
        "unique_exact_hops": numerics["unique_exact_hops"],
        "cost_rows": len(costs),
        "price_rows": len(prices),
        "cost_outcomes_R1": dict(Counter(r["winner_R1"] for r in costs)),
        "seeded_validation": {
            "seed": validation["seed"],
            "repetitions": validation["repetitions"],
            "method": validation["statistical_method"],
            "coverage": coverage,
            "rare_security_tail_validation": False,
        },
        "elapsed_seconds": execution["elapsed_seconds"],
        "raw_output_directory": str(args.run.resolve()),
        "execution_receipt_sha256": file_hash(args.run / "execution.json"),
        "comparison_targets_sha256": file_hash(here / "reproduction_targets.json"),
        "verifier_sha256": file_hash(Path(__file__)),
        "scope": "Same-platform fresh-environment reproduction. No changed model assumptions, universal protocol advantage, operational yield or causal finite-size claim.",
    }
    (args.evidence / "summary.json").write_text(json.dumps(retained, indent=2) + "\n")
    # Retain execution/provenance receipts, not another copy of the numerical cubes.
    (args.evidence / "execution.json").write_bytes(
        (args.run / "execution.json").read_bytes()
    )
    for label in ("tests", "lint", "task4_verify", "task5_verify_package"):
        (args.evidence / f"{label}.log").write_bytes(
            (args.run / f"{label}.log").read_bytes()
        )
    receipts = {
        "validation_manifest.json": "validation/manifest.json",
        "task2_manifest.json": "task2/manifest.json",
        "task3_manifest.json": "task3/manifest.json",
        "task4_run_manifest.json": "task4/manifest.json",
        "task4_analysis_manifest.json": "task4/analysis_manifest.json",
        "task5_run_manifest.json": "task5/manifest.json",
        "task5_analysis_manifest.json": "task5-analysis/analysis_manifest.json",
        "task5_verification.json": "task5-compact/verification.json",
    }
    for name, relative in receipts.items():
        (args.evidence / name).write_bytes((args.run / relative).read_bytes())
    print(json.dumps(retained, indent=2))


if __name__ == "__main__":
    main()
