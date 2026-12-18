# Finite-decoy LP audit: confirmed implementation discrepancies

## Question and unit

Do TNO 2.0.4's finite linear programs implement conservative error bounds and
photon truncation before we connect them to the new budget primitives?
Unit: one controlled count-estimation LP. This is an implementation audit, not
BB84/GG02 rate evidence. Branch `finite-key`; parent `76f63d4`, main `940607f`.
No production code, installed file, original thesis result or other PR was changed.

## Evidence and result

[audit_lp.py](audit_lp.py) captures the actual coefficient arrays assembled by the
fingerprinted dependency, tests a known expected-count witness, and solves two
LPs differing only in objective sign. Capturing arrays uses a temporary mock
return solely for inspection; those captures are never reported as solved LPs.
The two extrema use the real installed solver. Source AST records its rate-wrapper
arguments. A version/hash mismatch aborts instead of silently reusing row indices.

Five discrepancies are confirmed for the pinned source:

1. **Error bound direction.** The error-count call passes target_single=+1 to a
   minimising solver. A deliberately underdetermined single-intensity fixture
   allows 0–1,000 single-photon errors. The installed objective chooses 0; changing
   only its sign finds 1,000. This is not a corrected secure estimator: the other
   constraints remain unchanged for this diagnostic.
2. **Omitted Poisson mass.** Keeping photon numbers 0 through M requires the tail
   above M. The source uses sf(M+1), excluding the M+1 contribution. For mu=1 and
   M=1, the required tail is 0.2642411176571153; the source uses
   0.08030139707139418. Independent factorial mass checks pass at M=1,5,10,20.
3. **Truncation interval direction.** With one intensity and zero deviation, the
   assembled interval for the retained count is [observed, observed+tail_cap].
   The retained contribution plus nonnegative omitted mass equals the total,
   so the interval must instead allow [observed-tail_cap, observed]. For N=10^6,
   M=1, the unit-yield expected retained count is 735758.8823428847. The installed
   lower constraint exceeds it by 264241.11765711533 events. The reference interval
   includes it. This is a mathematical expected-count witness, not a sampled
   integer protocol transcript or a physical detector model.
4. **Extra count factor.** The photon-number cap multiplies the count-valued
   Chernoff deviation by N again. Here its final cap is 1,000,000 rather than
   371579.37224842916 for the zero-photon component. In this fixture that weakens
   the cap; it is not by itself proof of an optimistic final rate.
5. **Emitted/observed count confusion.** All three wrapper calls pass detected
   counts as the helper's emitted-basis-pulse argument. Normalising an LP by a
   count is legitimate only if emission-dependent terms retain the actual number
   emitted; this helper also uses that argument in photon-number concentration
   bounds. The audit records exact call-site expressions, not a repaired mapping.

