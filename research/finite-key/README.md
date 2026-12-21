# Finite-key feasibility and implementation audit

Branch: **finite-key**, created separately from main `940607f` at the user's
request. No asymptotic experiment, installed dependency, pending PR or historical
result is overwritten. This now includes an [end-to-end expected-data finite-key workflow](WORKFLOW.md),
[result summary](RESULTS.md), both block models and all 105 topologies.
Conditional formula and fixed-plan mappings are checked in the Task 2 completion
record; operational/device certification is outside this simulation scope.
The historical feasibility/audit record below explains why independent models were needed.

## Answer

A scientifically useful finite-key BB84/GG02 comparison is feasible, but it is not
just a switch in the current wrappers. QOSST 0.10.0 supplies no finite-key
calculator. TNO 2.0.4 supplies one for decoy BB84, but the installed implementation
needs correction/audit before its outputs can support a security claim.

The original thesis and main code use asymptotic estimators. The entire thesis was
read in the preceding research work; finite block length, parameter-estimation
uncertainty and composable failure accounting were absent from the headline
comparison. Existing dense single-intensity acceleration applies to the fully
asymptotic estimator, not automatically to the finite-key nonlinear/LP problem.

## Executed evidence

[probe.py](probe.py) reads installed source constants, inventories QOSST modules,
and calls TNO's fixed-parameter finite-key evaluator for nine cases (N=10^8,
10^10, 10^12; L=0,20,50 km). It uses the thesis DV receiver and attenuation,
three intensities and explicitly specified joint basis/intensity probabilities.
No optimiser or random sampling is used. [probe_config.json](probe_config.json)
separates experimental choices from code. [probe_results.json](probe_results.json)
records source hashes, versions, configuration, outputs and warnings.

All nine calls returned positive finite numbers, with NumPy scalar-conversion
warnings. **Those numbers are diagnostic outputs, not validated secret-key rates.**
A numerically successful call does not validate its security assumptions.

Three source-level concerns were found:

1. `epsilon_security` and `epsilon_correct` are `2e-50` in the installed source,
   whereas the cited paper's §6.2 uses `2**-50` (about 8.882e-16). Those are
   radically different numbers. The smaller epsilon constants have a similar
   scientific-notation versus exponentiation discrepancy.
2. The source sets `epsilon=1e-7`, making `epsilon_security-epsilon` negative.
   The paper requires a valid positive residual budget. Squaring this residual
   inside the logarithm can hide the invalid allocation and still return a rate.
3. The final entropy expression receives `number_single_photon_errors_in_basis_Z`
   plus a correction, rather than the normalised single-photon error-rate variable
   computed earlier. This count-versus-probability mismatch needs derivation-level
   review; do not assume changing one identifier completes the audit.

These observations apply to the fingerprinted installed TNO version, not every
release or the underlying proof. The probe leaves the library unchanged. No issue
or message was sent to the maintainers. A correction requires checking LP bounds,
phase-error normalisation, photon truncation, failure allocation and leakage
against the paper, followed by benchmarks. Simply changing `2e-50` is insufficient.

## Initial implementation proposal (historical; implemented scope in WORKFLOW.md)

**BB84:** start with an audited finite-decoy, finite-block path. Expose a validated
security-budget object, emitted-state count, joint basis/intensity probabilities,
observed or expected detection/error counts, and explicit leakage. Preserve the
thesis detector values. Do not append the current post-hoc f_EC penalty to a
finite-key expression that already includes reconciliation leakage without
re-deriving that accounting. Reject infeasible statistical bounds explicitly;
keep numerical failure distinct from a physically zero extractable key.

**GG02:** implement a new, separately tested finite-key layer rather than modifying
QOSST's asymptotic calculator. A practical starting reference is Pirandola (2021),
§II E–F, with trusted receiver loss/noise and collective Gaussian attacks. Its
construction includes parameter-estimation bounds, retained fraction, decoding
success, discretisation-dependent entropy correction and privacy-amplification
terms; equations 55–59 specify a rate and failure accounting. QOSST may supply the
asymptotic information terms only after conventions and trust mapping are verified.
This does not automatically give security against general coherent attacks;
Leverrier's reductions are a separate proof/implementation question.

Before translating equations, explicitly map channel T versus total eta*T,
input-referred SNU versus detector-output noise, heterodyne two-quadrature samples
versus optical symbols, and ADC alphabet size versus bits per quadrature. The
current distance-dependent xi term stays untrusted channel noise; Vel and eta
retain the current trusted-receiver assumption. A term's receiver origin does not
by itself authorise reclassifying it as trusted. Calibration uncertainty must be
bounded or explicitly assumed known. Do not vary trusted noise independently at
incompatible corners of a joint confidence region.

Suggested API (design only):

- Request: protocol, channel/receiver configuration, emitted states or acquisition
  duration and clock, security allocation, estimation sample split, optimiser budget.
- Result: integer extractable bits per successful block, expected bits per emitted
  state, acquisition-normalised bit/s, success probability, failure budget, proof
  identifier, trust/attack scope, optimiser status and zero-key/failure reason.
- Report both conditional and expected rates. Authentication consumption and
  classical processing time need explicit fields; missing times are not zero.
- Cache keys include every block, physical, security, noise/trust and optimiser
  setting. Do not reuse asymptotic rounded-distance caches across finite studies.

## Fair comparison and experiment sequence

