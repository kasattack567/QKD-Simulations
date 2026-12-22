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
- [x] **4. Optimisation and numerical accuracy.** See the
  [review](finite-key/OPTIMISATION_REVIEW.md): 54 link cases separate fixed-domain
  refinement from wider ranges; 8,501 exact hop distances and 1,680 network rows
  cover all 105 topologies at two numerical settings. Declared tolerances pass,
  one old protocol winner changes, one comparison is close, and discrete relay
  effects are explicit. 51 tests pass; no global-optimality claim.
- [x] **5. Network and cost interpretation.** See the
  [review](finite-key/NETWORK_COST_REVIEW.md): independent input/path/resource
  verification for all 105 topologies and 840 network cases; 65,520 nominal cost
  and 196,560 price cases with parallel blocks budgeted. Direct capacities,
  channel/duplicate-row sensitivity, complete bills and price crossings are
  verified. Asymptotic PR #9's unresolved quantitative tail is excluded from
  paper evidence rather than transferred. 59 tests pass.
- [x] **6. Final reproducible experiments.** See the
  [reproduction record](finite-key/REPRODUCIBILITY.md): scientific commit `0dc17fc`,
  fresh isolated environment with 32 hash-locked dependencies and fresh input
  download; all 49 final output targets match exactly. All 105 topologies, zeros,
  ties and solver statuses are retained; 59 scientific tests and seven reproduction
  guard checks pass. The eleven-stage pipeline takes 24 min 9 s on the recorded
  two-core host. Seeded component validation and confidence intervals reproduce.
  Same-platform evidence; no causal finite/asymptotic claim or device certification.
- [x] **7. Conclusions and manuscript.** The [manuscript package](paper/README.md)
  contains an eight-page main paper, four-page supplement, four vector figures,
  42 generated numerical facts, 21 claim records and 19 consulted references.
  Fifteen assets reproduce exactly; PDF layout/citations/evidence checks pass.
  Protocol/scenario effects, zeros, close cases and negative findings remain
  explicit. No model or parameter changes; independent final review remains Task 8.
- [ ] **8. Final review and release.** Cross-check manuscript/code/results; seek
  qualified independent review where feasible; resolve material findings, document
  limitations and identify/archive the publication version. No automatic merge.

## Current evidence and next task

Historical workflow runs comprise 54 link cases, 840 topology cases and 36 sensitivities.
Task 2 now has 43 passing tests, 27 fixed BB84 acceptance designs and 12 positive
GG02 author-code comparisons; benchmark tables repeat byte-identically. Existing
snapshot key lengths/rates are unchanged; Task 4 adds separate refined results. See the [experiment index](experiment-index.md),
[evidence map](paper-evidence-map.md) and [completion record](finite-key/TASK2_VALIDATION.md).

Recommended next task: **8**, final review and release. Task 8 remains
open. Task 3 provides parameter provenance and targeted link sensitivity,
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
74 unique scenarios verify. Repeated CSV tables/summary are byte-identical. At
that stage Tasks 1–3 were complete and five tasks remained.

Task 4 completion: original physical parameters, budgets and availability floor
are unchanged. Fixed-domain rates improve by up to 6.944% BB84 / 1.412% GG02.
The refined asymmetric relay counts are BB84/GG02 21/84; the SPIRALIGHT matched
direct margin is numerically close. Standard/tight refinement changes no winner,
coverage, system count or topology ordering. The original grid did change resource
counts and ordering, including a placement-driven throughput decrease; these are
retained findings. Wider-domain topology robustness and equal-cost conclusions
are not established. Final source/output checks pass and the link table repeats
byte-identically across worker counts. At that stage Tasks 1–4 were complete
and four tasks remained.

Task 5 completion: all input hashes match and the only removed row is Oxford's
known zero self-loop. Parallel-row interpretation is explicit; the five exact
repeats have an equal-price sensitivity check. All 840 independent forest/path
aggregate checks match. Every reported cost bill meets its nominal per-edge
capacity, channel limit and model-failure reserve. Largest setting-resolution
break-even movement is 0.5681% with no equal-price winner flips; 106 near-parity
cases are labelled. The eight-channel constraint changes eight equal-price
outcomes. All six numerical CSV tables and the summary repeat byte-identically;
59 tests, source/data hashes, analytic crossings and resource accounting pass.
Tasks 1–5 are complete within their stated conditional scope; three tasks remain.
Task 6 should freeze/reproduce these configurations and use compatible references
before attributing differences from the thesis/asymptotic work to finite size.

Task 6 completion: all final Task 2–5 evidence and the seeded component validation
reproduce in a clean checkout/environment without changing scientific assumptions
or numerical tolerances. The new receipts retain 324 zero-mean network rows,
798 partial/zero-coverage rows, 58 equal-price cost ties and zero solver failures
among 17,896 status records. A deliberate zero-row deletion is rejected. Full
commands, source/configuration/dependency/input hashes, actual runtimes and failed
preparation attempts are recorded. No compatible paired asymptotic control has
been added, so finite-size attribution relative to the thesis remains unsupported
and must be excluded from manuscript conclusions. Tasks 1–6 are complete within
this conditional scope; Tasks 7–8 remain open. Do not start Task 7 automatically.

Task 7 completion: [main PDF](paper/manuscript.pdf) and
[supplement](paper/supplement.pdf) compile to eight/four pages. The source
bibliography and claim ledger resolve; numerical facts are generated from frozen
evidence. All four figures and derived data repeat exactly without importing a
rate model. Layout checks find no overfull boxes, unresolved references or clipped
text; 14/five underfull warnings are retained and visually reviewed. The original
scientific source/configuration/results are unchanged. Qualified historical
context is not presented as a causal finite/asymptotic contrast. Authorship,
affiliation, funding/conflicts, journal format, independent review and archival
release remain Task 8; no merge or submission. Do not start Task 8 automatically.
