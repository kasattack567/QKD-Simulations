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
- [x] **2. Implementation and finite-key validation.** See the
  [completion record](finite-key/TASK2_VALIDATION.md): fixed-round BB84
  acceptance/proof mapping, conservative key-cap checks for all 27 designs,
  independent published-author GG02 finite-rate checks for all 12 positive link
  cases, and 43 passing tests. The older trusted-figure mismatch remains a
  disclosed external reference limitation and is not presented as a match;
  independent author-code evidence supplies the validation instead. Rates retain
  their nominal, assumption-conditional meaning; no device certification.
- [x] **3. Parameter provenance and fairness.** The [review](finite-key/PARAMETER_REVIEW.md)
  covers all 39 configuration leaves plus four derivation inputs, with 14 source
  records. Misattributions and joint-hardware claims are corrected; component,
  model and assumption values are distinguished. Sensitivity includes coupled
  detector/decoder choices and 74 deterministic link cases. The numeric baseline
  is unchanged; perfect maturity matching is neither claimed nor required.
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

Existing runs comprise 54 link cases, 840 topology cases and 36 sensitivities.
Task 2 now has 43 passing tests, 27 fixed BB84 acceptance designs and 12 positive
GG02 author-code comparisons; benchmark tables repeat byte-identically. Existing
link key lengths/rates are unchanged. See the [experiment index](experiment-index.md),
[evidence map](paper-evidence-map.md) and [completion record](finite-key/TASK2_VALIDATION.md).

Recommended next task: **4**, optimisation and numerical accuracy. Tasks 4–8
remain open. Task 3 provides parameter provenance and targeted link sensitivity,
not all-topology robustness, operational-yield validation or cost conclusions.
Its provenance table and source receipts supplement Task 2's formula checks.

Finish criteria for the project: correct and reproducible calculations, justified
assumptions, numerically adequate headline results, and conclusions that remain
supported within stated limitations. A transparent limitation is acceptable when
it does not invalidate the claim. Publication acceptance itself is external to
this checklist.

Task 1 verification: documented scenario constants checked against the executed
JSON configuration; 30 local Markdown links resolved; tracker checked for exactly
one completed task and seven open tasks; Git whitespace check passed. This was a
documentation-only change, so simulation tests were not rerun.

Task 2 completion evidence supersedes the earlier partial audit's open status,
while preserving its negative figure-comparison results. The new evidence uses
Wiesemann et al. (2026) for fixed-round acceptance mapping and pinned
Mountogiannakis et al. (2022) author code for an independent trusted finite-rate
benchmark. Tests and code references do not substitute for later independent
human review. Task 2 evidence is retained.

Task 3 completion: the baseline configuration is byte-identical and the original
wrapper AST unchanged after comment corrections. All 43 tests pass; source/output
hashes, provenance coverage, source IDs, derivations, clock/block accounting and
74 unique scenarios verify. Repeated CSV tables/summary are byte-identical. Exactly
Tasks 1, 2 and 3 are complete; five tasks remain.
