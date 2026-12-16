import importlib.util
from pathlib import Path
import tempfile
import unittest

import openpyxl


spec = importlib.util.spec_from_file_location(
    "audit_topologies", Path(__file__).resolve().parents[1] / "Networks" / "audit_topologies.py"
)
audit_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit_module)


class AuditTests(unittest.TestCase):
    def make_book(self, directory, nodes, edges):
        path = Path(directory) / "TOP_test.xlsx"
        wb = openpyxl.Workbook()
        ns = wb.active
        ns.title = "Nodes_test"
        ns.append(["Node_ID", "Latitude", "Longitude"])
        for row in nodes:
            ns.append(row)
        es = wb.create_sheet("Edges_test")
        es.append(["Edge_ID", "Source", "Destination", "Computed Length (km)"])
        for row in edges:
            es.append(row)
        wb.save(path)
        return path

    def test_valid_and_short_edge(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.make_book(tmp, [(1, 0, 0), (2, 0, 1)], [(1, 1, 2, 100)])
            report = audit_module.audit(path)
            self.assertEqual(report["errors"], [])
            self.assertEqual(len(report["warnings"]), 1)
            self.assertEqual((report["nodes"], report["edges"]), (2, 1))

    def test_unknown_endpoint_missing_length_and_duplicate_node(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.make_book(tmp, [(1, 0, 0), (1, 1, 1), (2, 0, 1)],
                                  [(1, 1, 3, 200), (2, 1, 2, None)])
            errors = audit_module.audit(path)["errors"]
            self.assertEqual(len(errors), 3)
            self.assertTrue(any("unknown endpoint" in error for error in errors))
            self.assertTrue(any("duplicate ID" in error for error in errors))
            self.assertTrue(any("invalid length" in error for error in errors))

    def test_unreadable_workbook(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "TOP_bad.xlsx"
            path.write_bytes(b"not a workbook")
            self.assertTrue(audit_module.audit(path)["errors"])


if __name__ == "__main__":
    unittest.main()
