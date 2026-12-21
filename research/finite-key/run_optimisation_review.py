"""Task 4: fixed-domain resolution, separate domain sensitivity, all-105 ranking.

Outputs are created exclusively. Full hop/settings records stay in the run
folder; compact audit tables may be committed. No baseline is overwritten.
"""

import argparse
import hashlib
import importlib.metadata
import json
import math
import os
import platform
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
from optimisation import Search, paired_search, refined_config, validate_audit
from run_workflow import load_all, optimise, widest_path_rates, write_csv

DIRECTORY = Path(__file__).resolve().parent
ROOT = DIRECTORY.parents[1]


def selected_row(selection, protocol, n, distance, method):
    return {
        "protocol": protocol,
        "N": n,
        "distance_km": distance,
        "method": method,
        "nominal_bits_per_use": selection.result.expected_bits_per_use,
        "key_bits": selection.result.key_bits,
        "settings": selection.settings,
        "normalised": json.dumps(selection.normalised),
        "calls": selection.calls,
        "solver_success": selection.solver_success,
        "solver_message": selection.solver_message,
    }


def link_task(task):
    protocol, n, distance, epsilon, config, audit = task
    rows = []
    for level in audit["grid_levels"]:
        r, settings = optimise(
            protocol, n, distance, epsilon, refined_config(config, protocol, level)
        )
        rows.append(
            {
                "protocol": protocol,
                "N": n,
                "distance_km": distance,
                "method": f"grid_{level}",
                "nominal_bits_per_use": r.expected_bits_per_use,
                "key_bits": r.key_bits,
                "settings": settings,
                "normalised": "",
                "calls": "",
                "solver_success": "",
                "solver_message": "",
            }
        )
    search = Search(protocol, n, distance, epsilon, config)
    for label in ("standard", "tight"):
        s = search.solve(audit["solver"][label])
        rows.append(selected_row(s, protocol, n, distance, label))
    s = search.solve(audit["solver"]["tight"], start=np.full(len(search.bounds), 0.5))
    rows.append(selected_row(s, protocol, n, distance, "independent_start"))
    wider = Search(
        protocol, n, distance, epsilon, config, audit["wider_domain"][protocol]
    )
    # Include the best fixed-domain design, so wider-domain gain cannot hide a
    # search failure that discarded a previously attainable setting.
    wider.seed()
    wider.objective(wider.encode(s.settings))
    w = wider.solve(audit["solver"]["tight"])
    rows.append(selected_row(w, protocol, n, distance, "wider_domain"))
    return rows


def hop_task(task):
    protocol, n, distance, epsilon, config, audit = task
    lo, hi = paired_search(protocol, n, distance, epsilon, config, audit)
    return [
        selected_row(s, protocol, n, distance, method)
        for s, method in ((lo, "standard"), (hi, "tight"))
    ]


def network_rows(topologies, config, reaches, exact, epsilon, hop_cap):
    """Same independent-pair and equal-subdivision abstraction as baseline."""
    rows = []
    net = config["network_study"]
    for method in ("standard", "tight"):
        for topo in topologies:
            for regime, clocks in net["clock_regimes"].items():
                for protocol, clock in clocks.items():
                    n = int(net["duration_seconds"] * clock)
                    span = reaches[(method, protocol, n)]
                    for mode in ("direct", "reach_relays"):
                        rates, systems = [], 0
                        for length in topo["edge_len_km"]:
                            hops = 1 if mode == "direct" else math.ceil(length / span)
                            if mode == "direct" and length > span:
                                rate = 0.0
                            else:
                                rate = (
                                    exact[(method, protocol, n, float(length / hops))]
                                    * clock
                                )
                            if mode == "reach_relays" and rate < net["floor_bps"]:
                                raise ArithmeticError(
                                    "refined relay below declared operational floor"
                                )
                            rates.append(rate if rate >= net["floor_bps"] else 0.0)
                            systems += hops
                        if systems > hop_cap:
                            raise ArithmeticError("network composition budget exceeded")
                        nodes = len(topo["node_ids"])
                        pairs = widest_path_rates(
                            nodes, topo["edges"], rates, floor=net["floor_bps"]
                        )
                        values = pairs[np.triu_indices(nodes, k=1)]
                        rows.append(
                            {
                                "method": method,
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
                                "acquisition_seconds": net["duration_seconds"],
                                "model_failure_union_excluding_authentication": systems
                                * epsilon,
                            }
                        )
    return rows


