"""Extend existing topology analyses; import pending engine/runner explicitly.

Use --help and README.md. No model source is copied from pending PRs. Outputs
are created exclusively, with input/source hashes; a failed run is not resumed.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.metadata
import importlib.util
import json
import os
import platform
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
RUNNER = None


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        raise ValueError(f"No results for {path.name}")
    with path.open("x", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def setup(engine: str, runner: str, clocks: dict, config: dict) -> None:
    global RUNNER
    os.environ.update(QKD_ENGINE_DIR=engine, QKD_DV_OPTIMIZER=config["optimizer"],
                      QKD_REACHABLE_BPS=str(config["floor_bps"]),
                      QKD_DV_CLOCK_HZ=str(clocks["dv_hz"]),
                      QKD_CV_CLOCK_HZ=str(clocks["cv_hz"]))
    sys.path[:0] = [str(ROOT / "Networks"), str(ROOT / "Cost"), engine]
    spec = importlib.util.spec_from_file_location("pending_runner", runner)
    RUNNER = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(RUNNER)
    RUNNER.init_worker(True)
    # The existing runner's run() uses net clocks for floors and relay rates.
    # Its CLI deliberately permits matched clocks only; the adapter below
    # converts direct per-channel rates using the explicitly requested clock.
    RUNNER.net.CLOCK_HZ.update(dv=clocks["dv_hz"], cv_het=clocks["cv_hz"],
                              cv_hom=clocks["cv_hz"])
    import sens_common
    if Path(sens_common.__file__).resolve() != Path(engine) / "sens_common.py":
        raise RuntimeError("Wrong engine imported")


def baseline_case(path: str) -> dict:
    result = RUNNER.run(path)
    for case in result["cases"]:
        if case["mode"] == "direct":
            raw = case["result"]
            raw["avg_pair_rate_bps"] = (raw["avg_pair_rate_channel"] *
                                        RUNNER.net.clock_hz(case["protocol"]))
    return result


def load_topologies(paths: list[Path]) -> tuple[dict, list[dict]]:
    from topo_loader import load_topology
    topologies, inventory = {}, []
    for path in paths:
        topo = load_topology(path.name, str(path.parent))
        removed = 0
        for i in range(len(topo["edges"]) - 1, -1, -1):
            length = topo["edge_len_km"][i]
            u, v = topo["edges"][i]
            if path.name == "TOP_77_OXFORD.xlsx" and u == v and length == 0:
                topo["edges"].pop(i)
                topo["edge_len_km"].pop(i)
                removed += 1
            elif not np.isfinite(length) or length <= 0:
                raise ValueError(f"{path.name}: invalid length {length}")
        topologies[path.name] = topo
        inventory.append({"topology": path.name, "sha256": digest(path),
                              "nodes": len(topo["node_ids"]), "edges": len(topo["edges"]),
                              "removed_zero_self_loops": removed,
                              "total_fibre_km": sum(topo["edge_len_km"])})
    return topologies, inventory


def uncertainty(topologies: dict, source: Path, config: dict) -> list[dict]:
    """Deterministic propagation of original saved matched-clock span samples."""
    samples = np.genfromtxt(source, delimiter=",", names=True)
    dv, cv = samples["dv_reach_km"], samples["cv_reach_km"]
    valid = np.isfinite(dv) & np.isfinite(cv) & (dv > 0) & (cv > 0)
    rows = []
    for name, topo in topologies.items():
        lengths = np.asarray(topo["edge_len_km"])
        counts = [np.maximum(0, np.ceil(lengths[None, :] / spans[valid, None]) - 1)
                  .sum(axis=1) for spans in (dv, cv)]
        ratio_valid = counts[0] > 0
        ratio = counts[1][ratio_valid] / counts[0][ratio_valid]
        row = {"topology": name, "regime": config["uncertainty_regime"],
                   "samples": len(samples), "valid_samples": int(valid.sum()),
                   "zero_dv_budget_samples": int((counts[0] == 0).sum()),
                   "ratio_valid_samples": len(ratio)}
        for metric, values in zip(("dv_relays", "cv_relays", "cv_over_dv_relays"),
                                  (*counts, ratio)):
            for label, q in zip(("p05", "median", "p95"), config["uncertainty_quantiles"]):
                row[f"{metric}_{label}"] = (float(np.quantile(values, q))
                                            if len(values) else "")
        rows.append(row)
    return rows


def costs(topologies: dict, config: dict, output: Path) -> list[dict]:
    from cost_batch import BatchCostModel
    from cost_common import RateTable
    grid = config["rate_table_km"]
    tables = {}
    rate_rows, rows = [], []
    demands = np.logspace(*config["demand_log10_bps"][:2],
                         int(config["demand_log10_bps"][2]))
    for regime, clocks in config["regimes"].items():
        current = {}
        for proto, hz in (("dv", clocks["dv_hz"]), ("cv_het", clocks["cv_hz"])):
            key = proto, hz
            if key not in tables:
                tables[key] = RateTable(proto, grid["min"], grid["max"], grid["step"],
                                        clock_override_hz=hz)
                rate_rows.extend({"protocol": proto, "clock_hz": hz, "length_km": l,
                                      "rate_bps": r} for l, r in
                                 zip(tables[key].L, tables[key].r_bps))
            current[proto] = tables[key]
        for i, (name, topo) in enumerate(topologies.items()):
            # Bound memory to one topology's candidate tables.
            model = BatchCostModel(current, "cv_het", config["floor_bps"],
                                   topologies={name: topo})
            for demand in demands:
                for site in config["site_cost_cv_units"]:
                    crossing = model.break_even(name, demand, site)
                    dv = model.provision(name, "dv", demand, site)
                    cv = model.provision(name, "cv_het", demand, site)
                    rows.append({
                        "topology": name, "regime": regime, "demand_bps": float(demand),
                        "site_cost_cv_units": site, "break_even_dv_over_cv": crossing,
                        "crossing_status": ("lower_bound" if crossing == 0.02 else
                                         "unbracketed" if not np.isfinite(crossing)
                                         else "interior"),
                        "dv_systems_at_R1": dv[0], "dv_relays_at_R1": dv[1],
                        "cv_systems_at_R1": cv[0], "cv_relays_at_R1": cv[1],
                        "fractional_cost_difference_at_R1": (dv[2] - cv[2]) / cv[2]})
            if (i + 1) % 15 == 0:
                print(f"cost {regime}: {i + 1}/{len(topologies)}", flush=True)
    write_csv(output / "rate_tables.csv", rate_rows)
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--engine-dir", type=Path, required=True)
    parser.add_argument("--topology-runner", type=Path, required=True)
    parser.add_argument("--config", type=Path, default=Path(__file__).with_name("config.json"))
    args = parser.parse_args()
    config = json.loads(args.config.read_text())
    if config["floor_bps"] != 256 or config["uncertainty_regime"] != "matched":
        raise ValueError("This experiment uses the thesis 256 bit/s and matched legacy samples")
    paths = sorted(args.data.resolve().glob("TOP_*.xlsx"),
                   key=lambda p: int(p.name.split("_")[1]))
    if (len(paths) != config["expected_topologies"] or
            {int(p.name.split("_")[1]) for p in paths} != set(range(1, 106))):
        raise ValueError("Require exactly the 105 numbered TopologyBench workbooks")
    engine, runner = str(args.engine_dir.resolve()), str(args.topology_runner.resolve())
    args.output.mkdir(parents=True, exist_ok=False)
    start = time.perf_counter()
    source = ROOT / config["uncertainty_samples"]
    files = [Path(__file__), args.config, source, Path(runner),
             *Path(engine).glob("*.py"), * (ROOT / "Cost").glob("*.py"),
             * (ROOT / "Networks").glob("*.py")]
    metadata = {"status": "running", "config": config, "python": sys.version,
                    "platform": platform.platform(), "command": sys.argv,
                    "commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                                   text=True).strip(),
                    "dirty": subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT,
                                                  text=True).splitlines(),
                    "source_sha256": {str(p.relative_to(ROOT)) if p.is_relative_to(ROOT)
                                   else f"external/{p.name}": digest(p) for p in files},
                    "packages": {p: importlib.metadata.version(p) for p in
                              ("numpy", "scipy", "pandas", "matplotlib", "openpyxl",
                               "qosst-skr", "tno.quantum.communication.qkd_key_rate")},
                    "threads": {k: os.environ.get(k) for k in
                             ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS")}}
    meta_path = args.output / "metadata.json"
    meta_path.write_text(json.dumps(metadata, indent=2) + "\n")
    baseline = []
    for regime, clocks in config["regimes"].items():
        with ProcessPoolExecutor(max_workers=config["workers"], initializer=setup,
                                 initargs=(engine, runner, clocks, config)) as pool:
            for i, result in enumerate(pool.map(baseline_case, map(str, paths))):
                for case in result["cases"]:
                    r = case["result"]
                    direct = case["mode"] == "direct"
                    baseline.append({
                        "topology": result["file"], "regime": regime,
                        "protocol": case["protocol"], "mode": case["mode"],
                        "clock_hz": clocks["dv_hz" if case["protocol"] == "dv" else "cv_hz"],
                        "nodes": r["nodes" if direct else "n"],
                        "edges": r["edges" if direct else "n_edges"],
                        "pair_coverage": r["pair_coverage" if direct else "coverage"],
                        "avg_pair_rate_bps": r["avg_pair_rate_bps" if direct else "avg_rate"],
                        "link_coverage": r["link_coverage"] if direct else "",
                        "relays": 0 if direct else r["total_relays"]})
                if (i + 1) % 15 == 0:
                    print(f"baseline {regime}: {i + 1}/105", flush=True)
    write_csv(args.output / "baseline.csv", baseline)
    setup(engine, runner, config["regimes"]["matched"], config)
    topologies, inventory = load_topologies(paths)
    write_csv(args.output / "inventory.csv", inventory)
    write_csv(args.output / "uncertainty.csv", uncertainty(topologies, source, config))
    write_csv(args.output / "costs.csv", costs(topologies, config, args.output))
    metadata.update(status="complete", elapsed_seconds=time.perf_counter() - start,
                    baseline_cases=len(baseline), topology_count=len(topologies))
    meta_path.write_text(json.dumps(metadata, indent=2) + "\n")
    print(f"Complete: {metadata['elapsed_seconds']:.3f} s", flush=True)


if __name__ == "__main__":
    main()
