# Publication completion tracker

Work on one numbered task at a time and report back when it is finished, as the
user requested. Existing experiments are evidence to inspect, not automatic
completion of the encompassing task. Fairness means justified comparisons of
different technologies, not guaranteed technological equivalence.

- [x] **1. Scope and comparison rules.** Research questions, units, main/supplement
  scenarios, clock/state distinctions, availability floor and metric boundaries
  are defined in [publication-scope.md](publication-scope.md). Documentation checked
  against the recorded configuration; no simulation or scientific validation
  claimed by this completion.
- [ ] **2. Implementation and finite-key validation — in progress.** See the
  [block audit](finite-key/BLOCK_AUDIT.md): an alphabet guard is fixed, 37 tests
  pass and all 54 existing link results are unchanged. The trusted-figure gap and
  complete fixed-N BB84 proof mapping remain open. Resolve or accurately explain
  the trusted-GG02 benchmark discrepancy; check complete BB84/GG02 formula,
  sampling, leakage, discretisation and failure-budget mapping; retain meaningful
  limits/error tests. Use established constructions with justified adaptations;
  state any remaining conditional scope. Tests alone are insufficient.
- [ ] **3. Parameter provenance and fairness.** Source consequential values and
  compatible hardware combinations; justify protocol-specific receivers, clocks,
  reconciliation and trust choices; identify defensible sensitivity ranges.
  Perfect equality is not a completion condition.
- [ ] **4. Optimisation and numerical accuracy.** Separate fixed-bound resolution
  from wider operating ranges; set practical tolerances and assess boundary
  solutions and conclusion/ranking stability. No global-optimality proof required.
- [ ] **5. Network and cost interpretation.** Verify all 105 inputs and exceptions,
  paths/relays/denominators/budgets; finish finite-key cost scenarios with equal
  declared service targets, resource bills and price sensitivity. Address existing
  asymptotic cost-resolution sensitivity without silently transferring its results.
- [ ] **6. Final reproducible experiments.** Rerun affected scenarios after justified
  corrections, freeze configurations/commits, retain zero/failure cases, verify
  clean-environment reproduction and record actual runtime/environment. Use seeds
  and statistical uncertainty when the experiment is stochastic.
- [ ] **7. Conclusions and manuscript.** Map claims to evidence, separate protocol
  and scenario effects, retain negative findings, prepare consistent figures and
  the 7–8-page manuscript plus supplementary/reproducibility material.
- [ ] **8. Final review and release.** Cross-check manuscript/code/results; seek
  qualified independent review where feasible; resolve material findings, document
  limitations and identify/archive the publication version. No automatic merge.

## Current evidence and next task

Existing finite-key runs comprise 54 link cases, 840 network cases and 36
sensitivities; 30 tests passed at commit `2ff1bc6`. This tracker does not claim
those checks were rerun for the scope-only change. See the
[experiment index](experiment-index.md) and [evidence map](paper-evidence-map.md).

Recommended next task: **2**, beginning with a reproducible record of the
published-figure comparison. The exploratory trusted-receiver discrepancy was
observed after `2ff1bc6` in scratch calculations; it remains unresolved and is not
a confirmed production-code defect. The earlier wider-grid study also changed
parameter bounds, so it does not isolate resolution convergence. Neither issue
was fixed during Task 1.

Finish criteria for the project: correct and reproducible calculations, justified
assumptions, numerically adequate headline results, and conclusions that remain
supported within stated limitations. A transparent limitation is acceptable when
it does not invalidate the claim. Publication acceptance itself is external to
this checklist.

Task 1 verification: documented scenario constants checked against the executed
JSON configuration; 30 local Markdown links resolved; tracker checked for exactly
one completed task and seven open tasks; Git whitespace check passed. This was a
documentation-only change, so simulation tests were not rerun.

Task 2 evidence added without marking it complete: 27 Decimal BB84 checks, 27
whole-GG02 reference checks, and six source-fingerprinted published-figure points.
Two untrusted-receiver points agree within plotted strokes; four trusted points
do not. Exact blocker, assumptions and attempted commands are in the audit.
