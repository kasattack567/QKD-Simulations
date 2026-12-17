# Research continuity

- Main inspected: `940607fa5be39e00065b2fdcc72c74fb88ccf759`.
- User priorities: use original code and saved thesis results; no thesis-reproduction
  PR; use 256 bit/s, never introduce an arbitrary 1,000 bit/s floor; prioritise
  performance and HPC before expanding scientific studies.
- Entire original MSc thesis (55 PDF pages, references and appendices included)
  read. See [context and assumptions](network-throughput/README.md).
- PR #5 closed at user's request, with recoverable branch history preserved.
  PR #3 (`research/topology-performance-baseline`) and PR #4
  (`fix/uncertainty-resume-provenance`) remain pending, not accepted into main.
- Active branch: `research/network-throughput`; implementation commit `44bd6c6`.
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
- Next: measure parallel scaling; cluster scaling remains unmeasured without
  a cluster connection. Independent optimiser accuracy analysis remains follow-up.
