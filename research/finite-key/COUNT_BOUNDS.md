# Corrected finite-decoy count-bound solver

## Question and scope

Can an independent LP implementation correct the five reproduced discrepancies
and enclose known single-photon counts across multiple intensities and block sizes?
Unit: one basis's count-estimation block, separately for detections and errors.
This increment implements count bounds, not a secret-key rate. Branch `finite-key`,
parent `8e59810`, main `940607f`. Source hashes identify the experiment precisely.
The original simulator, dependency installation and thesis results are unchanged.

## Implementation and assumptions

[count_bounds.py](count_bounds.py) is independent of TNO's implementation. It uses
[Attema et al. (2021), Appendix B, equations 54–55](https://publications.tno.nl/publication/34638043/DioHvQ/attema-2021-optimizing.pdf),
consulted 2026-12-18, including the explicit PDF equations on page 22. Events are
detections or errors in one basis. Emitted basis-compatible trials are supplied
separately. Photon-number probabilities come from a Poisson mixture; intensity
labels condition on photon number. This presupposes the source's decoy-state
indistinguishability assumptions. It is not a proof for arbitrary real devices.

The implementation uses min/max objectives explicitly, includes photon number
M+1 in the omitted tail, permits retained contributions below the observed total,
and adds concentration deviations once in count units. Signed intensity deviations
sum to zero. Both event and emitted counts remain distinct after normalisation.
Each call reports the elementary statistical union, including photon truncation;
these unions are not automatically a composed secrecy/authentication budget.

The LP is scaled by max(total observed events, 1) to preserve conditioning when
loss is high. Input vectors must have consistent dimensions, nonnegative finite
counts, and positive intensity probabilities. Probabilities within 1e-12 of unit
sum are normalised explicitly. Supported numerical domain: emitted integer counts
1..2^53, intensities 0..10 photons/pulse, cutoff 1..100. Zero-weight intensities
must be removed by callers. Expected fractional observations are allowed for
engineering benchmarks; they are not actual integer measurement transcripts.

### Numerical bound versus physical security

HiGHS primal and dual feasibility tolerances are 1e-9. The wrapper rejects a
normalised residual above 1e-8 or an absolute primal/dual gap above 1e-7 times the
count scale. Infeasibility, iteration failure and bad/nonfinite solver output
raise errors; they are never silently converted into zero counts or zero rates.

For a minimisation LP with finite variable bounds, take inequality multipliers
y<=0 and unrestricted equality multipliers z. The expression
`y*b + z*e + min_{lower<=x<=upper} (c-A^T*y-E^T*z)*x` is a lower bound.
We compute it with exact rational representations of the assembled binary-float
coefficients and solver multipliers; it remains valid without exact stationarity.
The final event count is rounded outward. Maximisation reverses the objective.
This is an independently evaluated optimisation bound, not merely the returned
primal objective. A dedicated analytic test exercises imperfect dual stationarity.

**Limit:** Poisson probabilities and confidence coefficients are still assembled
in floating point. Their roundoff is not enclosed by interval arithmetic. Thus
the outward bound certifies optimisation of the assembled LP, not the exact
physical/statistical model or a composable key. Tiny primal residuals may place
an approximate primal point just outside its feasible set; report the diagnostics
rather than interpreting the primal value as the rigorous extremum.

## Controlled experiment and fairness

Configuration: [count_experiment_config.json](count_experiment_config.json).
Runner: [run_count_experiment.py](run_count_experiment.py).

| Quantity | Units | Values and rationale |
|---|---|---|
| Emitted basis trials N | pulses | 10^6, 10^8, 10^10; finite-size sensitivity |
| Intensities | photons/pulse | 0.6, 0.2, 0; two nonzero intensities and exact vacuum |
| Conditional intensity probabilities | dimensionless | 0.7, 0.2, 0.1; fixed across all cases |
| Synthetic transmission | dimensionless | 0.1; creates nontrivial known yields |
| Synthetic vacuum yield | events/pulse | 10^-6; exercises vacuum events |
| Error-event factor | dimensionless | 0.01 of detection events, for every photon number |
| Cutoff M | photons | 5,10,20; truncation sensitivity |
| Elementary failures | probability | 10^-12 each; fixed diagnostic allocations |
| Optimisation variables | counts/scale | retained photon-event counts and intensity deviations |

These are synthetic mathematical fixtures, not the thesis receiver. In particular,
the fixed error fraction for vacuum events is not a physical BB84 detector model.
Yields are `Y_l = 1-(1-vacuum)*(1-transmission)^l`. The Poisson generating function
provides total mean observations; the known single-photon component is computed
separately from its probability and yield. For error fixtures both are scaled
by 0.01. No fitting, protocol-specific optimisation or parameter tuning occurs.

There is no GG02 comparison, channel-distance conversion, clock, reconciliation,
phase-error inference, attack simulation, trusted-node chain, topology service,
latency, cost or rate floor in this experiment. No claim about their metrics is
supported. No RNG, seeds or repeated stochastic trials: exact mean fixtures,
one evaluation per case, then a deterministic reproducibility rerun. No Monte
Carlo confidence intervals or empirical security-failure coverage are inferred.

## Results and caveats

[CSV results](count_results/counts.csv) contain all 18 cases (3 block sizes ×
3 cutoffs × detections/errors), using 36 min/max solves. All known single-photon
counts lie inside the returned intervals. The corrected constraints accept the
unit-yield witness rejected in the preceding audit. A one-intensity analytic
case correctly remains uninformative, spanning 0..1,000 single-photon errors.

At M=10, the detection-interval width per emitted basis pulse is:

| N | Width / N |
|---:|---:|
| 10^6 | 0.037399600229232666 |
| 10^8 | 0.008855169542815648 |
| 10^10 | 0.0060645403758274406 |

Relative uncertainty decreases with N in this controlled case. Finite decoy
information can leave nonzero width even at very large N; no convergence to an
infinite-decoy estimator is claimed. Increasing cutoff is not uniformly tighter:
more photon variables and concentration allowances can slightly widen the LP.
The union also grows with cutoff: 1.0e-11, 1.5e-11, 2.5e-11 for M=5,10,20.
This is a fixed-elementary-allocation sensitivity study, not equal-total-security
comparison. Some detection/error lower bounds remain zero: that denotes lack of
count information, not a calculated zero secure-key rate.

Maximum observed normalised primal violation: 6.041556144253946e-13.
Maximum absolute primal/dual discrepancy: 2.443557605147362e-7 events.
These are numerical diagnostics, not statistical error probabilities.
CSV rerun was byte-identical. All 23 finite-key tests pass, including 10 new tests
for mixture containment, analytic limits, malformed inputs, source emission
counts, infeasible/non-converged LPs, bad successful solver outputs and outward
numerical bounds. No performance or HPC speedup is claimed by this small sweep.

## Reproduction and attempted checks

Python 3.12.12, NumPy 1.26.4, SciPy 1.17.1, Ruff 0.17.7; Intel macOS 14.7.8.
New implementation requires Python >=3.10, NumPy and SciPy (existing dependencies).
TNO is needed only for the older audit tests. The [manifest](count_results/manifest.json)
records configuration, environment, parent commit and source/config hashes.

Executed from this worktree root:

```sh
/tmp/qkd-resume-venv/bin/ruff format research/finite-key/count_bounds.py research/finite-key/test_count_bounds.py research/finite-key/run_count_experiment.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /tmp/qkd-resume-venv/bin/python -m unittest discover -s research/finite-key -p 'test_*.py' -v
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /tmp/qkd-resume-venv/bin/python research/finite-key/run_count_experiment.py research/finite-key/count_results
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /tmp/qkd-resume-venv/bin/python research/finite-key/run_count_experiment.py /tmp/qkd-count-bound-final
cmp research/finite-key/count_results/counts.csv /tmp/qkd-count-bound-final/counts.csv
/tmp/qkd-resume-venv/bin/ruff check research/finite-key/*.py
```

Use your Python executable and a fresh output directory when reproducing; existing
directories are refused. The final manifest was copied from the final rerun after
adding the bad-solver-output regression, preserving its updated test hash. All
scripts passed built-in Python compilation without writing bytecode. Initial
Ruff flagged import order and a nested context manager; these were corrected
without changing assertions. A later new-runner import-order fix was also applied.
All numerical/test runs succeeded. No AGENTS.md was found (rg exit 1: no matches).

## Review and next increment

Review: equations, count units, objective signs, truncation direction, normalised
residuals, rational dual derivation and the boundary between LP correctness and
security claims. No production paths, large artefacts or old results changed.
The implemented bounds pass controlled validation; published rate benchmarks,
phase-error population mapping and full failure accounting remain outstanding.
Next: resolve the single-photon sampling/security mapping and validate a complete
BB84 block key-length calculation. GG02 implementation and all-105 finite-key
runs remain later stages, under separately validated trust/security assumptions.

Final review extended the nonfinite-output guard to include the solver objective.
The 10 new tests were rerun successfully, and the experiment was rerun with the
same command to `/tmp/qkd-count-bound-reviewed`; its CSV again matched byte-for-byte.
The committed manifest is from that reviewed run. Final source hashes,
compilation, Ruff and `git diff --check` passed.

Git staging exposed CRLF CSV line endings. The runner now writes LF explicitly
for portable byte comparisons. A final rerun to `/tmp/qkd-count-bound-portable`
matched the LF CSV; its manifest is committed. This formatting-only change leaves
all numerical values unchanged; Ruff passed again.
