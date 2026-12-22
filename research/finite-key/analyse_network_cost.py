"""Cost, relative-price, channel-limit and input-interpretation sensitivity."""

import argparse
import gzip
import hashlib
import json
import time
from fractions import Fraction
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from analyse_optimisation_review import read_results
from audit_networks import inventory
from network_cost import DesignPolicy, bill
from optimisation import paired_search
from run_workflow import write_csv

DIRECTORY = Path(__file__).resolve().parent


class NetworkBill:
    """Vectorised aggregation; padding can never win at positive system prices."""

    def __init__(self, frontiers, lengths):
        width = max(len(f) for f in frontiers)
        self.systems = np.full((len(frontiers), width), np.inf)
        self.sites = np.zeros_like(self.systems)
        self.parallel = np.zeros_like(self.systems)
        self.capacity = np.zeros_like(self.systems)
        self.fibre = np.zeros_like(self.systems)
        for i, (f, length) in enumerate(zip(frontiers, lengths, strict=True)):
            j = len(f)
            self.systems[i, :j] = f[:, 2]
            self.sites[i, :j] = f[:, 3]
            self.parallel[i, :j] = f[:, 1]
            self.capacity[i, :j] = f[:, 1] * f[:, 4]
            self.fibre[i, :j] = length * f[:, 1]

    def cost(self, price, site):
        return float(np.min(price * self.systems + site * self.sites, axis=1).sum())

    def resources(self, price, site):
        rational = Fraction(str(price))
        if rational.denominator <= 10000:
            objective = (
                rational.numerator * self.systems
                + rational.denominator * site * self.sites
            )
        else:
            objective = price * self.systems + site * self.sites
        indices = (np.arange(len(self.systems)), np.argmin(objective, axis=1))
        systems = int(self.systems[indices].sum())
        sites = int(self.sites[indices].sum())
        return {
            "systems": systems,
            "inserted_sites": sites,
            "cost": (rational.numerator * systems + rational.denominator * site * sites)
            / rational.denominator,
            "quantum_fibre_km": float(self.fibre[indices].sum()),
            "maximum_parallel": int(self.parallel[indices].max()),
            "minimum_nominal_capacity_bps": float(self.capacity[indices].min()),
        }

    def crossing(self, cv_cost, site, bracket, rtol):
        lo, hi = bracket
        if self.cost(lo, site) > cv_cost:
            return lo, lo, "below_bracket"
        if self.cost(hi, site) < cv_cost:
            return hi, hi, "above_bracket"
        while hi - lo > rtol * (hi + lo) / 2:
            mid = (hi + lo) / 2
            if self.cost(mid, site) > cv_cost:
                hi = mid
            else:
                lo = mid
        return lo, hi, "bracketed"


def load_frontiers(folder, manifest):
    tables = {}
    lengths = None
    for deployment in manifest["deployments"]:
        local = {}
        ids = []
        with gzip.open(folder / deployment["file"], "rt") as stream:
            for line in stream:
                r = json.loads(line)
                ids.append(r["length_km"])
                if r["length_id"] != len(ids) - 1:
                    raise ValueError("unordered length IDs")
                for e in r["entries"]:
                    options = np.asarray(e["options"])
                    demand = manifest["demands_bps"][e["demand_id"]]
                    if np.any(options[:, 1] * options[:, 4] < demand) or np.any(
                        options[:, 4] < manifest["config"]["floor_bps"]
                    ):
                        raise ArithmeticError("candidate capacity shortfall")
                    if np.any(options[:, 2] != options[:, 0] * options[:, 1]) or np.any(
                        options[:, 3] != options[:, 0] - 1
                    ):
                        raise ArithmeticError("frontier resource mismatch")
                    local[
                        (e["policy"], e["parallel_cap"], e["demand_id"], r["length_id"])
                    ] = options
        if lengths is not None and ids != lengths:
            raise ValueError("length inventory differs")
        lengths = ids
        tables[(deployment["protocol"], deployment["N"])] = local
    return tables, lengths


def winner(bb, cv):
    return "BB84" if bb < cv else "GG02" if cv < bb else "tie"


def check_budget(resources, demand, manifest):
    if resources["systems"] > manifest["config"]["network_block_reserve"]:
        raise ArithmeticError("selected bill exceeds predeclared composition reserve")
    if resources["minimum_nominal_capacity_bps"] < demand:
        raise ArithmeticError("selected bill misses nominal edge target")


