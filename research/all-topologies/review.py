"""Check recorded fingerprints and cost-curve overlap after all outputs exist."""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def main():
    output = Path(sys.argv[1])
    root = Path(__file__).resolve().parents[2]
    metadata = json.loads((output / "metadata.json").read_text())
    assert metadata["status"] == "complete"
    checked_sources = 0
    for name, expected in metadata["source_sha256"].items():
        if name.startswith("external/"):
            continue  # External dependencies have pinned revisions in README.
        assert hashlib.sha256((root / name).read_bytes()).hexdigest() == expected, name
        checked_sources += 1
    costs = pd.read_csv(output / "costs.csv")
    curves = pd.read_csv(output / "cost_curves.csv")
    config = json.loads((Path(__file__).with_name("curve_config.json")).read_text())
    assert len(curves) == 8610
    assert (curves.groupby(["regime", "dv_over_cv_price"]).size() == 105).all()
    assert not curves.duplicated(["topology", "regime", "dv_over_cv_price"]).any()
    at_one = curves[curves.dv_over_cv_price == 1]
    matching = costs[(costs.demand_bps == config["demand_bps"]) &
                     (costs.site_cost_cv_units == config["site_cost_cv_units"])]
    paired = matching.merge(at_one, on=["topology", "regime"], validate="one_to_one")
    assert len(paired) == 210
    for name in ["dv_systems", "dv_relays", "cv_systems", "cv_relays"]:
        assert (paired[name] == paired[f"{name}_at_R1"]).all()
    assert np.allclose(paired.fractional_cost_difference,
                       paired.fractional_cost_difference_at_R1, rtol=1e-12, atol=1e-12)
    spread = pd.read_csv(output / "cost_spread.csv")
    assert ((spread.above_parity + spread.at_parity + spread.below_parity) == 105).all()
    sanet = costs[(costs.topology == "TOP_97_SANET.xlsx") & (costs.demand_bps == 1e4)]
    assert (sanet.fractional_cost_difference_at_R1 == 0).all()
    assert (spread[spread.demand_bps == 1e4].at_parity == 1).all()
    record = {"source_fingerprints_checked": checked_sources,
              "curve_rows": len(curves), "curve_surface_overlap_cases": len(paired),
              "resource_counts_equal": True, "costs_equal_to_1e_minus12_relative": True,
              "parity_tie_regression": "pass"}
    (output / "review.json").write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps(record, indent=2))


if __name__ == "__main__":
    main()
