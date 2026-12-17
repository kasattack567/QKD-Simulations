"""Validate full grid coverage and retain compact sensitivity evidence."""
import argparse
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
    parser.add_argument("comparison", type=Path)
    parser.add_argument("run", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    baseline = pd.read_csv(args.comparison / "research/all-topologies/results/costs.csv")
    keys = ["topology", "regime", "demand_bps", "site_cost_cv_units"]
    frames = {0.5: baseline}
    for step in [.25, .125]:
        frames[step] = pd.read_csv(args.run / f"step_{step}" / "costs.csv")
    validations, scenario_rows = [], []
    for step, frame in frames.items():
        assert len(frame) == 16380
        assert not frame.duplicated(keys).any()
        assert (frame.groupby(keys[1:]).size() == 105).all()
        assert frame.topology.nunique() == 105
        assert set(frame.crossing_status) == {"interior"}
        zero = frame[frame.site_cost_cv_units == 0]
        assert np.allclose(zero.break_even_dv_over_cv,
                           zero.cv_systems_at_R1 / zero.dv_systems_at_R1, rtol=.001, atol=.001)
        paired = baseline.merge(frame, on=keys, suffixes=("_baseline", "_grid"), validate="one_to_one")
        assert len(paired) == 16380
        def winner(values):
            return np.sign(np.where(np.abs(values) <= 1e-12, 0, values))
        flips = winner(paired.fractional_cost_difference_at_R1_baseline) != winner(paired.fractional_cost_difference_at_R1_grid)
        delta = np.abs(paired.break_even_dv_over_cv_grid / paired.break_even_dv_over_cv_baseline - 1)
        validations.append({"step_km": step, "cases": len(frame),
                            "class_changes_vs_baseline": int(flips.sum()),
                            "max_relative_break_even_change": float(delta.max())})
        for (regime, demand, site), group in frame.groupby(keys[1:]):
            signs = winner(group.fractional_cost_difference_at_R1)
            scenario_rows.append({"step_km": step, "regime": regime, "demand_bps": demand,
                                  "site_cost_cv_units": site, "dv_cheaper": int((signs < 0).sum()),
                                  "cv_cheaper": int((signs > 0).sum()), "ties": int((signs == 0).sum()),
                                  "median_break_even": group.break_even_dv_over_cv.median()})
    paired = frames[.25].merge(frames[.125], on=keys, suffixes=("_quarter", "_eighth"))
    assert len(paired) == 16380
    finer_delta = np.abs(paired.break_even_dv_over_cv_eighth / paired.break_even_dv_over_cv_quarter - 1)
    exact = pd.read_csv(args.run / "exact_hops.csv")
    assert len(exact) % 2 == 0 and np.isfinite(exact.exact_rate_bps).all()
    diagnostics = []
    for table, group in exact.groupby("table"):
        relative = group.exact_capacity_margin_bps / group.demand_bps
        diagnostics.append({"table": table, "checks": len(group),
                            "capacity_shortfalls_beyond_1e_minus8_relative": int((relative < -1e-8).sum()),
                            "worst_relative_capacity_margin": float(relative.min()),
                            "max_relative_rate_interpolation_error": float(np.abs(
                                group.table_rate_bps / group.exact_rate_bps - 1).max())})
    record = {"coverage": validations, "quarter_to_eighth_max_relative_break_even_change": float(finer_delta.max()),
              "quarter_to_eighth_p95_relative_break_even_change": float(finer_delta.quantile(.95)),
              "exact_hop_diagnostics": diagnostics,
              "scope": "targeted changed decisions, not a random error-rate survey"}
    for name in ["summary.csv", "differences.csv", "exact_hops.csv", "metadata.json"]:
        shutil.copyfile(args.run / name, args.output / name)
    pd.DataFrame(scenario_rows).to_csv(args.output / "scenario_summary.csv", index=False)
    (args.output / "validation.json").write_text(json.dumps(record, indent=2) + "\n")
    plt.rcParams.update({"font.size": 9, "svg.fonttype": "none"})
    fig, ax = plt.subplots(figsize=(7, 3.4))
    for label, group in exact.groupby("table", sort=False):
        ax.plot(np.arange(len(group)), 100 * group.exact_capacity_margin_bps / group.demand_bps,
                ".", label=label)
    ax.axhline(0, color="black", lw=.8)
    ax.set(xlabel="Targeted changed edge case (deterministic selection)",
           ylabel="Direct-engine capacity margin (%)", yscale="symlog",
           title="Selected provisioning decisions: negative margin misses demand")
    ax.legend()
    fig.tight_layout()
    path = args.output / "exact_capacity.svg"
    fig.savefig(path)
    path.write_text("\n".join(line.rstrip() for line in path.read_text().splitlines()) + "\n")
    print(json.dumps(record, indent=2))


if __name__ == "__main__":
    main()
