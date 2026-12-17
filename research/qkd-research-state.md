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

- Active branch: `research/all-topology-comparison`, from main `940607f`.
- User requested all topology-dependent analyses across 105 networks.
- [Experiment](all-topologies/README.md): 840 baseline cases, 16,380 cost-surface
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
