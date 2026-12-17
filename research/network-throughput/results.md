# Results and review decision

The user accepted the measured numerical differences on 2026-12-17. The faster
**dense backend is now the default**, with upstream retained as an explicit
option. Dense linear algebra changes floating-point optimisation trajectories;
this selection does not imply bitwise equivalence or alter historical results.

## Full TopologyBench integration

Both runs completed all **105 distinct workbooks × 2 protocols × 2 modes = 420
cases**, at **256 bit/s** and matched **1 GHz** clocks. Input checksums matched.

| Check | Outcome |
|---|---|
| Coverage, links alive, trusted-relay counts and other non-rate metrics | Identical in all 420 cases |
| CV result dictionaries | Exactly equal in all 210 cases |
| Maximum relative difference in DV average pair rate | 0.0296812%, PACKETEXCHANGE, relayed |
| Rate at that maximum | 497.719578 → 497.867307 bit/s |
| Original optimiser, one worker, exact-rate cache | 478.937 seconds |
| Dense optimiser, two workers, exact-rate cache | 229.557 seconds |

The last two rows are operational wall times, **not an isolated backend speedup**:
worker counts differ and early upstream execution overlapped exploratory checks.
Do not present their ratio as a controlled benchmark. Both configurations start
with fresh worker caches; this is not a warm persisted-cache comparison.
The full runs used the implementation under development (upstream selected
explicitly throughout the first run; dense selected explicitly throughout the
second). Source comments/default-selection code evolved during development;
physical formulas and the explicitly selected upstream call were unchanged.
The independently repeated link benchmark below records frozen source hashes.

## Repeated link benchmark

See [timing_repetitions.csv](results/timing_repetitions.csv) for three paired
repetitions and [optimizer_cases.csv](results/optimizer_cases.csv) for all 266
inputs, parameter values, rates, threshold classifications and median call times.
The median paired speedup is **1.872×**, ranging from **1.474× to 1.894×**
over the three repetitions. Total DV evaluation time per repetition has a median
of 24.360 s upstream (22.151–30.980 s) and 15.023 s dense (13.011–16.358 s).
The median of paired ratios is distinct from the ratio of these two medians.
All rates repeated deterministically within each backend; **0/266** floor
classifications changed. The maximum relative link-rate difference was
**0.0380484%**, at 160 km. These timing ranges are observed variability, not
confidence intervals.

Timing excludes imports and uses no rate cache. Backend order alternates by case
and repetition. No other simulation from this session ran during these timings.

The parameter draws are numerical stress tests, not finite-key statistics or
confidence intervals for physical performance. See the recorded summary metadata
for timing medians/ranges and maximum numerical error.

## Validation and limits

The original nine focused tests passed: representative rate/floor agreement, unchanged default
selection, invalid configuration errors, private optimiser settings, negative-rate
behaviour, and local Slurm-shard coverage/overwrite protection. The representative
rate test retains its 1e-4 relative and 1e-12 absolute tolerances; it is not a
claim that every input meets that bound. The broader sweep exposed a larger
0.038% difference at 160 km, which prevents an exact-equivalence claim.
The user accepted this difference when selecting the dense default. No test was weakened to hide this finding.

Ruff checks on new Python files, Bash syntax checking and `git diff --check`
passed. The original scripts and package dependencies were used for the full
integration. No cluster/GPU run, finite-key study, service-latency measurement,
cost experiment or paper protocol-performance claim was made. The Slurm
launcher was tested locally with 105 synthetic filenames across eight shards;
this checks execution mechanics, not cluster speed or QKD physics.

Machine: Intel macOS laptop, two physical/four logical CPU cores, 8 GiB RAM.
Environment: Python 3.12.12, NumPy 1.26.4, SciPy 1.17.1, TNO 2.0.4, QOSST 0.10.0.
Pinned packages, source fingerprints, seed 61715 and three repetitions are
recorded alongside the compact outputs. Full raw traces live at the locations
in [commands.md](commands.md), not in Git.

Review checked unchanged physical parameters, post-hoc DV reconciliation,
first-hit rounded cache behaviour, zero/threshold outcomes, disjoint topology
assignment, process-local solver state, output overwrite refusal, dependency
provenance, hard-coded runtime paths and unsupported speed claims. The source
uses configured paths; `/tmp` paths in the execution record are examples/logs.

The default-selection update adds a test of the unset-environment dense path,
retains the upstream override test, and checks the Slurm dense default.
All ten tests pass after the default-selection update, along with Ruff, Bash
syntax and diff checks. The numerical regression tolerances are unchanged.

Next increment: measure parallel scaling on available hardware or an actual
cluster allocation. Independent optimiser accuracy analysis remains follow-up.
