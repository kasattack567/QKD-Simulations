"""Resume correctness without spending QKD solver time in unit tests."""

import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Parameter_sensitivity"))
import uncertainty_analysis as ua
import uncertainty_provenance as provenance


class ResumeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.contexts = contextlib.ExitStack()
        self.addCleanup(self.contexts.close)
        self.path = Path(self.tmp.name) / "samples.csv"
        self.engine = self.contexts.enter_context(patch.object(
            ua, "evaluate", side_effect=lambda p, **kw: {
                k: p["alpha"] * (i + 1) for i, k in enumerate(ua.OUTPUTS)
            }))
        self.contexts.enter_context(contextlib.redirect_stdout(io.StringIO()))

    def sample(self, target=1, size=4, seed=10, floor=256):
        ua.sample(str(self.path), target, size, seed, floor)

    def assert_preserved(self, operation):
        before = self.path.read_bytes()
        metadata = provenance.manifest_path(str(self.path)).read_bytes()
        self.engine.reset_mock()
        with self.assertRaises(ValueError):
            operation()
        self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual(provenance.manifest_path(str(self.path)).read_bytes(), metadata)
        self.engine.assert_not_called()

    def test_resumed_and_uninterrupted_bytes_match(self):
        self.sample()
        self.sample(target=4)
        resumed = self.path.read_bytes()
        other = Path(self.tmp.name) / "full.csv"
        ua.sample(str(other), 4, 4, 10, 256)
        self.assertEqual(resumed, other.read_bytes())
        self.assertEqual(ua.validate_run(str(self.path), 256), 4)

    def test_package_import(self):
        subprocess.run(
            [sys.executable, "-B", "-c", "import Parameter_sensitivity.uncertainty_analysis"],
            cwd=Path(__file__).resolve().parents[1], check=True, capture_output=True,
        )

    def test_changed_design_or_floor_refused_even_for_completed_target(self):
        self.sample()
        for change in ({"seed": 11}, {"size": 8}, {"floor": 1000}):
            with self.subTest(change=change):
                self.assert_preserved(lambda change=change: self.sample(**change))

    def test_changed_prior_refused(self):
        self.sample()
        with patch.dict(ua.PRIORS, {"alpha": (0.18, 0.23, "lin", "both")}):
            self.assert_preserved(self.sample)

    def test_changed_engine_version_refused(self):
        self.sample()
        with patch.object(provenance, "version", return_value="changed"):
            self.assert_preserved(self.sample)

    def test_changed_source_fingerprint_refused(self):
        self.sample()
        path = provenance.manifest_path(str(self.path))
        saved = json.loads(path.read_text())
        saved["source_sha256"]["sens_common.py"] = "older engine wrapper"
        path.write_text(json.dumps(saved))
        self.assert_preserved(self.sample)

    def test_wrong_floor_refused_before_analysis(self):
        self.sample()
        self.assert_preserved(lambda: ua.analyse(str(self.path), self.tmp.name, floor_bps=1000))

    def test_legacy_csv_preserved(self):
        self.path.write_text(",".join(list(ua.PRIORS) + ua.OUTPUTS) + "\n")
        before = self.path.read_bytes()
        with self.assertRaisesRegex(ValueError, "Legacy CSVs"):
            self.sample()
        self.assertEqual(self.path.read_bytes(), before)
        self.assertFalse(provenance.manifest_path(str(self.path)).exists())

    def test_invalid_rows_refused(self):
        self.sample()
        original = self.path.read_text()
        header, row = original.splitlines()
        cells = row.split(",")
        bad_design = ["0"] + cells[1:]
        bad_output = cells[:-1] + ["garbage"]
        infinite = cells[:-1] + ["inf"]
        cases = [original.rstrip("\n"), original + "\n",
                 header + "\n" + ",".join(cells[:-1]) + "\n",
                 header + "\n" + ",".join(bad_design) + "\n",
                 header + "\n" + ",".join(bad_output) + "\n",
                 header + "\n" + ",".join(infinite) + "\n",
                 header + "\n" + row + "\n" + row + "\n"]
        for contents in cases:
            with self.subTest(contents=contents):
                self.path.write_text(contents)
                self.assert_preserved(lambda: self.sample(target=2))

    def test_undefined_output_nan_is_preserved(self):
        self.engine.side_effect = None
        self.engine.return_value = dict.fromkeys(ua.OUTPUTS, float("nan"))
        self.sample()
        self.assertEqual(ua.validate_run(str(self.path), 256), 1)

    def test_invalid_request_creates_no_files(self):
        for change in ({"target": 0}, {"target": 5}, {"size": 0},
                       {"floor": 0}, {"floor": float("nan")},
                       {"floor": float("inf")}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.sample(**change)
        self.assertEqual(list(Path(self.tmp.name).iterdir()), [])

    def test_interrupted_evaluation_can_resume(self):
        self.engine.side_effect = RuntimeError("interrupted")
        with self.assertRaises(RuntimeError):
            self.sample()
        self.engine.side_effect = None
        self.engine.return_value = dict.fromkeys(ua.OUTPUTS, 1.0)
        self.sample(target=2)
        self.assertEqual(ua.validate_run(str(self.path), 256), 2)

    def test_orphaned_manifest_is_not_overwritten(self):
        path = provenance.manifest_path(str(self.path))
        path.write_text("orphaned")
        with self.assertRaises(FileExistsError):
            self.sample()
        self.assertEqual(path.read_text(), "orphaned")
        self.assertFalse(self.path.exists())


if __name__ == "__main__":
    unittest.main()
