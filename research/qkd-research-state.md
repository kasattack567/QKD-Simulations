# Research continuity — finite-key

- Branch `finite-key`, separate worktree, from main `940607f`; draft
  [PR #8](https://github.com/kasattack567/QKD-Simulations/pull/8). Nothing merged.
- Latest instruction: finish one publication task at a time and report back.
  **Tasks 1–4 are complete** for the documented conditional simulation scope;
  see [scope](publication-scope.md), [tracker](publication-checklist.md) and
  [Task 2 evidence](finite-key/TASK2_VALIDATION.md). Do not start Task 5 automatically.
- Fairness means justified protocol-specific choices, not equal technology maturity.
- Entire 55-page thesis read in preceding work. Historical code/results preserved;
  floor stays 256 bit/s. No thesis reproduction PR reopened (#5 remains closed).
- Verified branch name `research/topology-performance-baseline`; #3/#4/#6/#7 are
  pending, not main. #7 is the asymptotic all-105/cost baseline. Separate #9 cost
  resolution found no tested winner flips but nonconverged break-even tails.
- [Workflow](finite-key/WORKFLOW.md), [results](finite-key/RESULTS.md): 54 link cases,
  840 topology cases (105 × 2 clocks × 2 protocols × 2 modes), 8,501 exact hop
  evaluations, 36 assumption sensitivities. No simultaneous traffic or latency.
- BB84 uses Lim v1 analytic three-intensity bounds plus conservative Serfling
  sampling; the separately corrected LP is retained as audit evidence, not the
  rate backend. GG02 uses independent trusted-heterodyne covariance, Gaussian
  regression PE and Pirandola finite-size terms. No dependency patched.
- Initial workflow validation: 30 tests; 36 QOSST noisy-point comparisons, 12 pure-loss analytic points,
  12 controlled decoy cases, 16 PE rectangles. 100,000 seeded regression repeats
  support 1%/1% confidence-bound coverage, not rare security-tail validation.
- Historical mixed-domain/grid checks found up to 20.94% BB84 / 40.60% GG02 gains.
  Task 4 now separates fixed-domain resolution from domain sensitivity; use the
  refined results below for subsequent work. Global optimality and wider-domain
  topology robustness remain unestablished.
- Original-grid model reaches at 10 seconds: BB84 174.852 km; GG02 70.791 km matched / 52.628 km
  deployed, under conservative network budget and 256 bit/s floor. Relay results
  use different resources; no equal-cost protocol advantage is supported.
- Task 2 closure: fixed-round/fixed-output BB84 acceptance mapping to Wiesemann
  et al., arXiv:2405.16578v3, Theorem 2 / Appendix A.2. New immutable planner
  accepts a predeclared key or aborts; no adaptive key extension. All 27 designs
  respect mapped caps; 21 positive designs retain at least 78 bits of slack.
- Independent GG02 benchmark: pinned softquanta/hetCVQKD author functions,
  commit 4e79f1865e6442f7f3bd22652b20b55d3c73ed26. All 12 positive stored cases
  agree after the documented conservative AEP difference; maximum 4.510e-7
  bits/use, tolerance 1e-5 reflecting reference float32 eigenvalues. PE bounds
  are held common; no full author decoder/data-pipeline run is claimed.
- Task 2 had 43 passing tests. The earlier alphabet consistency fix and 54 unchanged link
  results are retained. New benchmark tables and summary repeat byte-identically.
- Original Figure 4 mismatch remains an external reproducibility limitation:
  four trusted points outside plotted strokes. No root cause, publication error
  or successful reproduction is claimed. It is excluded as validating evidence,
  replaced by the independent published-author benchmark, not parameter fitting.
- Security scope: authenticated classical channel assumed; authentication costs
  not simulated; ideal source and basis-independent BB84 detector assumptions;
  trusted calibrated GG02 receiver and collective Gaussian scope. Nominal counts
  choose acceptance plans before a run; actual acceptance/decoding yield is not
  measured. Legacy expected-rate fields are nominal planning predictions, not
  unconditional realised throughput or device certificates.
- Tasks 5–8 remain open. Next recommended task is network and finite-key cost interpretation.
  The earlier wider-grid study changed domains and resolution simultaneously.
  Finite-key costs, optimisation convergence and publication conclusions are not
  established by Task 2. PR #8 stays draft; nothing merged.
- Memory tool unavailable; repository notes are authoritative. Historical outputs
  and manifests are preserved, with new records under finite-key/task2_validation_results.

- Task 3: [parameter review](finite-key/PARAMETER_REVIEW.md), 43 provenance rows
  cover 39 config leaves and four derivation inputs; 14 source records with
  inspected PDF fingerprints. Thesis source trail confirmed more precise than
  old param.md. Numerical baseline preserved; cv_hetro.py comments only (AST same).
- Corrected Wang title and classification of noise coefficients as model values;
  2 dB optics tied to Duplinskiy, not unspecified Kelsey; CV electronics 0.1 tied
  to Wang, not Zhang 2020. 1 ns dark-count window is an assumption. Clason system
  clock is 50 MHz, not the composite 1 GHz reference. No equal-maturity or joint
  device demonstration claim. Historical 'deployed' label means asymmetric
  engineering clock scenario, not a measured pair.
- 74 targeted link cases (62 equal-N, 12 clock cases) and five-point noise-envelope
  cross-check completed. Tables/summary repeat identically; 43 tests pass. Coupled
  efficiency/dark-count and beta/FER cases preserve reported pairs. Ranges are
  stress scenarios, not empirical priors or confidence intervals.
- At 25 km nominal rate ordering changes with clock scenario; at 75 km three
  separate changes make GG02 positive from a zero baseline. No universal ranking,
  all-105 robustness or cost conclusion is established. Do not retune a baseline
  to favour either protocol. Literature-anchored composite modelling is the
  fairness standard; saturation, duty cycle and true processing yield remain
  outside the nominal-rate prediction.

- Task 4: [optimisation review](finite-key/OPTIMISATION_REVIEW.md) and
  [compact evidence](finite-key/optimisation_results). Bounded Powell search retains
  original-grid candidates; independent nested grids/centre starts challenge it.
  Fixed physical baseline/domains are unchanged; wider domains are separate.
- 54 link cases × seven methods, 8,501 exact hop distances and 1,680 network rows
  cover all 105 topologies at standard/tight numerical settings. All declared
  numerical tolerances pass, zero solver failures; 51 tests pass. Complete link
  tables repeat byte-identically with one versus two workers. Final full audit
  took 602.3 s; link repeat 43.9 s. No controlled speedup or clean-environment
  release-reproduction claim.
- Original-grid-to-refined link gains: max 6.944% BB84 / 1.412% GG02. ANS changes
  from GG02 to BB84 under asymmetric-clock minimum-relay placement (totals 21/84).
  SPIRALIGHT matched/direct remains nominally GG02-leading but numerically close.
  No standard/tight winner, coverage, system-count or topology-order changes.
- Reaches: 175.1269 km BB84; 52.6405/70.7929 km GG02 at 100 MHz/1 GHz. Refinement
  changes minimum-relay bills in 19 BB84, 11 asymmetric GG02 and one matched GG02
  topologies. HIBERNIACANADA falls from 98 to 97 BB84 systems and loses 60.29% mean
  pair rate through longer hop geometry. This is not a worse fixed-link rate.
- No edge decision is ambiguous inside actual bisection brackets. A separate
  ±10 m reach band affects 2/14/16 relay edge occurrences; retain geometry
  sensitivity when interpreting costs. Wider domains improve some links much
  more, including two BB84 zero-to-positive cases; no wider-domain all-105
  robustness claim is supported.
- New analysis initially failed when pandas merged adjacent binary64 distances.
  Round-trip CSV parsing and a regression test preserve all hop IDs. Raw data were
  not dropped or averaged. Original models/config/results remain unchanged.
- Use `tight` selections in the new optimisation runner/results for subsequent
  paper and cost work. Historical run_workflow.py still implements the original
  coarse grid; do not accidentally use it as the refined numerical baseline.
  Raw final audit: /tmp/qkd-task4-final; link repeat: /tmp/qkd-task4-repeat.
- Draft PR #8 remains the active finite-key PR. #7 and #9 were rechecked: both
  still open drafts, nothing merged. Memory remains unavailable; these notes,
  experiment index and evidence map are the durable record. Next: Task 5 only.
