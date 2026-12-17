# Cost-table resolution sensitivity across all 105 topologies

Research question: are the all-105 cost conclusions stable to finer distance
interpolation, and can table-selected provisioning miss its service demand when
checked with direct engine rates? Unit: topology with identical demand per physical
edge, not simultaneous routed network service.

Branch `research/cost-resolution` starts from main `940607f`. It imports the
implementation and baseline outputs from pending PR #7 at `aa841bc`, the accepted
dense engine from PR #6 at `46b93e4`, and PR #3 runner at `7f12570`. None of these
PRs is treated as merged. Original workbooks/results and pending code are preserved.
The separate user-requested `finite-key` branch/PR #8 contains an investigation;
no finite-key result enters this asymptotic sensitivity study.

## Controlled experiment

Only the cost-table spacing changes: **0.5 km baseline, 0.25 km, 0.125 km**.
The range remains 0.5–300 km and sub-0.5 km clamping stays unchanged. Both protocols
receive the same grid. Protocol optimisation, interpolation type, integer search
bounds, tie rules and break-even tolerance remain those of PR #7. No baseline
physical parameter or cost scenario is fitted to improve either protocol.

Every grid covers all 105 networks, 13 logarithmic per-edge demands from 10^4 to
10^8 bit/s, six site prices (0,1,2,5,10,20 CV-system units), and both thesis clock
scenarios (matched 1 GHz; deployed DV 1 GHz/CV 100 MHz): **16,380 cases per grid**.
The validity floor is **256 bit/s**. Service demands are separate from that floor.
Input and source hashes and workbook inventory are recorded. These deterministic
calculations have no random seed or sampling confidence interval.

As in the [PR #7 assumptions](https://github.com/kasattack567/QKD-Simulations/blob/research/all-topology-comparison/research/all-topologies/README.md),
BB84 uses a fully asymptotic infinite-decoy estimator with the existing post-hoc
reconciliation correction, and GG02 uses trusted heterodyne asymptotic reverse
reconciliation under the existing Gaussian model. Hardware/noise/reconciliation
parameters remain protocol-specific; both share fibre attenuation 0.2 dB/km.
Original and added intermediate nodes are trusted. Cost uses equal-hop subdivision
and independent parallel systems on each physical edge; fibre/channel availability
is free and unlimited, no insertion loss/traffic contention/energy/lease model.
Normalised hardware and site prices are scenario variables, not market quotations.
See the original [parameter table](https://github.com/kasattack567/QKD-Simulations/blob/research/all-topology-comparison/research/all-topologies/parameters.csv).

## Direct-engine diagnostic

From scenarios with the largest relative break-even changes, select deterministically
up to 48 distinct edge/protocol/clock/demand/site cases whose equal-price provisioning
changes between coarse and finest tables. Evaluate the selected coarse and fine hop
lengths directly with the accepted engines, recording interpolation rate and exact
parallel-system capacity margin against demand. This is a targeted diagnostic,
not a random accuracy survey or proof of continuous-distance optimality. Direct
engine evaluation itself retains the previously accepted solver tolerance/model.
A smaller interpolation interval need not make every ceiling decision stable.

The full alternative-grid tables are written to the requested output directory;
compact summaries, changed-case records and exact-hop diagnostics are retained in
this branch. Re-running the script regenerates the full grids.

## Reproduction

Use the Python 3.12 environment pinned in
[PR #7 requirements](https://github.com/kasattack567/QKD-Simulations/blob/research/all-topology-comparison/research/all-topologies/requirements.txt).
Export PR #7 to a separate folder, without replacing this checkout:

```bash
mkdir -p /tmp/qkd-comparison-source
git archive aa841bc Cost Networks Parameter_sensitivity research/all-topologies | tar -x -C /tmp/qkd-comparison-source
mkdir -p /tmp/qkd-accepted-engine
git show 46b93e4:Parameter_sensitivity/sens_common.py > /tmp/qkd-accepted-engine/sens_common.py
git show 46b93e4:Parameter_sensitivity/dv_optimizer.py > /tmp/qkd-accepted-engine/dv_optimizer.py
git show 7f12570:Networks/run_topologybench.py > /tmp/qkd-run-topologybench.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 python research/cost-resolution/run.py /tmp/qkd-comparison-source DATA_DIR NEW_OUTPUT --engine-dir /tmp/qkd-accepted-engine --runner /tmp/qkd-run-topologybench.py
python research/cost-resolution/summarise.py /tmp/qkd-comparison-source NEW_OUTPUT COMPACT_OUTPUT
python research/cost-resolution/check_rates.py /tmp/qkd-comparison-source NEW_OUTPUT COMPACT_OUTPUT/source_checks.json
ruff check research/cost-resolution/*.py
```

DATA_DIR is the verified TopologyBench real-topology archive (105 numbered files),
MD5 `bcb92010a9116f575851781436528eb0`. See
[the official record](https://zenodo.org/records/13921775) consulted in PR #7.
Only Oxford's known zero-length self-loop is removed, using the same loader.

## Attempted commands and failure record

The actual run used `/tmp/qkd-resume-venv/bin/python`, data at
`/tmp/qkd-topologybench`, and first output `/tmp/qkd-cost-resolution`.
The 0.25 km calculations completed all 16,380 cases, but their comparison to
baseline failed with `ValueError: Incomplete cost comparison`. Cause: exact
floating-point joining of in-memory logarithmic demand values to CSV-round-tripped
values. Re-reading both CSVs yielded all 16,380 pairs, confirming an indexing
problem rather than missing simulations. The fix labels each demand with its
configured integer grid index after a 1e-12 relative-tolerance membership check.

The second command used `/tmp/qkd-cost-resolution-complete` and
`--existing-quarter /tmp/qkd-cost-resolution/step_0.25`, explicitly reusing the
completed first calculation rather than recomputing it. Both reused input files
are hashed. This is explicit data import, not automatic resume with invented
provenance. The first failed script is preserved in the temporary output folder.
A fresh reproduction can omit the option and calculate both resolutions.
Initial Ruff import-order findings were fixed. The archive export emitted a
locale warning but exited successfully; imported files were available. No failed
comparison command is counted as a successful complete experiment.

See [results.md](results.md) for observations and reviewer checks. Memory tools
are unavailable; repository continuity notes record this increment.
