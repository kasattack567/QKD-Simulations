# Task 2: block implementation audit and published benchmark

**Historical partial audit at `d2b1467`; superseded by the
[Task 2 completion record](TASK2_VALIDATION.md).** The negative figure results
below remain unchanged. At the time of this audit Task 2 remained open. The implementation checks below pass and
one input-consistency bug is fixed. The trusted-receiver published-figure mismatch
is reproduced and narrowed down, but its origin is not established. This record
must not be cited as complete published-figure reproduction or independent
certification of the adapted security constructions. Tasks 3–8 were not started.

## Question, scope and references

Comparison unit: one expected-data link block. Does each implementation assemble
its documented formulas correctly, and does a separate calculation using the
published CV parameters agree with the published figure? There is no topology,
price, optimisation-range or hardware retuning in this increment.

Sources actually inspected:

- [Lim et al., arXiv:1311.7129v1](https://arxiv.org/pdf/1311.7129v1), main equations
  1–5 and supplementary equations 12–14: count, sampling and budget mapping.
- [Pirandola, Physical Review Research 3, 043014 (2021)](https://eprints.whiterose.ac.uk/id/eprint/184046/1/PhysRevResearch.3.043014.pdf),
  Tables I/II, equations 7, 13–17, 19–33, 44–59 and Figure 4.
- [Author's arXiv source archive](https://arxiv.org/src/2203.00706): checked the
  corresponding table values and equations. The archive contains TeX and EPS
  figures, but no numerical figure-generation program. No author was contacted. Source-archive SHA256:
  `b6544d510b60e5514c9da1e9890f775da4e5799f3efe071be09b1fae5d0c7e93`.

[block_audit_config.json](block_audit_config.json) fixes benchmark parameters and
PDF coordinates separately from implementation. It fingerprints the consulted
published PDF so a changed drawing order cannot silently select a different
curve. No parameters were fitted to the figure.

## Functional checks and correction

[audit_blocks.py](audit_blocks.py) independently evaluates the documented BB84
model with 60-digit Decimal arithmetic. All 27 recorded BB84 link cases agree:
maximum absolute raw-key difference **0.001059 bits** (tolerance 0.01 bit).
An independent GG02 calculation uses scalar standard-form symplectic invariants,
60-digit covariance arithmetic and direct special-function inverse CDFs. All 27
GG02 cases agree within **0.539551 raw bits** (tolerance 1 bit), with the largest
difference at N=1e12 and zero distance. Final integer key lengths match in all
54 reference cases. The reference shares SciPy's underlying special-function
library; it does not independently certify extreme-tail quantile accuracy.

The tests also compare 24 covariance configurations with independent scalar
formulas, check nine trust-model limiting configurations, and directly check the
published AEP/privacy expression. Earlier optical, QOSST, pure-loss, sampling,
count-LP, physical-domain and large-block tests remain in place. **37 tests pass.**
These are independent implementations by the same agent, not external peer review.

**Confirmed defect:** GG02 accepted an incompatible effective alphabet and
reconciliation-information assumption. At N=1e12, zero distance, VA=10 SNU,
PE fraction 0.1, success 0.9 and alphabet D=2, it returned 1,461,085,847,454 key
bits from 900,000,000,000 retained symbols. A two-symbol variable holds at most
one bit per symbol. The new guard rejects an assumed reconciled information
exceeding log2(D). Its regression test failed before the correction and passes
afterwards. This is a necessary consistency check, not a quantiser model or proof
that the assumed beta can be achieved.

All 54 stored link key lengths and expected rates are unchanged after the guard.
The baseline uses D=1024; configured alphabet sensitivity has D>=256. With the
original modulation bound VA<=10 and receiver parameters, the nominal reconciled
information is below 2 bits/symbol, well below those capacities. Existing network
outputs have not been rerun; no physical/rate formula was changed for valid
baseline inputs. Historical output/source manifests are preserved. Their strict
source-hash verifier requires the original code version; this new audit records
its own source hashes and explicitly compares against the old link table.

## Published-figure result

The benchmark uses the paper's N=1e7, sacrificed fraction 0.1, D=32, success 0.9,
elementary epsilon 2^-33, VA=9, eta=0.7 and beta=0.95, together with its optical
noise inputs. These are separate from repository deployment parameters. The
paper's PE approximation is used for this benchmark, while production retains
its documented conditional-regression PE model. Detector trust is varied only
among the three published scenarios.

[Six fixed points](block_audit_results/published_figure.csv) at 2 and 4 dB total
loss compare the literal equation calculation to vector boundaries of the plotted
black strokes. A stroke interval is graphical resolution, **not statistical
uncertainty**. Curves/ticks were identified by visual inspection; indices and PDF
hash are recorded. These six points do not reproduce an entire figure.

| Receiver model | 2 dB relative difference from stroke midpoint | 4 dB difference | Within stroke at both points? |
|---|---:|---:|---|
| Trusted loss and noise | +10.38% | +11.43% | No |
| Trusted noise only | +9.31% | +11.68% | No |
| Untrusted receiver | +0.0033% | +0.3001% | Yes |

The two separately implemented covariance calculations differ by at most
3.56e-15 at these six points. Intermediate noise constants also agree with the
rounded values printed in the paper. The source archive confirms the table
parameters used here. These checks narrow the issue; they do **not** identify
whether the remaining difference is a figure-generation convention, an
unreported parameter, or a remaining interpretation error in this benchmark.
They do not establish an error in the publication. No speculative correction or
parameter adjustment has been applied to the production model.

## Formula and assumption review

| Component | Checked implementation mapping | Remaining assumption / claim boundary |
|---|---|---|
| BB84 counts | Same optical gain/error model; separate X/Z expected detections and Z errors; three-intensity analytic lower/upper directions | Phase-randomised source, intensity indistinguishability conditional on photon number, basis-independent single-photon sampling |
| BB84 phase entropy | Integer lower single-photon counts; conservative Serfling deviation; entropy saturates at one above phase bound 1/2 | Uniform virtual sampling under the stated source/detector model; replacing the published sampling expression requires justified proof mapping |
| BB84 failure allocation | Secrecy/correctness split; common elementary allocation using the consulted v1 convention; squared phase-failure allocation | Arithmetic allocation alone is not proof of the fixed-N expected-count adaptation |
| BB84 post-processing | EC leakage charged once, verification/privacy overhead, final integer floor, success applied once to expected rate | Effective leakage and success are assumed; no actual decoder or measured transcript |
| CV PE | Two quadratures per sacrificed symbol; zero-intercept regression; residual df = 2m-1; trusted calibration subtracted consistently | Gaussian iid observations, fixed-design conditional inference; plugging in mean statistics is a prediction, not average performance over transcripts |
| CV covariance | Independent matrix, scalar and high-precision checks; exact trust-limit and pure-loss cases | Trusted receiver is exactly calibrated; distance-dependent excess noise remains untrusted |
| CV digitisation/leakage | Alphabet-dependent AEP; effective beta/FER assumptions; new information-capacity guard | Actual ADC clipping/binning and code performance absent; beta must include digitisation-related information loss in the conditional claim |
| CV failure allocation | Two PE contributions weighted by success, plus correctness, smoothing and hashing; finite terms assembled once | Collective-Gaussian scope only; effective correctness/leakage assumptions must correspond to a real protocol before operational certification |
| Both protocols | Nonnegative integer output, tested zero/high-loss/large-block limits; invalid physical input raises | Authentication, calibration uncertainty and implementation side channels are outside this model; no full deployed-system guarantee |

The review distinguishes verified numerical assembly from assumptions and open
proof-to-protocol mapping. It does not promote the earlier expected-data network
predictions to validated operational secure rates. A complete proof mapping of
the fixed-N BB84 adaptation and a satisfactory trusted finite-key benchmark are
still needed to close Task 2 under its recorded criteria.

## Reproducibility and attempted commands

Python 3.12.12, NumPy 1.26.4, SciPy 1.17.1, PyMuPDF 1.26.7. Use the existing
workflow requirements plus [requirements-block-audit.txt](requirements-block-audit.txt).
The study is deterministic, one evaluation per configuration; no seed or
stochastic confidence interval is applicable. Configurations, source hashes,
PDF hash and outputs are in [the audit manifest](block_audit_results/manifest.json).
No PDF, archive or large generated image is committed.

Commands executed from this branch:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /tmp/qkd-resume-venv/bin/python -m unittest discover -s research/finite-key -p 'test_*.py' -v
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /tmp/qkd-resume-venv/bin/python research/finite-key/run_block_audit.py /tmp/qkd-pirandola.pdf /tmp/qkd-block-audit-record
/tmp/qkd-resume-venv/bin/ruff check research/finite-key/*.py
```

Use a fresh output directory; replace temporary paths on another machine. A
successful audit-command exit means the diagnostic record was generated: consult
`figure_match_status`, which explicitly reports incomplete agreement. It does
not mean every benchmark passed.

Attempt history: the new alphabet regression initially failed as intended.
Initial lint found import ordering and one unused import, both fixed. An initial
audit export failed on a NumPy boolean/integer JSON conversion; native boolean
conversion fixed it and the study was rerun to a fresh directory. The first
whole-GG02 scalar reference differed by 3.141 raw bits at N=1e12/zero distance.
A 60-digit diagnosis attributed most of that difference to cancellation in the
new scalar reference; correcting that reference brought agreement within the
original one-bit tolerance, which was not relaxed. The production covariance
calculation was not changed to fit this test or the figure.

## Remaining Task 2 work

Retain the benchmark mismatch as an explicit open finding. Obtain an authoritative
numerical explanation or an independently reproducible complete trusted-finite
benchmark, and finish the fixed-N BB84 proof mapping. No other publication task
is started by this report. The PR remains draft; Task 2 remains unchecked.
