"""Fail closed on incomplete, changed or numerically inadequate Task 4 evidence."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from analyse_optimisation_review import read_results

DIRECTORY = Path(__file__).resolve().parent
ROOT = DIRECTORY.parents[1]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_directory", type=Path)
    args = parser.parse_args()
    folder = args.run_directory
    manifest = json.loads((folder / "manifest.json").read_text())
    summary = json.loads((folder / "summary.json").read_text())
    analysis = json.loads((folder / "analysis_manifest.json").read_text())
    for name, digest in manifest["source_sha256"].items():
        require(
            hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest,
            f"executed source differs: {name}",
        )
    for name, digest in manifest["output_sha256"].items():
        require(
            hashlib.sha256((folder / name).read_bytes()).hexdigest() == digest,
            f"raw output changed: {name}",
        )
    for name, digest in analysis.items():
        path = (
            DIRECTORY / "analyse_optimisation_review.py"
            if name == "analysis_source"
            else folder / name
        )
        require(
            hashlib.sha256(path.read_bytes()).hexdigest() == digest,
            f"analysis receipt changed: {name}",
        )
    baseline = json.loads((DIRECTORY / "workflow_config.json").read_text())
    require(manifest["baseline"] == baseline, "baseline parameters changed")
    original_manifest = json.loads(
        (DIRECTORY / "workflow_results/raw_manifest.json").read_text()
    )
    require(
        manifest["input_topologies"] == original_manifest["input_topologies"],
        "input manifest mismatch",
    )
    require(len(manifest["input_topologies"]) == 105, "not all 105 inputs recorded")
    require(
        manifest["hop_cap"] == original_manifest["hop_cap"],
        "composition hop cap changed",
    )
    require(
        manifest["network_link_block_epsilon"]
        == original_manifest["link_block_epsilon"],
        "per-hop budget changed",
    )
    require(summary["solver_failures"] == 0, "solver failure requires explicit review")
    links = read_results(folder / "links.csv")
    require(len(links) == 54 * 7, "incomplete 54-case link audit")
    require(
        not links.duplicated(["protocol", "N", "distance_km", "method"]).any(),
        "duplicate link cases",
    )
    require(np.isfinite(links.nominal_bits_per_use).all(), "nonfinite link rate")
    for protocol, record in summary["links"].items():
        for check in ("standard_vs_tight", "independent_start_vs_tight"):
            require(
                record[check]["outside_tolerance"] == 0,
                f"{protocol}: {check} not adequate",
            )
        require(
            record["dense_grid_exceeds_tight_outside_tolerance"] == 0,
            f"{protocol}: dense-grid challenge failed",
        )
    original = read_results(DIRECTORY / "workflow_results/links.csv")
    keys = ["protocol", "N", "distance_km"]
    a = (
        links[links.method == "grid_0"]
        .set_index(keys)
        .sort_index()
        .nominal_bits_per_use
    )
    b = original.set_index(keys).sort_index().expected_bits_per_use
    require(a.index.equals(b.index), "baseline link cases differ")
    require(
        np.allclose(a, b, rtol=1e-14, atol=1e-16),
        "original grid no longer reproduces recorded rates",
    )
    net = read_results(folder / "networks.csv")
    require(len(net) == 1680, "incomplete all-105 standard/tight network audit")
    require(
        not net.duplicated(
            ["method", "topology", "clock_regime", "protocol", "mode"]
        ).any(),
        "duplicate network cases",
    )
    for _, group in net.groupby(["method", "clock_regime", "protocol", "mode"]):
        require(group.topology.nunique() == 105, "missing topology in scenario")
    require(
        np.isfinite(net.select_dtypes(include=[np.number])).all().all(),
        "nonfinite network data",
    )
    for protocol, record in summary["hop_accuracy"].items():
        require(
            record["outside_tolerance"] == 0, f"{protocol}: hop refinement not adequate"
        )
    require(
        summary["network_accuracy"]["outside_tolerance"] == 0,
        "topology rate refinement not adequate",
    )
    require(
        summary["reach_accuracy"]["outside_tolerance"] == 0,
        "reach refinement not adequate",
    )
    for record in summary["networks"].values():
        require(record["topologies"] == 105, "incomplete ranking comparison")
    geometry = read_results(folder / "reach_geometry.csv")
    require(len(geometry) == 630, "incomplete reach-geometry sensitivity")
    for _, group in geometry.groupby(["method", "protocol", "N"]):
        require(group.topology.nunique() == 105, "reach geometry misses a topology")
    require(
        not geometry.duplicated(["method", "protocol", "N", "topology"]).any(),
        "duplicate geometry cases",
    )
    require(
        int(
            geometry.bisection_direct_ambiguous_edges.sum()
            + geometry.bisection_relay_ambiguous_edges.sum()
        )
        == 0,
        "bisection bracket leaves an ambiguous discrete edge decision",
    )
    # Discrete changes/margins are reported, not erased or equated to smooth-rate error.
    print(
        "Verified: hashes, unchanged baseline, 54 link cases, 105 inputs, 1,680 network rows, solver status and declared numerical tolerances."
    )


if __name__ == "__main__":
    main()
