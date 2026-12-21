# Research continuity — finite-key

- Branch `finite-key`, separate worktree, from main `940607f`; draft
  [PR #8](https://github.com/kasattack567/QKD-Simulations/pull/8). Nothing merged.
- Latest instruction: finish one publication task at a time and report back.
  **Tasks 1, 2 and 3 are complete** for the documented conditional simulation scope;
  see [scope](publication-scope.md), [tracker](publication-checklist.md) and
  [Task 2 evidence](finite-key/TASK2_VALIDATION.md). Do not start Task 4 automatically.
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
- 30 tests pass; 36 QOSST noisy-point comparisons, 12 pure-loss analytic points,
  12 controlled decoy cases, 16 PE rectangles. 100,000 seeded regression repeats
  support 1%/1% confidence-bound coverage, not rare security-tail validation.
- Optimisation remains a material limitation: 24 nested/wider-grid cases raise
  positive rates up to 20.94% BB84 / 40.60% GG02; one BB84 zero becomes positive.
  All-105 ranking stability under refinement is not established.
- Model reaches at 10 seconds: BB84 174.852 km; GG02 70.791 km matched / 52.628 km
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
- 43 tests pass. The earlier alphabet consistency fix and 54 unchanged link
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
- Tasks 4–8 remain open. Next recommended task is optimisation/numerical accuracy.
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
