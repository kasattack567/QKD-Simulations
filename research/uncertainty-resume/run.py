"""Compare real-engine CSVs before/after the resume guard, with fixed inputs.

Run from any directory: python run.py config.json NEW_OUTPUT_DIRECTORY
This is an engineering regression experiment, not an uncertainty estimate.
"""

import csv
import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "Parameter_sensitivity"))
import uncertainty_analysis as current
from uncertainty_provenance import manifest_path


def git(*args: str) -> str:
    return subprocess.check_output(["git", "-C", str(ROOT), *args], text=True).strip()


def main() -> None:
    config = json.loads(Path(sys.argv[1]).read_text())
    output = Path(sys.argv[2])
    output.mkdir(parents=True, exist_ok=False)
    rows = []
    cases = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        old_source = tmp / "baseline.py"
        old_source.write_text(git("show", config["baseline_revision"] +
                                  ":Parameter_sensitivity/uncertainty_analysis.py"))
        spec = importlib.util.spec_from_file_location("baseline_uncertainty", old_source)
        baseline = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(baseline)
        for seed in config["seeds"]:
            for floor in config["floors_bps"]:
                paths = {mode: tmp / f"{seed}-{floor}-{mode}.csv"
                         for mode in ("baseline", "full", "resumed")}
                args = (config["max_samples"], seed, floor)
                baseline.sample(str(paths["baseline"]), config["samples"], *args)
                current.sample(str(paths["full"]), config["samples"], *args)
                current.sample(str(paths["resumed"]), 1, *args)
                current.sample(str(paths["resumed"]), config["samples"], *args)
                equal = len({p.read_bytes() for p in paths.values()}) == 1
                if not equal:
                    raise AssertionError(f"Different CSVs for seed={seed}, floor={floor}")
                current.validate_run(str(paths["resumed"]), floor)
                cases.append({"seed": seed, "floor_bps": floor, "equal": equal,
                              "manifest": json.loads(manifest_path(
                                  str(paths["resumed"])).read_text())})
                for mode, path in paths.items():
                    with path.open() as fh:
                        for index, row in enumerate(csv.DictReader(fh)):
                            rows.append(dict(seed=seed, floor_bps=floor, mode=mode,
                                             sample_index=index, **row))
    with (output / "results.csv").open("x", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    metadata = {
        "config": config, "source_revision": git("rev-parse", "HEAD"),
        "working_tree_status": git("status", "--short"),
        "cases": cases, "comparison": "byte-identical CSV, baseline/full/resumed",
        "command": "python research/uncertainty-resume/run.py "
                   "research/uncertainty-resume/config.json NEW_OUTPUT_DIRECTORY",
    }
    (output / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n")
    print(f"PASS: {len(cases)} real-engine cases, all three variants byte-identical")


if __name__ == "__main__":
    main()
