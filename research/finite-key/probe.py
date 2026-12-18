"""Read-only audit of installed finite-key support; never certifies a key rate."""
import argparse
import ast
import hashlib
import importlib.metadata
import inspect
import json
import platform
import sys
import textwrap
import warnings
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "Parameter_sensitivity"))
import qosst_skr
import sens_common as baseline
from tno.quantum.communication.qkd_key_rate.quantum import standard_detector
from tno.quantum.communication.qkd_key_rate.quantum.bb84 import (
    BB84FiniteKeyRateEstimate,
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    config_file = Path(__file__).with_name("probe_config.json")
    config = json.loads(config_file.read_text())
    source = inspect.getsource(BB84FiniteKeyRateEstimate.compute_rate)
    constants = {}
    for node in ast.walk(ast.parse(textwrap.dedent(source))):
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant):
            for target in node.targets:
                if isinstance(target, ast.Name) and (target.id.startswith("epsilon") or target.id == "probability_abort"):
                    constants[target.id] = node.value.value
    detector = standard_detector.customise(
        efficiency_party=baseline.DV_EFFICIENCY, dark_count_rate=baseline.DV_DARK_COUNT,
        error_detector=baseline.DV_QBER,
        polarization_drift=float(np.arcsin(np.sqrt(baseline.DV_QBER))))
    rows = []
    for pulses in config["pulse_counts"]:
        for length in config["distances_km"]:
            estimator = BB84FiniteKeyRateEstimate(detector, number_of_pulses=pulses, number_of_decoy=2)
            # Match optimiser state initialisation without running its search.
            estimator.last_x = np.array(config["mu"] + config["probability_basis_X"] + config["probability_basis_Z"])
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                try:
                    result = float(estimator.compute_rate(
                        mu=config["mu"], attenuation=baseline.ALPHA_DB_KM * length,
                        probability_basis_X=config["probability_basis_X"],
                        probability_basis_Z=config["probability_basis_Z"]))
                    row = {"N": pulses, "length_km": length,
                           "diagnostic_bits_per_pulse": result if np.isfinite(result) else None,
                           "status": "finite_return" if np.isfinite(result) else "nonfinite_return"}
                except Exception as error:  # noqa: BLE001 -- diagnostic records failures, never substitutes a rate
                    row = {"N": pulses, "length_km": length, "status": "exception",
                           "exception": f"{type(error).__name__}: {error}"}
                row["warnings"] = sorted({str(w.message) for w in caught})
                rows.append(row)
    package_dir = Path(qosst_skr.__file__).parent
    report = {"purpose": config["purpose"], "config": config, "python": sys.version,
              "platform": platform.platform(),
              "versions": {name: importlib.metadata.version(name) for name in
                           ["numpy", "scipy", "tno.quantum.communication.qkd_key_rate", "qosst-skr"]},
              "tno_source_sha256": hashlib.sha256(Path(inspect.getfile(BB84FiniteKeyRateEstimate)).read_bytes()).hexdigest(),
              "probe_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "config_sha256": hashlib.sha256(config_file.read_bytes()).hexdigest(),
              "source_constants": constants,
              "error_count_passed_to_entropy": any(
                  isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "h"
                  and n.args and isinstance(n.args[0], ast.BinOp)
                  and isinstance(n.args[0].left, ast.Name)
                  and n.args[0].left.id == "number_single_photon_errors_in_basis_Z"
                  for n in ast.walk(ast.parse(textwrap.dedent(source)))),
              "security_budget_residual": constants["epsilon_security"] - constants["epsilon"],
              "paper_security_value_2_power_minus_50": 2.0**-50,
              "qosst_calculator_modules": sorted(p.stem for p in package_dir.glob("gaussian*.py")),
              "cases": rows}
    with args.output.open("x") as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