def reach_geometry(
    topologies: list[dict], brackets: list[dict], budget_km: float
) -> list[dict]:
    """Discrete reach sensitivity; the budget band is not an error confidence interval."""
    rows = []
    for bracket in brackets:
        lo, hi = bracket["reach_lower_km"], bracket["reach_upper_km"]
        if not 0 < budget_km < lo <= hi:
            raise ValueError("invalid reach geometry bracket or sensitivity band")
        for topo in topologies:
            lengths = topo["edge_len_km"]
            rows.append(
                {
                    "method": bracket["method"],
                    "protocol": bracket["protocol"],
                    "N": bracket["N"],
                    "topology": topo["name"],
                    "bisection_direct_ambiguous_edges": sum(
                        lo < x <= hi for x in lengths
                    ),
                    "bisection_relay_ambiguous_edges": sum(
                        math.ceil(x / lo) != math.ceil(x / hi) for x in lengths
                    ),
                    "budget_km": budget_km,
                    "budget_direct_sensitive_edges": sum(
                        lo - budget_km < x <= hi + budget_km for x in lengths
                    ),
                    "budget_relay_sensitive_edges": sum(
                        math.ceil(x / (lo - budget_km))
                        != math.ceil(x / (hi + budget_km))
                        for x in lengths
                    ),
                    "systems_at_lower_budget_reach": sum(
                        math.ceil(x / (lo - budget_km)) for x in lengths
                    ),
                    "systems_at_upper_budget_reach": sum(
                        math.ceil(x / (hi + budget_km)) for x in lengths
                    ),
                }
            )
    return rows


