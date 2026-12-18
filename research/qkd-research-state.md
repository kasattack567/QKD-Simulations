# Research continuity — finite-key

- Branch `finite-key`, separate worktree, from main `940607f`; draft
  [PR #8](https://github.com/kasattack567/QKD-Simulations/pull/8). Nothing merged.
- Latest user instruction expands beyond small increments: complete the finite-key
  workflow. Both expected-data block models, link studies, all-105 predictions,
  numerical validation, sensitivity, tables and SVG figures are now implemented.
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
- Security caveats: expected counts, fixed-N BB84 sampling adaptation, CV
  collective Gaussian scope, known receiver calibration, effective ADC alphabet;
  authentication absent. Complete proof validation and identical-convention
  published finite-key benchmark are still open. PR stays draft.
- Recommended next task: independent theorem-to-code review and full published
  block benchmark, then convergence before paper ranking claims.
- Memory tool unavailable; this repository is the durable record. Full raw results
  are outside Git; compact tables, figures, configs and source/output hashes are
  committed under `research/finite-key/workflow_results`.
