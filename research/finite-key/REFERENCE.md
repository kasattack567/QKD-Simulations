# BB84 budget and sampling reference audit

## Question and scope

Can checked arithmetic reject the invalid budget and count/probability misuse
observed in TNO 2.0.4, while passing independent finite-population checks?
Unit: one abstract sampling population and one block security budget. This is
an engineering benchmark, not a link simulation or protocol comparison.

[reference.py](reference.py) adds immutable budget accounting, stable log-space
privacy/verification overhead, a sampling deviation, and saturated phase entropy.
It intentionally supplies no key-length or secure-rate API. No dependency or
production simulation was changed. Base main: `940607f`; experiment parent and
exact source/configuration SHA256 hashes are in [reference_results.json](reference_results.json).

## Source mapping and unresolved assumption

[Attema et al. (2021)](https://link.springer.com/article/10.1007/s11128-021-03078-0),
consulted 2026-12-18: equation 20 supplies the sampling expression; equation 21
saturates entropy at one above probability 1/2; equation 39 includes statistical
and truncation failures in the secrecy allocation. Correctness is additional.
The overhead is evaluated as a sum of logarithms, avoiding underflow in products.

A population ambiguity remains: equations 18–21 discuss single-photon errors but
write n_X/n_Z, previously defined as all sifted detections. The reference API
therefore accepts explicit retained/sampled sizes of one homogeneous population.
Its exact sampling tests do not justify inserting total detections into a
single-photon bound. Establish the decoy-bound/sample mapping before integration.
No erratum resolving this was identified by the targeted search; absence of a
search result is not evidence that none exists.

## Configuration and comparability

| Input | Units | Values / provenance / rationale |
|---|---|---|
| secrecy, correctness | probability per block | 2^-50 each; paper §6.2 convention, not deployment defaults |
| epsilon_1/2/3 | probability | 2^-55 each; same convention |
| epsilon_e, epsilon_X | aggregate probability | 2^-54, 2^-55; illustrative supplied bounds, no LP certification |
| truncation_X/Z | probability | 2^-60 each; explicit synthetic allocation, not a proven photon cutoff |
| retained/sample sizes | events | 10^4/10^3, 10^6/10^5, 10^8/10^7; controlled scaling |
| error-rate upper bound | dimensionless | 0.01; synthetic input, not detector QBER or measured data |
| exact test splits | events | 5/5, 10/5, 5/10, 30/20; both sampling orientations |
| exact test failures | probability | 0.1, 0.01; chosen to exercise nonempty tails |

All settings reside in [reference_config.json](reference_config.json).
No physical channel, receiver, reconciliation efficiency, clock, topology, relay,
attack model implementation, cost model or optimisation is exercised. A full
security claim additionally requires those mappings and authenticated classical
communication. Authentication consumption/failure is excluded, not assumed zero.
No GG02 metric is comparable to these arithmetic outputs. No rate floor is used.

Deterministic enumeration, no RNG or seeds, one execution; no Monte Carlo
confidence intervals. Enumerating every possible total error count checks the
sampling inequality for 188 small populations using exact rational probabilities.
These checks are independent of TNO and of any decoy LP. They are not an exhaustive
proof for all sample sizes. Additional tests use 80-digit Decimal arithmetic and
rational budgets; malformed/exhausted allocations, entropy saturation, and
underflow-prone epsilon products are covered.

## Executed results

- Seven unit tests passed; all 188 enumerated tails were below their allocations.
- Allocated secrecy terms: 1.960237527853792e-16; residual:
  6.92154666914746e-16. Privacy/verification overhead: 371.7195101275553 bits.
- Sampling deviations: 0.1448095266, 0.01448023590, 0.001448022873 as both
  populations increase 100-fold. These are probabilities, not rates.
- Invalid installed-style budget raises ValueError; an error count of 20 supplied
  as a probability raises ValueError. Existing probe results remain diagnostic.
- Negative/ambiguous outcome: no validated finite-key key rate, no ranking, and
  no resolution of the population-mapping ambiguity yet.

Before: installed estimator returned positive diagnostics despite the recorded
negative residual. After: isolated reference primitives reject such inputs;
**the installed estimator itself is unchanged**. Source hashes identify versions,
not security certification. No speedup claim follows from these small tests.

## Reproduce

Python 3.12.12 on Intel macOS 14.7.8; reference files use standard library only
(require Python >=3.10). Ruff 0.17.7. From repository root, commands executed:

```sh
PYTHONDONTWRITEBYTECODE=1 /tmp/qkd-resume-venv/bin/python -m unittest discover -s research/finite-key -p test_reference.py -v
/tmp/qkd-resume-venv/bin/ruff format research/finite-key/reference.py research/finite-key/test_reference.py research/finite-key/audit_reference.py
PYTHONDONTWRITEBYTECODE=1 /tmp/qkd-resume-venv/bin/python research/finite-key/audit_reference.py research/finite-key/reference_results.json
```

Use your Python executable and a fresh output filename to rerun the audit; it
refuses to overwrite outputs. Commit/platform metadata can differ; compare the
numeric fields and source hashes. Configuration remains separate from code.

Reviewer checks: verify budget weights and units, exact probability enumeration,
log-space equivalence, and entropy saturation. Do not treat supplied aggregate
bounds as decoy-estimation evidence. Next increment: audit the finite-decoy LP
bound directions, truncation and sample-count mapping; then connect these
primitives to certified count bounds. GG02 and all-105 finite-key runs remain
subsequent work.

Final checks also executed successfully:

```sh
/tmp/qkd-resume-venv/bin/ruff check research/finite-key/*.py
PYTHONDONTWRITEBYTECODE=1 /tmp/qkd-resume-venv/bin/python research/finite-key/verify.py research/finite-key/probe_results.json
PYTHONDONTWRITEBYTECODE=1 /tmp/qkd-resume-venv/bin/python research/finite-key/audit_reference.py /tmp/qkd-reference-rerun-20261218.json
cmp research/finite-key/reference_results.json /tmp/qkd-reference-rerun-20261218.json
git diff --check
```

All finite-key scripts compiled via Python's built-in `compile` (no bytecode
written). The rerun matched byte-for-byte. Seven focused tests passed again after
formatting. No failed command occurred in this increment; the older probe's
limitations remain recorded in the feasibility report. Final review covered
scientific scope, domain checks, numerical overflow/underflow, source provenance,
configuration separation, and absence of changes to production paths.
