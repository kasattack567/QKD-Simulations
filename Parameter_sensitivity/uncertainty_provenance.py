"""Fail-closed provenance and CSV checks for single-writer uncertainty runs."""

import csv
import hashlib
import json
import math
import platform
from importlib.metadata import version
from pathlib import Path


def manifest_path(csv_path: str) -> Path:
    return Path(str(csv_path) + ".manifest.json")


def make_manifest(seed: int, max_n: int, floor_bps: float, priors: dict,
                  names: list, cols: dict, outputs: list) -> dict:
    """Bind the design, operating conditions, source and numerical environment."""
    here = Path(__file__).resolve().parent
    source = {
        name: hashlib.sha256((here / name).read_bytes()).hexdigest()
        for name in ("uncertainty_analysis.py", "sens_common.py",
                     "uncertainty_provenance.py")
    }
    design = [[float(cols[k][i]).hex() for k in names] for i in range(max_n)]
    return {
        "schema_version": 1,
        "seed": seed,
        "max_samples": max_n,
        "floor_bps": floor_bps,
        "clock_hz": 1e9,
        "detection": "heterodyne",
        "priors": {k: list(v) for k, v in priors.items()},
        "columns": names + outputs,
        "design_sha256": hashlib.sha256(json.dumps(design).encode()).hexdigest(),
        "source_sha256": source,
        "python": platform.python_version(),
        "platform": platform.platform(),
        "packages": {name: version(name) for name in (
            "numpy", "scipy", "qosst-skr",
            "tno.quantum.communication.qkd_key_rate")},
    }


def read_manifest(csv_path: str) -> dict:
    path = manifest_path(csv_path)
    try:
        value = json.loads(path.read_text())
    except (OSError, ValueError) as exc:
        raise ValueError(
            f"Missing or unreadable provenance: {path}. Preserve the old run; "
            "use a new output directory. Legacy CSVs cannot be verified."
        ) from exc
    if not isinstance(value, dict) or value.get("schema_version") != 1:
        raise ValueError(f"Unsupported provenance in {path}; use a new output directory.")
    return value


def validate_rows(csv_path: str, expected: dict, names: list,
                  cols: dict, outputs: list) -> int:
    """Check metadata and every serialized design row before append or analysis."""
    saved = read_manifest(csv_path)
    if saved != expected:
        changed = sorted(k for k in saved.keys() | expected.keys()
                         if saved.get(k) != expected.get(k))
        raise ValueError(
            f"Incompatible uncertainty run ({', '.join(changed)}). "
            "Preserve the old run; use a new output directory."
        )
    path = Path(csv_path)
    if not path.read_bytes().endswith(b"\n"):
        raise ValueError("CSV has an incomplete final line; preserve and inspect the run.")
    with path.open(newline="") as fh:
        reader = csv.reader(fh)
        if next(reader, None) != names + outputs:
            raise ValueError("CSV column order does not match the recorded design.")
        count = 0
        for i, row in enumerate(reader):
            if i >= expected["max_samples"] or len(row) != len(names) + len(outputs):
                raise ValueError(f"Invalid CSV row {i + 2}: size or design exhausted.")
            wanted = [f"{cols[k][i]:.10g}" for k in names]
            if row[:len(names)] != wanted:
                raise ValueError(f"CSV row {i + 2} does not match the recorded design.")
            try:
                values = [float(value) for value in row[len(names):]]
            except ValueError as exc:
                raise ValueError(f"Non-numeric output in CSV row {i + 2}.") from exc
            # NaN denotes an undefined crossover/reach in the existing model.
            if any(math.isinf(value) for value in values):
                raise ValueError(f"Infinite output in CSV row {i + 2}.")
            count += 1
    return count
