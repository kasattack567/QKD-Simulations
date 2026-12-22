"""Generate direct finite-key cost frontiers and audit all 105 network inputs."""

import argparse
import gzip
import hashlib
import importlib.metadata
import json
import os
import platform
import subprocess
import time
from concurrent.futures import ProcessPoolExecutor
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
from audit_networks import audit_task4, inventory
from network_cost import DesignPolicy, enumerate_edge, frontier
from optimisation import paired_search
from run_workflow import write_csv

DIRECTORY = Path(__file__).resolve().parent
ROOT = DIRECTORY.parents[1]
POLICIES = []
COST = {}
DEMANDS = []


def anchor(task):
    p, n, clock, distance, eps, baseline, audit = task
    lo, hi = paired_search(p, n, distance, eps, baseline, audit)
    if not lo.solver_success or not hi.solver_success:
        raise ArithmeticError(f"anchor solver failed: {p} {n} {distance}")
    return {
        "protocol": p,
        "N": n,
        "clock_hz": clock,
        "distance_km": distance,
        "nominal_bps": hi.result.expected_bits_per_use * clock,
        "coordinates": hi.normalised,
        "settings": hi.settings,
        "calls": hi.calls,
    }


def initialise(policies, config, demands):
    global POLICIES, COST, DEMANDS
    POLICIES = policies
    COST = config
    DEMANDS = demands


def edge_task(task):
    index, length = task
    hops, rates = enumerate_edge(
        length,
        POLICIES,
        max(DEMANDS),
        COST["floor_bps"],
        min(c for c in COST["parallel_caps"] if c),
        COST["incumbent_spans_km"],
    )
    entries = []
    for j, r in enumerate(rates):
        for cap in COST["parallel_caps"]:
            for k, demand in enumerate(DEMANDS):
                entries.append(
                    {
                        "policy": j,
                        "parallel_cap": cap,
                        "demand_id": k,
                        "options": frontier(
                            hops, r, demand, COST["floor_bps"], cap
                        ).tolist(),
                    }
                )
    return {
        "length_id": index,
        "length_km": length,
        "enumerated_hops": len(hops),
        "entries": entries,
    }


