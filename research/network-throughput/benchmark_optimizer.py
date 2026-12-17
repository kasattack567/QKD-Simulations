"""Paired timing and numerical comparison; does not reproduce thesis results."""
import argparse
import csv
import hashlib
import importlib.metadata
import json
import os
import platform
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "Parameter_sensitivity"))
from sens_common import dv_rate


def cases(config):
    """Fixed distances plus independent uniform parameter draws (not an UQ study)."""
    rows = []
    for key in ("distance_grid_km", "floor_neighbourhood_km"):
        start, stop, count = config[key]
        rows.extend({"L_km": float(x)} for x in np.linspace(start, stop, count))
    rng = np.random.default_rng(config["seed"])
    for _ in range(config["parameter_draws"]):
        row = {"L_km": float(rng.uniform(*config["distance_grid_km"][:2]))}
        for name, band in config["bands"].items():
            value = float(rng.uniform(*band))
            row["dark_pergate" if name == "dark_pergate_log10" else name] = (
                10**value if name == "dark_pergate_log10" else value
            )
        rows.append(row)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    config = json.loads(args.config.read_text())
    if config["repetitions"] < 1:
        parser.error("repetitions must be positive")
    args.output.mkdir(parents=True, exist_ok=False)
    metadata = {
        "config": config,
        "revision": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "working_diff": subprocess.check_output(
            ["git", "diff", "--stat"], cwd=ROOT, text=True
        ),
        "python": sys.version,
        "platform": platform.platform(),
        "logical_cpus": os.cpu_count(),
        "packages": {name: importlib.metadata.version(name) for name in (
            "numpy", "scipy", "qosst-skr", "tno.quantum.communication.qkd_key_rate"
        )},
        "sources_sha256": {
            str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in (Path(__file__), ROOT / "Parameter_sensitivity/sens_common.py",
                      ROOT / "Parameter_sensitivity/dv_optimizer.py")
        },
        "thread_environment": {k: os.environ.get(k) for k in (
            "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"
        )},
        "note": "Alternating backend order; no rate memoisation; imports excluded.",
    }
    (args.output / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n")
    fields = ["repetition", "case", "backend", "seconds", "rate", "reachable",
              "L_km", "eta", "dark_pergate", "qber", "f_ec", "alpha"]
    with (args.output / "timings.csv").open("x", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for repeat in range(config["repetitions"]):
            for i, parameters in enumerate(cases(config)):
                order = ("upstream", "dense") if (repeat + i) % 2 == 0 else (
                    "dense", "upstream"
                )
                for backend in order:
                    start = time.perf_counter()
                    rate = dv_rate(**parameters, optimizer_backend=backend)
                    seconds = time.perf_counter() - start
                    writer.writerow(dict(
                        repetition=repeat, case=i, backend=backend,
                        seconds=seconds, rate=rate,
                        reachable=int(rate * config["clock_hz"] >= config["floor_bps"]),
                        **parameters,
                    ))
            stream.flush()
            print(f"Completed repetition {repeat + 1}", flush=True)


if __name__ == "__main__":
    main()
