"""Verify recorded hashes and independently rerun all 54 link rows serially."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

from run_workflow import ROOT, evaluate_task, write_csv


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw_directory", type=Path)
    parser.add_argument("output_csv", type=Path)
    args = parser.parse_args()
    manifest = json.loads((args.raw_directory / "manifest.json").read_text())
    for name, digest in manifest["source_sha256"].items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Source hash mismatch: {name}")
    for name, digest in manifest["output_sha256"].items():
        if (
            hashlib.sha256((args.raw_directory / name).read_bytes()).hexdigest()
            != digest
        ):
            raise ValueError(f"Output hash mismatch: {name}")
    config = manifest["config"]
    with (args.raw_directory / "links.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    results = [
        evaluate_task(
            (
                r["protocol"],
                int(r["N"]),
                float(r["distance_km"]),
                config["security"]["link_block_total_failure"],
                config,
            )
        )
        for r in rows
    ]
    write_csv(args.output_csv, results)
    if args.output_csv.read_bytes() != (args.raw_directory / "links.csv").read_bytes():
        raise AssertionError("Serial link rerun differs from parallel study")
    print(
        f"Source/output hashes verified; {len(rows)} serial link results byte-identical"
    )


if __name__ == "__main__":
    main()
