"""Contracts for fixed-domain searches and discontinuous network decisions."""

import copy
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
from analyse_optimisation_review import read_results
from optimisation import (
    AXES,
    Search,
    paired_search,
    refined_config,
    search_key,
    validate_audit,
)
from run_optimisation_review import network_rows, reach_geometry
from run_workflow import candidates, optimise

DIRECTORY = Path(__file__).resolve().parent


class OptimisationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = json.loads((DIRECTORY / "workflow_config.json").read_text())
        cls.audit = json.loads((DIRECTORY / "optimisation_config.json").read_text())

    def test_adjacent_hop_distances_survive_csv_round_trip(self):
        # Reproduced: the default pandas parser merges these actual run values.
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "hops.csv"
            path.write_text("distance_km\n142.85999999999999\n142.86\n")
            data = read_results(path)
            self.assertEqual(data.distance_km.nunique(), 2)
            self.assertEqual(
                list(data.distance_km), [float("142.85999999999999"), 142.86]
            )

    def test_invalid_audit_settings_rejected(self):
        validate_audit(self.audit)
        for section, key, value in (
            ("solver", "method", "unknown"),
            ("tolerances", "reach_km", 0),
        ):
            audit = copy.deepcopy(self.audit)
            audit[section][key] = value
            with self.assertRaises(ValueError):
                validate_audit(audit)

    def test_reach_geometry_distinguishes_bracket_and_budget(self):
        rows = reach_geometry(
            [{"name": "test", "edge_len_km": [10.005, 30.0]}],
            [
                {
                    "method": "tight",
                    "protocol": "BB84",
                    "N": 100,
                    "reach_lower_km": 10.001,
                    "reach_upper_km": 10.002,
                }
            ],
            0.01,
        )
        self.assertEqual(rows[0]["bisection_relay_ambiguous_edges"], 0)
        self.assertEqual(rows[0]["budget_relay_sensitive_edges"], 2)
        self.assertEqual(rows[0]["budget_direct_sensitive_edges"], 1)

    def test_nested_grids_preserve_domain_and_physics(self):
        for protocol, expected in (("BB84", (36, 225, 2025)), ("GG02", (48, 155, 549))):
            previous = self.config
            for level, count in enumerate(expected):
                cfg = refined_config(self.config, protocol, level)
                self.assertEqual(len(list(candidates(protocol, cfg))), count)
                key = search_key(protocol)
                for axis in AXES[protocol]:
                    self.assertTrue(set(previous[key][axis]) <= set(cfg[key][axis]))
                    self.assertEqual(
                        (min(cfg[key][axis]), max(cfg[key][axis])),
                        (min(self.config[key][axis]), max(self.config[key][axis])),
                    )
                self.assertEqual(cfg["physical"], self.config["physical"])
                self.assertEqual(cfg["security"], self.config["security"])
                previous = cfg

    def test_round_trip_and_invalid_domains(self):
        for protocol in AXES:
            search = Search(protocol, 10**10, 25, 1e-10, self.config)
            for settings in candidates(protocol, self.config):
                x = search.encode(settings)
                np.testing.assert_allclose(
                    search.encode(search.decode(x)), x, atol=1e-14
                )
            with self.assertRaises(ValueError):
                search.objective(np.full(len(AXES[protocol]), 1.1))
        with self.assertRaises(ValueError):
            Search("unknown", 10**10, 25, 1e-10, self.config)
        with self.assertRaises(ValueError):
            Search(
                "BB84",
                10**10,
                25,
                1e-10,
                self.config,
                [[0.1, 0.2], [0.1, 0.2], [0.7, 0.9], [0.6, 0.8]],
            )

    def test_incumbent_repeatability_and_zero_cases(self):
        for protocol in AXES:
            for distance in (25.0, 250.0):
                base, _ = optimise(protocol, 10**10, distance, 1e-10, self.config)
                first = paired_search(
                    protocol, 10**10, distance, 1e-10, self.config, self.audit
                )
                second = paired_search(
                    protocol, 10**10, distance, 1e-10, self.config, self.audit
                )
                self.assertEqual(first, second)
                self.assertGreaterEqual(first[0].result.key_bits, base.key_bits)
                self.assertGreaterEqual(
                    first[1].result.key_bits, first[0].result.key_bits
                )
                for selection in first:
                    self.assertTrue(selection.solver_success, selection.solver_message)
                if distance == 250:
                    self.assertEqual(first[1].result.key_bits, 0)

    def test_solver_exhaustion_is_exposed_not_reported_as_zero_or_success(self):
        search = Search("BB84", 10**10, 25, 1e-10, self.config)
        result = search.solve({"maxfev": 1})
        self.assertFalse(result.solver_success)
        self.assertGreater(result.result.key_bits, 0)
        self.assertIn("function evaluations", result.solver_message)

    def test_relay_geometry_recomputed_at_each_reach_and_zeros_preserved(self):
        cfg = {
            "network_study": {
                "duration_seconds": 10,
                "floor_bps": 256,
                "clock_regimes": {"test": {"BB84": 1}},
            }
        }
        topo = {
            "name": "synthetic",
            "node_ids": [0, 1, 2],
            "edges": [(0, 1), (1, 2)],
            "edge_len_km": [10.0, 20.0],
        }
        reaches = {("standard", "BB84", 10): 9.99, ("tight", "BB84", 10): 10.01}
        exact = {
            ("standard", "BB84", 10, 5.0): 400.0,
            ("standard", "BB84", 10, 20 / 3): 300.0,
            ("tight", "BB84", 10, 10.0): 260.0,
        }
        rows = network_rows([topo], cfg, reaches, exact, 1e-12, 100)
        lookup = {(r["method"], r["mode"]): r for r in rows}
        self.assertEqual(lookup[("standard", "direct")]["pair_coverage"], 0)
        self.assertEqual(lookup[("tight", "direct")]["pair_coverage"], 1 / 3)
        self.assertEqual(
            lookup[("standard", "reach_relays")]["physical_hop_systems"], 5
        )
        self.assertEqual(lookup[("tight", "reach_relays")]["physical_hop_systems"], 3)
        self.assertEqual(lookup[("tight", "reach_relays")]["pair_coverage"], 1)
        self.assertAlmostEqual(
            lookup[("tight", "direct")]["mean_pair_bps_including_zero"], 260 / 3
        )


if __name__ == "__main__":
    unittest.main()
