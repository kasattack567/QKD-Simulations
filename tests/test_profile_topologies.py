import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest.mock import patch


class ProfileTests(unittest.TestCase):
    def test_profile_records_four_cold_cases(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.xlsx"
            path.write_bytes(b"fixture")
            out = Path(tmp) / "profile.json"
            net = types.ModuleType("net_common")
            net._RATE_CACHE = {"old": 1}
            net._SPAN_CACHE = {"old": 1}
            net.REACHABLE_BPS = 256
            net.clock_hz = lambda protocol: 1e9
            loader = types.ModuleType("topo_loader")
            loader.TOPOLOGY_FILES = {"test": "test.xlsx"}
            loader.DATA_DIR = tmp
            loader.load_topology = lambda name, directory: {"name": name}
            direct = types.ModuleType("topo_direct")
            relay = types.ModuleType("topo_realscale_relays")
            def check_cold(*args, **kwargs):
                self.assertEqual(net._RATE_CACHE, {})
                self.assertEqual(net._SPAN_CACHE, {})
                net._RATE_CACHE["used"] = True
                net._SPAN_CACHE["used"] = True
                return {"value": 1}
            direct.analyse = check_cold
            relay.analyse = check_cold
            modules = {"net_common": net, "topo_loader": loader,
                       "topo_direct": direct, "topo_realscale_relays": relay}
            file = Path(__file__).resolve().parents[1] / "Networks" / "profile_topologies.py"
            with patch.dict(sys.modules, modules), patch.object(sys, "argv", [str(file), "--output", str(out)]):
                spec = importlib.util.spec_from_file_location("profile_topologies", file)
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                module.main()
            report = json.loads(out.read_text())
            self.assertEqual(len(report["cases"]), 4)
            self.assertEqual({case["mode"] for case in report["cases"]}, {"direct", "relay"})
            self.assertTrue(all(case["result"] == {"value": 1} for case in report["cases"]))


if __name__ == "__main__":
    unittest.main()
