"""Check shared-grid engine identity and disclose targeted-sample concentration."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("comparison", type=Path)
parser.add_argument("run", type=Path)
parser.add_argument("output", type=Path)
args = parser.parse_args()
baseline = pd.read_csv(args.comparison / "research/all-topologies/results/rate_tables.csv")
checks = []
for step in [.25, .125]:
    fine = pd.read_csv(args.run / f"step_{step}" / "rate_tables.csv")
    pairs = baseline.merge(fine, on=["protocol", "clock_hz", "length_km"],
                           suffixes=("_old", "_new"), validate="one_to_one")
    assert len(pairs) == 1800
    maximum = float(np.abs(pairs.rate_bps_old - pairs.rate_bps_new).max())
    assert maximum == 0
    checks.append({"step_km": step, "common_points": len(pairs), "max_absolute_rate_difference": maximum})
exact = pd.read_csv(args.run / "exact_hops.csv")
report = {"shared_grid_checks": checks, "targeted_protocols": sorted(exact.protocol.unique()),
          "targeted_distinct_edge_lengths": int(exact.length_km.nunique()),
          "distinct_engine_inputs": len(exact[["protocol", "clock_hz", "hop_km"]].drop_duplicates())}
args.output.write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report, indent=2))