def main():
    started = time.monotonic()
    started_utc = datetime.now(UTC).isoformat()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data_directory", type=Path)
    parser.add_argument("output_directory", type=Path)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--links-only", action="store_true")
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("workers must be positive")
    audit = json.loads((DIRECTORY / "optimisation_config.json").read_text())
    validate_audit(audit)
    config = json.loads((DIRECTORY / audit["baseline_config"]).read_text())
    args.output_directory.mkdir(parents=True, exist_ok=False)
    out = args.output_directory
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        tasks = [
            (
                p,
                n,
                float(d),
                config["security"]["link_block_total_failure"],
                config,
                audit,
            )
            for p in ("BB84", "GG02")
            for n in config["link_study"]["emitted_blocks"]
            for d in config["link_study"]["distances_km"]
        ]
        links = [
            row for group in pool.map(link_task, tasks, chunksize=1) for row in group
        ]
        write_csv(out / "links.csv", links)
        print(
            f"Link audit: {len(tasks)} cases; {time.monotonic() - started:.1f}s",
            flush=True,
        )
        inputs, reaches, brackets, curves, hops = [], {}, [], [], []
        hop_cap, epsilon = None, None
        if not args.links_only:
            net = config["network_study"]
            topologies, inputs = load_all(args.data_directory, net["topology_count"])
            baseline_manifest = json.loads(
                (DIRECTORY / "workflow_results/raw_manifest.json").read_text()
            )
            if inputs != baseline_manifest["input_topologies"]:
                raise ValueError("topology inputs differ from the recorded baseline")
            hop_cap = max(
                sum(math.ceil(d / net["distance_step_km"]) for d in t["edge_len_km"])
                for t in topologies
            )
            epsilon = net["failure_target_excluding_authentication"] / hop_cap
            deployments = sorted(
                {
                    (p, int(clock * net["duration_seconds"]), clock)
                    for clocks in net["clock_regimes"].values()
                    for p, clock in clocks.items()
                }
            )
            for protocol, n, clock in deployments:
                distances = np.arange(
                    0,
                    net["max_distance_km"] + audit["curve_step_km"] / 2,
                    audit["curve_step_km"],
                )
                groups = list(
                    pool.map(
                        hop_task,
                        [
                            (protocol, n, float(d), epsilon, config, audit)
                            for d in distances
                        ],
                        chunksize=1,
                    )
                )
                curves.extend(row for group in groups for row in group)
                for index, method in enumerate(("standard", "tight")):
                    rates = np.array(
                        [g[index]["nominal_bits_per_use"] * clock for g in groups]
                    )
                    if np.any(np.diff(rates) > 1e-7 * max(1.0, rates.max())):
                        raise ArithmeticError(
                            "nonmonotone sampled curve; reach search requires review"
                        )
                    alive = np.flatnonzero(rates >= net["floor_bps"])
                    if not len(alive) or alive[-1] == len(distances) - 1:
                        raise ArithmeticError("reach not bracketed")
                    lo, hi = (
                        float(distances[alive[-1]]),
                        float(distances[alive[-1] + 1]),
                    )
                    while hi - lo > audit["reach_bisection_km"]:
                        mid = (lo + hi) / 2
                        group = hop_task((protocol, n, mid, epsilon, config, audit))
                        curves.extend(group)
                        if (
                            group[index]["nominal_bits_per_use"] * clock
                            >= net["floor_bps"]
                        ):
                            lo = mid
                        else:
                            hi = mid
                    reaches[(method, protocol, n)] = lo
                    brackets.append(
                        {
                            "method": method,
                            "protocol": protocol,
                            "N": n,
                            "clock_hz": clock,
                            "reach_lower_km": lo,
                            "reach_upper_km": hi,
                            "floor_bps": net["floor_bps"],
                        }
                    )
                    print(
                        f"{protocol} N={n} {method} reach=[{lo:.6f},{hi:.6f}] km",
                        flush=True,
                    )
            write_csv(out / "reaches.csv", brackets)
            write_csv(out / "curves.csv", curves)
            write_csv(
                out / "reach_geometry.csv",
                reach_geometry(topologies, brackets, audit["tolerances"]["reach_km"]),
            )
            requests = set()
            for (method, p, n), span in reaches.items():
                for topo in topologies:
                    for length in topo["edge_len_km"]:
                        if length <= span:
                            requests.add((p, n, float(length)))
                        requests.add((p, n, float(length / math.ceil(length / span))))
            tasks = [(p, n, d, epsilon, config, audit) for p, n, d in sorted(requests)]
            for i, group in enumerate(pool.map(hop_task, tasks, chunksize=8), 1):
                hops.extend(group)
                if i % 500 == 0:
                    print(
                        f"Exact hops: {i}/{len(tasks)}; elapsed {time.monotonic() - started:.1f}s",
                        flush=True,
                    )
            write_csv(out / "hops.csv", hops)
            exact = {
                (r["method"], r["protocol"], r["N"], r["distance_km"]): r[
                    "nominal_bits_per_use"
                ]
                for r in hops
            }
            networks = network_rows(
                topologies, config, reaches, exact, epsilon, hop_cap
            )
            write_csv(out / "networks.csv", networks)
    files = [
        DIRECTORY / p
        for p in (
            "block_models.py",
            "run_workflow.py",
            "optimisation.py",
            "run_optimisation_review.py",
            "optimisation_config.json",
            "workflow_config.json",
        )
    ]
    files.extend(
        ROOT / "Networks" / name for name in ("topo_loader.py", "topo_direct.py")
    )
    manifest = {
        "parent_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "command": sys.argv,
        "configuration": audit,
        "baseline": config,
        "input_topologies": inputs,
        "python": platform.python_version(),
        "platform": platform.platform(),
        "versions": {
            name: importlib.metadata.version(name)
            for name in ("numpy", "scipy", "openpyxl", "pandas", "qosst-skr")
        },
        "workers": args.workers,
        "started_utc": started_utc,
        "thread_environment": {
            k: os.environ.get(k)
            for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS")
        },
        "hop_cap": hop_cap,
        "network_link_block_epsilon": epsilon,
        "elapsed_seconds": time.monotonic() - started,
        "seeds": [],
        "statistical_method": "deterministic paired numerical comparisons; no sampling or confidence intervals",
        "source_sha256": {
            str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in files
        },
        "output_sha256": {
            p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(out.glob("*.csv"))
        },
    }
    (out / "manifest.json").write_text(
        json.dumps(manifest, indent=2, allow_nan=False) + "\n"
    )
    print(f"Finished in {manifest['elapsed_seconds']:.1f}s", flush=True)


if __name__ == "__main__":
    main()
