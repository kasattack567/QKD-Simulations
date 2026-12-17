"""Independent coverage checks and original cost-enumeration oracle checks."""
import argparse
import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "Cost"), str(ROOT / "Networks"),
               str(ROOT / "Parameter_sensitivity")]
import uncertainty_analysis as ua
from cost_batch import BatchCostModel
from cost_common import RateTable, provision_network


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("results", type=Path)
    args = parser.parse_args()
    spec = importlib.util.spec_from_file_location("suite", Path(__file__).with_name("run.py"))
    suite = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(suite)
    topologies, _ = suite.load_topologies(sorted(args.data.glob("TOP_*.xlsx")))
    baseline = pd.read_csv(args.results / "baseline.csv")
    costs = pd.read_csv(args.results / "costs.csv")
    uncertainty = pd.read_csv(args.results / "uncertainty.csv")
    assert len(topologies) == 105
    assert len(baseline) == 840 and len(costs) == 16380 and len(uncertainty) == 105
    assert not baseline.duplicated(["topology", "regime", "protocol", "mode"]).any()
    assert not costs.duplicated(["topology", "regime", "demand_bps", "site_cost_cv_units"]).any()
    assert (baseline.groupby(["regime", "protocol", "mode"]).size() == 105).all()
    assert (costs.groupby(["regime", "demand_bps", "site_cost_cv_units"]).size() == 105).all()
    assert np.isfinite(baseline.avg_pair_rate_bps).all()
    assert baseline.pair_coverage.between(0, 1).all()
    assert (baseline.avg_pair_rate_bps >= 0).all()
    assert set(costs.crossing_status) == {"interior"}
    zero_site = costs[costs.site_cost_cv_units == 0]
    analytic = zero_site.cv_systems_at_R1 / zero_site.dv_systems_at_R1
    assert np.allclose(zero_site.break_even_dv_over_cv, analytic, rtol=.001, atol=.001)
    # Identical DV clocks must yield identical DV results across regimes.
    dv = baseline[baseline.protocol == "dv"].pivot(
        index=["topology", "mode"], columns="regime", values="avg_pair_rate_bps")
    assert (dv.matched == dv.deployed).all()
    table_frame = pd.read_csv(args.results / "rate_tables.csv")
    tables = {}
    for (proto, hz), values in table_frame.groupby(["protocol", "clock_hz"]):
        table = RateTable.__new__(RateTable)
        table.protocol, table.clock_hz = proto, hz
        table.L = values.length_km.to_numpy()
        table.r_bps = values.rate_bps.to_numpy()
        positive = table.r_bps > 0
        table.L_pos = table.L[positive]
        table.log_r = np.log10(table.r_bps[positive])
        table.l_reach = table.L_pos.max()
        table.rmax_bps = table.r_bps.max()
        tables[proto, hz] = table
    checks, old_seconds, new_seconds = 0, 0.0, 0.0
    max_cost_difference = 0.0
    # All 105 networks, both clocks, both protocols, demand/site extremes.
    for hz in [1e9, 1e8]:
        current = {"dv": tables["dv", 1e9], "cv_het": tables["cv_het", hz]}
        for name, topo in topologies.items():
            model = BatchCostModel(current, "cv_het", topologies={name: topo})
            for proto, table in current.items():
                for demand in [1e4, 1e8]:
                    for q in [0, 5, 20]:
                        start = time.perf_counter()
                        old = provision_network(topo, table, demand, q)
                        old_seconds += time.perf_counter() - start
                        start = time.perf_counter()
                        new = model.provision(name, proto, demand, q)
                        new_seconds += time.perf_counter() - start
                        assert new[:2] == (old["systems"], old["relays"]), (name, proto, demand, q)
                        difference = abs(new[2] - old["cost"])
                        max_cost_difference = max(max_cost_difference, difference)
                        assert np.isclose(new[2], old["cost"], rtol=1e-12, atol=1e-8)
                        checks += 1
    samples = np.genfromtxt(ROOT / "Parameter_sensitivity/uncertainty/uncertainty_samples.csv",
                           delimiter=",", names=True)
    names, design = ua.build_design(1024, 20260805)
    assert all(np.allclose(samples[n], design[n], rtol=1e-9, atol=1e-12) for n in names)
    sample_checks = []
    for index in [0, 511, 1023]:
        computed = ua.evaluate({n: float(samples[n][index]) for n in names}, floor_bps=256)
        assert all(np.isclose(computed[n], samples[n][index], rtol=1e-9) for n in ua.OUTPUTS)
        sample_checks.append({"row_zero_based": index, "computed": computed,
                              "saved": {n: float(samples[n][index]) for n in ua.OUTPUTS}})
    result = {"baseline_cases": len(baseline), "cost_cases": len(costs),
              "uncertainty_topologies": len(uncertainty), "oracle_cases": checks,
              "max_absolute_cost_difference": max_cost_difference,
              "oracle_seconds": old_seconds, "batch_seconds_including_preparation": new_seconds,
              "timing_scope": "single interleaved observation; not a controlled speedup estimate",
              "zero_site_analytic_check": "pass", "same_clock_dv_check": "pass",
              "legacy_design": {"n": 1024, "seed": 20260805, "all_parameters_match": True},
              "legacy_spot_checks_original_solver_256bps": sample_checks}
    (args.results / "validation.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "legacy_spot_checks_original_solver_256bps"}, indent=2))


if __name__ == "__main__":
    main()
