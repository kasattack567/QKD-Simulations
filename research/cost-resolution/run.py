"""Cost-grid sensitivity using the pinned all-105 experiment without copying it."""
import argparse
import copy
import hashlib
import importlib.util
import json
import shutil
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("comparison", type=Path)
    parser.add_argument("data", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--engine-dir", required=True, type=Path)
    parser.add_argument("--runner", required=True, type=Path)
    parser.add_argument("--existing-quarter", type=Path, help="Explicit input from the completed first calculation; hashed in metadata")
    args = parser.parse_args()
    config_path = Path(__file__).with_name("config.json")
    config = json.loads(config_path.read_text())
    previous = args.comparison / "research/all-topologies"
    spec = importlib.util.spec_from_file_location("suite", previous / "run.py")
    suite = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(suite)
    original = json.loads((previous / "config.json").read_text())
    suite.setup(str(args.engine_dir.resolve()), str(args.runner.resolve()),
                original["regimes"]["matched"], original)
    import sens_common
    from cost_common import RateTable, provision_edge
    topologies, inventory = suite.load_topologies(sorted(args.data.glob("TOP_*.xlsx")))
    if len(topologies) != 105:
        raise ValueError("Expected all 105 topologies")
    args.output.mkdir(parents=True, exist_ok=False)
    started = time.perf_counter()
    baseline = pd.read_csv(previous / "results/costs.csv")
    summaries, differences = [], []
    keys = ["topology", "regime", "demand_index", "site_cost_cv_units"]
    demand_grid = np.logspace(*original["demand_log10_bps"][:2], int(original["demand_log10_bps"][2]))

    def label_demands(frame):
        indices = np.abs(frame.demand_bps.to_numpy()[:, None] - demand_grid).argmin(axis=1)
        if not np.allclose(frame.demand_bps, demand_grid[indices], rtol=1e-12, atol=0):
            raise ValueError("Demand is not in configured grid")
        frame["demand_index"] = indices

    label_demands(baseline)
    for step in config["steps_km"]:
        changed = copy.deepcopy(original)
        changed["rate_table_km"]["step"] = step
        folder = args.output / f"step_{step}"
        folder.mkdir()
        if step == 0.25 and args.existing_quarter is not None:
            for name in ["costs.csv", "rate_tables.csv"]:
                shutil.copyfile(args.existing_quarter / name, folder / name)
            frame = pd.read_csv(folder / "costs.csv")
        else:
            rows = suite.costs(topologies, changed, folder)
            suite.write_csv(folder / "costs.csv", rows)
            frame = pd.DataFrame(rows)
        label_demands(frame)
        paired = baseline.merge(frame, on=keys, suffixes=("_old", "_new"), validate="one_to_one")
        paired["demand_bps"] = paired["demand_bps_old"]
        if len(paired) != 16380:
            raise ValueError("Incomplete cost comparison")
        relative = (paired.break_even_dv_over_cv_new / paired.break_even_dv_over_cv_old - 1).abs()
        old = np.sign(np.where(paired.fractional_cost_difference_at_R1_old.abs() < 1e-12,
                               0, paired.fractional_cost_difference_at_R1_old))
        new = np.sign(np.where(paired.fractional_cost_difference_at_R1_new.abs() < 1e-12,
                               0, paired.fractional_cost_difference_at_R1_new))
        resources = ["dv_systems_at_R1", "dv_relays_at_R1", "cv_systems_at_R1", "cv_relays_at_R1"]
        changed_resources = np.column_stack([paired[f"{k}_old"] != paired[f"{k}_new"] for k in resources]).any(axis=1)
        summaries.append({"step_km": step, "cases": len(paired),
                          "changed_resource_cases": int(changed_resources.sum()),
                          "equal_price_class_changes": int((old != new).sum()),
                          "max_relative_break_even_change": float(relative.max()),
                          "p95_relative_break_even_change": float(relative.quantile(.95))})
        paired["step_km"] = step
        paired["relative_break_even_change"] = relative
        paired["equal_price_class_changed"] = old != new
        differences.append(paired.loc[changed_resources | (old != new) | (relative > 0)])
    pd.DataFrame(summaries).to_csv(args.output / "summary.csv", index=False)
    all_diff = pd.concat(differences, ignore_index=True)
    all_diff.to_csv(args.output / "differences.csv", index=False)
    # Deterministic diagnostic sample of changed provisioning decisions, not a
    # population accuracy claim. Exact engine rates check selected hop capacity.
    finest = min(config["steps_km"])
    fine = pd.read_csv(args.output / f"step_{finest}" / "rate_tables.csv")
    coarse = pd.read_csv(previous / "results/rate_tables.csv")
    tables = {}
    for label, source in [("coarse", coarse), ("fine", fine)]:
        for (proto, hz), frame in source.groupby(["protocol", "clock_hz"]):
            table = RateTable.__new__(RateTable)
            table.protocol, table.clock_hz = proto, hz
            table.L, table.r_bps = frame.length_km.to_numpy(), frame.rate_bps.to_numpy()
            ok = table.r_bps > 0
            table.L_pos, table.log_r = table.L[ok], np.log10(table.r_bps[ok])
            table.l_reach, table.rmax_bps = table.L_pos.max(), table.r_bps.max()
            tables[label, proto, hz] = table
    selected = all_diff[all_diff.step_km == finest].sort_values(
        ["relative_break_even_change", *keys], ascending=[False, True, True, True, True])
    checks, seen = [], set()
    for row in selected.itertuples():
        clocks = original["regimes"][row.regime]
        for proto, hz in [("dv", clocks["dv_hz"]), ("cv_het", clocks["cv_hz"])]:
            for length in topologies[row.topology]["edge_len_km"]:
                provisions = [provision_edge(length, tables[label, proto, hz], row.demand_bps,
                                              row.site_cost_cv_units, 256) for label in ["coarse", "fine"]]
                if provisions[0]["n_hops"] == provisions[1]["n_hops"] and provisions[0]["m_per_hop"] == provisions[1]["m_per_hop"]:
                    continue
                key = (proto, hz, length, row.demand_bps, row.site_cost_cv_units)
                if key in seen:
                    continue
                seen.add(key)
                for label, provision in zip(["coarse", "fine"], provisions):
                    hop = provision["hop_km"]
                    exact = (sens_common.dv_rate(hop) if proto == "dv" else
                             sens_common.cv_rate(hop, detection="heterodyne")) * hz
                    interpolated = tables[label, proto, hz](hop)
                    checks.append({"topology": row.topology, "protocol": proto, "clock_hz": hz,
                                   "table": label, "length_km": length, "hop_km": hop,
                                   "demand_bps": row.demand_bps, "m_per_hop": provision["m_per_hop"],
                                   "table_rate_bps": interpolated, "exact_rate_bps": exact,
                                   "exact_capacity_margin_bps": provision["m_per_hop"] * exact - row.demand_bps})
                if len(seen) >= config["exact_hop_checks"]:
                    break
            if len(seen) >= config["exact_hop_checks"]:
                break
        if len(seen) >= config["exact_hop_checks"]:
            break
    pd.DataFrame(checks).to_csv(args.output / "exact_hops.csv", index=False)
    files = [Path(__file__), config_path, previous / "run.py", previous / "config.json",
             previous / "results/costs.csv", args.comparison / "Cost/cost_common.py",
             args.comparison / "Cost/cost_batch.py", *args.engine_dir.glob("*.py")]
    if args.existing_quarter is not None:
        files.extend(args.existing_quarter / name for name in ["costs.csv", "rate_tables.csv"])
    metadata = {"config": config, "reused_quarter": str(args.existing_quarter), "command": sys.argv, "seconds": time.perf_counter() - started,
                "source_sha256": {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
                "workbooks": inventory, "status": "complete"}
    (args.output / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n")
    print(json.dumps(summaries, indent=2), flush=True)


if __name__ == "__main__":
    main()