def plot_cost_tradeoffs(fine: pd.DataFrame, out: Path, preview: bool = False) -> None:
    """Isolate figure typography from legacy modules' global plotting defaults."""
    with plt.rc_context(
        {
            "font.family": "DejaVu Sans",
            "font.size": 9,
            "axes.labelsize": 9,
            "axes.titlesize": 10,
            "xtick.labelsize": 8,
            "ytick.labelsize": 8,
            "legend.fontsize": 8,
            "svg.fonttype": "path",
        }
    ):
        plt.rcParams["svg.hashsalt"] = "qkd-task5"
        fig, axes = plt.subplots(2, 2, figsize=(9, 6), sharex=True, sharey=True)
        for j, regime in enumerate(("matched", "deployed")):
            for i, site in enumerate((0, 20)):
                ax = axes[i, j]
                for cap, color, style in ((0, "#17659b", "-"), (8, "#b65120", "--")):
                    g = fine[
                        (fine.clock_regime == regime)
                        & (fine.site_price_cv_units == site)
                        & (fine.parallel_cap == cap)
                    ].copy()
                    g["ratio"] = (g.break_even_lower + g.break_even_upper) / 2
                    q = (
                        g.groupby("demand_bps")
                        .ratio.quantile([0.25, 0.5, 0.75])
                        .unstack()
                    )
                    ax.plot(
                        q.index,
                        q[0.5],
                        style,
                        color=color,
                        label="Uncapped" if cap == 0 else "At most 8 parallel",
                    )
                    ax.fill_between(q.index, q[0.25], q[0.75], color=color, alpha=0.13)
                ax.axhline(1, color="gray", linewidth=0.8)
                ax.set_xscale("log")
                ax.set_yscale("log")
                ax.set_title(
                    f"{'Matched' if regime == 'matched' else 'Asymmetric'} clocks; site price {site}"
                )
                ax.grid(alpha=0.2)
                if i == 1:
                    ax.set_xlabel("Nominal per-edge target (bit/s)")
                if j == 0:
                    ax.set_ylabel("BB84/CV break-even ratio")
        axes[0, 0].legend(fontsize=8)
        fig.tight_layout()
        fig.savefig(out / "cost_tradeoffs.svg", metadata={"Date": None})
        if preview:
            fig.savefig(out / "cost_tradeoffs.png", dpi=140)
        plt.close(fig)


