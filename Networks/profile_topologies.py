"""Profile the existing native-scale analyses without changing their results.

Example: python Networks/profile_topologies.py --names CESNET SAGO --output profile.json
Run from the repository root after installing requirements.txt. Each analysis
starts with cold process-local rate and span caches; input loading is timed
separately. The output is diagnostic, not a scientific results table.
"""
import argparse
import cProfile
import hashlib
import importlib.metadata
import io
import json
import os
from pathlib import Path
import platform
import pstats
import subprocess
import time

import net_common
import topo_direct
import topo_loader
import topo_realscale_relays


def revision():
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=Path(__file__).resolve().parent,
            stderr=subprocess.DEVNULL, text=True, timeout=5,
        ).strip()
    except (OSError, subprocess.SubprocessError):
        return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--names", nargs="+", default=list(topo_loader.TOPOLOGY_FILES))
    parser.add_argument("--data-dir", default=topo_loader.DATA_DIR)
    parser.add_argument("--output", required=True, help="New JSON file; existing files are not overwritten")
    args = parser.parse_args()
    if Path(args.output).exists():
        parser.error("Output already exists")
    data_dir = Path(args.data_dir).resolve()
    versions = {}
    for package in ("numpy", "scipy", "pandas", "openpyxl", "qosst-skr",
                    "tno.quantum.communication.qkd_key_rate"):
        try:
            versions[package] = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            versions[package] = None
    report = {"revision": revision(), "python": platform.python_version(),
              "platform": platform.platform(), "packages": versions,
              "environment": {k: os.environ[k] for k in (
                  "QKD_ENGINE_DIR", "QKD_REACHABLE_BPS", "QKD_DV_CLOCK_HZ",
                  "QKD_CV_CLOCK_HZ", "QKD_COST_DV_CLOCK_HZ", "QKD_COST_CV_CLOCK_HZ"
              ) if k in os.environ},
              "floor_bps": net_common.REACHABLE_BPS,
              "dv_clock_hz": net_common.clock_hz("dv"),
              "cv_clock_hz": net_common.clock_hz("cv_het"),
              "note": "Cold in-process caches per analysis; timings include profiler overhead.",
              "cases": []}
    for name in args.names:
        path = data_dir / topo_loader.TOPOLOGY_FILES.get(name, name)
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        start = time.perf_counter()
        topo = topo_loader.load_topology(name, str(data_dir))
        load_seconds = time.perf_counter() - start
        for protocol in ("dv", "cv_het"):
            for mode in ("direct", "relay"):
                net_common._RATE_CACHE.clear()
                net_common._SPAN_CACHE.clear()
                profiler = cProfile.Profile()
                start = time.perf_counter()
                profiler.enable()
                if mode == "direct":
                    result = topo_direct.analyse(name, topo, protocol)
                else:
                    result = topo_realscale_relays.analyse(topo, protocol, criterion="reach")
                profiler.disable()
                elapsed = time.perf_counter() - start
                stats = io.StringIO()
                pstats.Stats(profiler, stream=stats).strip_dirs().sort_stats("cumulative").print_stats(20)
                report["cases"].append({"topology": name, "input_sha256": digest,
                                        "protocol": protocol, "mode": mode,
                                        "load_seconds": load_seconds,
                                        "analysis_seconds": elapsed,
                                        "result": result, "profile": stats.getvalue()})
                print(f"{name} {protocol} {mode}: {elapsed:.3f}s", flush=True)
    with open(args.output, "x", encoding="utf-8") as output:
        json.dump(report, output, indent=2, allow_nan=False)
        output.write("\n")


if __name__ == "__main__":
    main()