The underlying reference is [Attema et al. (2021)](https://link.springer.com/article/10.1007/s11128-021-03078-0):
upper error estimation in §4.2, emitted-count caps in equations 27/31, and omitted
mass in Appendix B, equations 48–51. [SciPy's Poisson documentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.poisson.html)
defines the survival function as the complement of the CDF. Both were consulted
on 2026-12-18. The linprog documentation URL could not be retrieved; objective
orientation was checked by actual solves and installed source instead.

## Sensitivity and limitations

| M | Witness violation of installed constraint (events) | Required omitted probability |
|---|---:|---:|
| 1 | 264241.11765711533 | 0.2642411176571153 |
| 5 | 594.1848175817777 | 0.000594184817581693 |
| 10 | 0.010047766396681368 | 1.004776637569095e-8 |
| 20 | 0 in floating-point arithmetic | 7.542625077205275e-21 |

The zero at M=20 is a numerical null, not proof that the expression is correct.
The larger low-cutoff discrepancies intentionally make constraint errors visible;
they do not quantify their effect at the adaptive cutoff used by compute_rate.
No distance, topology ranking, key rate or speedup follows from this table.

The earlier single-photon versus total-detection sampling ambiguity remains
unresolved. Source call-site evidence distinguishes emission from detection;
it does not resolve that separate proof-level ambiguity. Basis sifting,
zero-denominator handling, failure unions, multi-intensity feasibility, solver
residual certification, and independent published rate benchmarks remain gates
before a security claim. Passing regression tests here means the diagnosed
behaviour was reproduced, not that the library is safe to use for finite rates.

## Configuration and fairness

[lp_audit_config.json](lp_audit_config.json) is independent of implementation.

| Parameter | Units | Choice and rationale |
|---|---|---|
| Intensity | photons/pulse | mu=1, one intensity with probability 1; removes mixture ambiguity |
| Emitted basis pulses | pulses | 10^6, controlled fixture |
| Yield for witness | detections/emitted pulse | 1 for every photon number, including vacuum; mathematical LP witness only |
| Error total for objective test | events | 1,000; deliberately does not identify the single-photon component |
| Cutoffs | photons | 1,5,10,20; tests visible and small-tail regimes |
| Elementary failures | probability | 10^-8, diagnostic concentration parameters; not a valid composed security budget |
| Solver | implementation | installed HiGHS configuration, recorded in JSON; objective sign is the sole changed setting between extrema |

No matched physical comparison is attempted. Channel, detectors, reconciliation,
attack scope, clocks, trusted nodes, topology and costs are not instantiated.
The witness's vacuum yield is not the thesis receiver. No security or deployment
claim uses these synthetic choices. No floor is applied. No RNG, seeds or Monte
Carlo confidence intervals; one deterministic evaluation per configuration.

## Reproduction and checks

Python 3.12.12, NumPy 1.26.4, SciPy 1.17.1, TNO 2.0.4, Ruff 0.17.7 on Intel macOS
14.7.8. Installed source hash, solver settings, configuration/source hashes and
numeric outputs are in [lp_audit_results.json](lp_audit_results.json). Small JSON
only; no large artefacts. No new dependencies added.

From repository root (use a fresh output path when rerunning):

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /tmp/qkd-resume-venv/bin/python -m unittest discover -s research/finite-key -p 'test_*.py' -v
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /tmp/qkd-resume-venv/bin/python research/finite-key/audit_lp.py research/finite-key/lp_audit_results.json
/tmp/qkd-resume-venv/bin/ruff check research/finite-key/*.py
```

Initial attempts: a guessed dependency `_config.py` path did not exist. Initial
six-test run had one failure because AST traversal order was mistaken for source
order; sort by source line fixed the audit, retaining the exact three-call
assertion. Ruff flagged a dict-construction style issue; its suggested literal
conversion was reviewed and applied. The subsequent full 13-test run passed.
These failed attempts are not represented as successful checks.

Before this increment the LP questions were unresolved; now five discrepancies
have reproducible source/constraint evidence. No dependency fix is claimed.
Reviewer checks: verify objective signs, row offsets against pinned source,
normalisation units, missing tail mass and the limited meaning of the witness.
Next increment: build an isolated finite-decoy count-bound solver with explicit
emitted/detected counts, corrected constraints and min/max objectives; validate
against known multi-intensity count fixtures before linking it to privacy terms.
This keeps GG02 and all-105 finite-key simulation downstream of validated links.

Final rerun and hygiene checks passed:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /tmp/qkd-resume-venv/bin/python research/finite-key/audit_lp.py /tmp/qkd-lp-audit-rerun.json
cmp research/finite-key/lp_audit_results.json /tmp/qkd-lp-audit-rerun.json
/tmp/qkd-resume-venv/bin/ruff check research/finite-key/*.py
git diff --check
```

The report reproduced byte-for-byte. All finite-key scripts also passed Python's
built-in `compile` without writing bytecode. Review found no production edits,
large data, hard-coded implementation paths or unsupported secure-rate claims.
