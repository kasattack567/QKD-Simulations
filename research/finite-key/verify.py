"""Verify reproducible diagnostic findings, not cryptographic correctness."""
import hashlib
import json
import sys
from pathlib import Path

path = Path(sys.argv[1])
result = json.loads(path.read_text())
source = Path(__file__).with_name("probe.py")
assert hashlib.sha256(source.read_bytes()).hexdigest() == result["probe_sha256"]
assert result["versions"]["tno.quantum.communication.qkd_key_rate"] == "2.0.4"
assert len(result["cases"]) == 9
assert len({(r["N"], r["length_km"]) for r in result["cases"]}) == 9
assert result["source_constants"]["epsilon_security"] < result["source_constants"]["epsilon"]
assert result["security_budget_residual"] < 0
assert result["error_count_passed_to_entropy"]
assert all("asymptotic" in name for name in result["qosst_calculator_modules"])
print("Verified nine diagnostic cases and the recorded source-level blockers; no secure-rate certification.")