def main():
    start = time.monotonic()
    utc = datetime.now(UTC).isoformat()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data_directory", type=Path)
    parser.add_argument("task4_directory", type=Path)
    parser.add_argument("output_directory", type=Path)
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("workers must be positive")
    cost = json.loads((DIRECTORY / "network_cost_config.json").read_text())
    baseline = json.loads((DIRECTORY / cost["baseline_config"]).read_text())
    audit = json.loads((DIRECTORY / cost["optimisation_config"]).read_text())
    out = args.output_directory
    out.mkdir(parents=True, exist_ok=False)
    topo, inputs, rows = inventory(args.data_directory)
    write_csv(out / "topology_inventory.csv", rows)
    network_checks = audit_task4(topo, args.task4_directory, out)
    print(
        f"Workbook inventory and {len(network_checks)} independent network checks passed",
        flush=True,
    )
    lengths = sorted({float(d) for t in topo for d in t["edge_len_km"]})
    lookup = {d: i for i, d in enumerate(lengths)}
    topology_lengths = [
        {
            "topology": t["name"],
            "original_nodes": len(t["node_ids"]),
            "length_ids": [lookup[float(d)] for d in t["edge_len_km"]],
        }
        for t in topo
    ]
    (out / "topology_lengths.json").write_text(
        json.dumps(topology_lengths, separators=(",", ":")) + "\n"
    )
    demands = np.logspace(*cost["demand_log10_bps"]).tolist()
    eps = (
        cost["network_failure_target_excluding_authentication"]
        / cost["network_block_reserve"]
    )
    deployments = sorted(
        {
            (p, int(clock * cost["duration_seconds"]), clock)
            for clocks in baseline["network_study"]["clock_regimes"].values()
            for p, clock in clocks.items()
        }
    )
    step = min(cost["setting_grid_steps_km"])
    distances = np.arange(0, cost["max_design_hop_km"] + step / 2, step)
    all_anchors = []
    stats = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for p, n, clock in deployments:
            tasks = [(p, n, clock, float(d), eps, baseline, audit) for d in distances]
            results = list(pool.map(anchor, tasks, chunksize=4))
            all_anchors.extend(results)
            print(
                f"{p} N={n}: {len(results)} direct optimisation anchors; elapsed {time.monotonic() - start:.1f}s",
                flush=True,
            )
    write_csv(out / "anchors.csv", all_anchors)
    for p, n, clock in deployments:
        a = [r for r in all_anchors if r["protocol"] == p and r["N"] == n]
        policies = []
        for width in cost["setting_grid_steps_km"]:
            stride = round(width / step)
            if stride * step != width:
                raise ValueError("setting grids must nest exactly")
            policies.append(
                DesignPolicy(
                    p,
                    n,
                    clock,
                    eps,
                    baseline,
                    np.array([r["distance_km"] for r in a[::stride]]),
                    np.array([r["coordinates"] for r in a[::stride]]),
                )
            )
        name = f"frontiers_{p}_{n}.jsonl.gz"
        evaluated = 0
        frontier_rows = 0
        with (
            gzip.open(out / name, "wt", encoding="utf-8") as stream,
            ProcessPoolExecutor(
                max_workers=args.workers,
                initializer=initialise,
                initargs=(policies, cost, demands),
            ) as pool,
        ):
            for i, r in enumerate(
                pool.map(edge_task, enumerate(lengths), chunksize=4), 1
            ):
                stream.write(
                    json.dumps(r, separators=(",", ":"), allow_nan=False) + "\n"
                )
                evaluated += r["enumerated_hops"] * len(policies)
                frontier_rows += sum(len(e["options"]) for e in r["entries"])
                if i % 500 == 0:
                    print(
                        f"{p} N={n}: {i}/{len(lengths)} edge lengths; elapsed {time.monotonic() - start:.1f}s",
                        flush=True,
                    )
        stats.append(
            {
                "protocol": p,
                "N": n,
                "clock_hz": clock,
                "file": name,
                "direct_candidate_evaluations": evaluated,
                "frontier_rows": frontier_rows,
            }
        )
    source = [
        "network_cost.py",
        "run_network_cost.py",
        "audit_networks.py",
        "network_cost_config.json",
        "optimisation.py",
        "optimisation_config.json",
        "block_models.py",
        "workflow_config.json",
        "run_workflow.py",
    ]
    files = [DIRECTORY / name for name in source] + [
        ROOT / "Networks/topo_loader.py",
        ROOT / "Networks/topo_direct.py",
    ]
    manifest = {
        "parent_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "started_utc": utc,
        "elapsed_seconds": time.monotonic() - start,
        "workers": args.workers,
        "command": [
            "run_network_cost.py",
            str(args.data_directory),
            str(args.task4_directory),
            str(out),
            "--workers",
            str(args.workers),
        ],
        "config": cost,
        "baseline": baseline,
        "demands_bps": demands,
        "block_epsilon": eps,
        "deployments": stats,
        "input_topologies": inputs,
        "python": platform.python_version(),
        "platform": platform.platform(),
        "versions": {
            k: importlib.metadata.version(k)
            for k in ("numpy", "scipy", "pandas", "networkx", "openpyxl", "qosst-skr")
        },
        "thread_environment": {
            k: os.environ.get(k)
            for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS")
        },
        "seeds": [],
        "statistical_method": "deterministic scenarios, not sampling confidence intervals",
        "source_sha256": {
            str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in files
        },
        "task4_input_sha256": {
            name: hashlib.sha256((args.task4_directory / name).read_bytes()).hexdigest()
            for name in ("manifest.json", "hops.csv", "networks.csv", "reaches.csv")
        },
        "output_sha256": {
            p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(out.iterdir())
        },
    }
    (out / "manifest.json").write_text(
        json.dumps(manifest, indent=2, allow_nan=False) + "\n"
    )
    print(f"Complete: {time.monotonic() - start:.1f}s", flush=True)


if __name__ == "__main__":
    main()
