"""Original cost-vs-price and distance-rate-product panels, all 105 networks."""
import argparse
import importlib.util
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "Cost"), str(ROOT / "Networks")]
from cost_batch import BatchCostModel
from cost_common import RateTable


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("results", type=Path)
    args = parser.parse_args()
    config_path = Path(__file__).with_name("curve_config.json")
    config = json.loads(config_path.read_text())
    spec = importlib.util.spec_from_file_location("suite", Path(__file__).with_name("run.py"))
    suite = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(suite)
    topologies, _ = suite.load_topologies(sorted(args.data.glob("TOP_*.xlsx")))
    frame = pd.read_csv(args.results / "rate_tables.csv")
    tables = {}
    for (proto, hz), values in frame.groupby(["protocol", "clock_hz"]):
        table = RateTable.__new__(RateTable)
        table.protocol, table.clock_hz = proto, hz
        table.L, table.r_bps = values.length_km.to_numpy(), values.rate_bps.to_numpy()
        positive = table.r_bps > 0
        table.L_pos, table.log_r = table.L[positive], np.log10(table.r_bps[positive])
        table.l_reach, table.rmax_bps = table.L_pos.max(), table.r_bps.max()
        tables[proto, hz] = table
    rows = []
    for regime, hz in [("matched", 1e9), ("deployed", 1e8)]:
        current = {"dv": tables["dv", 1e9], "cv_het": tables["cv_het", hz]}
        for name, topo in topologies.items():
            model = BatchCostModel(current, "cv_het", topologies={name: topo})
            for price in np.logspace(*config["price_log10"]):
                demand, site = config["demand_bps"], config["site_cost_cv_units"]
                dv = model.provision(name, "dv", demand, site / price)
                cv = model.provision(name, "cv_het", demand, site)
                rows.append({"topology": name, "regime": regime, "dv_over_cv_price": price,
                             "demand_bps": demand, "site_cost_cv_units": site,
                             "dv_systems": dv[0], "dv_relays": dv[1],
                             "cv_systems": cv[0], "cv_relays": cv[1],
                             "fractional_cost_difference": (price * dv[2] - cv[2]) / cv[2]})
    curves = pd.DataFrame(rows)
    assert len(curves) == 105 * 2 * config["price_log10"][2]
    curves.to_csv(args.results / "cost_curves.csv", index=False)
    plt.rcParams.update({"font.size": 9, "svg.fonttype": "none"})
    fig, axes = plt.subplots(1, 2, figsize=(8.3, 3.6))
    for regime, color in [("matched", "tab:blue"), ("deployed", "tab:orange")]:
        group = curves[curves.regime == regime].groupby("dv_over_cv_price").fractional_cost_difference
        axes[0].fill_between(group.median().index, group.min(), group.max(), color=color, alpha=.12)
        axes[0].plot(group.median().index, group.median(), color=color, label=regime)
    axes[0].axhline(0, color="black", ls=":", lw=.8)
    axes[0].set(xscale="log", xlabel="DV/CV system price", ylabel="(DV cost − CV cost)/CV cost",
                title="10 Mbit/s per edge; site price 5")
    axes[0].legend()
    for (proto, hz), table in tables.items():
        x, y, _, _ = table.distance_rate_product()
        axes[1].plot(x, y, label=f"{proto}, {hz / 1e9:g} GHz")
    axes[1].set(xlabel="Hop length (km)", ylabel="Distance × rate (bit km/s)",
                title="Shared cost-table diagnostic")
    axes[1].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(args.results / "cost_curves.svg")
    (args.results / "curves_metadata.json").write_text(json.dumps({
        "rows": len(curves), "config": config, "source_sha256": suite.digest(Path(__file__)),
        "rate_tables_sha256": suite.digest(args.results / "rate_tables.csv"),
        "config_sha256": suite.digest(config_path)}, indent=2) + "\n")
    print(f"Cost curves: {len(curves)} rows")


if __name__ == "__main__":
    main()
