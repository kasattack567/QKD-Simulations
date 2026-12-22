"""Task 3 deterministic parameter-source sensitivity; no baseline retuning."""

import argparse
import copy
import csv
import hashlib
import importlib.metadata
import json
import platform
import subprocess
import time
from pathlib import Path

from run_workflow import optimise

DIRECTORY = Path(__file__).resolve().parent
ROOT = DIRECTORY.parents[1]


def main():
    started = time.monotonic()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output_directory", type=Path)
    args = parser.parse_args()
    audit = json.loads((DIRECTORY / "parameter_review_config.json").read_text())
    baseline = json.loads((DIRECTORY / audit["baseline_config"]).read_text())
    args.output_directory.mkdir(parents=True, exist_ok=False)
    source_ids = {
        s["id"]
        for s in json.loads((DIRECTORY / "parameter_sources.json").read_text())[
            "sources"
        ]
    }
    first = audit["cases"][0]
    if (
        first["id"] != "baseline"
        or set(first["protocols"]) != {"BB84", "GG02"}
        or first["physical"]
        or first.get("search", {})
    ):
        raise ValueError(
            "First case must be the unmodified baseline for both protocols"
        )
    rows = []
    reference = {}
    for case in audit["cases"]:
        if not set(case["source_ids"]) <= source_ids:
            raise ValueError("Unknown parameter source")
        if not set(case["physical"]) <= set(baseline["physical"]):
            raise ValueError("Unknown physical override")
        for protocol in case["protocols"]:
            if protocol not in ("BB84", "GG02"):
                raise ValueError("Unknown protocol")
            search_key = "bb84_search" if protocol == "BB84" else "cv_search"
            if not set(case.get("search", {})) <= set(baseline[search_key]):
                raise ValueError("Unknown search override")
            cfg = copy.deepcopy(baseline)
            cfg["physical"].update(case["physical"])
            cfg["bb84_search" if protocol == "BB84" else "cv_search"].update(
                case.get("search", {})
            )
            for distance in audit["distances_km"]:
                n = audit["fixed_emitted_states"]
                r, settings = optimise(
                    protocol, n, distance, audit["total_failure_target"], cfg
                )
                if case["id"] == "baseline":
                    reference[(protocol, distance)] = r.expected_bits_per_use
                base = reference[(protocol, distance)]
                rows.append(
                    {
                        "case": case["id"],
                        "kind": case["kind"],
                        "protocol": protocol,
                        "N": n,
                        "distance_km": distance,
                        "clock_hz": "",
                        "acquisition_seconds": "",
                        "key_bits": r.key_bits,
                        "nominal_bits_per_use": r.expected_bits_per_use,
                        "nominal_bps": "",
                        "same_N_baseline_rate": base,
                        "relative_change": r.expected_bits_per_use / base - 1
                        if base > 0
                        else "",
                        "zero_to_positive": base == 0 and r.key_bits > 0,
                        "physical_overrides": json.dumps(
                            case["physical"], sort_keys=True
                        ),
                        "search_overrides": json.dumps(
                            case.get("search", {}), sort_keys=True
                        ),
                        "selected_settings": json.dumps(settings, sort_keys=True),
                        "source_ids": ";".join(case["source_ids"]),
                    }
                )
    for case in audit["clock_cases"]:
        for protocol, clock in case["clocks_hz"].items():
            if protocol not in ("BB84", "GG02") or type(clock) is not int or clock <= 0:
                raise ValueError(
                    "Clock cases need a known protocol and positive integer rate"
                )
            duration = audit["clock_acquisition_seconds"]
            n = int(clock * duration)
            for distance in audit["distances_km"]:
                r, settings = optimise(
                    protocol, n, distance, audit["total_failure_target"], baseline
                )
                rows.append(
                    {
                        "case": case["id"],
                        "kind": "clock",
                        "protocol": protocol,
                        "N": n,
                        "distance_km": distance,
                        "clock_hz": clock,
                        "acquisition_seconds": duration,
                        "key_bits": r.key_bits,
                        "nominal_bits_per_use": r.expected_bits_per_use,
                        "nominal_bps": clock * r.expected_bits_per_use,
                        "same_N_baseline_rate": "",
                        "relative_change": "",
                        "zero_to_positive": "",
                        "physical_overrides": "{}",
                        "search_overrides": "{}",
                        "selected_settings": json.dumps(settings, sort_keys=True),
                        "source_ids": "dixon;clason"
                        if protocol == "BB84"
                        else "qosst;hajomer;pi",
                    }
                )
    with (args.output_directory / "links.csv").open("x", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    noise = audit["noise_envelope_check"]
    envelope = []
    for distance, mean, sd in zip(
        noise["distances_km"],
        noise["reported_mean_snu"],
        noise["reported_sd_snu"],
        strict=True,
    ):
        transmission = 10 ** (-noise["source_alpha_db_per_km"] * distance / 10)
        denominator = noise["source_eta"] * transmission
        lower = (
            noise["constant_range_snu"][0]
            + noise["receiver_numerator_range_snu"][0] / denominator
        )
        upper = (
            noise["constant_range_snu"][1]
            + noise["receiver_numerator_range_snu"][1] / denominator
        )
        envelope.append(
            {
                "distance_km": distance,
                "reported_mean_snu": mean,
                "reported_sd_snu": sd,
                "engineering_lower_snu": lower,
                "engineering_upper_snu": upper,
                "mean_inside_envelope": lower <= mean <= upper,
            }
        )
    with (args.output_directory / "noise_envelope.csv").open("x", newline="") as stream:
        writer = csv.DictWriter(
            stream, fieldnames=list(envelope[0]), lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(envelope)
    summary = {
        "rows": len(rows),
        "noise_means_inside_engineering_envelope": sum(
            row["mean_inside_envelope"] for row in envelope
        ),
        "noise_envelope_is_confidence_interval": False,
        "fixed_N_rows": sum(r["kind"] != "clock" for r in rows),
        "clock_rows": sum(r["kind"] == "clock" for r in rows),
        "baseline_changed": False,
        "topologies_rerun": False,
        "seed": None,
        "repetitions": 1,
        "statistical_method": "deterministic controlled scenarios, not an empirical parameter distribution",
        "zero_to_positive_cases": [
            {
                "case": r["case"],
                "protocol": r["protocol"],
                "distance_km": r["distance_km"],
            }
            for r in rows
            if r["zero_to_positive"] is True
        ],
        "scope": "Fixed grids; same-state sensitivity and separate same-time clock scenarios; no robustness or universal ranking claim",
    }
    for protocol in ("BB84", "GG02"):
        valid = [
            r for r in rows if r["protocol"] == protocol and r["relative_change"] != ""
        ]
        summary[protocol] = {
            "minimum_relative_change": min(r["relative_change"] for r in valid),
            "maximum_relative_change": max(r["relative_change"] for r in valid),
        }
    (args.output_directory / "summary.json").write_text(
        json.dumps(summary, indent=2) + "\n"
    )
    source_names = (
        "run_parameter_review.py",
        "parameter_review_config.json",
        "parameter_sources.json",
        "parameter-provenance.csv",
        "workflow_config.json",
        "run_workflow.py",
        "block_models.py",
    )
    manifest = {
        "parent_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "config": audit,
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
