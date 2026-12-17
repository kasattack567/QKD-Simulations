"""Descriptive topology spread and vector figures; no population inference."""
import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    args = parser.parse_args()
    costs = pd.read_csv(args.results / "costs.csv")
    baseline = pd.read_csv(args.results / "baseline.csv")
    groups = ["regime", "demand_bps", "site_cost_cv_units"]
    rows = []
    for keys, group in costs.groupby(groups):
        values = group.break_even_dv_over_cv
        row = dict(zip(groups, keys))
        row.update(dict(zip(("minimum", "p05", "median", "p95", "maximum"),
                            np.quantile(values, [0, .05, .5, .95, 1]))))
        row.update(topologies=len(group), above_parity=int((group.fractional_cost_difference_at_R1 < -1e-12).sum()),
                   at_parity=int((group.fractional_cost_difference_at_R1.abs() <= 1e-12).sum()),
                   below_parity=int((group.fractional_cost_difference_at_R1 > 1e-12).sum()),
                   lowest_topology=group.loc[values.idxmin(), "topology"],
                   highest_topology=group.loc[values.idxmax(), "topology"])
        rows.append(row)
    summary = pd.DataFrame(rows)
    summary.to_csv(args.results / "cost_spread.csv", index=False)
    plt.rcParams.update({"font.size": 9, "svg.fonttype": "none"})
    fig, axes = plt.subplots(1, 2, figsize=(8.3, 3.6), sharey=True)
    for ax, regime in zip(axes, ["matched", "deployed"]):
        for site, color in [(0, "tab:blue"), (20, "tab:orange")]:
            subset = summary[(summary.regime == regime) & (summary.site_cost_cv_units == site)]
            x = subset.demand_bps
            ax.fill_between(x, subset.minimum, subset.maximum, color=color, alpha=.07)
            ax.fill_between(x, subset.p05, subset.p95, color=color, alpha=.2)
            ax.plot(x, subset["median"], color=color, label=f"Site cost {site}: median")
        ax.axhline(1, color="black", ls=":", lw=.8)
        ax.set(xscale="log", yscale="log", xlabel="Demand per physical edge (bit/s)",
               title=regime.capitalize())
        ax.grid(alpha=.15)
        ax.legend(fontsize=8)
    axes[0].set_ylabel("Break-even DV/CV system price")
    fig.suptitle("105 topologies: inner shading 5–95%; outer shading full range", fontsize=10)
    fig.tight_layout()
    fig.savefig(args.results / "cost_spread.svg")
    plt.close(fig)
    fig, axes = plt.subplots(1, 2, figsize=(8.3, 3.6))
    for proto, color in [("dv", "tab:blue"), ("cv_het", "tab:red")]:
        direct = baseline[(baseline.protocol == proto) & (baseline.regime == "matched") &
                          (baseline["mode"] == "direct")]
        values = np.sort(direct.pair_coverage.to_numpy())
        axes[0].step(values, np.arange(1, len(values) + 1) / len(values), where="post",
                     color=color, label=proto)
    relay = baseline[(baseline.regime == "matched") & (baseline["mode"] == "relay")]
    pivot = relay.pivot(index="topology", columns="protocol", values="relays")
    axes[1].scatter(pivot.dv, pivot.cv_het, s=12, alpha=.6)
    limit = pivot.to_numpy().max()
    axes[1].plot([0, limit], [0, limit], color="black", ls=":", lw=.8)
    axes[1].set(xscale="symlog", yscale="symlog", xlabel="BB84 added relays",
                ylabel="GG02 added relays", title="Reach-sized chains (zeros retained)")
    axes[0].set(xlabel="Direct pair coverage", ylabel="Fraction of 105 topologies",
                title="Matched 1 GHz; 256 bit/s")
    axes[0].legend()
    fig.tight_layout()
    fig.savefig(args.results / "coverage_relays.svg")
    plt.close(fig)
    report = {"baseline_rows": len(baseline), "cost_rows": len(costs),
              "cost_crossings": costs.crossing_status.value_counts().to_dict(),
              "matched_zero_dv_relay_topologies": int((pivot.dv == 0).sum()),
              "matched_total_dv_relays": int(pivot.dv.sum()),
              "matched_total_cv_relays": int(pivot.cv_het.sum())}
    import json
    (args.results / "summary.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    print(summary[(summary.demand_bps.isin([1e4, 1e6, 1e8])) &
                  (summary.site_cost_cv_units.isin([0, 20]))].to_string(index=False))


if __name__ == "__main__":
    main()
