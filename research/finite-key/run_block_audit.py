"""Run Task 2 arithmetic checks and six fixed published-figure comparisons.

Requires the specified published PDF; no figure/parameter fitting is performed.
The plot stroke envelope is a digitisation interval, not a confidence interval.
"""

import argparse
import csv
import hashlib
import importlib.metadata
import json
import math
import platform
import subprocess
from pathlib import Path

import fitz
from audit_blocks import decimal_bb84, paper_information, reference_gg02
from block_models import (
    bb84_block,
    cv_penalties,
    gg02_block,
    trusted_heterodyne_information,
)
from scipy.constants import c, h
from scipy.stats import norm

DIRECTORY = Path(__file__).resolve().parent
ROOT = DIRECTORY.parents[1]


def write_rows(path: Path, rows: list[dict]) -> None:
    with path.open("x", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def figure_interval(
    drawings, curve_index: int, ticks: dict, db: float
) -> tuple[float, float]:
    def midpoint(index, axis):
        rect = drawings[index]["rect"]
        return (rect.x0 + rect.x1) / 2 if axis == "x" else (rect.y0 + rect.y1) / 2

    x0 = midpoint(ticks["x_zero"], "x")
    x4 = midpoint(ticks["x_four_db"], "x")
    y0 = midpoint(ticks["y_one"], "y")
    y1 = midpoint(ticks["y_tenth"], "y")
    x = x0 + (x4 - x0) * db / 4
    crossings = []
    for item in drawings[curve_index]["items"]:
        if item[0] != "l":
            continue
        a, b = item[1:]
        if a.x != b.x and min(a.x, b.x) <= x <= max(a.x, b.x):
            crossings.append(a.y + (x - a.x) * (b.y - a.y) / (b.x - a.x))
    if len(crossings) != 2:
        raise ValueError("Expected two plot-stroke boundaries at fixed benchmark point")
    rates = [10 ** ((y0 - y) / (y1 - y0)) for y in crossings]
    return min(rates), max(rates)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paper_pdf", type=Path)
    parser.add_argument("output_directory", type=Path)
    args = parser.parse_args()
    out = args.output_directory
    out.mkdir(parents=True, exist_ok=False)
    audit = json.loads((DIRECTORY / "block_audit_config.json").read_text())
    cfg = json.loads((DIRECTORY / "workflow_config.json").read_text())
    with (DIRECTORY / "workflow_results/links.csv").open() as stream:
        original = list(csv.DictReader(stream))
    arithmetic = []
    cv_arithmetic = []
    for row in original:
        n, distance = int(row["N"]), float(row["distance_km"])
        settings = json.loads(row["settings"])
        model = bb84_block if row["protocol"] == "BB84" else gg02_block
        result = model(n, distance, cfg["physical"], settings, 1e-10)
        if result.key_bits != int(row["key_bits"]):
            raise AssertionError(
                "Production correction changes recorded link key length"
            )
        if row["protocol"] == "BB84":
            ref = decimal_bb84(n, distance, cfg["physical"], settings, 1e-10)
            discrepancy = abs(result.diagnostics["raw_key_bits"] - ref["raw_key_bits"])
            if discrepancy > audit["bb84_raw_bits_absolute_tolerance"]:
                raise AssertionError("Decimal BB84 agreement failed")
            arithmetic.append(
                {
                    "N": n,
                    "distance_km": distance,
                    "production_bits": result.key_bits,
                    "decimal_bits": ref["key_bits"],
                    "absolute_raw_bit_difference": discrepancy,
                }
            )
        else:
            ref = reference_gg02(n, distance, cfg["physical"], settings, 1e-10)
            discrepancy = abs(result.diagnostics["raw_key_bits"] - ref["raw_key_bits"])
            if discrepancy > audit["cv_raw_bits_absolute_tolerance"]:
                raise AssertionError("Whole GG02 reference agreement failed")
            cv_arithmetic.append(
                {
                    "N": n,
                    "distance_km": distance,
                    "production_bits": result.key_bits,
                    "reference_bits": ref["key_bits"],
                    "absolute_raw_bit_difference": discrepancy,
                }
            )
    write_rows(out / "gg02_reference.csv", cv_arithmetic)
    write_rows(out / "bb84_decimal.csv", arithmetic)
    p = audit["paper"]
    # The original published file is fingerprinted to keep drawing indices safe.
    pdf_hash = hashlib.sha256(args.paper_pdf.read_bytes()).hexdigest()
    if pdf_hash != p["pdf_sha256"]:
        raise ValueError("Paper fingerprint differs; re-inspect figure coordinates")
    with fitz.open(args.paper_pdf) as doc:
        drawings = doc[p["pdf_page_zero_based"]].get_drawings()
    n = p["N"]
    m = n * p["pe_fraction"]
    retained = int(n - m)
    eps = p["elementary_epsilon"]
    w = norm.isf(eps)
    va, eta = p["modulation_variance_snu"], p["eta"]
    electronic = (
        2
        * p["nep_w_per_sqrt_hz"] ** 2
        * p["bandwidth_hz"]
        * p["lo_pulse_seconds"]
        / (2 * h * (c / p["wavelength_m"]) * p["lo_power_w"])
    )
    phase = math.pi * va * p["linewidth_hz"] / p["clock_hz"]
    aep, theta = cv_penalties(
        retained, p["alphabet_size"], p["success_probability"], eps, eps
    )
    benchmarks = []
    for db in p["loss_db_points"]:
        tau = 10 ** (-db / 10)
        thermal = eta * p["background_photons"] + electronic + phase * tau
        variance = 2 * thermal + 2
        tau_lower = tau - 2 * w * math.sqrt(
            (2 * tau * tau + tau * variance / va) / (2 * m)
        )
        thermal_upper = thermal + w * variance / math.sqrt(4 * m)
        setup_lower = electronic + phase * tau_lower
        background_upper = (thermal_upper - setup_lower) / eta
        for trust, index in p["curve_drawing_indices"].items():
            mi, chi = paper_information(
                va, tau_lower, thermal_upper, background_upper, eta, trust
            )
            trusted_setup = setup_lower if trust != "untrusted" else 0
            detector = eta if trust == "loss_and_noise" else 1
            channel = tau_lower / detector
            xi = 2 * (thermal_upper - trusted_setup) / tau_lower
            mi2, chi2 = trusted_heterodyne_information(
                va, channel, xi, detector, trusted_setup
            )
            discrepancy = max(abs(mi - mi2), abs(chi - chi2))
            if discrepancy > audit["covariance_absolute_tolerance"]:
                raise AssertionError("Independent covariance expressions disagree")
            rate = max(
                0,
                p["success_probability"]
                * (retained * (p["beta"] * mi - chi) - aep + theta)
                / n,
            )
            low, high = figure_interval(drawings, index, p["tick_drawing_indices"], db)
            midpoint = math.sqrt(low * high)
            benchmarks.append(
                {
                    "receiver_trust": trust,
                    "total_loss_db": db,
                    "equation_rate_bits_per_use": rate,
                    "figure_stroke_lower": low,
                    "figure_stroke_upper": high,
                    "relative_difference_from_stroke_midpoint": rate / midpoint - 1,
                    "inside_plotted_stroke": bool(low <= rate <= high),
                    "independent_covariance_difference": discrepancy,
                }
            )
    write_rows(out / "published_figure.csv", benchmarks)
    summary = {
        "bb84_cases": len(arithmetic),
        "cv_cases": len(cv_arithmetic),
        "max_cv_raw_bit_difference": max(
            r["absolute_raw_bit_difference"] for r in cv_arithmetic
        ),
        "max_bb84_raw_bit_difference": max(
            r["absolute_raw_bit_difference"] for r in arithmetic
        ),
        "original_link_cases_unchanged": len(original),
        "figure_cases": len(benchmarks),
        "figure_cases_inside_stroke": sum(
            r["inside_plotted_stroke"] for r in benchmarks
        ),
        "figure_match_status": "incomplete; trusted curves disagree with literal published-parameter calculation",
        "parameter_fitting_performed": False,
        "max_covariance_difference": max(
            r["independent_covariance_difference"] for r in benchmarks
        ),
        "paper_electronic_photons": electronic,
        "paper_phase_coefficient": phase,
        "paper_confidence_w": float(w),
        "seed": None,
        "repetitions": 1,
        "method": "deterministic; 60-digit arithmetic and vector plot-stroke intervals",
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    paths = [
        DIRECTORY / name
        for name in (
            "audit_blocks.py",
            "block_models.py",
            "run_block_audit.py",
            "block_audit_config.json",
            "workflow_config.json",
            "workflow_results/links.csv",
        )
    ]
    manifest = {
        "parent_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "config": audit,
        "paper_sha256": pdf_hash,
        "python": platform.python_version(),
        "versions": {
            name: importlib.metadata.version(name)
            for name in ("numpy", "scipy", "pymupdf")
        },
        "source_sha256": {
            str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in paths
        },
        "output_sha256": {
            path.name: hashlib.sha256(path.read_bytes()).hexdigest()
            for path in out.iterdir()
        },
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
