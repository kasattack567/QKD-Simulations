"""Exercise Slurm environment handling locally; no scheduler is required."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "research/network-throughput/run_slurm.sh"


class SlurmShardTests(unittest.TestCase):
    def test_all_105_inputs_once_and_no_output_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = root / "inputs"
            data.mkdir()
            for i in range(1, 106):
                (data / f"TOP_{i}_test.xlsx").write_text(str(i))
            runner = root / "runner.py"
            runner.write_text(
                "import json,os,sys\nfrom pathlib import Path\n"
                "assert os.environ['QKD_REACHABLE_BPS']=='256'\n"
                "assert os.environ['OPENBLAS_NUM_THREADS']=='1'\n"
                "assert os.environ['QKD_DV_OPTIMIZER']=='dense'\n"
                "assert sys.argv[3:]==['--workers','2','--reuse-exact-rates']\n"
                "names=[p.name for p in Path(sys.argv[1]).glob('TOP_*.xlsx') "
                "if p.read_text()]\n"
                "with open(sys.argv[2],'x') as f:json.dump(names,f)\n"
            )
            env = dict(os.environ, QKD_PYTHON=sys.executable,
                       QKD_TOPOLOGY_RUNNER=str(runner), QKD_TOPOLOGY_DATA=str(data),
                       QKD_OUTPUT_DIR=str(root / "out"), SLURM_ARRAY_TASK_COUNT="8",
                       SLURM_ARRAY_TASK_MIN="0", SLURM_ARRAY_TASK_MAX="7",
                       SLURM_ARRAY_JOB_ID="test", SLURM_CPUS_PER_TASK="2")
            env.pop("QKD_DV_OPTIMIZER", None)
            for i in range(8):
                env["SLURM_ARRAY_TASK_ID"] = str(i)
                subprocess.run(["bash", str(SCRIPT)], cwd=ROOT, env=env,
                               check=True, capture_output=True, text=True)
            names = []
            for output in (root / "out").glob("*.jsonl"):
                names.extend(json.loads(output.read_text()))
            self.assertEqual(len(names), 105)
            self.assertEqual(set(names), {p.name for p in data.iterdir()})
            repeated = subprocess.run(["bash", str(SCRIPT)], cwd=ROOT, env=env,
                                      capture_output=True, text=True, check=False)
            self.assertNotEqual(repeated.returncode, 0)

    def test_invalid_array_fails_before_starting_runner(self):
        env = dict(os.environ, QKD_PYTHON=sys.executable,
                   QKD_TOPOLOGY_RUNNER="unused", QKD_TOPOLOGY_DATA="unused",
                   QKD_OUTPUT_DIR="unused", SLURM_ARRAY_TASK_ID="2",
                   SLURM_ARRAY_TASK_COUNT="2", SLURM_ARRAY_TASK_MIN="1",
                   SLURM_ARRAY_TASK_MAX="2")
        result = subprocess.run(["bash", str(SCRIPT)], cwd=ROOT, env=env,
                                capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 2)
        self.assertIn("zero-based", result.stderr)


if __name__ == "__main__":
    unittest.main()