[study_plan.json](study_plan.json) is a proposed, unexecuted configuration. Its
sensitivity ranges are research choices, not claimed hardware measurements or
paper-recommended defaults. The initial total target is 1e-10 per link block,
with protocol-specific internal allocations whose sums/weights must be justified.
The thesis physical parameters stay fixed; the operational floor stays 256 bit/s.

Run two distinct comparisons: equal emitted optical states (resource comparison),
and equal acquisition time (deployment comparison). At 1 GHz DV versus 100 MHz CV,
equal N takes ten times longer for CV; equal time means different N. Match total
security meaning and trust scope, not arbitrary internal epsilon values, basis
probabilities, PE fractions or reconciliation factors. Reoptimise protocol-specific
parameters with documented budgets and report non-convergence.

Validation gates before topology runs:

1. Audit BB84 against its paper, including binary-entropy domains and all failure
   terms; match published or independent benchmark points.
2. Validate CV convention mapping against current QOSST asymptotic outputs, then
   reproduce a finite-key reference figure/table with its own parameters before
   applying thesis parameters. Do not fit parameters to force agreement.
3. Check zero/noisy/high-loss limits, nonnegative integer keys, valid confidence
   regions, security-budget exhaustion and conservative failures. Increasing N
   should approach the appropriate finite-decoy/asymptotic model under consistent
   sampling fractions; it need not match the infinite-decoy baseline. Fixed
   nonzero PE fraction and decoding failure retain their throughput penalties.
4. If sampling measurements, record seeds, repeats and uncertainty; analytic
   expected-data bounds are not Monte Carlo confidence intervals. Distinguish
   statistical failure events from performance variability.
5. Profile validated link calculations, cache deterministic full configurations,
   parallelise independent blocks/losses, and only then map all 105 topologies.
   All-hop security must allocate failure across the used blocks/links and
   authentication. The original min-hop steady-state model alone cannot describe
   first-block latency, asynchronous accumulation or simultaneous network traffic.

For a 7–8-page paper, begin with validated link-level block/distance curves and a
small predeclared selection of finite-key operating scenarios evaluated on all 105
networks. Keep extensive parameter grids and benchmark checks in supplementary
CSV records. This can distinguish finite-statistics penalties, clock effects and
trust assumptions without conflating them with solver behaviour.

## Sources consulted

- [QOSST available calculators](https://qosst-skr.readthedocs.io/en/latest/introduction/available.html):
  explicitly lists no finite-size trusted-heterodyne implementation; checked
  against installed 0.10.0 modules.
- [Attema, Bosman and Neumann (2021)](https://link.springer.com/article/10.1007/s11128-021-03078-0),
  especially equations 37–39 and §6.2; also the
  [TNO-hosted paper](https://publications.tno.nl/publication/34638043/DioHvQ/attema-2021-optimizing.pdf).
- [Pirandola (2021), published open-access version](https://eprints.whiterose.ac.uk/id/eprint/184046/1/PhysRevResearch.3.043014.pdf),
  §II E–F: candidate trusted-detector finite-key construction and its attack scope.
- [Leverrier (2017)](https://arxiv.org/abs/1701.03393): distinct general-attack
  reduction; not implemented or silently assumed here.
- Installed TNO 2.0.4 source and QOSST 0.10.0 inventory, fingerprinted in the probe.

## Reproduction, limitations and next task

Python 3.12.12, NumPy 1.26.4, SciPy 1.17.1, TNO 2.0.4, QOSST-SKR 0.10.0.
From this branch, use a fresh output path:

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python research/finite-key/probe.py /tmp/finite-key-probe.json
python research/finite-key/verify.py /tmp/finite-key-probe.json
ruff check research/finite-key/*.py
```

The probe deliberately records exceptions as failures rather than substituting
zero rates. Initial lint flagged that broad diagnostic catch; its purpose is now
explicit and the final lint check passes. A guessed entropy-module path did not
exist; source inspection used the actual BB84 implementation instead. These are
not successful finite-key validation claims. No dependency code was patched.

**Completed follow-up:** [budget and sampling reference audit](REFERENCE.md),
with independent Decimal/rational checks and exact small-population enumeration.
These primitives reject invalid inputs; no finite-decoy estimator is certified.

**Completed LP follow-up:** [five reproducible implementation discrepancies](LP_AUDIT.md),
including objective direction, omitted mass and count units. No dependency patched.

**Completed solver increment:** [independent count-bound LP](COUNT_BOUNDS.md),
18 controlled cases and 23 total passing tests. Outward optimisation bounds cover
the assembled floating-point LP; no full security certification is claimed.

**Completed end-to-end follow-up:** [workflow](WORKFLOW.md), [results](RESULTS.md),
54 link cases, 840 all-105 network cases, 36 sensitivities and 30 tests.
Independent proof review and optimisation convergence remain open; the network
results are conditional research predictions. Repository notes preserve state.

**Task 2 completed:** [fixed-block mapping and independent author-code validation](TASK2_VALIDATION.md),
43 passing tests, 27 BB84 acceptance plans and 12 positive GG02 benchmark cases.
The earlier figure mismatch is retained as a limitation, not a passing benchmark.
Reported rates remain nominal predictions under stated assumptions; the remaining
publication tasks and independent human review are still open.

**Task 3 completed:** [parameter provenance and fairness](PARAMETER_REVIEW.md),
with complete config coverage, corrected source attributions, 74 deterministic
link cases and documented coupled sensitivities. The original numeric baseline
is retained as a composite engineering scenario. Tasks 4–8 remain open.
