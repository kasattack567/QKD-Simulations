"""Reduce raw timing/integration runs to compact, reviewable tables."""
import argparse
import csv
import json
import statistics
from pathlib import Path


def write_csv(path, rows):
    with path.open("x", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--timings", type=Path, required=True)
    parser.add_argument("--upstream", type=Path, required=True)
    parser.add_argument("--dense", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    with args.timings.open() as stream:
        timings = list(csv.DictReader(stream))
    totals, grouped = {}, {}
    for row in timings:
        key = (row["repetition"], row["backend"])
        totals[key] = totals.get(key, 0.0) + float(row["seconds"])
        grouped.setdefault((row["case"], row["backend"]), []).append(row)
    write_csv(args.output / "timing_repetitions.csv", [
        {"repetition": rep, "backend": backend, "seconds": seconds}
        for (rep, backend), seconds in sorted(totals.items())
    ])
    cases = []
    for case in sorted({k[0] for k in grouped}, key=int):
        row = {"case": case}
        for backend in ("upstream", "dense"):
            samples = grouped[case, backend]
            rates = {float(s["rate"]) for s in samples}
            if len(rates) != 1:
                raise ValueError(f"Non-deterministic rates for {case}/{backend}")
            row[backend] = rates.pop()
            row[backend + "_median_s"] = statistics.median(
                float(s["seconds"]) for s in samples
            )
            row[backend + "_reachable"] = int(samples[0]["reachable"])
        row.update({k: samples[0][k] for k in (
            "L_km", "eta", "dark_pergate", "qber", "f_ec", "alpha"
        )})
        cases.append(row)
    write_csv(args.output / "optimizer_cases.csv", cases)

    runs = [[json.loads(line) for line in path.read_text().splitlines()]
            for path in (args.upstream, args.dense)]
    for run in runs:
        if run[-1].get("completed") != 105:
            raise ValueError("Expected a complete 105-topology run")
    for key in ("floor_bps", "clock_hz", "packages", "reuse_exact_rates"):
        if runs[0][0]["meta"][key] != runs[1][0]["meta"][key]:
            raise ValueError(f"Mismatched run setting: {key}")
    maps = [{r["file"]: r for r in run if "file" in r} for run in runs]
    if len(maps[0]) != 105 or maps[0].keys() != maps[1].keys():
        raise ValueError("Missing or mismatched topology inventory")
    output = []
    for name in sorted(maps[0]):
        first, second = maps[0][name], maps[1][name]
        if first["sha256"] != second["sha256"]:
            raise ValueError(f"Input changed: {name}")
        case_maps = [{(c["protocol"], c["mode"]): c["result"] for c in r["cases"]}
                     for r in (first, second)]
        expected = {(p, m) for p in ("dv", "cv_het") for m in ("direct", "relay")}
        if any(set(m) != expected for m in case_maps):
            raise ValueError(f"Invalid case inventory: {name}")
        for protocol, mode in sorted(expected):
            a, b = (m[protocol, mode] for m in case_maps)
            rate = "avg_pair_rate_bps" if mode == "direct" else "avg_rate"
            other_rate = "avg_pair_rate_channel" if mode == "direct" else rate
            same = all(a[k] == b[k] for k in a if k not in (rate, other_rate))
            output.append({
                "topology": name, "protocol": protocol, "mode": mode,
                "input_sha256": first["sha256"], "non_rate_metrics_equal": int(same),
                "upstream_bps": a[rate], "dense_bps": b[rate],
                "relative_difference": (b[rate] - a[rate]) / a[rate] if a[rate] else 0.0,
            })
            if a[rate] == 0 and b[rate] != 0:
                raise ValueError(f"Zero/nonzero rate changed: {name}")
    write_csv(args.output / "topology_comparison.csv", output)
    print(json.dumps({"cases": len(cases), "topology_cases": len(output),
                      "non_rate_differences": sum(not r["non_rate_metrics_equal"]
                                                  for r in output)}, indent=2))


if __name__ == "__main__":
    main()
