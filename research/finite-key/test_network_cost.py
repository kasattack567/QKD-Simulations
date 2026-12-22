"""Independent exhaustive/resource checks for the finite-key cost experiment."""

import json
import math
import unittest
from pathlib import Path

import numpy as np
from analyse_network_cost import NetworkBill
from audit_networks import forest_bottlenecks
from network_cost import (
    DesignPolicy,
    bill,
    break_even,
    choose,
    enumerate_edge,
    frontier,
    parallel_count,
)
from run_workflow import widest_path_rates


class CostTests(unittest.TestCase):
    def test_decimal_price_tie_preserves_lowest_hop_and_resource_bill(self):
        # 14*0.1 versus 4*0.1+1 is a mathematical tie, despite binary64 rounding.
        options = np.array([[1, 14, 14, 0, 100], [2, 2, 4, 1, 700]])
        result = NetworkBill([options], [10]).resources(0.1, 1)
        self.assertEqual(result["systems"], 14)
        self.assertEqual(result["inserted_sites"], 0)
        self.assertEqual(result["cost"], 1.4)

    def test_parallel_thresholds_and_capacity(self):
        self.assertEqual(parallel_count(100.0, 50.0), 2)
        self.assertEqual(parallel_count(np.nextafter(100.0, math.inf), 50.0), 3)
        for demand in (256, 1e4, 1e8):
            for rate in (256.0, 12345.6789, 1e8):
                m = parallel_count(demand, rate)
                self.assertGreaterEqual(m * rate, demand)
                self.assertLess((m - 1) * rate, demand)
        for bad in (0, -1, math.nan):
            with self.assertRaises(ValueError):
                parallel_count(10, bad)

    def test_pareto_matches_full_enumeration(self):
        rng = np.random.default_rng(20261222)
        for _ in range(40):
            hops = np.arange(1, 50)
            rates = rng.uniform(1, 1e5, len(hops))
            demand = 1e5
            for cap in (0, 8):
                f = frontier(hops, rates, demand, 256, cap)
                full = []
                for n, r in zip(hops, rates, strict=True):
                    m = parallel_count(demand, r)
                    if r >= 256 and (not cap or m <= cap):
                        full.append([n, m, n * m, n - 1, r])
                for price in (0.1, 1, 10):
                    for site in (0, 1, 20):
                        expected = min(
                            full, key=lambda x: (price * x[2] + site * x[3], x[0])
                        )
                        np.testing.assert_array_equal(choose(f, price, site), expected)

    def test_incumbent_bound_even_for_nonmonotone_rates(self):
        class Policy:
            distances = np.array([0.0, 10.0])

            def rate(self, d):
                return 10 / (1 + d) + 0.2 * (1 + math.sin(5 * d))

        p = Policy()
        hops, rates = enumerate_edge(20.0, [p], 12.0, 0.1, 8, [1, 2, 5, 10])
        f = frontier(hops, rates[0], 12, 0.1)
        extended = np.arange(2, len(hops) * 10 + 20)
        g = frontier(extended, np.array([p.rate(20 / n) for n in extended]), 12, 0.1)
        for price in (0.1, 1, 10):
            for site in (0, 1, 20):
                np.testing.assert_array_equal(
                    choose(f, price, site), choose(g, price, site)
                )

    def test_bill_counts_hardware_sites_fibres_and_parallel_blocks(self):
        f = np.array([[3.0, 2.0, 6.0, 2.0, 256.0]])
        b = bill([f], 3, 20, [30.0], 1e-15, 5)
        self.assertEqual((b["systems"], b["inserted_sites"], b["cost"]), (6, 2, 58))
        self.assertEqual(b["quantum_fibre_km"], 60)
        self.assertEqual(b["minimum_nominal_capacity_bps"], 512)
        self.assertAlmostEqual(b["model_failure_union"], 6e-15)
        self.assertFalse(b["within_block_reserve"])

    def test_break_even_zero_site_ratio_and_tie(self):
        dv = [np.array([[1, 4, 4, 0, 100], [2, 1, 2, 1, 400]])]
        lo, hi, status = break_even(dv, 6, 0, [0.01, 100], 1e-7)
        self.assertEqual(status, "bracketed")
        self.assertLessEqual(lo, 3)
        self.assertGreaterEqual(hi, 3)
        self.assertEqual(choose(dv[0], 1, 2)[0], 1)
        with self.assertRaises(ValueError):
            choose(dv[0], 0, 0)

    def test_forest_paths_keep_isolates_parallel_edges_and_floor_equality(self):
        edges = [(0, 1), (0, 1), (1, 2), (0, 2), (3, 3)]
        rates = [100, 300, 256, 200, 999]
        result = forest_bottlenecks(4, edges, rates, 256)
        expected = np.array(
            [[0, 300, 256, 0], [300, 0, 256, 0], [256, 256, 0, 0], [0, 0, 0, 0]]
        )
        np.testing.assert_array_equal(result, expected)
        np.testing.assert_array_equal(
            result, widest_path_rates(4, edges, rates, floor=256)
        )
        self.assertEqual(np.mean(result[np.triu_indices(4, 1)] > 0), 0.5)

    def test_settings_interpolation_evaluates_actual_block_not_rate_table(self):
        config = json.loads(
            (Path(__file__).parent / "workflow_config.json").read_text()
        )
        p = DesignPolicy(
            "BB84",
            10**10,
            1e9,
            1e-15,
            config,
            np.array([0.0, 100.0]),
            np.array([[0.4] * 4, [0.6] * 4]),
        )
        r = p.model(p.emitted, 12.3, config["physical"], p.settings(12.3), p.epsilon)
        self.assertEqual(p.rate(12.3), r.expected_bits_per_use * 1e9)
        linear = 0.877 * p.rate(0) + 0.123 * p.rate(100)
        self.assertGreater(abs(p.rate(12.3) - linear), 1000)
        with self.assertRaises(ValueError):
            p.rate(101)


if __name__ == "__main__":
    unittest.main()
