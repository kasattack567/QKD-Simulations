"""Reproducible expected-data link and all-105 trusted-network comparison.

Uses the original topology loader and widest-path routine. Protocol models and
experiment configuration remain separate. No simultaneous traffic or latency
model is implied by independent-pair bottleneck rates.
"""

import argparse
import csv
import hashlib
import importlib.metadata
import itertools
import json
import math
import platform
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from block_models import bb84_block, gg02_block

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "Networks"))
from topo_direct import widest_path_rates
from topo_loader import load_topology


def candidates(protocol: str, config: dict):
    if protocol == "BB84":
        cfg = config["bb84_search"]
        for mu, nu, basis, prob in itertools.product(
            cfg["signal_intensities"],
            cfg["decoy_intensities"],
            cfg["basis_x"],
            cfg["signal_probabilities"],
        ):
            pv = (1 - prob) * cfg["vacuum_share_of_non_signal"]
            yield {
                "intensities": [mu, nu, 0.0],
                "probabilities": [prob, 1 - prob - pv, pv],
                "basis_x": basis,
                "success_probability": cfg["success_probability"],
            }
    else:
        cfg = config["cv_search"]
        for va, fraction in itertools.product(
            cfg["modulation_snu"], cfg["pe_fractions"]
        ):
            yield {
                "modulation_snu": va,
                "pe_fraction": fraction,
                "success_probability": cfg["success_probability"],
                "alphabet_size": cfg["alphabet_size"],
            }


def optimise(protocol: str, n: int, distance: float, epsilon: float, config: dict):
    model = bb84_block if protocol == "BB84" else gg02_block
    best, chosen = None, None
    for settings in candidates(protocol, config):
        result = model(n, distance, config["physical"], settings, epsilon)
        if best is None or result.expected_bits_per_use > best.expected_bits_per_use:
            best, chosen = result, settings
    return best, chosen


def evaluate_task(task):
    protocol, n, distance, epsilon, config = task
    best, settings = optimise(protocol, n, distance, epsilon, config)
    return {
        "protocol": protocol,
        "N": n,
        "distance_km": distance,
        "key_bits": best.key_bits,
        "expected_bits_per_use": best.expected_bits_per_use,
        "status": best.status,
        "settings": settings,
        "diagnostics": best.diagnostics,
    }


