# Topology input and performance baseline

## Question and scope

How much of the native-scale, asymptotic BB84 versus GG02 network analysis can
be accelerated while preserving the outputs? This first increment prepares a
repeatable profile and an input audit. It does not change the scientific model,
run a QKD experiment, or claim a speedup. Main was inspected at
`940607fa5be39e00065b2fdcc72c74fb88ccf759`.

## Commands

From the repository root with Python 3.9-3.12 and dependencies installed:

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python Networks/audit_topologies.py Networks --output audit.json
python Networks/profile_topologies.py --names CESNET SAGO --output profile.json
```

For other TopologyBench workbooks, use `--data-dir` and pass filenames as
`--names`. Audit the source dataset separately before using any additional
file. Both commands refuse to overwrite their output. Profile one workload on
the same machine and environment before and after each optimisation, repeat it,
and compare coverage, rate, and relay outputs as well as wall time. Timings
include cProfile overhead and deliberately reset the process-local caches for
each case; they are not equivalent to the runtime of the original whole script.
The profile records the input checksum, Python and dependency versions, Git
revision where available, clock/floor values, settings, output and call costs.
Record uncommitted changes separately: a Git revision alone does not capture them.

## Checks and observations

The audit was run on the six files committed in the inspected main tree. It
reported 0 errors and two warnings, both in CESNET: edge sheet row 17, nodes
11-9, 114.74 km versus 140.89 km great-circle; row 19, nodes 9-7, 74.73 km
versus 157.30 km great-circle. This is consistent with the thesis's two flagged
links. Coordinates and lengths need source investigation; no correction is
applied. Great-circle calculation uses radius 6371 km and 0.1 km tolerance.
The audit checks a limited set of schema and integrity conditions; it is not
proof of validity, connectivity, completeness, or independent topologies.

Focused tests: `python -m unittest discover -s tests -v` passed 4 tests on Python
3.12. The profile test uses mock modules and does not execute either QKD engine.
Attempted `python -m pip install -r requirements.txt`; package access failed with
an HTTP CONNECT 403. Both QKD engines were missing. Direct Git clone was also
blocked, so source and the six inputs were obtained through the GitHub connector.
The original 105-file dataset and actual QKD profile were not run in this cycle.

## Performance interpretation

The existing rate cache uses a rounded distance as its key but calculates the
first exact distance encountered. This can make results order-dependent; any
replacement must quantify numerical and coverage changes, particularly near
thresholds. The existing widest-path routines perform per-source graph searches.
Both are candidates for measurement, not established bottlenecks.

For a fixed workload with measured parallel fraction p and N workers, ideal
Amdahl speedup is 1 / (1 - p + p/N), excluding overhead. It does not bound
algorithmic changes or approximations, and p is not yet measured here. Actual
parallel execution can be slower due to startup, memory and scheduling costs.
No defensible numeric upper bound or end-to-end speedup is available yet.

## Next steps

1. Obtain and checksum the complete versioned TopologyBench real dataset;
   reconcile its inventory with the published 105 and document exclusions.
2. Install the engines, repeat cold and warm profiles, and reproduce all six
   thesis results before changing numerical algorithms.
3. Optimise the measured dominant cost and test agreement at distance and
   threshold boundaries, then assess workload-wide speedup and uncertainty.
