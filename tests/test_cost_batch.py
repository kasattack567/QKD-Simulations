"""Compare accelerated provisioning with the original enumerating oracle."""
import importlib.util
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "Cost"), str(ROOT / "Networks")]
from cost_batch import BatchCostModel, edge_choices
from cost_common import CostModel, RateTable, provision_network


class BatchTests(unittest.TestCase):
    def setUp(self):
        # A deterministic exponential table exercises integer ceiling changes.
        self.table = RateTable.__new__(RateTable)
        self.table.protocol = "dv"
        self.table.L = np.arange(0.5, 301, 0.5)
        self.table.r_bps = 1e7 * np.exp(-self.table.L / 30)
        self.table.L_pos = self.table.L
        self.table.log_r = np.log10(self.table.r_bps)
        self.table.l_reach = self.table.L[-1]
        self.table.rmax_bps = self.table.r_bps.max()
        self.topo = {"name": "controlled", "edge_len_km": [0, 0.1, 12, 40, 299, 1500]}
        self.tables = {"dv": self.table, "cv_het": self.table}

    def test_original_enumeration_agrees(self):
        model = BatchCostModel(self.tables, "cv_het", topologies={"x": self.topo})
        for demand in [256, 1e4, 1e6, 1e7, 1e8]:
            for q in [0, 1e-8, .1, 1, 5, 20, 1000]:
                with self.subTest(demand=demand, q=q):
                    old = provision_network(self.topo, self.table, demand, q)
                    new = model.provision("x", "dv", demand, q)
                    self.assertEqual(new[:2], (old["systems"], old["relays"]))
                    self.assertAlmostEqual(new[2], old["cost"], places=7)

    def test_zero_site_analytic_break_even(self):
        # Identical curves must give parity regardless of topology and demand.
        model = BatchCostModel(self.tables, "cv_het", topologies={"x": self.topo})
        for demand in [1e4, 1e6, 1e8]:
            self.assertAlmostEqual(model.break_even("x", demand, 0), 1, delta=.001)

    def test_break_even_matches_original(self):
        args = (self.tables, "cv_het")
        old = CostModel(*args, topologies={"x": self.topo})
        new = BatchCostModel(*args, topologies={"x": self.topo})
        for site in [0, 1, 20]:
            self.assertEqual(old.break_even("x", 1e6, site), new.break_even("x", 1e6, site))

    def test_precise_cost_ratio_not_rounded(self):
        model = BatchCostModel(self.tables, "cv_het", topologies={"x": self.topo})
        for q in [1.0000001, 1.0000002]:
            result = model.provision("x", "dv", 1e6, q)
            self.assertAlmostEqual(result[2], result[0] + q * result[1])

    def test_dominance_and_invalid_inputs(self):
        choices = edge_choices(1500, self.table, 1e6, 256)
        self.assertTrue((np.diff(choices[:, 0]) < 0).all())
        self.assertTrue((np.diff(choices[:, 1]) > 0).all())
        for length, demand, floor in [(-1, 1, 1), (1, 0, 1), (1, 1, 0), (np.nan, 1, 1)]:
            with self.assertRaises(ValueError):
                edge_choices(length, self.table, demand, floor)


class AdapterTests(unittest.TestCase):
    def test_deployed_direct_conversion_uses_protocol_clock(self):
        spec = importlib.util.spec_from_file_location("suite", ROOT / "research/all-topologies/run.py")
        suite = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(suite)
        result = {"cases": [{"mode": "direct", "protocol": "cv_het", "result": {
            "avg_pair_rate_channel": .01, "avg_pair_rate_bps": 1e7}}]}
        suite.RUNNER = Mock()
        suite.RUNNER.run.return_value = result
        suite.RUNNER.net.clock_hz.return_value = 1e8
        self.assertEqual(suite.baseline_case("unused")["cases"][0]["result"]["avg_pair_rate_bps"], 1e6)

    def test_zero_budget_ratio_is_missing_not_infinity(self):
        import tempfile
        spec = importlib.util.spec_from_file_location("suite", ROOT / "research/all-topologies/run.py")
        suite = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(suite)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "samples.csv"
            path.write_text("dv_reach_km,cv_reach_km\n200,50\n210,60\n")
            rows = suite.uncertainty({"short": {"edge_len_km": [10]}}, path,
                                     {"uncertainty_regime": "matched",
                                      "uncertainty_quantiles": [.05, .5, .95]})
        self.assertEqual(rows[0]["zero_dv_budget_samples"], 2)
        self.assertEqual(rows[0]["cv_over_dv_relays_median"], "")


if __name__ == "__main__":
    unittest.main()
