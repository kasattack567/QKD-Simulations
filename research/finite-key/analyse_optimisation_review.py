"""Summarise Task 4 numerical evidence without treating it as a confidence bound."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from optimisation import AXES
from run_workflow import write_csv

DIRECTORY = Path(__file__).resolve().parent


def read_results(path: str | Path) -> pd.DataFrame:
    """Preserve adjacent binary64 distances as distinct exact-hop identifiers."""
    return pd.read_csv(path, float_precision="round_trip")


def relative_max(delta, reference):
    positive = reference > 0
    return (
        float((delta[positive] / reference[positive]).max()) if positive.any() else None
    )


def compare_values(a, b, relative, absolute):
    difference = (a - b).abs()
    tolerance = np.maximum(absolute, relative * np.maximum(a, b))
    return {
        "cases": len(a),
        "outside_tolerance": int((difference > tolerance).sum()),
        "max_absolute_difference": float(difference.max()),
        "max_relative_difference_positive_reference": relative_max(difference, b),
        "zero_status_changes": int(((a > 0) != (b > 0)).sum()),
    }


def winner(bb, cv):
    return "BB84" if bb > cv else "GG02" if cv > bb else "tie"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_directory", type=Path)
    args = parser.parse_args()
    folder = args.run_directory
    manifest = json.loads((folder / "manifest.json").read_text())
    for name, digest in manifest["output_sha256"].items():
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"run output hash mismatch: {name}")
    audit = manifest["configuration"]
    tolerance = audit["tolerances"]
    relative, absolute = tolerance["relative_rate"], tolerance["absolute_bits_per_use"]
    links = read_results(folder / "links.csv")
    index = ["protocol", "N", "distance_km"]
    table = links.pivot(index=index, columns="method", values="nominal_bits_per_use")
    summary = {
        "scope": audit["scope"],
        "tolerances": tolerance,
        "links": {},
        "boundaries": {},
        "networks": {},
    }
    details = []
    for protocol, frame in table.groupby(level="protocol"):
        baseline, tight, independent, wider = (
            frame[k] for k in ("grid_0", "tight", "independent_start", "wider_domain")
        )
        summary["links"][protocol] = {
            "fixed_domain_max_positive_gain": relative_max(tight - baseline, baseline),
            "fixed_domain_zero_to_positive": int(((baseline == 0) & (tight > 0)).sum()),
            "wider_domain_max_positive_gain_over_independent_fixed": relative_max(
                wider - independent, independent
            ),
            "wider_domain_zero_to_positive": int(
                ((independent == 0) & (wider > 0)).sum()
            ),
            "standard_vs_tight": compare_values(
                frame.standard, tight, relative, absolute
            ),
            "independent_start_vs_tight": compare_values(
                independent, tight, relative, absolute
            ),
            "dense_grid_exceeds_tight_outside_tolerance": int(
                (
                    (frame.grid_2 - tight)
                    > np.maximum(absolute, relative * frame.grid_2)
                ).sum()
            ),
            "dense_grid_max_advantage": relative_max(frame.grid_2 - tight, tight),
        }
        for key, row in frame.iterrows():
            details.append(
                {
                    "protocol": key[0],
                    "N": key[1],
                    "distance_km": key[2],
                    **{k: float(row[k]) for k in frame.columns},
                    "fixed_domain_gain": float(row.tight / row.grid_0 - 1)
                    if row.grid_0
                    else "",
                    "domain_gain": float(row.wider_domain / row.independent_start - 1)
                    if row.independent_start
                    else "",
                }
            )
        selected = links[
            (links.protocol == protocol)
            & (links.method == "tight")
            & (links.key_bits > 0)
        ]
        boundaries = {axis: {"lower": 0, "upper": 0} for axis in AXES[protocol]}
        for x in selected.normalised:
            for axis, val in zip(AXES[protocol], json.loads(x), strict=True):
                boundaries[axis]["lower"] += int(
                    val <= tolerance["boundary_normalised"]
                )
                boundaries[axis]["upper"] += int(
                    val >= 1 - tolerance["boundary_normalised"]
                )
        summary["boundaries"][protocol] = {
            "positive_cases": len(selected),
            "hits": boundaries,
        }
    write_csv(folder / "link_comparisons.csv", details)
    all_solver_rows = links[links.solver_success.notna()]
    if (folder / "hops.csv").exists():
        hops = read_results(folder / "hops.csv")
        curves = read_results(folder / "curves.csv")
        all_solver_rows = pd.concat([all_solver_rows, hops, curves])
        hop_table = hops.pivot(
            index=index, columns="method", values="nominal_bits_per_use"
        )
        summary["hop_accuracy"] = {
            p: compare_values(g.standard, g.tight, relative, absolute)
            for p, g in hop_table.groupby(level="protocol")
        }
        failures = hop_table[
            (hop_table.tight - hop_table.standard)
            > np.maximum(absolute, relative * hop_table.tight)
        ]
        if len(failures):
            failures.to_csv(folder / "hop_accuracy_exceptions.csv", lineterminator="\n")
        reach = read_results(folder / "reaches.csv")
        r = reach.pivot(
            index=["protocol", "N"], columns="method", values="reach_lower_km"
        )
        summary["reach_accuracy"] = {
            "max_standard_tight_km": float((r.tight - r.standard).abs().max()),
            "outside_tolerance": int(
                ((r.tight - r.standard).abs() > tolerance["reach_km"]).sum()
            ),
            "max_bisection_width_km": float(
                (reach.reach_upper_km - reach.reach_lower_km).max()
            ),
        }
        networks = read_results(folder / "networks.csv")
        baseline = read_results(DIRECTORY / "workflow_results/networks.csv")
        baseline["method"] = "original_grid"
        network_key = ["topology", "clock_regime", "protocol", "mode"]
        n = networks.pivot(
            index=network_key, columns="method", values="mean_pair_bps_including_zero"
        )
        summary["network_accuracy"] = compare_values(
            n.standard, n.tight, relative, tolerance["absolute_bps"]
        )
        for metric in ("physical_hop_systems", "pair_coverage", "edge_coverage"):
            v = networks.pivot(index=network_key, columns="method", values=metric)
            summary["network_accuracy"][metric + "_changes"] = int(
                (v.standard != v.tight).sum()
            )
        merged = baseline.merge(
            networks[networks.method == "tight"],
            on=network_key,
            suffixes=("_original", "_tight"),
            validate="one_to_one",
        )
        metrics = [
            "mean_pair_bps_including_zero",
            "pair_coverage",
            "edge_coverage",
            "physical_hop_systems",
        ]
        selected = merged[
            network_key
            + [m + suffix for m in metrics for suffix in ("_original", "_tight")]
        ].copy()
        old_rate, new_rate = (
            selected["mean_pair_bps_including_zero_" + k] for k in ("original", "tight")
        )
        selected["relative_rate_change"] = (new_rate / old_rate - 1).where(old_rate > 0)
        selected.to_csv(
            folder / "network_comparisons.csv", index=False, lineterminator="\n"
        )
        summary["original_to_refined_geometry_effects"] = [
            {
                "clock_regime": regime,
                "protocol": p,
                "mode": mode,
                "system_count_changes": int(
                    (
                        g.physical_hop_systems_original != g.physical_hop_systems_tight
                    ).sum()
                ),
                "pair_coverage_changes": int(
                    (g.pair_coverage_original != g.pair_coverage_tight).sum()
                ),
                "minimum_positive_reference_rate_change": float(
                    g.relative_rate_change.min()
                ),
                "maximum_positive_reference_rate_change": float(
                    g.relative_rate_change.max()
                ),
            }
            for (regime, p, mode), g in selected.groupby(
                ["clock_regime", "protocol", "mode"]
            )
        ]
        combined = pd.concat([baseline, networks])
        rates = combined.pivot(
            index=["topology", "clock_regime", "mode"],
            columns=["method", "protocol"],
            values="mean_pair_bps_including_zero",
        )
        comparisons = []
        for (topology, regime, mode), row in rates.iterrows():
            entry = {"topology": topology, "clock_regime": regime, "mode": mode}
            for method in ("original_grid", "standard", "tight"):
                bb, cv = float(row[(method, "BB84")]), float(row[(method, "GG02")])
                entry[method + "_BB84_bps"], entry[method + "_GG02_bps"] = bb, cv
                entry[method + "_winner"] = winner(bb, cv)
                budget = max(tolerance["absolute_bps"], relative * bb) + max(
                    tolerance["absolute_bps"], relative * cv
                )
                entry[method + "_margin_within_accuracy_budget"] = bool(
                    abs(bb - cv) <= budget and max(bb, cv) > 0
                )
            comparisons.append(entry)
        write_csv(folder / "rankings.csv", comparisons)
        comparisons = pd.DataFrame(comparisons)
        for (regime, mode), group in comparisons.groupby(["clock_regime", "mode"]):
            summary["networks"][regime + "/" + mode] = {
                "topologies": len(group),
                "winners": {
                    method: group[method + "_winner"].value_counts().to_dict()
                    for method in ("original_grid", "standard", "tight")
                },
                "original_to_tight_changes": int(
                    (group.original_grid_winner != group.tight_winner).sum()
                ),
                "standard_to_tight_changes": int(
                    (group.standard_winner != group.tight_winner).sum()
                ),
                "tight_nonzero_margins_within_accuracy_budget": int(
                    group.tight_margin_within_accuracy_budget.sum()
                ),
            }
        # Same-protocol ordering across topologies is distinct from protocol wins.
        ordering = []
        for (regime, protocol, mode), group in combined.groupby(
            ["clock_regime", "protocol", "mode"]
        ):
            t = group.pivot(
                index="topology",
                columns="method",
                values="mean_pair_bps_including_zero",
            )
            for left in ("original_grid", "standard"):
                upper = np.triu_indices(len(t), k=1)
                before = np.sign(
                    t[left].to_numpy()[:, None] - t[left].to_numpy()[None, :]
                )[upper]
                after = np.sign(
                    t.tight.to_numpy()[:, None] - t.tight.to_numpy()[None, :]
                )[upper]
                ordering.append(
                    {
                        "clock_regime": regime,
                        "protocol": protocol,
                        "mode": mode,
                        "comparison": left + "_to_tight",
                        "topology_pairs": len(before),
                        "reversed_order": int(((before * after) < 0).sum()),
                        "tie_status_changes": int(
                            ((before == 0) != (after == 0)).sum()
                        ),
                    }
                )
        write_csv(folder / "topology_ordering.csv", ordering)
        summary["unique_exact_hops"] = len(hop_table)
        if (folder / "reach_geometry.csv").exists():
            geometry = read_results(folder / "reach_geometry.csv")
            summary["reach_geometry"] = [
                {
                    "method": method,
                    "protocol": p,
                    "N": int(n),
                    "topologies": len(g),
                    "bisection_ambiguous_edges": int(
                        g.bisection_direct_ambiguous_edges.sum()
                        + g.bisection_relay_ambiguous_edges.sum()
                    ),
                    "budget_direct_sensitive_edges": int(
                        g.budget_direct_sensitive_edges.sum()
                    ),
                    "budget_relay_sensitive_edges": int(
                        g.budget_relay_sensitive_edges.sum()
                    ),
                    "budget_sensitive_topologies": int(
                        (
                            (
                                g.budget_relay_sensitive_edges
                                + g.budget_direct_sensitive_edges
                            )
                            > 0
                        ).sum()
                    ),
                }
                for (method, p, n), g in geometry.groupby(["method", "protocol", "N"])
            ]
    summary["solver_status_records"] = len(all_solver_rows)
    summary["solver_failures"] = int((all_solver_rows.solver_success == False).sum())
    summary["interpretation"] = (
        "Empirical numerical agreement, not global optimality, statistical confidence, or equal-cost advantage. Wider-domain settings are not adopted. Zero ties retained."
    )
    (folder / "summary.json").write_text(
        json.dumps(summary, indent=2, allow_nan=False) + "\n"
    )
    receipts = {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(folder.glob("*.csv"))
    }
    receipts["summary.json"] = hashlib.sha256(
        (folder / "summary.json").read_bytes()
    ).hexdigest()
    receipts["analysis_source"] = hashlib.sha256(
        Path(__file__).read_bytes()
    ).hexdigest()
    (folder / "analysis_manifest.json").write_text(
        json.dumps(receipts, indent=2) + "\n"
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
