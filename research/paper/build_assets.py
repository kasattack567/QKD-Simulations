"""Make manuscript figures, tables and traceable numbers from frozen evidence.

No rate model is imported or executed. Every scientific input must match the
Task 6 reproduction target. All topologies and zero outcomes are retained.
"""

import argparse
import hashlib
import json
import platform
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE.parent / "finite-key"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    out = args.output
    out.mkdir(parents=True, exist_ok=False)
    config = json.loads((HERE / "figure_config.json").read_text())
    targets = json.loads((EVIDENCE / "reproduction_targets.json").read_text())
    if targets["source_commit"] != config["numerical_source_commit"]:
        raise ValueError("numerical evidence version differs")
    inputs: dict[str, str] = {}

    def load(name: str, target: str):
        path = EVIDENCE / name
        digest = sha(path)
        if digest != targets["targets"][target]["sha256"]:
            raise ValueError(f"frozen evidence changed: {name}")
        inputs[name] = digest
        return (
            pd.read_csv(path, float_precision="round_trip")
            if path.suffix == ".csv"
            else json.loads(path.read_text())
        )

    links = load("optimisation_results/links.csv", "task4/links.csv")
    networks = load("optimisation_results/networks.csv", "task4/networks.csv")
    reaches = load("optimisation_results/reaches.csv", "task4/reaches.csv")
    numerics = load("optimisation_results/summary.json", "task4/summary.json")
    costs = load(
        "network_cost_results/primary_costs.csv", "task5-compact/primary_costs.csv"
    )
    cost_summary = load(
        "network_cost_results/summary.json", "task5-analysis/summary.json"
    )
    close = load(
        "network_cost_results/close_or_policy_sensitive_cases.csv",
        "task5-compact/close_or_policy_sensitive_cases.csv",
    )
    inventory = load(
        "network_cost_results/topology_inventory.csv",
        "task5-compact/topology_inventory.csv",
    )
    sensitivity = load("parameter_review_results/links.csv", "task3/links.csv")
    benchmark = load("task2_validation_results/summary.json", "task2/summary.json")
    links = links[links.method.eq(config["link_method"])].copy()
    networks = networks[networks.method.eq(config["link_method"])].copy()
    if len(links) != 54 or len(networks) != 840 or networks.topology.nunique() != 105:
        raise ValueError("incomplete headline scenario collection")
    for _, group in networks.groupby(["protocol", "mode", "clock_regime"]):
        if group.topology.nunique() != 105:
            raise ValueError("topology omitted in a scenario")
    facts: dict[str, dict] = {}

    def fact(name: str, value, display: str, unit: str, source: str, selection: str):
        facts[name] = {
            "value": value,
            "display": display,
            "unit": unit,
            "source": source,
            "selection": selection,
        }

    fact(
        "TopologyCount",
        len(inventory),
        str(len(inventory)),
        "topologies",
        "network_cost_results/topology_inventory.csv",
        "all rows",
    )
    fact(
        "EdgeCount",
        int(inventory.retained_edges.sum()),
        f"{inventory.retained_edges.sum():,}",
        "edge rows",
        "network_cost_results/topology_inventory.csv",
        "sum retained_edges",
    )
    fact(
        "LongestEdge",
        float(inventory.maximum_edge_km.max()),
        f"{inventory.maximum_edge_km.max():,.1f}",
        "km",
        "network_cost_results/topology_inventory.csv",
        "max maximum_edge_km",
    )
    for regime, tag in [("deployed", "Asymmetric"), ("matched", "Matched")]:
        for mode, mt in [("direct", "Direct"), ("reach_relays", "Relay")]:
            g = networks[networks.clock_regime.eq(regime) & networks["mode"].eq(mode)]
            paired = g.pivot(
                index="topology",
                columns="protocol",
                values="mean_pair_bps_including_zero",
            )
            counts = {
                "BB": int((paired.BB84 > paired.GG02).sum()),
                "CV": int((paired.GG02 > paired.BB84).sum()),
                "Tie": int((paired.BB84 == paired.GG02).sum()),
            }
            for protocol, count in counts.items():
                fact(
                    mt + tag + protocol,
                    count,
                    str(count),
                    "topologies",
                    "optimisation_results/networks.csv",
                    f"tight/{regime}/{mode}; compare mean pair rates; all 105",
                )
    resource_rows = []
    for (regime, protocol), g in networks[networks["mode"].eq("reach_relays")].groupby(
        ["clock_regime", "protocol"]
    ):
        resource_rows.append(
            {
                "clock_regime": regime,
                "protocol": protocol,
                "median_systems": float(g.physical_hop_systems.median()),
                "median_sites": float(g.inserted_trusted_sites.median()),
                "median_pair_bps": float(g.mean_pair_bps_including_zero.median()),
                "all_full_pair_coverage": bool(g.pair_coverage.eq(1).all()),
            }
        )
    resource = pd.DataFrame(resource_rows)
    resource.to_csv(out / "resource_summary.csv", index=False, lineterminator="\n")
    for regime, n, tag in [
        ("matched", 10**10, "Matched"),
        ("deployed", 10**9, "Asymmetric"),
    ]:
        for protocol, pt in [("BB84", "BB"), ("GG02", "CV")]:
            r = resource[
                (resource.clock_regime == regime) & (resource.protocol == protocol)
            ].iloc[0]
            for field, suffix in [
                ("median_systems", "Systems"),
                ("median_sites", "Sites"),
            ]:
                fact(
                    pt + tag + suffix,
                    float(r[field]),
                    f"{r[field]:.0f}",
                    "count",
                    "optimisation_results/networks.csv",
                    f"median tight/{regime}/{protocol}/reach_relays/{field}",
                )
    for protocol, n, tag in [
        ("BB84", 10**10, "ReachBB"),
        ("GG02", 10**9, "ReachCVAsymmetric"),
        ("GG02", 10**10, "ReachCVMatched"),
    ]:
        r = reaches[
            reaches.method.eq("tight") & reaches.protocol.eq(protocol) & reaches.N.eq(n)
        ].iloc[0]
        value = float(r["reach_lower_km"])
        fact(
            tag,
            value,
            f"{value:.2f}",
            "km",
            "optimisation_results/reaches.csv",
            f"tight/{protocol}/N={n}; lower bracket endpoint",
        )
    for protocol, tag in [("BB84", "BB"), ("GG02", "CV")]:
        gain = 100 * numerics["links"][protocol]["fixed_domain_max_positive_gain"]
        fact(
            tag + "GridGain",
            gain,
            f"{gain:.2f}",
            "percent",
            "optimisation_results/summary.json",
            f"links/{protocol}/fixed_domain_max_positive_gain × 100",
        )
    for name, value, unit, source, selection, fmt in [
        (
            "CostCases",
            cost_summary["scenario_rows"],
            "cases",
            "network_cost_results/summary.json",
            "scenario_rows",
            ",.0f",
        ),
        (
            "PriceCases",
            cost_summary["price_rows"],
            "cases",
            "network_cost_results/summary.json",
            "price_rows",
            ",.0f",
        ),
        (
            "CloseCases",
            len(close),
            "cases",
            "network_cost_results/close_or_policy_sensitive_cases.csv",
            "all rows",
            ".0f",
        ),
        (
            "ChannelFlips",
            cost_summary["parallel_cap_eight_winner_changes"],
            "cases",
            "network_cost_results/summary.json",
            "parallel_cap_eight_winner_changes",
            ".0f",
        ),
        (
            "CrossingShift",
            100 * cost_summary["resolution"]["max_relative_break_even_change"],
            "percent",
            "network_cost_results/summary.json",
            "resolution/max_relative_break_even_change × 100",
            ".3f",
        ),
        (
            "AuthorDifference",
            benchmark["max_author_rate_absolute_difference"],
            "bits/use",
            "task2_validation_results/summary.json",
            "max_author_rate_absolute_difference",
            ".3e",
        ),
    ]:
        display = format(value, fmt)
        if name == "AuthorDifference":
            mantissa, exponent = format(value, ".2e").split("e")
            display = mantissa + r"\times10^{" + str(int(exponent)) + "}"
        fact(name, value, display, unit, source, selection)
    costs["crossing_midpoint"] = (costs.break_even_lower + costs.break_even_upper) / 2
    surfaces = (
        costs.groupby(
            ["clock_regime", "demand_id", "demand_bps", "site_price_cv_units"]
        )
        .crossing_midpoint.agg(["min", "median", "max", "count"])
        .reset_index()
    )
    if not surfaces["count"].eq(105).all():
        raise ValueError("cost aggregation omits a topology")
    surfaces.to_csv(out / "cost_surface.csv", index=False, lineterminator="\n")
    for regime, rt in [("matched", "Matched"), ("deployed", "Asymmetric")]:
        for demand, dt in [(1e4, "Low"), (1e8, "High")]:
            for site, st in [(0, "Free"), (20, "Priced")]:
                g = costs[
                    costs.clock_regime.eq(regime)
                    & costs.demand_bps.eq(demand)
                    & costs.site_price_cv_units.eq(site)
                ]
                if len(g) != 105 or g.winner_R1.nunique() != 1:
                    raise ValueError("endpoint winner is not common to all topologies")
                v = float(g.crossing_midpoint.median())
                fact(
                    "Cost" + rt + dt + st,
                    v,
                    f"{v:.2f}",
                    "BB84/CV price ratio",
                    "network_cost_results/primary_costs.csv",
                    f"median midpoint; {regime}, Q={demand}, site={site}, uncapped; unanimous {g.winner_R1.iloc[0]} at R=1",
                )
    colours = config["colours"]
    plt.rcParams.update(
        {
            "font.family": "serif",
            "font.serif": ["DejaVu Serif"],
            "font.size": 8,
            "axes.labelsize": 8,
            "axes.titlesize": 9,
            "legend.fontsize": 7,
            "pdf.fonttype": 42,
            "svg.hashsalt": "qkd-task7",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "savefig.dpi": 180,
        }
    )

    def save(fig, name):
        fig.savefig(
            out / f"{name}.pdf",
            bbox_inches="tight",
            metadata={"CreationDate": None, "ModDate": None},
        )
        svg = out / f"{name}.svg"
        fig.savefig(svg, bbox_inches="tight", metadata={"Date": None})
        svg.write_text(
            "\n".join(line.rstrip() for line in svg.read_text().splitlines()) + "\n"
        )
        plt.close(fig)

    fig, axes = plt.subplots(
        2, 1, figsize=(3.25, 3.55), sharex=True, layout="constrained"
    )
    for ax, protocol in zip(axes, ["BB84", "GG02"], strict=True):
        for n, style, marker in [
            (10**8, ":", "o"),
            (10**10, "--", "s"),
            (10**12, "-", "^"),
        ]:
            g = links[links.protocol.eq(protocol) & links.N.eq(n)].sort_values(
                "distance_km"
            )
            ax.plot(
                g.distance_km,
                g.nominal_bits_per_use,
                style,
                marker=marker,
                markersize=3,
                linewidth=1,
                color=colours[protocol],
                label=f"$N=10^{{{int(np.log10(n))}}}$",
            )
        ax.set_yscale("symlog", linthresh=1e-7, linscale=0.5)
        ax.set_ylim(-1e-8, 3)
        ax.set_yticks(
            [0, 1e-5, 1e-3, 1e-1, 1], ["0", "$10^{-5}$", "$10^{-3}$", "$10^{-1}$", "1"]
        )
        ax.set_ylabel("Nominal bits / state")
        ax.set_title(protocol, loc="left", color=colours[protocol])
        ax.grid(alpha=0.18)
    axes[0].legend(ncol=3, loc="upper right", frameon=False, handlelength=1.5)
    axes[1].set_xlabel("Fibre length (km)")
    save(fig, "link_rates")
    links[["protocol", "N", "distance_km", "nominal_bits_per_use", "key_bits"]].to_csv(
        out / "link_points.csv", index=False, lineterminator="\n"
    )

    fig, axes = plt.subplots(1, 2, figsize=(6.85, 2.55), layout="constrained")
    direct = networks[networks["mode"].eq("direct")]
    for protocol, regime, style, label in [
        ("BB84", "matched", "-", "BB84, either clock"),
        ("GG02", "matched", "-", "GG02, matched"),
        ("GG02", "deployed", "--", "GG02, asymmetric"),
    ]:
        a = np.sort(
            direct[
                direct.protocol.eq(protocol) & direct.clock_regime.eq(regime)
            ].pair_coverage.to_numpy()
        )
        axes[0].step(
            np.r_[a[0], a],
            np.r_[0, np.arange(1, 106) / 105],
            where="post",
            color=colours[protocol],
            linestyle=style,
            label=label,
        )
    axes[0].set(
        xlabel="Direct pair coverage",
        ylabel="Fraction of 105 topologies",
        title="(a) Coverage at native scale",
        xlim=(-0.02, 1.02),
        ylim=(0, 1.04),
    )
    axes[0].legend(frameon=False, loc="lower right")
    pairs = []
    for regime, marker, colour, label in [
        ("deployed", "o", "#6F4D86", "Asymmetric"),
        ("matched", "^", "#188176", "Matched"),
    ]:
        g = networks[
            networks["mode"].eq("reach_relays") & networks.clock_regime.eq(regime)
        ]
        a = g[g.protocol.eq("BB84")].set_index("topology")
        b = g[g.protocol.eq("GG02")].set_index("topology").reindex(a.index)
        x = b.physical_hop_systems / a.physical_hop_systems
        y = b.mean_pair_bps_including_zero / a.mean_pair_bps_including_zero
        axes[1].scatter(
            x, y, s=12, alpha=0.65, marker=marker, color=colour, label=label
        )
        pairs.extend(
            {
                "topology": t,
                "clock_regime": regime,
                "system_ratio_cv_bb": float(x.loc[t]),
                "pair_rate_ratio_cv_bb": float(y.loc[t]),
            }
            for t in a.index
        )
    axes[1].axhline(1, color="0.4", linewidth=0.7)
    axes[1].axvline(1, color="0.4", linewidth=0.7)
    axes[1].set(
        xscale="log",
        yscale="log",
        xlabel="Physical systems: GG02 / BB84",
        ylabel="Mean pair rate: GG02 / BB84",
        title="(b) Minimum-reach relay designs",
    )
    axes[1].legend(frameon=False)
    save(fig, "network_tradeoffs")
    pd.DataFrame(pairs).to_csv(
        out / "relay_ratios.csv", index=False, lineterminator="\n"
    )

    fig, axes = plt.subplots(1, 2, figsize=(6.85, 2.55), layout="constrained")
    cmap = LinearSegmentedColormap.from_list(
        "parity", [colours["GG02"], "#fbfaf7", colours["BB84"]]
    )
    for ax, regime, title in zip(
        axes,
        ["matched", "deployed"],
        ["(a) Matched clocks", "(b) Asymmetric clocks"],
        strict=True,
    ):
        g = surfaces[surfaces.clock_regime.eq(regime)]
        grid = g.pivot(
            index="site_price_cv_units", columns="demand_id", values="median"
        )
        im = ax.imshow(
            np.log10(grid.to_numpy()),
            origin="lower",
            aspect="auto",
            cmap=cmap,
            norm=TwoSlopeNorm(vmin=-1, vcenter=0, vmax=2),
        )
        ax.set_yticks(range(6), grid.index.astype(int))
        ax.set_xticks([0, 3, 6, 9, 12], ["0.01", "0.1", "1", "10", "100"])
        ax.set(
            xlabel="Nominal target per edge (Mbit/s)",
            ylabel="New-site price (CV-system units)",
            title=title,
        )
    bar = fig.colorbar(im, ax=axes, shrink=0.85, pad=0.02)
    bar.set_ticks([-1, 0, 1, 2], labels=["0.1", "1", "10", "100"])
    bar.set_label("Median parity ratio $R^*$")
    save(fig, "cost_surface")

    chosen = sensitivity[
        sensitivity.distance_km.eq(config["sensitivity_distance_km"])
        & sensitivity.N.eq(config["sensitivity_N"])
        & ~sensitivity.kind.eq("clock")
        & ~sensitivity.case.eq("baseline")
    ].copy()
    if chosen.relative_change.isna().any() or not set(chosen.case).issubset(
        config["sensitivity_labels"]
    ):
        raise ValueError("sensitivity plot has an undefined relative change/label")
    fig, axes = plt.subplots(1, 2, figsize=(6.85, 4.0), layout="constrained")
    for ax, protocol in zip(axes, ["BB84", "GG02"], strict=True):
        g = chosen[chosen.protocol.eq(protocol)].reset_index(drop=True)
        bars = ax.barh(
            np.arange(len(g)),
            100 * g.relative_change,
            color=colours[protocol],
            height=0.65,
        )
        for bar, kind in zip(bars, g.kind, strict=True):
            if kind == "coupled":
                bar.set_hatch("///")
                bar.set_edgecolor("white")
        ax.set_yticks(
            range(len(g)),
            [config["sensitivity_labels"][x] for x in g.case],
            fontsize=6.7,
        )
        ax.invert_yaxis()
        ax.axvline(0, color="0.3", linewidth=0.7)
        ax.set_xlim(-100, 25)
        ax.set_title(protocol, loc="left", color=colours[protocol])
        ax.set_xlabel("Change from own baseline (%)")
        ax.grid(axis="x", alpha=0.2)
    save(fig, "parameter_sensitivity")
    chosen[
        [
            "case",
            "kind",
            "protocol",
            "N",
            "distance_km",
            "relative_change",
            "nominal_bits_per_use",
        ]
    ].to_csv(out / "sensitivity_points.csv", index=False, lineterminator="\n")
    (out / "facts.json").write_text(json.dumps(facts, indent=2, allow_nan=False) + "\n")
    (out / "facts.tex").write_text(
        "% Generated from frozen tables; edit build_assets.py, not these values.\n"
        + "".join(
            "\\newcommand{\\" + name + "}{" + entry["display"] + "}\n"
            for name, entry in facts.items()
        )
    )
    manifest = {
        "numerical_source_commit": config["numerical_source_commit"],
        "evidence_commit": config["evidence_commit"],
        "python": platform.python_version(),
        "versions": {
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "matplotlib": matplotlib.__version__,
        },
        "source_sha256": {
            p.name: sha(p) for p in [Path(__file__), HERE / "figure_config.json"]
        },
        "input_sha256": inputs,
        "output_sha256": {p.name: sha(p) for p in sorted(out.iterdir())},
        "scope": "Presentation and deterministic aggregation only; no new model run; no sampling or confidence intervals over topologies.",
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(
        f"Built four vector figures and {len(facts)} traceable manuscript numbers from {len(inputs)} checked inputs."
    )


if __name__ == "__main__":
    main()
