"""Verify complete Task 5 evidence and retain compact, reconstructible tables."""

import argparse
import ast
import hashlib
import json
import shutil
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
from analyse_optimisation_review import read_results

DIRECTORY = Path(__file__).resolve().parent
ROOT = DIRECTORY.parents[1]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def executable_ast(source):
    tree = ast.parse(source)
    if (
        tree.body
        and isinstance(tree.body[0], ast.Expr)
        and isinstance(tree.body[0].value, ast.Constant)
        and isinstance(tree.body[0].value.value, str)
    ):
        tree.body.pop(0)
    return ast.dump(tree, include_attributes=False)


def normalise_svg(path: Path) -> None:
    """Remove generated trailing whitespace without changing SVG structure/data."""
    original = path.read_text()
    cleaned = "\n".join(line.rstrip() for line in original.splitlines()) + "\n"

    def structure(node):
        return (
            node.tag,
            sorted((k, " ".join(v.split())) for k, v in node.attrib.items()),
            " ".join((node.text or "").split()),
            [structure(child) for child in node],
        )

    require(
        structure(ET.fromstring(original)) == structure(ET.fromstring(cleaned)),
        "SVG whitespace normalisation changed structure",
    )
    path.write_text(cleaned)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw_directory", type=Path)
    parser.add_argument("analysis_directory", type=Path)
    parser.add_argument("output_directory", type=Path)
    args = parser.parse_args()
    raw = args.raw_directory
    analysis = args.analysis_directory
    m = json.loads((raw / "manifest.json").read_text())
    a = json.loads((analysis / "analysis_manifest.json").read_text())
    cfg = m["config"]
    for name, digest in m["source_sha256"].items():
        require(
            hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest,
            f"source changed: {name}",
        )
    for name, digest in m["output_sha256"].items():
        require(
            hashlib.sha256((raw / name).read_bytes()).hexdigest() == digest,
            f"raw output changed: {name}",
        )
    require(
        hashlib.sha256((raw / "manifest.json").read_bytes()).hexdigest()
        == a["run_manifest_sha256"],
        "run/analysis receipt mismatch",
    )
    require(
        hashlib.sha256((DIRECTORY / "analyse_network_cost.py").read_bytes()).hexdigest()
        == a["analysis_source_sha256"],
        "analysis source changed",
    )
    for name, digest in a["output_sha256"].items():
        require(
            hashlib.sha256((analysis / name).read_bytes()).hexdigest() == digest,
            f"analysis output changed: {name}",
        )
    old = json.loads((DIRECTORY / "workflow_results/raw_manifest.json").read_text())
    require(
        m["input_topologies"] == old["input_topologies"], "not the original 105 inputs"
    )
    require(
        m["baseline"] == json.loads((DIRECTORY / "workflow_config.json").read_text()),
        "physical baseline changed",
    )
    require(
        m["block_epsilon"]
        == cfg["network_failure_target_excluding_authentication"]
        / cfg["network_block_reserve"],
        "incorrect block budget",
    )
    for name in ("Cost/cost_common.py", "Networks/net_common.py"):
        earlier = subprocess.check_output(
            ["git", "show", f"{m['parent_commit']}:{name}"], cwd=ROOT, text=True
        )
        require(
            executable_ast(earlier) == executable_ast((ROOT / name).read_text()),
            f"legacy executable code changed: {name}",
        )
    frame = read_results(analysis / "costs.csv")
    prices = read_results(analysis / "price_sensitivity.csv")
    keys = [
        "topology",
        "clock_regime",
        "setting_step_km",
        "parallel_cap",
        "demand_id",
        "site_price_cv_units",
    ]
    expected = (
        105 * 2 * 2 * 2 * len(m["demands_bps"]) * len(cfg["site_cost_cv_system_units"])
    )
    require(
        len(frame) == expected and not frame.duplicated(keys).any(),
        "incomplete or duplicate cost cases",
    )
    for _, group in frame.groupby(keys[1:]):
        require(group.topology.nunique() == 105, "missing topology")
    require(
        len(prices) == len(frame) * len(cfg["system_price_ratios"])
        and not prices.duplicated(keys + ["system_price_ratio"]).any(),
        "incomplete price cases",
    )
    price_keys = [key for key in keys if key != "setting_step_km"] + [
        "system_price_ratio"
    ]
    price_pairs = prices[
        prices.setting_step_km == max(cfg["setting_grid_steps_km"])
    ].merge(
        prices[prices.setting_step_km == min(cfg["setting_grid_steps_km"])],
        on=price_keys,
        suffixes=("_coarse", "_fine"),
        validate="one_to_one",
    )
    price_resolution = {
        "paired_cases": len(price_pairs),
        "winner_changes": int(
            (price_pairs.winner_coarse != price_pairs.winner_fine).sum()
        ),
        "maximum_relative_cost_change_BB84": float(
            (price_pairs.BB84_cost_fine / price_pairs.BB84_cost_coarse - 1).abs().max()
        ),
        "maximum_relative_cost_change_GG02": float(
            (price_pairs.GG02_cost_fine / price_pairs.GG02_cost_coarse - 1).abs().max()
        ),
    }
    for p in ("BB84", "GG02"):
        require(
            (
                frame[p + "_cost_R1"]
                == frame[p + "_systems"]
                + frame.site_price_cv_units * frame[p + "_inserted_sites"]
            ).all(),
            "bill arithmetic mismatch",
        )
        require(
            (frame[p + "_min_capacity_bps_R1"] >= frame.demand_bps).all(),
            "capacity shortfall",
        )
        require(
            (frame.loc[frame.parallel_cap == 8, p + "_max_parallel_R1"] <= 8).all(),
            "channel limit exceeded",
        )
    require(
        (
            frame.maximum_reported_model_failure_union
            <= cfg["network_failure_target_excluding_authentication"]
        ).all(),
        "network model budget exceeded",
    )
    require(
        np.isfinite(frame.select_dtypes(include=[np.number])).all().all(),
        "nonfinite cost results",
    )
    zero = frame[frame.site_price_cv_units == 0]
    ratio = zero.GG02_systems / zero.BB84_systems
    require(
        (
            (zero.break_even_lower <= ratio + 1e-12)
            & (zero.break_even_upper >= ratio - 1e-12)
        ).all(),
        "zero-site analytic crossing failed",
    )
    require(
        (frame.break_even_status == "bracketed").all(),
        "censored break-even requires separate handling",
    )
    audit = read_results(raw / "network_audit.csv")
    require(len(audit) == 840, "incomplete independent network audit")
    # The full cube remains in the raw analysis directory. The primary cube and
    # exact changed-row overlay retain every field needed for the reported cost claims.
    out = args.output_directory
    out.mkdir(parents=True, exist_ok=False)
    fine = frame[frame.setting_step_km == min(cfg["setting_grid_steps_km"])]
    columns = [
        "topology",
        "clock_regime",
        "demand_id",
        "demand_bps",
        "site_price_cv_units",
        "BB84_systems",
        "GG02_systems",
        "BB84_inserted_sites",
        "GG02_inserted_sites",
        "winner_R1",
        "break_even_lower",
        "break_even_upper",
        "BB84_quantum_fibre_km_R1",
        "GG02_quantum_fibre_km_R1",
        "maximum_reported_model_failure_union",
    ]
    primary = (
        fine[fine.parallel_cap == 0][columns]
        .sort_values(keys[:2] + ["demand_id", "site_price_cv_units"])
        .reset_index(drop=True)
    )
    limited = (
        fine[fine.parallel_cap == 8][columns]
        .sort_values(keys[:2] + ["demand_id", "site_price_cv_units"])
        .reset_index(drop=True)
    )
    require(
        primary.iloc[:, :5].equals(limited.iloc[:, :5]), "channel scenario key mismatch"
    )
    changed = (primary != limited).any(axis=1)
    primary.to_csv(out / "primary_costs.csv", index=False, lineterminator="\n")
    limited[changed].to_csv(
        out / "eight_channel_changes.csv", index=False, lineterminator="\n"
    )
    rebuilt = primary.copy()
    rebuilt.loc[changed] = limited[changed]
    require(
        rebuilt.equals(limited),
        "channel overlay does not reconstruct the limited scenario",
    )
    resolution = read_results(analysis / "resolution_comparison.csv")
    resolution[
        (resolution.BB84_relative_cost_change != 0)
        | (resolution.GG02_relative_cost_change != 0)
        | (resolution.relative_break_even_change != 0)
    ].to_csv(out / "resolution_changes.csv", index=False, lineterminator="\n")
    ckeys = [
        "topology",
        "clock_regime",
        "parallel_cap",
        "demand_id",
        "site_price_cv_units",
    ]
    paired = frame[frame.setting_step_km == max(cfg["setting_grid_steps_km"])].merge(
        fine, on=ckeys, suffixes=("_coarse", "_fine"), validate="one_to_one"
    )
    close = (paired.BB84_cost_R1_fine - paired.GG02_cost_R1_fine).abs() <= cfg[
        "cost_resolution_relative_tolerance"
    ] * np.maximum(paired.BB84_cost_R1_fine, paired.GG02_cost_R1_fine)
    exceptional = paired[
        close | (paired.winner_R1_coarse != paired.winner_R1_fine)
    ].copy()
    exceptional["within_one_percent_cost_margin"] = close.loc[exceptional.index]
    exceptional[
        ckeys
        + [
            "BB84_cost_R1_coarse",
            "GG02_cost_R1_coarse",
            "BB84_cost_R1_fine",
            "GG02_cost_R1_fine",
            "winner_R1_coarse",
            "winner_R1_fine",
            "within_one_percent_cost_margin",
        ]
    ].to_csv(
        out / "close_or_policy_sensitive_cases.csv", index=False, lineterminator="\n"
    )
    grouped = (
        prices[prices.setting_step_km == min(cfg["setting_grid_steps_km"])]
        .groupby(
            [
                "clock_regime",
                "parallel_cap",
                "demand_id",
                "site_price_cv_units",
                "system_price_ratio",
                "winner",
            ]
        )
        .size()
        .unstack(fill_value=0)
        .reset_index()
    )
    grouped.to_csv(out / "price_summary.csv", index=False, lineterminator="\n")
    for name in (
        "scenario_summary.csv",
        "duplicate_row_sensitivity.csv",
        "rate_policy_checks.csv",
        "cost_tradeoffs.svg",
        "summary.json",
        "analysis_manifest.json",
    ):
        shutil.copyfile(analysis / name, out / name)
    for name in ("topology_inventory.csv", "network_audit.csv", "anchors.csv"):
        shutil.copyfile(raw / name, out / name)
    shutil.copyfile(raw / "manifest.json", out / "run_manifest.json")
    normalise_svg(out / "cost_tradeoffs.svg")
    verification = {
        "svg_normalisation": "Trailing line whitespace removed; parsed SVG structure and data unchanged. The analysis receipt hashes the raw SVG; retained hashes describe this normalised copy.",
        "price_resolution_at_declared_ratios": price_resolution,
        "cost_cases": len(frame),
        "price_cases": len(prices),
        "topologies": 105,
        "independent_network_cases": len(audit),
        "primary_cost_rows": len(primary),
        "eight_channel_overlay_rows": int(changed.sum()),
        "overlay_reconstruction_exact": True,
        "close_or_policy_sensitive_cases": len(exceptional),
        "within_one_percent_margin": int(close.sum()),
        "checks": "source/input/output hashes; unchanged physical baseline and legacy executable ASTs; case coverage; exact bills; nominal capacities; channel/budget constraints; zero-site analytic crossing; channel overlay reconstruction",
        "raw_directory": str(raw),
        "analysis_directory": str(analysis),
        "packaging_source_sha256": hashlib.sha256(
            Path(__file__).read_bytes()
        ).hexdigest(),
        "retained_sha256": {
            p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(out.iterdir())
        },
    }
    (out / "verification.json").write_text(json.dumps(verification, indent=2) + "\n")
    print(
        json.dumps(
            {k: v for k, v in verification.items() if k != "retained_sha256"}, indent=2
        )
    )


if __name__ == "__main__":
    main()
