"""Independent workbook inventory and maximum-spanning-forest network audit."""

import hashlib
import json
import math
from collections import Counter
from pathlib import Path

import networkx as nx
import numpy as np
import openpyxl
from analyse_optimisation_review import read_results
from run_workflow import load_all, write_csv

DIRECTORY = Path(__file__).resolve().parent


def normalise_id(value):
    return (
        str(int(value))
        if isinstance(value, float) and value.is_integer()
        else str(value)
    )


def inventory(data: Path) -> tuple[list[dict], list[dict], list[dict]]:
    topologies, manifest = load_all(data, 105)
    recorded = json.loads(
        (DIRECTORY / "workflow_results/raw_manifest.json").read_text()
    )
    if manifest != recorded["input_topologies"]:
        raise ValueError("workbooks or loader output differ from baseline")
    rows = []
    for topo, receipt in zip(topologies, manifest, strict=True):
        wb = openpyxl.load_workbook(data / receipt["file"], data_only=True)
        try:
            ns = [s for s in wb.sheetnames if s.lower().startswith("nodes")]
            es = [s for s in wb.sheetnames if s.lower().startswith("edges")]
            if len(ns) != 1 or len(es) != 1:
                raise ValueError("ambiguous workbook sheets")
            nodes = [
                r
                for r in wb[ns[0]].iter_rows(min_row=2, values_only=True)
                if r and r[0] is not None
            ]
            edges = [
                r
                for r in wb[es[0]].iter_rows(min_row=2, values_only=True)
                if any(v is not None for v in r)
            ]
            ids = [normalise_id(r[0]) for r in nodes]
            if len(ids) != len(set(ids)) or ids != topo["node_ids"]:
                raise ValueError("duplicate or reordered node identifiers")
            bad = [
                r
                for r in edges
                if len(r) < 4
                or r[1] is None
                or r[2] is None
                or normalise_id(r[1]) not in ids
                or normalise_id(r[2]) not in ids
            ]
            if bad:
                raise ValueError(f"orphan or incomplete edge rows: {receipt['file']}")
            if any(r[3] is None for r in edges):
                raise ValueError("unreviewed geographic length fallback")
            if len(edges) != len(topo["edges"]) + receipt["removed_zero_self_loops"]:
                raise ValueError("unexplained dropped edge rows")
            pairs = [tuple(sorted(e)) for e in topo["edges"]]
            graph = nx.Graph()
            graph.add_nodes_from(range(len(ids)))
            graph.add_edges_from(pairs)
            rows.append(
                {
                    "topology": topo["name"],
                    "sha256": receipt["sha256"],
                    "nodes": len(ids),
                    "raw_edge_rows": len(edges),
                    "retained_edges": len(pairs),
                    "removed_zero_self_loops": receipt["removed_zero_self_loops"],
                    "parallel_edge_rows": sum(v - 1 for v in Counter(pairs).values()),
                    "retained_self_loops": sum(a == b for a, b in pairs),
                    "components": nx.number_connected_components(graph),
                    "isolated_nodes": len(list(nx.isolates(graph))),
                    "bridges_simple_projection": len(list(nx.bridges(graph))),
                    "original_unordered_pairs": len(ids) * (len(ids) - 1) // 2,
                    "total_native_fibre_km": sum(topo["edge_len_km"]),
                    "minimum_edge_km": min(topo["edge_len_km"]),
                    "maximum_edge_km": max(topo["edge_len_km"]),
                }
            )
        finally:
            wb.close()
    return topologies, manifest, rows


def forest_bottlenecks(n: int, edges: list, rates: list, floor: float) -> np.ndarray:
    """Independent maximum-spanning-forest path implementation, including isolates."""
    if len(edges) != len(rates):
        raise ValueError("edge/rate length mismatch")
    g = nx.Graph()
    g.add_nodes_from(range(n))
    for (a, b), rate in zip(edges, rates, strict=True):
        if not math.isfinite(rate) or rate < 0:
            raise ValueError("invalid edge rate")
        if (
            a != b
            and rate >= floor
            and rate > 0
            and (not g.has_edge(a, b) or rate > g[a][b]["weight"])
        ):
            g.add_edge(a, b, weight=rate)
    tree = nx.maximum_spanning_tree(g)
    out = np.zeros((n, n))
    for source in range(n):
        stack = [(source, -1, math.inf)]
        while stack:
            node, parent, capacity = stack.pop()
            if node != source:
                out[source, node] = capacity
            for nxt, attrs in tree[node].items():
                if nxt != parent:
                    stack.append((nxt, node, min(capacity, attrs["weight"])))
    return out


def audit_task4(topologies: list[dict], raw: Path, output: Path) -> list[dict]:
    manifest = json.loads((raw / "manifest.json").read_text())
    for name in ("hops.csv", "networks.csv", "reaches.csv"):
        if (
            hashlib.sha256((raw / name).read_bytes()).hexdigest()
            != manifest["output_sha256"][name]
        ):
            raise ValueError(f"Task 4 input checksum mismatch: {name}")
    hops = read_results(raw / "hops.csv")
    exact = {
        (r.method, r.protocol, int(r.N), float(r.distance_km)): r.nominal_bits_per_use
        for r in hops.itertuples()
    }
    networks = read_results(raw / "networks.csv")
    lookup = {t["name"]: t for t in topologies}
    rows = []
    for r in networks[networks.method == "tight"].itertuples():
        topo = lookup[r.topology]
        clock = manifest["baseline"]["network_study"]["clock_regimes"][r.clock_regime][
            r.protocol
        ]
        n = int(clock * r.acquisition_seconds)
        rates = []
        systems = 0
        for length in topo["edge_len_km"]:
            count = 1 if r.mode == "direct" else math.ceil(length / r.reach_km)
            rate = (
                0.0
                if r.mode == "direct" and length > r.reach_km
                else exact[("tight", r.protocol, n, float(length / count))] * clock
            )
            rates.append(rate if rate >= 256 else 0.0)
            systems += count
        values = forest_bottlenecks(len(topo["node_ids"]), topo["edges"], rates, 256)[
            np.triu_indices(len(topo["node_ids"]), 1)
        ]
        observed = [
            float(values.mean()),
            float(np.mean(values > 0)),
            float(np.mean(np.array(rates) > 0)),
            systems,
            systems - len(rates),
        ]
        expected = [
            r.mean_pair_bps_including_zero,
            r.pair_coverage,
            r.edge_coverage,
            r.physical_hop_systems,
            r.inserted_trusted_sites,
        ]
        if not np.allclose(observed, expected, rtol=1e-12, atol=1e-9):
            raise ArithmeticError(
                f"independent network mismatch: {r.topology} {r.clock_regime} {r.protocol} {r.mode}"
            )
        if not math.isclose(
            systems * manifest["network_link_block_epsilon"],
            r.model_failure_union_excluding_authentication,
            rel_tol=1e-14,
        ):
            raise ArithmeticError("composition budget mismatch")
        rows.append(
            {
                "topology": r.topology,
                "clock_regime": r.clock_regime,
                "protocol": r.protocol,
                "mode": r.mode,
                "unordered_pairs": len(values),
                "reachable_pairs": int(sum(values > 0)),
                "mean_pair_bps_including_zero": observed[0],
                "systems": systems,
                "inserted_sites": observed[-1],
                "absolute_mean_rate_difference": abs(observed[0] - expected[0]),
            }
        )
    write_csv(output / "network_audit.csv", rows)
    return rows