def write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("x", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(
            {
                k: json.dumps(v, sort_keys=True) if isinstance(v, dict) else v
                for k, v in row.items()
            }
            for row in rows
        )


def load_all(data: Path, expected: int):
    files = sorted(data.glob("TOP_*.xlsx"), key=lambda p: int(p.name.split("_")[1]))
    if len(files) != expected or {int(p.name.split("_")[1]) for p in files} != set(
        range(1, expected + 1)
    ):
        raise ValueError("Expected every topology ID 1..105 exactly once")
    topologies, manifest = [], []
    for path in files:
        topo = load_topology(path.name, str(data))
        keep = []
        removed = 0
        for i, ((u, v), length) in enumerate(
            zip(topo["edges"], topo["edge_len_km"], strict=True)
        ):
            if length == 0 and u == v and path.name == "TOP_77_OXFORD.xlsx":
                removed += 1
            elif not math.isfinite(length) or length <= 0:
                raise ValueError(f"Invalid length in {path.name}")
            else:
                keep.append(i)
        topo["edges"] = [topo["edges"][i] for i in keep]
        topo["edge_len_km"] = [topo["edge_len_km"][i] for i in keep]
        topologies.append(topo)
        manifest.append(
            {
                "file": path.name,
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                "nodes": len(topo["node_ids"]),
                "edges": len(keep),
                "removed_zero_self_loops": removed,
            }
        )
    return topologies, manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data_directory", type=Path)
    parser.add_argument("output_directory", type=Path)
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("workers must be positive")
    directory = Path(__file__).resolve().parent
    config = json.loads((directory / "workflow_config.json").read_text())
    output = args.output_directory
    output.mkdir(parents=True, exist_ok=False)
    network = config["network_study"]
    topologies, inputs = load_all(args.data_directory, network["topology_count"])
    # A universal conservative upper bound on physical hop blocks per network,
    # using the grid spacing as a minimum hop length. Actual relaying checks it.
    step = network["distance_step_km"]
    hop_cap = max(
        sum(math.ceil(length / step) for length in topo["edge_len_km"])
        for topo in topologies
    )
    network_epsilon_target = network["failure_target_excluding_authentication"]
    link_epsilon = network_epsilon_target / hop_cap
    link_tasks = [
        (
            proto,
            n,
            float(length),
            config["security"]["link_block_total_failure"],
            config,
        )
        for proto in ("BB84", "GG02")
        for n in config["link_study"]["emitted_blocks"]
        for length in config["link_study"]["distances_km"]
    ]
    duration = network["duration_seconds"]
    deployments = sorted(
        {
            (proto, int(clock * duration), clock)
            for clocks in network["clock_regimes"].values()
            for proto, clock in clocks.items()
        }
    )
    grid = np.arange(0, network["max_distance_km"] + step / 2, step)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        links = list(pool.map(evaluate_task, link_tasks, chunksize=4))
        write_csv(output / "links.csv", links)
        print(f"Link study complete: {len(links)} cases", flush=True)
        curve_rows = []
        reach = {}
        for protocol, n, clock in deployments:
            tasks = [
                (protocol, n, float(length), link_epsilon, config) for length in grid
            ]
            evaluated = list(pool.map(evaluate_task, tasks, chunksize=8))
            rates = np.array([r["expected_bits_per_use"] * clock for r in evaluated])
            if np.any(np.diff(rates) > 1e-7 * max(1.0, rates.max())):
                raise ArithmeticError(
                    "Rate curve is not monotone: reach search needs review"
                )
            alive = np.flatnonzero(rates >= network["floor_bps"])
            if not len(alive) or alive[-1] == len(grid) - 1:
                raise ArithmeticError("Reach not bracketed by configured distance grid")
            lo, hi = float(grid[alive[-1]]), float(grid[alive[-1] + 1])
            for _ in range(30):
                mid = (lo + hi) / 2
                r, _ = optimise(protocol, n, mid, link_epsilon, config)
                if r.expected_bits_per_use * clock >= network["floor_bps"]:
                    lo = mid
                else:
                    hi = mid
            reach[(protocol, n)] = lo
            for row in evaluated:
                curve_rows.append(
                    {
                        **row,
                        "clock_hz": clock,
                        "expected_bps": row["expected_bits_per_use"] * clock,
                    }
                )
            print(f"{protocol} N={n} reach={lo:.6f} km", flush=True)
        write_csv(output / "network_curves.csv", curve_rows)
        requests = set()
        for protocol, n, clock in deployments:
            span = reach[(protocol, n)]
            for topo in topologies:
                for length in topo["edge_len_km"]:
                    if length <= span:
                        requests.add((protocol, n, float(length)))
                    hops = math.ceil(length / span)
                    requests.add((protocol, n, float(length / hops)))
        ordered = sorted(requests)
        tasks = [(p, n, length, link_epsilon, config) for p, n, length in ordered]
        exact = {}
        for i, row in enumerate(pool.map(evaluate_task, tasks, chunksize=8), 1):
            exact[(row["protocol"], row["N"], row["distance_km"])] = row[
                "expected_bits_per_use"
            ]
            if i % 500 == 0:
                print(f"Exact network hop evaluations: {i}/{len(tasks)}", flush=True)
        write_csv(
            output / "exact_hop_rates.csv",
            [
                {"protocol": p, "N": n, "distance_km": d, "expected_bits_per_use": rate}
                for (p, n, d), rate in exact.items()
            ],
        )
    network_rows = []
    for topo in topologies:
        for regime, clocks in network["clock_regimes"].items():
            for protocol, clock in clocks.items():
                n = int(duration * clock)
                span = reach[(protocol, n)]
                for mode in ("direct", "reach_relays"):
                    rates, systems = [], 0
                    for length in topo["edge_len_km"]:
                        hops = 1 if mode == "direct" else math.ceil(length / span)
                        rate = (
                            exact.get((protocol, n, float(length / hops)), 0.0) * clock
                        )
                        if mode == "reach_relays" and rate < network["floor_bps"]:
                            raise ArithmeticError(
                                "Exact relay hop falls below operational floor"
                            )
                        rates.append(rate if rate >= network["floor_bps"] else 0.0)
                        systems += hops
                    if systems > hop_cap:
                        raise ArithmeticError("Network block budget exceeded")
                    nodes = len(topo["node_ids"])
                    pairs = widest_path_rates(
                        nodes, topo["edges"], rates, floor=network["floor_bps"]
                    )
                    values = pairs[np.triu_indices(nodes, k=1)]
                    network_rows.append(
                        {
                            "topology": topo["name"],
                            "clock_regime": regime,
                            "protocol": protocol,
                            "mode": mode,
                            "nodes": nodes,
                            "edges": len(rates),
                            "mean_pair_bps_including_zero": float(np.mean(values)),
                            "pair_coverage": float(np.mean(values > 0)),
                            "edge_coverage": float(np.mean(np.array(rates) > 0)),
                            "physical_hop_systems": systems,
                            "inserted_trusted_sites": systems - len(rates),
                            "reach_km": span,
                            "acquisition_seconds": duration,
                            "model_failure_union_excluding_authentication": systems
                            * link_epsilon,
                        }
                    )
    write_csv(output / "networks.csv", network_rows)
    # Sensitivity at a predeclared representative link; no topology retuning.
    sensitivity = []
    for protocol in ("BB84", "GG02"):
        for eps in config["sensitivity"]["failure_targets"]:
            for success in config["sensitivity"]["success_probabilities"]:
                cfg = json.loads(json.dumps(config))
                cfg["bb84_search" if protocol == "BB84" else "cv_search"][
                    "success_probability"
                ] = success
                for alphabet in (
                    config["sensitivity"]["cv_alphabet_sizes"]
                    if protocol == "GG02"
                    else [0]
                ):
                    if alphabet:
                        cfg["cv_search"]["alphabet_size"] = alphabet
                    result, settings = optimise(protocol, 10**10, 25.0, eps, cfg)
                    sensitivity.append(
                        {
                            "protocol": protocol,
                            "N": 10**10,
                            "distance_km": 25.0,
                            "failure_target": eps,
                            "success_probability": success,
                            "alphabet_size": alphabet,
                            "expected_bits_per_use": result.expected_bits_per_use,
                            "settings": settings,
                        }
                    )
    write_csv(output / "sensitivity.csv", sensitivity)
    manifest = {
        "config": config,
        "input_topologies": inputs,
        "network_rows": len(network_rows),
        "unique_exact_hops": len(exact),
        "network_epsilon_target_excluding_authentication": network_epsilon_target,
        "hop_cap": hop_cap,
        "link_block_epsilon": link_epsilon,
        "python": platform.python_version(),
        "platform": platform.platform(),
        "workers": args.workers,
        "versions": {
            name: importlib.metadata.version(name)
            for name in ("numpy", "scipy", "qosst-skr", "openpyxl")
        },
        "parent_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "source_sha256": {
            str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in [
                directory / "block_models.py",
                directory / "run_workflow.py",
                directory / "workflow_config.json",
                ROOT / "Networks/topo_loader.py",
                ROOT / "Networks/topo_direct.py",
            ]
        },
        "output_sha256": {
            p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in output.glob("*.csv")
        },
    }
    (output / "manifest.json").write_text(
        json.dumps(manifest, indent=2, allow_nan=False) + "\n"
    )
    print(
        f"Completed {len(network_rows)} topology cases and {len(sensitivity)} sensitivity cases",
        flush=True,
    )


if __name__ == "__main__":
    main()
