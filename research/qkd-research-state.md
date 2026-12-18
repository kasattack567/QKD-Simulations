# Research continuity — finite-key

- Branch `finite-key`, separate worktree, from main `940607f` on 2026-12-17.
- User requested investigation of finite-key BB84/GG02 and a separate branch.
- Original 55-page thesis was read in prior work. Preserve its asymptotic results;
  use 256 bit/s only and retain protocol-specific physical assumptions.
- PRs #3, #4, #6 and #7 remain pending, not main. #5 reproduction PR is closed.
  #7 provides all-105 asymptotic baseline/cost/legacy-uncertainty results.
  Independent branch `research/cost-resolution` has draft PR #9: zero equal-price winner flips on tested finer grids,
  but break-even tails are not converged (maximum shift 19.794%).
- [Finite-key investigation](finite-key/README.md): QOSST 0.10.0 has no finite-key
  calculator. TNO 2.0.4 has one but installed source has a negative security-budget
  residual, exponent/scientific-notation discrepancy against its paper, and an
  error-count/entropy issue requiring audit. Nine diagnostic calls returned finite
  positive numbers; they are not validated secure-rate results.
- Proposed CV layer: trusted heterodyne, collective Gaussian attack scope, explicit
  PE/entropy/privacy terms and convention mapping; general-attack claim deferred.
- Completed: [budget/sampling primitives](finite-key/REFERENCE.md), seven tests,
  188 exact small-population cases; no rate certification. Population mapping
  between single-photon errors and total sifted detections remains unresolved.
- Completed: [finite-LP audit](finite-key/LP_AUDIT.md), five source/constraint
  discrepancies reproduced; all 13 tests pass. Installed solver remains unchanged.
- Completed: [independent count-bound solver](finite-key/COUNT_BOUNDS.md): 18
  known-count cases enclosed, 23 tests passed, CSV rerun identical. Exact rational
  dual bounds cover floating-point LP coefficients, not the full physical model.
- Next: single-photon sampling/security mapping and BB84 block key length; then CV;
  validate links before extending to all 105. Equal states and equal time are
  separate comparisons. Allocate network failure budgets across used hop blocks.
- No library patched, no finite-key protocol ranking, no user results overwritten.
- Memory unavailable; this repository is the durable record. [Draft PR #8](https://github.com/kasattack567/QKD-Simulations/pull/8) is open to main; nothing merged.
