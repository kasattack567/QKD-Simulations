"""Validate output integrity and publish compact tables and vector figures."""

import argparse
import hashlib
import json
import shutil
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw_directory", type=Path)
    parser.add_argument("validation_directory", type=Path)
    parser.add_argument("output_directory", type=Path)
    args = parser.parse_args()
    out = args.output_directory
    out.mkdir(parents=True, exist_ok=False)
    for source in (args.raw_directory, args.validation_directory):
        manifest = json.loads((source / "manifest.json").read_text())
        for name, expected in manifest["output_sha256"].items():
            if hashlib.sha256((source / name).read_bytes()).hexdigest() != expected:
                raise ValueError(f"Output hash mismatch: {name}")
    raw = args.raw_directory
    networks = pd.read_csv(raw / "networks.csv")
    keys = ["topology", "clock_regime", "protocol", "mode"]
    if len(networks) != 840 or networks.duplicated(keys).any():
        raise ValueError("Expected 840 unique network cases")
    if (
        networks.topology.nunique() != 105
        or not (networks.groupby("topology").size() == 8).all()
    ):
        raise ValueError("Incomplete topology coverage")
    if not np.isfinite(networks.select_dtypes("number")).all().all():
        raise ValueError("Nonfinite network output")
    if not networks.pair_coverage.between(0, 1).all():
        raise ValueError("Invalid coverage")
    if (networks.model_failure_union_excluding_authentication > 1e-8).any():
        raise ValueError("Failure budget exceeds declared target")
    grouped = networks.groupby(["clock_regime", "protocol", "mode"])
    summary = grouped.agg(
        topologies=("topology", "nunique"),
        median_mean_pair_bps=("mean_pair_bps_including_zero", "median"),
        median_pair_coverage=("pair_coverage", "median"),
        minimum_pair_coverage=("pair_coverage", "min"),
        median_systems=("physical_hop_systems", "median"),
        median_inserted_sites=("inserted_trusted_sites", "median"),
        reach_km=("reach_km", "first"),
    ).reset_index()
    summary.to_csv(out / "network_summary.csv", index=False)
    winners = []
    for (regime, mode), group in networks.groupby(["clock_regime", "mode"]):
        pivot = group.pivot(
            index="topology", columns="protocol", values="mean_pair_bps_including_zero"
        )
        winners.append(
            {
                "clock_regime": regime,
                "mode": mode,
                "BB84_higher": int((pivot.BB84 > pivot.GG02).sum()),
                "GG02_higher": int((pivot.GG02 > pivot.BB84).sum()),
                "ties": int((pivot.BB84 == pivot.GG02).sum()),
            }
        )
    grid = pd.read_csv(args.validation_directory / "grid_sensitivity.csv")
    refinement = []
    for protocol, group in grid.groupby("protocol"):
        positive = group[group.base_rate > 0]
        refinement.append(
            {
                "protocol": protocol,
                "max_relative_gain_percent": float(
                    (100 * positive.absolute_gain / positive.base_rate).max()
                ),
                "zero_to_positive_cases": int(
                    ((group.base_rate == 0) & (group.refined_rate > 0)).sum()
                ),
            }
        )
    report = {
        "scope": "expected-data, specified grids, independent-pair trusted networks",
        "network_cases": len(networks),
        "topologies": networks.topology.nunique(),
        "rate_comparison_counts_not_universal_protocol_rankings": winners,
        "grid_refinement": refinement,
        "maximum_model_failure_union_excluding_authentication": float(
            networks.model_failure_union_excluding_authentication.max()
        ),
    }
    (out / "summary.json").write_text(json.dumps(report, indent=2) + "\n")
    for name in ("links.csv", "networks.csv", "sensitivity.csv"):
        shutil.copyfile(raw / name, out / name)
    shutil.copyfile(raw / "manifest.json", out / "raw_manifest.json")
    for name in (
        "regression_coverage.csv",
        "analytic_decoy.csv",
        "grid_sensitivity.csv",
        "pe_corner.csv",
    ):
        shutil.copyfile(args.validation_directory / name, out / name)
    shutil.copyfile(
        args.validation_directory / "manifest.json", out / "validation_manifest.json"
    )
    curves = pd.read_csv(raw / "network_curves.csv")
    curves.drop(columns=["settings", "diagnostics"]).to_csv(
        out / "network_curves.csv", index=False
    )
    plt.rcParams.update(
        {"svg.fonttype": "none", "svg.hashsalt": "qkd-finite-key", "font.size": 9}
    )
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.5), constrained_layout=True)
    links = pd.read_csv(raw / "links.csv")
    colours = {"BB84": "#0072B2", "GG02": "#D55E00"}
    styles = {10**8: ":", 10**10: "--", 10**12: "-"}
    for (protocol, n), group in links.groupby(["protocol", "N"]):
        axes[0].plot(
            group.distance_km,
            group.expected_bits_per_use.replace(0, np.nan),
            color=colours[protocol],
            linestyle=styles[n],
            label=f"{protocol}, N={n:.0e}",
        )
    axes[0].set(
        xlabel="Distance (km)",
        ylabel="Expected bits / emitted optical state",
        yscale="log",
        title="Equal emitted states; link target 1e−10",
    )
    axes[0].legend(fontsize=7)
    for (protocol, clock), group in curves.groupby(["protocol", "clock_hz"]):
        axes[1].plot(
            group.distance_km,
            group.expected_bps.replace(0, np.nan),
            color=colours[protocol],
            linestyle="-" if clock == 10**9 else "--",
            label=f"{protocol}, {clock / 1e6:g} MHz",
        )
    axes[1].axhline(256, color="grey", linestyle=":", label="256 bit/s floor")
    axes[1].set(
        xlabel="Distance (km)",
        ylabel="Expected acquisition-normalised bit/s",
        yscale="log",
        xlim=(0, 200),
        ylim=(100, 3e9),
        title="10 s blocks; network-allocated failure budget",
    )
    axes[1].legend(fontsize=7)
    for ax in axes:
        ax.grid(alpha=0.2)
    fig.savefig(out / "finite_key_rates.svg", metadata={"Date": None})
    plt.close(fig)
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.3), constrained_layout=True)
    for ax, regime in zip(axes, ("matched", "deployed"), strict=True):
        for protocol in ("BB84", "GG02"):
            group = networks[
                (networks.clock_regime == regime)
                & (networks.protocol == protocol)
                & (networks["mode"] == "direct")
            ]
            ax.step(
                np.sort(group.pair_coverage),
                np.arange(1, 106) / 105,
                color=colours[protocol],
                label=protocol,
            )
        ax.set(
            xlabel="Direct-network pair coverage",
            ylabel="Fraction of 105 topologies",
            title=f"{regime.capitalize()} clocks",
            xlim=(0, 1),
        )
        ax.legend()
        ax.grid(alpha=0.2)
    fig.savefig(out / "network_coverage.svg", metadata={"Date": None})
    plt.close(fig)
    for svg in out.glob("*.svg"):
        svg.write_text(
            "\n".join(line.rstrip() for line in svg.read_text().splitlines()) + "\n"
        )
    manifest = {
        "raw_outputs_not_committed": [
            "exact_hop_rates.csv",
            "network_curves.csv with diagnostics",
        ],
        "note": "raw_manifest hashes full run; network_curves.csv here is a compact projection",
        "analysis_source_sha256": hashlib.sha256(
            Path(__file__).read_bytes()
        ).hexdigest(),
        "output_sha256": {
            p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(out.iterdir())
        },
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