def main():
    started = time.monotonic()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_directory", type=Path)
    parser.add_argument("data_directory", type=Path)
    parser.add_argument("output_directory", type=Path)
    args = parser.parse_args()
    raw = args.run_directory
    out = args.output_directory
    out.mkdir(parents=True, exist_ok=False)
    manifest = json.loads((raw / "manifest.json").read_text())
    cfg = manifest["config"]
    for name, digest in manifest["output_sha256"].items():
        if hashlib.sha256((raw / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"raw checksum mismatch: {name}")
    topologies, inputs, _ = inventory(args.data_directory)
    if inputs != manifest["input_topologies"]:
        raise ValueError("input hashes changed")
    maps, lengths = load_frontiers(raw, manifest)
    length_index = {d: i for i, d in enumerate(lengths)}
    full = json.loads((raw / "topology_lengths.json").read_text())
    topo_map = {t["name"]: t for t in topologies}
    rows = []
    price_rows = []
    duplicate_rows = []
    verified = 0
    regimes = manifest["baseline"]["network_study"]["clock_regimes"]
    for topology in full:
        name = topology["topology"]
        lids = topology["length_ids"]
        L = [lengths[i] for i in lids]
        topo = topo_map[name]
        unique = {}
        for (a, b), length in zip(topo["edges"], topo["edge_len_km"], strict=True):
            unique[(min(a, b), max(a, b), float(length))] = length_index[float(length)]
        reduced = list(unique.values())
        for regime, clocks in regimes.items():
            for policy, width in enumerate(cfg["setting_grid_steps_km"]):
                for cap in cfg["parallel_caps"]:
                    for did, demand in enumerate(manifest["demands_bps"]):
                        models = {}
                        options = {}
                        for p in ("BB84", "GG02"):
                            n = int(clocks[p] * cfg["duration_seconds"])
                            options[p] = [
                                maps[(p, n)][(policy, cap, did, i)] for i in lids
                            ]
                            models[p] = NetworkBill(options[p], L)
                        for site in cfg["site_cost_cv_system_units"]:
                            cv = models["GG02"].resources(1, site)
                            dv = models["BB84"].resources(1, site)
                            check_budget(cv, demand, manifest)
                            check_budget(dv, demand, manifest)
                            lo, hi, status = models["BB84"].crossing(
                                cv["cost"],
                                site,
                                cfg["break_even_bracket"],
                                cfg["break_even_relative_tolerance"],
                            )
                            at_root = models["BB84"].resources((lo + hi) / 2, site)
                            check_budget(at_root, demand, manifest)
                            if site == 0:
                                ratio = cv["systems"] / dv["systems"]
                                if (
                                    status != "bracketed"
                                    or not lo - 1e-12 <= ratio <= hi + 1e-12
                                ):
                                    raise ArithmeticError(
                                        "analytic zero-site crossing mismatch"
                                    )
                            base = {
                                "topology": name,
                                "clock_regime": regime,
                                "setting_step_km": width,
                                "parallel_cap": cap,
                                "demand_id": did,
                                "demand_bps": demand,
                                "site_price_cv_units": site,
                            }
                            rows.append(
                                {
                                    **base,
                                    "BB84_systems": dv["systems"],
                                    "GG02_systems": cv["systems"],
                                    "BB84_inserted_sites": dv["inserted_sites"],
                                    "GG02_inserted_sites": cv["inserted_sites"],
                                    "BB84_cost_R1": dv["cost"],
                                    "GG02_cost_R1": cv["cost"],
                                    "winner_R1": winner(dv["cost"], cv["cost"]),
                                    "break_even_lower": lo,
                                    "break_even_upper": hi,
                                    "break_even_status": status,
                                    "BB84_max_parallel_R1": dv["maximum_parallel"],
                                    "GG02_max_parallel_R1": cv["maximum_parallel"],
                                    "BB84_quantum_fibre_km_R1": dv["quantum_fibre_km"],
                                    "GG02_quantum_fibre_km_R1": cv["quantum_fibre_km"],
                                    "BB84_min_capacity_bps_R1": dv[
                                        "minimum_nominal_capacity_bps"
                                    ],
                                    "GG02_min_capacity_bps_R1": cv[
                                        "minimum_nominal_capacity_bps"
                                    ],
                                    "BB84_blocks_at_break_even": at_root["systems"],
                                    "maximum_reported_model_failure_union": max(
                                        dv["systems"], cv["systems"], at_root["systems"]
                                    )
                                    * manifest["block_epsilon"],
                                }
                            )
                            for ratio in cfg["system_price_ratios"]:
                                resource = models["BB84"].resources(ratio, site)
                                check_budget(resource, demand, manifest)
                                rows[-1]["maximum_reported_model_failure_union"] = max(
                                    rows[-1]["maximum_reported_model_failure_union"],
                                    resource["systems"] * manifest["block_epsilon"],
                                )
                                rational = Fraction(str(ratio))
                                exact_bb = (
                                    rational.numerator * resource["systems"]
                                    + rational.denominator
                                    * site
                                    * resource["inserted_sites"]
                                )
                                exact_cv = rational.denominator * int(cv["cost"])
                                price_rows.append(
                                    {
                                        **base,
                                        "system_price_ratio": ratio,
                                        "BB84_cost": resource["cost"],
                                        "GG02_cost": cv["cost"],
                                        "BB84_systems": resource["systems"],
                                        "BB84_inserted_sites": resource[
                                            "inserted_sites"
                                        ],
                                        "winner": winner(exact_bb, exact_cv),
                                    }
                                )
                            if (
                                width == min(cfg["setting_grid_steps_km"])
                                and cap == 0
                                and len(reduced) != len(lids)
                            ):
                                alt = {}
                                for p in ("BB84", "GG02"):
                                    n = int(clocks[p] * cfg["duration_seconds"])
                                    alt[p] = NetworkBill(
                                        [
                                            maps[(p, n)][(policy, cap, did, i)]
                                            for i in reduced
                                        ],
                                        [lengths[i] for i in reduced],
                                    ).resources(1, site)
                                duplicate_rows.append(
                                    {
                                        **base,
                                        "removed_exact_duplicate_rows": len(lids)
                                        - len(reduced),
                                        "row_preserving_winner": winner(
                                            dv["cost"], cv["cost"]
                                        ),
                                        "collapsed_winner": winner(
                                            alt["BB84"]["cost"], alt["GG02"]["cost"]
                                        ),
                                        "BB84_row_cost": dv["cost"],
                                        "BB84_collapsed_cost": alt["BB84"]["cost"],
                                        "GG02_row_cost": cv["cost"],
                                        "GG02_collapsed_cost": alt["GG02"]["cost"],
                                    }
                                )
                            if did in (
                                0,
                                len(manifest["demands_bps"]) - 1,
                            ) and site in (0, 20):
                                for p in ("BB84", "GG02"):
                                    reference = bill(
                                        options[p],
                                        1,
                                        site,
                                        L,
                                        manifest["block_epsilon"],
                                        cfg["network_block_reserve"],
                                    )
                                    got = dv if p == "BB84" else cv
                                    for key in (
                                        "systems",
                                        "inserted_sites",
                                        "cost",
                                        "maximum_parallel",
                                        "minimum_nominal_capacity_bps",
                                    ):
                                        if reference[key] != got[key]:
                                            raise ArithmeticError(
                                                "matrix/loop bill mismatch"
                                            )
                                verified += 1
        if len(rows) % 1000 < 624:
            print(
                f"Cost analysis: {name}; {len(rows)} scenarios; {time.monotonic() - started:.1f}s",
                flush=True,
            )
    write_csv(out / "costs.csv", rows)
    write_csv(out / "price_sensitivity.csv", price_rows)
    write_csv(out / "duplicate_row_sensitivity.csv", duplicate_rows)
    frame = pd.DataFrame(rows)
    keys = [
        "topology",
        "clock_regime",
        "parallel_cap",
        "demand_id",
        "site_price_cv_units",
    ]
    wide = frame[frame.setting_step_km == max(cfg["setting_grid_steps_km"])].merge(
        frame[frame.setting_step_km == min(cfg["setting_grid_steps_km"])],
        on=keys,
        suffixes=("_coarse", "_fine"),
        validate="one_to_one",
    )
    diffs = wide[keys].copy()
    for p in ("BB84", "GG02"):
        diffs[p + "_relative_cost_change"] = (
            wide[p + "_cost_R1_fine"] / wide[p + "_cost_R1_coarse"] - 1
        )
        diffs[p + "_system_count_changed"] = (
            wide[p + "_systems_fine"] != wide[p + "_systems_coarse"]
        )
    diffs["relative_break_even_change"] = (
        wide.break_even_lower_fine + wide.break_even_upper_fine
    ) / (wide.break_even_lower_coarse + wide.break_even_upper_coarse) - 1
    diffs["winner_changed"] = wide.winner_R1_coarse != wide.winner_R1_fine
    diffs.to_csv(out / "resolution_comparison.csv", index=False, lineterminator="\n")
    # Outcome-independent link-design check at equally spaced length ranks,
    # chosen at the high-demand, unit-site cost frontier for the finer policy.
    anchors = read_results(raw / "anchors.csv")
    audit_cfg = json.loads((DIRECTORY / "optimisation_config.json").read_text())
    rate_checks = []
    for deployment in manifest["deployments"]:
        p, n, clock = deployment["protocol"], deployment["N"], deployment["clock_hz"]
        a = anchors[(anchors.protocol == p) & (anchors.N == n)]
        design = DesignPolicy(
            p,
            n,
            clock,
            manifest["block_epsilon"],
            manifest["baseline"],
            a.distance_km.to_numpy(),
            np.array([json.loads(x) for x in a.coordinates]),
        )
        for lid in np.unique(
            np.linspace(
                0, len(lengths) - 1, cfg["rate_audit_per_deployment"], dtype=int
            )
        ):
            f = maps[(p, n)][
                (
                    len(cfg["setting_grid_steps_km"]) - 1,
                    0,
                    len(manifest["demands_bps"]) - 1,
                    int(lid),
                )
            ]
            best = f[int(np.argmin(f[:, 2] + f[:, 3]))]
            distance = lengths[int(lid)] / best[0]
            rate = design.rate(distance)
            _, direct = paired_search(
                p,
                n,
                distance,
                manifest["block_epsilon"],
                manifest["baseline"],
                audit_cfg,
            )
            if not direct.solver_success:
                raise ArithmeticError("rate diagnostic solve failed")
            optimal = direct.result.expected_bits_per_use * clock
            rate_checks.append(
                {
                    "protocol": p,
                    "N": n,
                    "length_id": int(lid),
                    "hop_km": distance,
                    "policy_bps": rate,
                    "bounded_search_bps": optimal,
                    "relative_policy_deficit": (optimal - rate) / optimal
                    if optimal
                    else 0.0,
                }
            )
    write_csv(out / "rate_policy_checks.csv", rate_checks)
    fine = frame[frame.setting_step_km == min(cfg["setting_grid_steps_km"])]
    counts = []
    for (regime, cap, did, site), g in fine.groupby(
        ["clock_regime", "parallel_cap", "demand_id", "site_price_cv_units"]
    ):
        counts.append(
            {
                "clock_regime": regime,
                "parallel_cap": int(cap),
                "demand_id": int(did),
                "demand_bps": float(g.demand_bps.iloc[0]),
                "site_price_cv_units": int(site),
                "BB84_wins": int((g.winner_R1 == "BB84").sum()),
                "GG02_wins": int((g.winner_R1 == "GG02").sum()),
                "ties": int((g.winner_R1 == "tie").sum()),
                "median_break_even": float(
                    ((g.break_even_lower + g.break_even_upper) / 2).median()
                ),
            }
        )
    write_csv(out / "scenario_summary.csv", counts)
    paired = fine[fine.parallel_cap == 0].merge(
        fine[fine.parallel_cap == 8],
        on=["topology", "clock_regime", "demand_id", "site_price_cv_units"],
        suffixes=("_unlimited", "_eight"),
    )
    summary = {
        "scenario_rows": len(rows),
        "topologies": len(full),
        "price_rows": len(price_rows),
        "independent_bill_checks": verified,
        "maximum_model_failure_union": float(
            frame.maximum_reported_model_failure_union.max()
        ),
        "resolution": {
            "max_relative_cost_change_BB84": float(
                diffs.BB84_relative_cost_change.abs().max()
            ),
            "max_relative_cost_change_GG02": float(
                diffs.GG02_relative_cost_change.abs().max()
            ),
            "max_relative_break_even_change": float(
                diffs.relative_break_even_change.abs().max()
            ),
            "winner_changes": int(diffs.winner_changed.sum()),
            "break_even_changes_above_tolerance": int(
                (
                    diffs.relative_break_even_change.abs()
                    > cfg["cost_resolution_relative_tolerance"]
                ).sum()
            ),
        },
        "parallel_cap_eight_winner_changes": int(
            (paired.winner_R1_unlimited != paired.winner_R1_eight).sum()
        ),
        "duplicate_row_winner_changes": sum(
            r["row_preserving_winner"] != r["collapsed_winner"] for r in duplicate_rows
        ),
        "maximum_rate_policy_deficit": max(
            r["relative_policy_deficit"] for r in rate_checks
        ),
        "rate_policy_diagnostic_cases": len(rate_checks),
        "unbracketed_break_even_cases": int(
            (frame.break_even_status != "bracketed").sum()
        ),
        "zero_site_identity": "verified in every zero-site scenario",
        "scope": "Exact integer provisioning for the declared interpolated-settings control policy, not global continuous protocol optimisation; capacities evaluated directly; costs normalised, nominal and conditional.",
    }
    (out / "summary.json").write_text(
        json.dumps(summary, indent=2, allow_nan=False) + "\n"
    )
    plot_cost_tradeoffs(fine, out)
    receipts = {
        "run_manifest_sha256": hashlib.sha256(
            (raw / "manifest.json").read_bytes()
        ).hexdigest(),
        "analysis_source_sha256": hashlib.sha256(
            Path(__file__).read_bytes()
        ).hexdigest(),
        "elapsed_seconds": time.monotonic() - started,
        "command": [
            "analyse_network_cost.py",
            str(raw),
            str(args.data_directory),
            str(out),
        ],
        "output_sha256": {
            p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(out.iterdir())
        },
    }
    (out / "analysis_manifest.json").write_text(json.dumps(receipts, indent=2) + "\n")
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
