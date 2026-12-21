# Paper evidence map

| Statement | Evidence | Classification / boundary |
|---|---|---|
| Installed QOSST has no finite-key calculator | Inventory and official docs in [audit](finite-key/README.md) | Version-specific engineering finding |
| Pinned TNO finite-key path has implementation discrepancies | [LP audit](finite-key/LP_AUDIT.md), probe and exact source hashes | Engineering finding; not indictment of the theorem |
| Independent count bounds enclose controlled counts | [18 cases](finite-key/COUNT_BOUNDS.md) | Numerical LP evidence, not security proof |
| Both finite-block research models and all-105 workflow execute | [workflow](finite-key/WORKFLOW.md), manifests, 840 rows | Established execution and conditional model predictions |
| Trusted-heterodyne information calculation matches independent references | [tests](finite-key/test_block_models.py): 36 QOSST and 12 analytic pure-loss points | Numerical component validation |
| Gaussian PE intervals show expected ordinary-tail coverage | [100,000 repeats](finite-key/workflow_results/regression_coverage.csv) | Statistical evidence at epsilon 0.01 only |
| At specified grids, matched-clock direct mean pair rates favour BB84 in 43 / GG02 in 37 topologies, with 25 zero ties | [summary](finite-key/workflow_results/summary.json), [all rows](finite-key/workflow_results/networks.csv) | Conditional expected-data result; not global optimum or universal advantage |
| Relay comparisons depend on trust/resources as well as protocol | [network summary](finite-key/workflow_results/network_summary.csv): median systems 95 BB84 / 213 matched GG02 / 284 deployed GG02 | Conditional resource result; no equal-cost advantage |
| Tested rates depend on parameter-search choices | [24 checks](finite-key/workflow_results/grid_sensitivity.csv): up to 20.94% / 40.60% increases | Established combined resolution/domain sensitivity; does not isolate fixed-bound convergence |
| Finite blocks change rankings relative to the thesis | No controlled paired asymptotic comparison in this branch | Hypothesis only |
| Expected-data models have documented formula/proof mapping and independent numerical checks | [Task 2 validation](finite-key/TASK2_VALIDATION.md) | Conditional model validation; not operational key certification; actual acceptance/decoding yield and broader paper tasks remain open |

Underlying constructions: [Lim v1](https://arxiv.org/pdf/1311.7129v1) and
[Pirandola 2021](https://eprints.whiterose.ac.uk/id/eprint/184046/1/PhysRevResearch.3.043014.pdf).
Read [assumption/implementation differences](finite-key/WORKFLOW.md). Do not cite
the initial TNO probe outputs as validated secure rates. Keep separate PR #7's
asymptotic/cost evidence separate from finite-key predictions. Recommended next
research task is independent proof/benchmark review, then optimisation convergence.

Interpret claims under the [publication comparison rules](publication-scope.md).
Task 1 establishes scope only; it does not resolve the numerical or proof-review
items in the [completion tracker](publication-checklist.md).

Task 2 [independent block audit](finite-key/BLOCK_AUDIT.md) confirms arithmetic
agreement for all 54 recorded link configurations and fixes an invalid-alphabet
input case. This is functional correctness evidence. The six-point published
figure comparison matches only the two untrusted-receiver points; the four
trusted-receiver points differ outside the plot strokes. No claim of complete
published benchmark reproduction or complete proof validation is supported.

Task 2 is now closed for the conditional simulation scope: a fixed-round BB84
acceptance contract maps to the consolidated theorem with conservative overhead,
and independent published-author GG02 functions agree within 4.510e-7 bits/use
after the known AEP-convention difference. All prior mismatched Figure 4 points
remain in the record and are not validating evidence. No root cause is claimed.
The rates are nominal planning predictions; do not promote them to unconditional
operational throughput or a device-security guarantee.

Task 3 [parameter review](finite-key/PARAMETER_REVIEW.md) supports describing the
baseline as a literature-anchored composite engineering scenario. It does not
support equal technology maturity or a jointly demonstrated hardware pair. Noise
coefficients are source modelling choices, and timing-window/transfer assumptions
are explicit. The [74 cases](finite-key/parameter_review_results/links.csv) show
clock-dependent nominal ordering and parameter-sensitive zero-key boundaries;
they are not evidence of all-105 robustness. The numerical baseline was not changed.
