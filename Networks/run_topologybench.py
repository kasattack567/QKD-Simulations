"""Run native-scale matched-clock direct and reach-relay analyses on TopologyBench.
Each workbook is processed independently to avoid cross-network cache-order effects.
The Oxford zero-length self-loop is removed explicitly from analysed edges.
"""
import argparse
import concurrent.futures
import hashlib
import functools
import json
from pathlib import Path
import time
import importlib.metadata

import net_common as net
import topo_loader
import topo_direct
import topo_realscale_relays as relay

def init_worker(reuse_exact_rates):
    # Keep rounded per-case caches unchanged; memoise identical engine calls only.
    if reuse_exact_rates:
        net.dv_rate = functools.lru_cache(maxsize=65536)(net.dv_rate)
        net.cv_rate = functools.lru_cache(maxsize=65536)(net.cv_rate)

def run(path):
    path = Path(path)
    start = time.perf_counter()
    topo = topo_loader.load_topology(path.name, str(path.parent))
    removed = []
    for i, ((u, v), length) in enumerate(zip(topo["edges"], topo["edge_len_km"])):
        if length <= 0:
            if path.name == "TOP_77_OXFORD.xlsx" and u == v and length == 0:
                removed.append(i)
            else:
                raise ValueError(f"Invalid edge length in {path.name}: {length}")
    for i in reversed(removed):
        topo["edges"].pop(i)
        topo["edge_len_km"].pop(i)
    cases = []
    for protocol in ("dv", "cv_het"):
        for mode in ("direct", "relay"):
            net._RATE_CACHE.clear()
            net._SPAN_CACHE.clear()
            t = time.perf_counter()
            result = topo_direct.analyse(path.name, topo, protocol) if mode == "direct" else relay.analyse(topo, protocol, criterion="reach")
            cases.append(dict(protocol=protocol, mode=mode, seconds=time.perf_counter()-t, result=result))
    return dict(file=path.name, sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                removed_zero_self_loops=len(removed), seconds=time.perf_counter()-start, cases=cases)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--workers", type=int, default=1)
    p.add_argument("--reuse-exact-rates", action="store_true", help="Memoise identical engine calls within a worker")
    args = p.parse_args()
    if net.clock_hz("dv") != 1e9 or net.clock_hz("cv_het") != 1e9:
        p.error("Direct analysis pins matched 1 GHz clocks")
    paths = sorted(args.data.glob("TOP_*.xlsx"), key=lambda x: int(x.name.split("_")[1]))
    if not paths:
        p.error("No workbooks found")
    t = time.perf_counter()
    cases = []
    with args.output.open("x") as f:
        meta = dict(floor_bps=net.REACHABLE_BPS, clock_hz=1e9, workers=args.workers, reuse_exact_rates=args.reuse_exact_rates,
                    packages={k:importlib.metadata.version(k) for k in ("numpy","scipy","qosst-skr","tno.quantum.communication.qkd_key_rate")})
        f.write(json.dumps({"meta":meta})+"\n"); f.flush()
        with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers, initializer=init_worker, initargs=(args.reuse_exact_rates,)) as pool:
            for result in pool.map(run, paths):
                cases.append(result)
                f.write(json.dumps(result, allow_nan=False)+"\n"); f.flush()
                print(f"{len(cases)}/{len(paths)} {result['file']} {result['seconds']:.2f}s",flush=True)
        f.write(json.dumps({"total_seconds":time.perf_counter()-t, "completed":len(cases)})+"\n")
if __name__ == "__main__":
    main()
