"""Run the frozen final experiments, preserving commands, logs and failures.

Invoke with a fresh virtualenv and a separate clean checkout of the configured
scientific commit. Outputs must not exist; no previous simulation cache is read.
The harness lives outside that checkout so its receipt does not self-reference.
"""

import argparse
import hashlib
import importlib.metadata
import json
import os
import platform
import re
import site
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(source: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(source), *args], text=True).strip()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("data", type=Path)
    parser.add_argument("reference", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()
    source, data, reference, output = (
        p.resolve() for p in (args.source, args.data, args.reference, args.output)
    )
    here = Path(__file__).resolve().parent
    config = json.loads((here / "reproduction_config.json").read_text())
    if args.workers < 1:
        parser.error("workers must be positive")
    if sys.prefix == sys.base_prefix or site.ENABLE_USER_SITE:
        parser.error("use an isolated virtualenv with user-site packages disabled")
    if platform.python_version() != config["python"]:
        parser.error("Python version differs from the frozen experiment")
    normalise = lambda name: re.sub(r"[-_.]+", "-", name).lower()
    locked = {
        normalise(name): version
        for name, version in re.findall(
            r"^([A-Za-z0-9_.-]+)==([^\s]+)",
            (here / "requirements-reproduction.lock").read_text(),
            re.MULTILINE,
        )
    }
    installed = {
        normalise(d.metadata["Name"]): d.version
        for d in importlib.metadata.distributions()
    }
    if installed != locked:
        parser.error("installed dependency closure differs from the hash lock")
    if git(source, "rev-parse", "HEAD") != config["source_commit"]:
        parser.error("scientific source commit differs from the frozen experiment")
    if git(source, "status", "--porcelain"):
        parser.error("scientific checkout must be clean, including untracked files")
    scientific = source / "research/finite-key"
    inputs = json.loads(
        (scientific / "workflow_results/raw_manifest.json").read_text()
    )["input_topologies"]
    if {p.name for p in data.glob("TOP_*.xlsx")} != {r["file"] for r in inputs}:
        parser.error("input workbook collection differs from the frozen experiment")
    for row in inputs:
        if digest(data / row["file"]) != row["sha256"]:
            parser.error(f"input hash mismatch: {row['file']}")
    reference_config = json.loads(
        (scientific / "task2_validation_config.json").read_text()
    )
    if git(reference, "rev-parse", "HEAD") != reference_config["reference_commit"]:
        parser.error("independent author reference commit differs")
    if git(reference, "status", "--porcelain"):
        parser.error("independent author reference checkout must be clean")
    output.mkdir(parents=True, exist_ok=False)
    env = os.environ.copy()
    env.pop("PYTHONPATH", None)
    env.pop("PYTHONHOME", None)
    env.update(config["environment"])
    env["MPLCONFIGDIR"] = str(output / "matplotlib-cache")
    receipt = {
        "status": "running",
        "started_utc": datetime.now(UTC).isoformat(),
        "source_commit": config["source_commit"],
        "source_tree": git(source, "rev-parse", "HEAD^{tree}"),
        "reference_commit": reference_config["reference_commit"],
        "harness_sha256": digest(Path(__file__)),
        "config_sha256": digest(here / "reproduction_config.json"),
        "dependency_lock_sha256": digest(here / "requirements-reproduction.lock"),
        "input_topologies": inputs,
        "python": sys.version,
        "executable": sys.executable,
        "interpreter_sha256": digest(Path(sys.executable).resolve()),
        "prefix": sys.prefix,
        "base_prefix": sys.base_prefix,
        "user_site_enabled": site.ENABLE_USER_SITE,
        "platform": platform.platform(),
        "logical_cpus": os.cpu_count(),
        "packages": dict(
            sorted(
                (d.metadata["Name"], d.version)
                for d in importlib.metadata.distributions()
            )
        ),
        "environment": {k: env[k] for k in (*config["environment"], "MPLCONFIGDIR")},
        "workers": args.workers,
        "cwd": str(source),
        "commands": [],
    }
    steps = [
        (
            "tests",
            [
                "-m",
                "unittest",
                "discover",
                "-s",
                str(scientific),
                "-p",
                "test_*.py",
                "-q",
            ],
        ),
        ("lint", ["-m", "ruff", "check", *map(str, sorted(scientific.glob("*.py")))]),
        (
            "seeded_validation",
            [str(scientific / "validate_workflow.py"), str(output / "validation")],
        ),
        (
            "task2",
            [
                str(scientific / "run_task2_validation.py"),
                str(reference),
                str(output / "task2"),
            ],
        ),
        ("task3", [str(scientific / "run_parameter_review.py"), str(output / "task3")]),
        (
            "task4_run",
            [
                str(scientific / "run_optimisation_review.py"),
                str(data),
                str(output / "task4"),
                "--workers",
                str(args.workers),
            ],
        ),
        (
            "task4_analysis",
            [str(scientific / "analyse_optimisation_review.py"), str(output / "task4")],
        ),
        (
            "task4_verify",
            [str(scientific / "verify_optimisation_review.py"), str(output / "task4")],
        ),
        (
            "task5_run",
            [
                str(scientific / "run_network_cost.py"),
                str(data),
                str(output / "task4"),
                str(output / "task5"),
                "--workers",
                str(args.workers),
            ],
        ),
        (
            "task5_analysis",
            [
                str(scientific / "analyse_network_cost.py"),
                str(output / "task5"),
                str(data),
                str(output / "task5-analysis"),
            ],
        ),
        (
            "task5_verify_package",
            [
                str(scientific / "package_network_cost.py"),
                str(output / "task5"),
                str(output / "task5-analysis"),
                str(output / "task5-compact"),
            ],
        ),
    ]
    started = time.monotonic()
    receipt_path = output / "execution.json"
    for label, command in steps:
        print(f"Starting {label}", flush=True)
        step = {
            "label": label,
            "argv": [sys.executable, *command],
            "started_utc": datetime.now(UTC).isoformat(),
        }
        receipt["commands"].append(step)
        receipt_path.write_text(json.dumps(receipt, indent=2) + "\n")
        tick = time.monotonic()
        log = output / f"{label}.log"
        with log.open("x") as stream:
            result = subprocess.run(
                step["argv"],
                cwd=source,
                env=env,
                stdout=stream,
                stderr=subprocess.STDOUT,
                check=False,
            )
        step.update(
            exit_code=result.returncode,
            elapsed_seconds=time.monotonic() - tick,
            log_sha256=digest(log),
        )
        receipt["elapsed_seconds"] = time.monotonic() - started
        if result.returncode:
            receipt["status"] = "failed"
            receipt_path.write_text(json.dumps(receipt, indent=2) + "\n")
            raise RuntimeError(f"{label} failed ({result.returncode}); inspect {log}")
        receipt_path.write_text(json.dumps(receipt, indent=2) + "\n")
        print(f"Finished {label}: {step['elapsed_seconds']:.1f}s", flush=True)
    receipt["source_clean_after"] = not git(source, "status", "--porcelain")
    receipt["status"] = "executed" if receipt["source_clean_after"] else "failed"
    receipt["finished_utc"] = datetime.now(UTC).isoformat()
    receipt_path.write_text(json.dumps(receipt, indent=2) + "\n")
    if not receipt["source_clean_after"]:
        raise RuntimeError("scientific checkout changed during reproduction")
    print(
        "All stages executed; compare frozen output receipts before claiming reproduction."
    )


if __name__ == "__main__":
    main()
