# Task 2 completion: validation of the conditional simulation model

Task 2 is complete for the **expected-data simulation and stated protocol
assumptions**. The BB84 fixed-block mapping is now explicit and executable, and
GG02 has an independent author-code finite-rate benchmark. This is not a device
certificate, a measured-transcript implementation, an independent human review,
or completion of Tasks 3–8.

The earlier Pirandola Figure 4 mismatch is **not resolved or relabelled as a
pass**. It remains a reproducibility limitation of that particular comparison.
The replacement validation evidence is the separately published heterodyne
construction and its pinned author code, described below. No parameter fitting
or change to either protocol's physical baseline was made.

## BB84: fixed acquisition and fixed key length

Reference: Wiesemann et al., *A consolidated and accessible security proof for
finite-size decoy-state quantum key distribution*, Quantum 10, 2037 (2026),
[consulted version arXiv:2405.16578v3](https://arxiv.org/abs/2405.16578v3),
Fig. 2, Theorem 2 and Appendix A.2. This supplies the fixed-round acceptance-test
framework missing from the earlier mapping. It uses the same three-intensity
decoy bounds in the two-decoy case. Our X key basis corresponds to its Z basis.

[fixed_block_plan.py](fixed_block_plan.py) makes a frozen plan **before a run**:
N, two sifted-subset quotas, vacuum/single-photon lower thresholds, a test-error
upper threshold, an EC disclosure limit and one output key length. Announcements
occur after all N emissions. If enough matching detections are available, the
protocol must select uniform random subsets of the fixed quotas and evaluate
its decoy bounds on those subsets. Actual sampling/transmission/decoding are
assumed protocol operations, not implemented by this planning helper.

`accepted_key_bits` takes the resulting bounds and verification result. It
returns the predeclared length or zero. Better observations cannot increase the
key length; failed bounds, changed subset sizes, excessive disclosure or failed
verification cause an abort. The helper validates dimensions/domains but relies
on its caller to supply correctly computed decoy bounds and authentic classical
communications. It is not a production key-extraction service.

### Conservative mapping of the existing formula

Let e = epsilon_sec/21, retaining the original allocation and numerical rates.
The implementation's concentration events are five in the key basis, five in the
test basis and two for test-basis single-photon errors. Repeated uses of the same
bound do not require duplicate failure terms; use the conservative union 12e.
Choose the theorem's smoothing/chain-rule parameters nu = alpha_2 = e and its
privacy-amplification term Delta_PA = e. Then

```
2*nu + 2*alpha_2 + Delta_PA + Delta_ci <= 17*e <= epsilon_sec.
```

This leaves 4e of the stated secrecy target unused; correctness is additional.
No improvement to the legacy privacy penalty is taken for the comparison.

For phase sampling, the population is **single-photon detections**, not all
sifted detections, emitted pulses or errors. Write x and z for the retained and
test single-photon counts. Applying the standard Serfling lower-tail bound to
the test subset gives

```
P(test/retained phase-rate gap >= delta)
    <= exp(-2*z*x*x*delta**2 / ((x+z)*(x+1))).
```

With the implemented delta this is e**2. It is the complementary-subset
orientation of the sampling argument; the alternate orientation in the paper
has a different finite-population factor. Both require uniform sampling of a
basis-independent single-photon population. The same tail-to-smoothing argument
then uses nu=e. The deviation decreases in both counts, so replacing actual
counts by integer floors of valid lower thresholds is conservative. The fixed
single-photon error-rate threshold similarly upper-bounds the actual test rate
when its decoy bounds hold. Saturating phase entropy at one above 1/2 preserves
the worst-case entropy. The existing exact small-population sampling checks and
new tail-exponent tests support this classical numerical mapping.

At these allocations the mapped theorem overhead is
`H_new = log2(1/epsilon_cor) + 4*log2(1/e)`. The production overhead is
`H_old = log2(2/epsilon_cor) + 6*log2(1/e)`, hence

```
H_old - H_new = 1 + 2*log2(1/e) > 0.
```

Actual integer photon counts satisfying real-valued lower thresholds are at
least their ceilings. Rounding a valid real lower bound up preserves its failure
event for an integer count. The raw-bound acceptance check is at least as strict
as checking those integer-rounded bounds against integer-rounded thresholds. The audit uses those integer lower counts for the theorem
cap, while the legacy calculation uses the smaller real-valued bounds and a
conservative phase margin. Its final floor therefore remains below the mapped
cap. All 27 recorded BB84 designs pass; the 21 positive designs are at least
**78 bits below** that cap. The key lengths are unchanged.

The proof assumptions remain phase-randomised coherent signals, ideal mutually
unbiased single-photon encoding, no basis-dependent detection mismatch,
independent private choices, and authenticated public discussion. The bound is
conditional on those assumptions. The authentication resource cost is excluded
from this simulator. No novel security theorem or extension to unmodelled
hardware is claimed here.

### Meaning of the expected-data output

The nominal counts choose a plan before any observations; they are not measured
counts or an acceptance-probability calculation. Choosing thresholds near mean
statistics does not guarantee high acceptance. The legacy field
`expected_bits_per_use` is a **success-weighted nominal planning rate**, not an
unconditional prediction of realised throughput after every statistical abort.
The supplied success factor is an assumption, not a measured or derived yield.
Any operational interpretation must account for acceptance and decoding yield.
This distinction applies to the GG02 expected-data layer too. It is now an
explicit limitation of the comparison, rather than an implicit proof claim.

## GG02: independent published-code validation

Reference: Mountogiannakis, Papanastasiou and Pirandola, *Data post-processing for
the one-way heterodyne protocol under composable finite-size security*, Physical
Review A 106, 042606 (2022), [arXiv:2205.10142v2](https://arxiv.org/abs/2205.10142v2),
particularly Eqs. 61–65 and Appendix A. The paper makes the two-quadrature
alphabet dimension explicit: p bits per quadrature means D=2**(2*p) per optical
symbol. Its entropy/leakage relation also explains the required meaning of beta
as effective reconciliation information after digitisation. We assume that
information relation; no actual ADC or decoder performance is measured here.

Author repository: [softquanta/hetCVQKD](https://github.com/softquanta/hetCVQKD),
pinned commit `4e79f1865e6442f7f3bd22652b20b55d3c73ed26`.
[author_reference.py](author_reference.py) checks SHA256 hashes and executes the
**unmodified** `key_rate_calculation`, its entropy/eigenvalue helpers and the
`composable_key_rate` theoretical return. Only inspected function definitions
are loaded, avoiding unrelated JIT/FFT/decoder imports. Source code is not
vendored or patched. Practical-only arguments are placeholders; their outputs
are neither used nor presented as an error-correction experiment.

Convention mapping:

| Item | Explicit mapping |
|---|---|
| Modulation | Author mu = our VA + 1 |
| Electronic noise | Author v_el = 2 * our Vel in rescaled heterodyne units |
| Alphabet | p=5 gives our D=1024 |
| PE input | Both rate implementations evaluated at the same confidence-region corner; this does not claim to reproduce the author's different PE estimator |
| Finite correction | Author uses the improved log2(sqrt(D)+2) AEP coefficient; ours retains the larger log2(2*sqrt(D)+1) coefficient |
| Failure budget | Same elementary epsilons and success weight; no empirical entropy-estimation failure in the assumed-information model |
| Integer output | Author theoretical rate is continuous; our block key is floored, with a rate discrepancy at most success/N from that step |

The known AEP difference is computed analytically and subtracted from the author
rate for comparison; it is not a fitted correction. All **12 positive GG02
cases** in the existing link table pass. Maximum absolute difference:
**4.510e-7 bits/use**, below the configured 1e-5 tolerance. The author's helper
casts symplectic eigenvalues to float32, explaining why this external comparison
uses a rate tolerance rather than the tighter Decimal bit tolerance. A separate
zero-information control yields zero usable key. Zero/high-loss cases also remain
covered by the existing model tests.

This is an independent check of information terms and finite-rate assembly,
conditional on common PE bounds. PE itself is covered by the existing
Gaussian-regression derivation, direct inverse-CDF reference and seeded
sufficient-statistic coverage experiment. It is not a full run of the author's
LDPC/privacy-amplification data pipeline or a reproduction of their empirical
figures. The effective leakage/success assumptions and Gaussian collective scope
remain explicit.

## Disposition of the older Figure 4 discrepancy

The [earlier six-point record](block_audit_results/published_figure.csv) is
unchanged: the untrusted points agree within the plotted strokes, the trusted
points do not. The source archive does not identify a numerical cause. Changing
m versus 2m in a diagnostic check did not reproduce both losses consistently;
no such change was adopted. We cannot assert a cause or an error in that paper.

That plot is therefore **excluded as validating evidence** for our trusted model.
Task 2's validation requirement is instead met by the independent author-code
benchmark above, the high-precision whole-block references, analytic limits and
explicit fixed-plan mapping. The discrepancy remains a documented external
reproducibility limitation, not a successful match. This closes implementation
validation to the agreed reasonable standard without claiming universal
certification or hiding a negative finding.

## Evidence, execution and boundaries

- [Summary](task2_validation_results/summary.json),
  [27 BB84 plans](task2_validation_results/bb84_fixed_plans.csv),
  [12 author-code comparisons](task2_validation_results/gg02_author_benchmark.csv),
  [configuration](task2_validation_config.json), and
  [manifest](task2_validation_results/manifest.json).
- **43 unit tests pass**, including immutable/predeclared key length, aborts on
  failed acceptance/verification or excessive leakage, invalid bounds, all
  recorded theorem caps, the squared sampling allocation and source-integrity
  rejection. Previous 37 tests are retained.
- Original block-rate formulas, physical parameters, integer link results and
  historical manifests are unchanged. Existing tests reconfirm all 54 link keys
  and rates. No topology or optimisation sweep was run in this task.
- Deterministic runs; no seed or confidence interval applies to code agreement.
  Experimental confidence intervals from earlier stochastic checks retain their
  original scope. The new benchmark was rerun and its tables/summary compared
  byte-for-byte; elapsed time is recorded separately in each manifest.

Exact local commands (fresh output directories):

```sh
git clone --depth 1 https://github.com/softquanta/hetCVQKD.git /tmp/qkd-het-reference
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /tmp/qkd-resume-venv/bin/python research/finite-key/run_task2_validation.py /tmp/qkd-het-reference /tmp/qkd-task2-closed
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /tmp/qkd-resume-venv/bin/python research/finite-key/run_task2_validation.py /tmp/qkd-het-reference /tmp/qkd-task2-closed-repeat
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /tmp/qkd-resume-venv/bin/python -m unittest discover -s research/finite-key -p 'test_*.py' -v
/tmp/qkd-resume-venv/bin/ruff check research/finite-key/*.py
```

Use the pinned reference commit recorded above, not an arbitrary future HEAD;
source hash mismatches are rejected. Python 3.12.12, NumPy 1.26.4 and SciPy 1.17.1
were used. The new author-code benchmark does not require PyMuPDF or Numba;
PyMuPDF is only needed for the separate historical figure audit. Unit tests also
use the existing QOSST/TNO benchmark dependencies.

Initial lint flagged unused return values and the intentional source execution.
Unused names were corrected; execution has a narrow, explained lint exception
after fingerprint checking. No test assertion or tolerance was relaxed. The
exploratory first output directory was superseded by the final run after these
source edits. No failed or unexecuted check is counted as passing evidence.

Task 2 is closed for this conditional simulation scope. Independent human review
remains Task 8; parameter provenance/assumption sensitivity, optimisation,
network/cost validation, final production runs and paper conclusions remain
Tasks 3–7. The next task is **3**, not an automatic start on all remaining work.
