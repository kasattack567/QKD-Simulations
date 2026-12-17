# Research continuity

- Main inspected: `940607fa5be39e00065b2fdcc72c74fb88ccf759`.
- User priorities: use original code and saved thesis results; no thesis-reproduction
  PR; use 256 bit/s, never introduce an arbitrary 1,000 bit/s floor; prioritise
  performance and HPC before expanding scientific studies.
- Entire original MSc thesis (55 PDF pages, references and appendices included)
  read. See [context and assumptions](https://github.com/kasattack567/QKD-Simulations/blob/research/network-throughput/research/network-throughput/README.md).
- PR #5 closed at user's request, with recoverable branch history preserved.
  PR #3 (`research/topology-performance-baseline`) and PR #4
  (`fix/uncertainty-resume-provenance`) remain pending, not accepted into main.
- Previous increment branch: `research/network-throughput`; implementation commit `44bd6c6`.
  [PR #6](https://github.com/kasattack567/QKD-Simulations/pull/6) is open as a
  draft to main; nothing merged or set to auto-merge.
  User accepted the measured rate differences on 2026-12-17: dense is now
  the default in Python and Slurm; upstream remains an explicit option.
  Ten tests plus lint/syntax/diff checks pass after the default change.
  Slurm launcher reuses PR #3's runner instead of duplicating it.
- Memory tools are unavailable; these repository notes are the durable fallback.
- Results: nine tests passed; 266 link cases × three paired repetitions gave
  median 1.872× DV evaluation speedup (1.474–1.894×), max rate difference 0.038%.
  Both 105-topology/420-case runs completed at 256 bit/s; all non-rate metrics
  and CV outputs agree; maximum DV mean-rate difference 0.030%. Faster two-worker
  run took 229.557 s locally; no isolated full-workload speedup claim.
- Previous proposed next step: measure parallel scaling; cluster scaling remains unmeasured without
  a cluster connection. Independent optimiser accuracy analysis remains follow-up.

## Current increment — 105-topology comparison

- Previous all-105 branch: `research/all-topology-comparison`, from main `940607f`.
- User requested all topology-dependent analyses across 105 networks.
- [Experiment](https://github.com/kasattack567/QKD-Simulations/blob/research/all-topology-comparison/research/all-topologies/README.md): 840 baseline cases, 16,380 cost-surface
  cases, 8,610 price-curve cases, and 105 legacy-sample uncertainty summaries.
- Accepted dense engine imported from PR #6; runner imported from PR #3. Neither
  merged; no repeated implementation or six-topology reproduction PR.
- All 2,520 original-enumerator checks match exactly; seven focused tests pass.
  Main run completed in 247.992 s locally; not a controlled speedup or HPC result.
- Cost winner depends on clock, demand and site price. Exact SANET cost tie must
  not be misclassified using the rounded break-even midpoint. Twelve baseline
  networks need zero added DV relays; denominator handling is explicit.
- Original samples match N=1024 / seed=20260805, not default N=4096. No historical
  manifest; legacy provenance caveat remains. Only matched-clock sensitivity.
- Next: cost-grid interpolation/ceiling sensitivity on all 105 before paper claims.
- [Draft PR #7](https://github.com/kasattack567/QKD-Simulations/pull/7) is open to main; implementation/results commit `a39455f`. No merge/auto-merge.

## Current cost-resolution increment

- Branch `research/cost-resolution`, from main `940607f`; imports PR #7 at
  `aa841bc` and accepted dense engine from #6. No merges or duplicated pending code.
- [Results](cost-resolution/results.md): all 105 × both clocks × 13 demands ×
  six site prices, at 0.25 and 0.125 km. Zero equal-price ranking/tie changes,
  but maximum break-even shifts 8.97% and 19.79%; tail not converged.
- Shared 1,800 rate points match exactly. 48 targeted changed cases (CV only,
  five distinct edge lengths) have no direct-engine capacity shortfall, but
  finest-table interpolation underestimates a selected near-cutoff rate by 39.4%.
- Seven imported provisioning/adapter tests pass; all new scripts lint/compile.
  First comparison failed on CSV/in-memory float joins; grid-index join fixed it.
  Completed quarter-grid data explicitly reused and hashed, not falsely rerun.
- Next cost step: conservative adaptive/exact checks at near-cutoff candidate hops.
- User also requested separate `finite-key` branch, created from main in sibling
  worktree. [Draft PR #8](https://github.com/kasattack567/QKD-Simulations/pull/8)
  records QOSST's missing finite-key support and TNO 2.0.4 source issues. Nine
  positive diagnostic returns are not secure-rate evidence. Next finite-key step:
  audited BB84 security budget and phase-error reference, then CV finite layer.
- [Draft PR #9](https://github.com/kasattack567/QKD-Simulations/pull/9) is open; experiment commit `043cf29`. Memory unavailable; repo notes used.
