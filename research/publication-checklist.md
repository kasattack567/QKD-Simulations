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

Existing runs comprise 54 link cases, 840 topology cases and 36 sensitivities.
Task 2 now has 43 passing tests, 27 fixed BB84 acceptance designs and 12 positive
GG02 author-code comparisons; benchmark tables repeat byte-identically. Existing
link key lengths/rates are unchanged. See the [experiment index](experiment-index.md),
[evidence map](paper-evidence-map.md) and [completion record](finite-key/TASK2_VALIDATION.md).

Recommended next task: **3**, parameter provenance and fairness. Tasks 3–8
remain open. Task 2 did not retune parameters, run topology/cost studies or
validate operational acceptance/decoding yield. The earlier wider-grid study
changed bounds as well as resolution; Task 4 must separate those effects.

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
human review. Exactly Tasks 1 and 2 are complete.
