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
asymptotic/cost evidence separate from finite-key predictions. Tasks 2–4 now supply conditional validation, parameter provenance and fixed-domain
numerical assessment. Task 5 now supplies conditional network/cost evidence; independent
human review remains part of the final publication review.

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

Task 4 [numerical review](finite-key/OPTIMISATION_REVIEW.md) supports these
conditional findings using the unchanged physical baseline:

| Statement | Validated evidence | Boundary |
|---|---|---|
| Original grid resolution affects link rates and some network conclusions | [Link comparisons](finite-key/optimisation_results/link_comparisons.csv), [rankings](finite-key/optimisation_results/rankings.csv) | Up to 6.944% BB84 / 1.412% GG02 fixed-domain link gains; ANS asymmetric relay winner flips to BB84 |
| Refined fixed-domain results meet declared practical numerical tolerances | [Summary](finite-key/optimisation_results/summary.json), 8,501 paired exact hops, 840 paired network cases, dense grids and centre starts | Empirical accuracy, not global optimality or statistical confidence; SPIRALIGHT matched/direct is numerically close |
| Minimum-relay geometry can reduce throughput when supported reach increases | [Before/after table](finite-key/optimisation_results/network_comparisons.csv) | HIBERNIACANADA BB84: 98→97 systems, about 60.29% mean-rate decrease; placement effect, not fixed-link deterioration |
| Standard/tight refinement leaves tested rankings and resource counts stable | [Topology ordering](finite-key/optimisation_results/topology_ordering.csv), [geometry sensitivity](finite-key/optimisation_results/reach_geometry.csv) | Fixed bounds and tested settings only; ±10 m sensitivity can change discrete counts |
| Wider operating domains can change rates much more than resolution | [Link comparisons](finite-key/optimisation_results/link_comparisons.csv) | Separate domain sensitivity; two BB84 zeros become positive; no all-topology robustness or adopted new baseline |

For link/network claims use Task 4’s refined `tight` results, not historical
coarse-grid values as if already numerically adequate; use Task 5 below for cost. These findings do not establish an
equal-cost advantage, unconditional operational yield or device security.

Task 5 [network/cost review](finite-key/NETWORK_COST_REVIEW.md) establishes the
following additional conditional findings:

| Statement | Evidence | Boundary |
|---|---|---|
| All 105 workbook inputs and refined network aggregates verify independently | [Inventory](finite-key/network_cost_results/topology_inventory.csv), [840 forest checks](finite-key/network_cost_results/network_audit.csv) | Native source rows preserved; Oxford exception; explicit parallel-row interpretation; not geographic/buildability certification |
| Finite-key costs can be compared at identical nominal per-edge targets with parallel blocks charged | [Primary cube](finite-key/network_cost_results/primary_costs.csv), [verification](finite-key/network_cost_results/verification.json) | 10 s, epsilon=1e-15 per system within common network reserve; trusted sites; hardware/site-only costs |
| Tested cost conclusions are numerically adequate for the declared control policies | [Summary](finite-key/network_cost_results/summary.json), [close cases](finite-key/network_cost_results/close_or_policy_sensitive_cases.csv) | Maximum break-even shift 0.5681%; no resolution-induced equal-price winner flips; 106 near-parity/tied comparisons; not a global continuous optimum |
| Cost ordering depends on clocks, demand and relative resources/prices | [Scenario summary](finite-key/network_cost_results/scenario_summary.csv), [price summary](finite-key/network_cost_results/price_summary.csv), [figure](finite-key/network_cost_results/cost_tradeoffs.svg) | At 100 Mbit/s equal-price endpoints matched clocks favour GG02/all 105; asymmetric clocks favour BB84/all 105; not observed market prices or unconditional yield |
| Eight-channel availability can alter equal-price conclusions | [Changed-row overlay](finite-key/network_cost_results/eight_channel_changes.csv), [summary](finite-key/network_cost_results/summary.json) | Eight outcome changes in the tested grid; illustrative resource constraint, not a universal channel limit |
| Exact duplicate-row interpretation changes bills but no tested equal-price winners | [Sensitivity](finite-key/network_cost_results/duplicate_row_sensitivity.csv) | Five exact duplicates; differing-length routes retained; no invariance claim at arbitrary prices |

Asymptotic PR #9's precise break-even tails are **not** eligible quantitative
paper evidence. This finite-key study does not fix that separate branch, and a
finite/asymptotic contrast is not a causal finite-size result without compatible
controls. Task 6 now freezes and reproduces the final finite-key experiments;
it does not supply a compatible paired asymptotic control. Market pricing, simultaneous service,
lifetime costs and geographic relay siting remain outside the declared model.

Task 6 [final reproduction](finite-key/REPRODUCIBILITY.md) adds engineering evidence:

| Statement | Validated evidence | Boundary |
|---|---|---|
| Final conditional experiments reproduce in a fresh environment from frozen source | [49 comparisons](finite-key/reproduction_results/comparisons.csv), [execution](finite-key/reproduction_results/execution.json), full dependency lock | Same platform, source `0dc17fc`; exact bytes or gzip payloads; not independent human scientific review |
| Zero, tie and numerical-failure outcomes remain in the final evidence | [Summary](finite-key/reproduction_results/summary.json), [guard checks](finite-key/reproduction_results/negative-checks.json) | 324 zero-mean network rows, 58 cost ties across the full scenario cube; zero solver failures; a removed zero-key row is detected |
| Ordinary-tail component coverage is reproducible with declared uncertainty | [Fresh validation receipt](finite-key/reproduction_results/validation_manifest.json), retained seed/95% intervals in summary | 100,000 repeats, seed 20261218, epsilon 0.01; no empirical validation of rare security tails |

These repetitions do not strengthen the underlying model assumptions into a
device guarantee or operational service promise. There is no controlled evidence
that finite size alone explains changes from the thesis. Task 7 must keep that
claim excluded and use the recorded within-model comparisons. Tasks 7–8 remain.

Task 7 now supplies the [eight-page manuscript](paper/manuscript.pdf),
[four-page supplement](paper/supplement.pdf) and [rebuild instructions](paper/README.md).
Use its [21-row claim ledger](paper/claim-ledger.csv) as the manuscript-level map;
[42 generated facts](paper/assets/facts.json) identify exact files/selections for
headline values. Four figures use the complete declared datasets, with explicit
zero cases, cost aggregation and sensitivity-study boundaries. Exceptional named
networks diagnose exhaustive-audit results rather than represent a selected sample.

The [presentation validation](paper/validation.json) verifies all 15 generated
assets repeat byte-identically, their ten numerical input fingerprints, citation
coverage and PDF page/text bounds. These are engineering checks, not stronger
security or operational claims. No scientific configuration/result was changed.
The thesis contrast stays historical; the older reference mismatch remains
negative evidence. Task 8's independent review and archival release remain open.
