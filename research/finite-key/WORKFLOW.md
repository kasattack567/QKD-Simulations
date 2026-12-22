# Finite-key BB84 / GG02 workflow

Cost follow-up: [Task 5](NETWORK_COST_REVIEW.md) now supplies direct-capacity
provisioning with an explicit parallel-block budget. Use that study for cost;
Task 4 remains the fixed-domain link/network numerical reference.

Latest numerical assessment: [Task 4 review](OPTIMISATION_REVIEW.md). It separates
fixed-domain resolution from wider ranges and provides refined all-105 results.
Use its `tight` selections for subsequent paper/cost work. The coarse-grid
workflow/results below are preserved historical snapshots; one asymmetric-relay
protocol winner changes after refinement and a matched-direct case is close.

Latest validation: [Task 2 completion record](TASK2_VALIDATION.md). It supersedes
the open fixed-block mapping status in this historical workflow description.
Read its nominal-rate interpretation and the retained figure limitation.

## Question and scope

How do finite block length, acquisition clock and trusted relay insertion change
BB84/GG02 performance on the complete set of 105 original topology workbooks?
Comparison units are (1) one emitted optical-state block on a link and (2) an
independently served node pair in a trusted network. This is a deterministic
**expected-data research model**, not processing of measured transcripts or a
certificate of operational composable security. Both protocol implementations,
link studies, all-105 execution, component validation, sensitivity tables and
vector figures are provided. Proof-level review remains necessary before making
security claims from these predictions.

This branch starts at main `940607f`; experiment parent is `9f680df`. Exact source
hashes identify the subsequent implementation in the result manifests. The
verified extension branch is `research/topology-performance-baseline`. Its work
and the asymptotic all-105 PR #7 are pending, not changes accepted into main. This
workflow reuses the original topology loader and widest-path code, adds no thesis
reproduction project and changes none of the historical results.

## Model and proof mapping

[block_models.py](block_models.py) exposes `bb84_block` and `gg02_block`, returning
integer key bits conditional on a successful block, expected bits per emitted
state, status and diagnostic components. Inputs are emitted N, distance in km,
physical parameters, protocol settings and a total failure target. Zero key is a
physical/statistical prediction; invalid parameters and numerical failures raise
exceptions. No installed dependency is patched.

**BB84.** Phase-randomised weak coherent states, three intensities, independent
basis choices, basis-independent single-photon detection, ideal state preparation
and calibrated detector parameters. The model uses the analytic decoy bounds in
[Lim et al., arXiv:1311.7129v1](https://arxiv.org/pdf/1311.7129v1), equations 1–4.
The consulted v1 uses 21 in the failure allocation; the later 19-term convention
is not mixed into it. Its underlying theorem addresses general attacks. We
compare only within the common collective-attack scope of the two models.

The total target is split equally into correctness and secrecy, with elementary
allocation `eps_sec/21`. Expected detections in X/Z are `N*q_basis**2*p_j*Q_j`;
errors use the original TNO optical rotation model. Vacuum and single-photon
bounds are evaluated separately in each basis. The Z error numerator is bounded
before division by the Z single-photon lower count. With integer lower counts
`x=floor(sX1)` and `z=floor(sZ1)`, the phase deviation is
`sqrt((1/z+1/x)*(1+1/x)*log(1/elementary**2)/2)`, evaluated in log space.
This Serfling expression decreases in both counts, so substituting their lower
bounds is conservative. A zero count gives no phase information; phase entropy
is saturated at one for upper bounds at or above 1/2. The squared failure
allocation is deliberately conservative relative to the original phase term.

Key length is floored after vacuum/single contributions, `ceil(fEC*nX*h(QBER))`
leakage and the v1 verification/privacy overhead. Reconciliation is charged once;
the asymptotic wrapper's post-hoc penalty is not appended. This changes the
sampling bound from Lim's original construction and uses fixed emitted N with
mean counts rather than the paper's stopping/observed-block protocol. The
adaptation has component tests, **not an independently reviewed complete proof**.
The separate corrected [count LP](COUNT_BOUNDS.md) remains useful audit evidence;
it is not silently substituted for the analytic backend or charged with a second
failure budget.

**GG02.** Gaussian modulation, reverse reconciliation, heterodyne detection,
trusted and exactly calibrated receiver efficiency/electronics, iid Gaussian
channel and collective Gaussian attacks. No coherent-attack reduction is claimed.
[Pirandola 2021, equations 55–59](https://eprints.whiterose.ac.uk/id/eprint/184046/1/PhysRevResearch.3.043014.pdf)
supply AEP, hashing and success-weighted finite-block terms. We retain the larger
original AEP prefactor rather than the improved one. A pair alphabet of 1024 is
used for two nominal five-bit quadratures, conservatively larger than the paper's
32-symbol example. ADC clipping and actual reconciliation codes are not simulated;
constant beta and success probability are explicit operating assumptions.

In rescaled heterodyne units, `y=sqrt(eta*T)*x+z`, `Var(x)=VA`, and
`Var(z)=2+2*Vel+eta*T*xi`. Two quadrature observations per sacrificed optical state
are used. With a known zero intercept and fixed modulation design, least-squares
slope and residual variance have independent normal and chi-square sufficient
statistics; the slope studentisation has `2*m-1` degrees of freedom. One-sided
Student-t/chi-square quantiles replace the paper's approximate PE bounds. For
expected data we insert `Sxx=2*m*VA` and residual variance equal to its model mean;
this is neither a measured confidence interval nor an average over fluctuating
transcripts. Unknown offsets, correlations and calibration drift would invalidate
this particular regression model. The standard regression inference structure is
also described by [NIST](https://www.itl.nist.gov/div898/handbook/eda/section4/eda4283.htm);
our one-parameter, zero-intercept degrees of freedom differ from its fitted
intercept example.

The lower gain and upper output-noise corner is mapped to channel T and
input-referred xi. Receiver-origin `0.0005/(eta*T)` stays **untrusted**; it is not
absorbed into trusted electronics. An independent entangling-cloner covariance
calculation supplies mutual information and Holevo information, with symplectic
entropy limits handled explicitly. It agrees with QOSST at 36 noisy points and a
separate pure-loss analytic expression at 12 points. PE-corner tests cover 16
rectangles / 400 grid points; they do not constitute a global extremality proof.
All four epsilon labels are set to `target/(2*p_success+3)`, giving
`2*p_success*eps_PE + eps_correct + eps_smooth + eps_hash = target`.

Neither model implements authentication, source side channels or detector
calibration uncertainty. A scalar target shared between models does not erase
these different assumptions. Treat security labels as conditional model budgets.

## Parameters, comparison fairness and optimisation

[parameters.csv](parameters.csv) gives units, provenance and rationale;
[workflow_config.json](workflow_config.json) is the executed configuration.
Physical values preserve [the original wrapper](../../cv_hetro.py) and
[repository parameter record](../../param.md). Their hardware citations are
inherited provenance, not new measurements or a fresh endorsement of every
hardware assumption. In particular, the wrapper's receiver comments say homodyne
while its selected calculator is trusted heterodyne; this study explicitly uses
the calculator's heterodyne convention.

Shared quantities: attenuation 0.2 dB/km, link target 1e-10, 256 bit/s operational
floor, emitted-state grids and network acquisition duration. Protocol-specific
receiver efficiencies, noise and reconciliation factors retain physical meaning;
DV fEC is not equated numerically to CV beta. Both success probabilities are 0.9
as a controlled comparison, with 0.5/0.9/0.99 sensitivity; no claim that equal
hardware frame-error rates are achieved. Equal N compares optical uses, while
10-second acquisition compares deployed resources. Matched clocks are 1 GHz for
both; deployed clocks are 1 GHz BB84 and 100 MHz GG02.

Optimisation is exhaustive over 36 BB84 and 48 GG02 configurations, with deterministic
first-tie selection. BB84 varies signal/decoy intensity, basis bias and intensity
probability; GG02 varies modulation and PE fraction. These are grid-constrained
operating scenarios, **not globally optimised rates**. A separately recorded
nested/wider grid checks 24 link cases without choosing parameters to favour a
protocol. It reveals important non-convergence, including zero-to-positive BB84
and large zero-distance GG02 changes; see the result summary. Network rankings
are conditional on the original grid and have not been shown invariant to that
refinement. The denser study is diagnostic, not quietly substituted into one
protocol's network calculation.

## All 105 topologies and interpretation

The runner requires exactly topology IDs 1–105 and hashes every workbook. It uses
original workbook lengths/fallback geometry through `topo_loader`; the known
zero-length Oxford self-loop alone is removed. This is not a fresh audit of all
loader omissions or topology metadata. Data acquisition and coverage were already
reviewed on the separate baseline branch. Supply that same full collection;
[raw_manifest.json](workflow_results/raw_manifest.json) records exact inputs.

Each scenario computes a monotonic 0.5-km rate grid, brackets the 256 bit/s reach,
refines its boundary with 30 bisections and **re-evaluates exact physical hop
lengths**. No rounded-distance interpolation sets final rates. Direct edges below
the floor are unavailable. The relay scenario equally subdivides each original
edge into the minimum integer number of hops satisfying that reach. All original
nodes and inserted sites are trusted; no insertion loss or geographic siting
constraint is added. Relay counts are resources, not optimised costs.

A common model budget of 1e-8 per topology/block collection, excluding
authentication, is allocated conservatively across a global hop cap:
`max_topology sum_edges ceil(length/0.5km)`. The same per-hop target is used for
both protocols. Every output checks actual system count against the cap and
records its union bound. This budget covers one collection of link blocks, not
unlimited operation. It requires the protocol model assumptions and does not
certify an end-to-end secure network service.

The original widest-path/minimum-hop-rate abstraction supplies independently
served pair rates, including zero pairs in the mean. Pair coverage, edge coverage,
physical systems and inserted trusted sites are comparable within these scenarios.
Taking the minimum of expected link rates assumes steady-state buffering; it is
not joint success of a single chain block. Simultaneous multicommodity throughput,
first-key latency, processing delay, outage distributions, energy and monetary
cost are not computed. Acquisition time is not service latency. Existing
asymptotic cost/uncertainty studies remain separate evidence.

## Validation and execution

Python 3.12.12; pinned tested dependencies in [requirements-workflow.txt](requirements-workflow.txt).
macOS 14.7.8, Intel two physical/four logical cores, 8 GB RAM. Two processes and
one BLAS thread per process avoid oversubscription. Quantiles are cached;
protocol/block curves and 8,501 distinct exact hop lengths are reused across all
networks. `--workers` permits scaling independent link evaluations to a multicore
node; distributed HPC scheduling and speedup scaling have not been benchmarked.

Exact successful commands from this branch (fresh output directories required):

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 /tmp/qkd-resume-venv/bin/python research/finite-key/run_workflow.py /tmp/qkd-topologybench /tmp/qkd-finite-workflow-final --workers 2
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /tmp/qkd-resume-venv/bin/python research/finite-key/validate_workflow.py /tmp/qkd-finite-validation-final
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /tmp/qkd-resume-venv/bin/python -m unittest discover -s research/finite-key -p 'test_*.py' -v
/tmp/qkd-resume-venv/bin/ruff check research/finite-key/*.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MPLBACKEND=Agg /tmp/qkd-resume-venv/bin/python research/finite-key/analyse_workflow.py /tmp/qkd-finite-workflow-final /tmp/qkd-finite-validation-final research/finite-key/workflow_results
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /tmp/qkd-resume-venv/bin/python research/finite-key/verify_workflow.py /tmp/qkd-finite-workflow-final /tmp/qkd-finite-links-rerun.csv
```

The whitespace-corrected figure export was rerun with the same analysis command
using `/tmp/qkd-finite-publication-final` as output and copied into the committed
result directory. Replace the temporary interpreter/data/output paths for another machine. To
publish compact tables and SVG figures, run `analyse_workflow.py RAW VALIDATION
OUTPUT`. Full hop/diagnostic outputs stay outside Git; manifests hash them. The
committed curve table drops large diagnostics, with its separate hash and explicit
projection label. A serial rerun of all 54 links is byte-identical to the two-process run, and
source/output hashes verify. Validation CSVs are also byte-identical across both
runs. No random seed affects deterministic rate/network calculations.
The confidence experiment uses seed 20261218, 100,000 repetitions, epsilon 0.01,
and exact Gaussian sufficient statistics, with Clopper–Pearson 95% intervals. It
does not empirically validate the much rarer security tails used in production.

Numerical tests: original TNO optical gain/error agreement; QOSST covariance and
pure-loss analytic limits; integer/nonnegative keys; high-loss zero, invalid
physical inputs, stricter security/larger-alphabet penalties, large-block limit;
previous rational/Decimal, exact sampling and LP audits. Additional experiments:
12 known-photon-count cases, regression coverage, 24 grid-refinement cases and
16 PE rectangles. Output checks require 840 unique rows, eight cases per topology,
finite metrics and valid failure budgets. All-105 results are predictions, not
independent experimental observations; no artificial confidence intervals are
attached to their deterministic differences.

Attempt record: the initial QOSST pure-loss comparison raised a math-domain error
in QOSST; this was reproduced before adding the independent covariance path and
analytic pure-loss check. Initial tests also exposed a missing import, corrected
before passing. Lint initially flagged import/pairwise and loop-closure issues;
all were corrected. A first full run at `/tmp/qkd-finite-workflow` completed but
had a DV efficiency transcription error (difference 8.58e-10); its outputs are
superseded by the exact-baseline final run. Source files changed before that first
manifest was written, so it is not used as final provenance. Validation was rerun
after moving settings into JSON. The staged whitespace check also caught Matplotlib SVG trailing whitespace;
the exporter now strips it and recomputes output hashes. No failed command is
evidence of passing a gate.

## Claim boundaries and next review

Established here: the listed numerical identities/limits, conditional model
predictions for all 105 inputs, and the measured grid sensitivity. Hypothesis:
these finite-data penalties materially alter deployment tradeoffs. Unsupported:
universal protocol superiority, globally optimal reach/cost, complete composable
security for the adapted implementations, or coherent-attack security for GG02.
A published complete finite-key figure/table has **not** been independently
reproduced with identical protocol conventions; component benchmarks replace that
gate for exploratory network execution only. Keep the PR draft for this reason.

Recommended next research task: independent theorem-to-implementation review of
the fixed-N BB84 sampling adaptation and GG02 digitisation/PE mapping, alongside
an identical-convention published finite-key benchmark. Grid convergence is also
required before elevating topology rankings to paper conclusions. Nothing here
changes or disputes the thesis's historical reproduction.
