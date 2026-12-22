# Task 6 — final reproducible experiments

Status: **Task 6 complete** for the frozen conditional finite-key experiments.
All 49 comparison targets reproduce exactly; no scientific correction was needed.
See the [summary](reproduction_results/summary.json),
[comparison table](reproduction_results/comparisons.csv) and
[execution receipt](reproduction_results/execution.json).

## Question, scope and frozen source

Can a fresh checkout, independently installed environment and freshly downloaded
inputs reproduce the final conditional link, topology and provisioning results,
including zeros, sensitivities and numerical diagnostics?

The scientific source is frozen at **`0dc17fcf7d83b3c5727ef3511478d3a10a1bc012`**
on `finite-key`. The separately versioned reproduction harness calls that source;
its hashes are recorded without a circular claim to know its own future commit.
Tasks 2–5 are reproduced together. Earlier coarse-grid results remain historical
references, not the headline network or cost results. This is not a thesis
reproduction exercise, and pending asymptotic PRs are not treated as merged work.

No numerical model, parameter, optimisation domain, relay rule or cost assumption
was changed for this run. The [configuration](reproduction_config.json),
[full dependency lock](requirements-reproduction.lock) and
[49 frozen comparison targets](reproduction_targets.json) define the experiment.
The target digests come from receipts already present in the frozen scientific
commit. For the three compressed candidate-frontier files, the old compressed
files were first checked against those receipts, then their decompressed payloads
were hashed; gzip timestamp headers do not represent numerical differences.

## Comparability and parameters

| Comparison unit | Frozen operating conditions | Provenance / boundary |
|---|---|---|
| Link / acquisition block | Original 54 cases, seven numerical variants; 74 parameter-sensitivity cases | [Task 3](PARAMETER_REVIEW.md), [Task 4](OPTIMISATION_REVIEW.md); finite, nominal expected-data predictions |
| All 105 trusted topologies | Both protocols at 1 GHz, or BB84 1 GHz / GG02 100 MHz; 10 s; **256 bit/s** availability | [Workflow config](workflow_config.json); matched clock is an idealised normalisation scenario |
| Network security accounting | Target 1e-8; 375,625-block reserve; per-hop epsilon 2.6622296173044927e-14 | Task 4 configuration; excludes authentication |
| Per-edge provisioning cost | 13 targets from 1e4 to 1e8 bit/s; site prices 0, 1, 2, 5, 10, 20 CV-system units; hardware ratios 0.1, 1, 10 | [Task 5 config](network_cost_config.json); common nominal capacity, not simultaneous routed traffic |
| Cost security accounting | 10 s per system; 1e7-block reserve; per-system epsilon 1e-15 | Separate from Task 4; parallel physical systems are counted |
| Numerical settings | Standard/tight bounded search; cost setting grids 1 and 0.5 km; uncapped/eight-channel scenarios | Existing [optimisation](optimisation_config.json) and cost configs; no tolerance changes |

Shared fibre attenuation is 0.2 dB/km. Protocol-specific detection, noise,
reconciliation, sampling and optimisation values remain those of the frozen
[parameter provenance table](parameter-provenance.csv), which distinguishes
shared physics, protocol choices, implementation and optimisation. Physical
parameters are not made numerically equal merely for symmetry. All original and
inserted relay nodes are trusted; paths serve pairs independently with the
existing bottleneck/buffering abstraction. Costs include declared hardware and
new trusted sites, with installed fibre free. Market prices, lifetime costs,
geographic siting and operational processing yield are not established.

Security/trust and proof-scope differences remain as documented in
[Task 2](TASK2_VALIDATION.md): the BB84 theorem mapping and GG02 trusted-heterodyne,
collective-Gaussian model are not interchangeable security statements. The
independent GG02 benchmark uses pinned author functions, not a full decoder.
The historical trusted-receiver figure mismatch remains excluded from validating
evidence. Reproduction does not resolve that mismatch or certify devices.

## Clean environment and execution

Python 3.12.12; all 32 direct/transitive packages frozen with distribution hashes.
The fresh virtualenv was created using `uv 0.9.9` and installed with
`--require-hashes --no-cache`. It has no inherited system/user-site packages;
the runner checks the complete installed version set before executing. The
scientific checkout is clean at entry and exit, and every workbook SHA256 must
match the recorded 105-file manifest before computation starts. A fresh
Matplotlib cache is used. The Task 4/5 capacity and provisioning calculations
do not reuse prior raw-run outputs or rate caches. Frozen historical link tables
still supply Task 2's declared benchmark settings and expected key lengths;
Task 4 analysis also uses the historical coarse-grid tables for before/after
comparisons. These are explicit reference inputs, not newly generated evidence.

The host is Intel Core i5-8210Y, two physical/four logical CPUs, 8 GiB RAM,
macOS 14.7.8. Two process workers and one BLAS/OpenMP thread per process are used.
The OS and base Python interpreter are shared with earlier runs: this is a fresh
environment on the same platform, not independent cross-platform validation or
an HPC scaling benchmark. The retained environment receipt records module paths,
NumPy/BLAS build, interpreter hash and dependency compatibility check.

Deterministic link/network/cost cases use no random seeds or sampling intervals.
The original component coverage experiment is rerun with seed **20261218**,
100,000 Gaussian sufficient-statistic repeats and Clopper–Pearson 95% intervals
at epsilon 0.01. This tests ordinary-tail implementation behaviour, not extremely
rare security failure probabilities. The 105 topologies are a fixed collection,
not independent samples of a global network population.

## Reproduction commands

Run from a checkout containing this recipe. `uv`, `git` and `curl` must be
available. The Python selector must supply exactly 3.12.12. Run directories are
new; existing results are never overwritten. The commands below use the same
flags and stages as the executed run; the receipt preserves its exact expanded
paths, argv, return codes, logs and subprocess wall times.

```sh
RECIPE="$PWD/research/finite-key"
RUN_ROOT=$(mktemp -d "${TMPDIR:-/tmp}/qkd-reproduction.XXXXXX")
git clone https://github.com/kasattack567/QKD-Simulations "$RUN_ROOT/source"
git -C "$RUN_ROOT/source" checkout --detach 0dc17fcf7d83b3c5727ef3511478d3a10a1bc012
uv venv --python 3.12.12 "$RUN_ROOT/venv"
uv pip sync --python "$RUN_ROOT/venv/bin/python" --require-hashes --no-cache \
  "$RECIPE/requirements-reproduction.lock"
uv pip check --python "$RUN_ROOT/venv/bin/python"
curl --fail --location --retry 2 --silent --show-error \
  https://zenodo.org/api/records/13921775/files/real_topologies.zip/content \
  --output "$RUN_ROOT/topologies.zip"
"$RUN_ROOT/venv/bin/python" - "$RUN_ROOT" "$RECIPE" <<'PY'
import hashlib, json, sys, zipfile
from pathlib import Path
root, recipe = map(Path, sys.argv[1:])
config = json.loads((recipe / "reproduction_config.json").read_text())
archive = root / "topologies.zip"
assert hashlib.md5(archive.read_bytes()).hexdigest() == config["topology_archive_md5"]
data = root / "topologies"
data.mkdir()
with zipfile.ZipFile(archive) as bundle:
    for member in bundle.namelist():
        name = Path(member).name
        if "__MACOSX" not in member and name.startswith("TOP_") and name.endswith(".xlsx"):
            with (data / name).open("xb") as stream:
                stream.write(bundle.read(member))
assert len(list(data.glob("TOP_*.xlsx"))) == 105
PY
git clone https://github.com/softquanta/hetCVQKD "$RUN_ROOT/author-reference"
git -C "$RUN_ROOT/author-reference" checkout --detach 4e79f1865e6442f7f3bd22652b20b55d3c73ed26
PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 "$RUN_ROOT/venv/bin/python" \
  "$RECIPE/run_reproduction.py" "$RUN_ROOT/source" "$RUN_ROOT/topologies" \
  "$RUN_ROOT/author-reference" "$RUN_ROOT/run" --workers 2
PYTHONDONTWRITEBYTECODE=1 "$RUN_ROOT/venv/bin/python" \
  "$RECIPE/verify_reproduction.py" "$RUN_ROOT/source" "$RUN_ROOT/run" \
  "$RUN_ROOT/evidence"
```

The topology archive is the official
[Topology Bench record](https://zenodo.org/records/13921775), CC-BY-4.0. Archive
MD5 is the publisher's transport identifier; each workbook also has a recorded
SHA256, and the acquisition receipt includes archive SHA256. The executed source
clone was local with `--no-hardlinks`; the source tree and pinned commit are the
same as the remote-clone recipe above. The author repository was cloned remotely.

The runner executes tests/lint; seeded validation; Task 2 author/fixed-plan
checks; Task 3 sensitivity; Task 4 generation/analysis/verification; then Task 5
generation/analysis/verified packaging, in order. The Task 5 generator consumes
only the newly generated Task 4 outputs. Failure stops the pipeline and leaves
the command/log receipt; `executed` alone does not mean the final digest
comparison passed. The verifier separately records `reproduced` or `mismatch`.

## Outcomes and limitations

All **49** targets match: exact file bytes for numerical tables, summaries and
figures, and exact decompressed payloads for three gzip frontier files. No
comparison tolerance was widened. The source checkout remained clean. This is a
null reproduction result: no changed rate, ranking, resource count, cost crossing
or scientific configuration was required.

| Retained evidence | Fresh result |
|---|---:|
| Existing scientific tests | 59 pass |
| New reproduction guard/metadata checks | 7 pass |
| Topologies | 105 |
| Link rows (54 cases × seven variants) | 378 |
| Tight-method zero-key cases | BB84 6; GG02 15 |
| Network rows, including both numerical settings | 1,680 |
| Zero-mean network rows | 324 |
| Rows with partial/zero pair coverage | 798 |
| Solver status records / failures | 17,896 / 0 |
| Unique exact hop distances | 8,501 |
| Cost / price cases | 65,520 / 196,560 |

The full cost cube retains **58 equal-price ties** across both resolutions and
channel policies. These counts are scenario rows, not independent statistical
samples. Parameter sensitivities and the ordinary-tail confidence intervals also
repeat exactly. No positive cases were selected at the expense of zeros or ties.

The [guard-check record](reproduction_results/negative-checks.json) covers invalid
worker count, missing inputs, a changed workbook, a dirty scientific checkout,
an unfinished pipeline, gzip metadata versus changed payload, and deletion of a
tight-method zero-key row. The last check used a separate mirror of completed
outputs and produced exactly one reported mismatch; the real run was untouched.

Subprocess wall times include imports and startup, unlike the inner timers in
some historical records:

| Stage | Wall seconds |
|---|---:|
| Tests, including first-run imports/font-cache setup | 116.24 (test body 1.439) |
| Lint | 0.11 |
| Seeded component validation | 11.86 |
| Task 2 independent benchmark | 3.12 |
| Task 3 parameter sensitivity | 7.79 |
| Task 4 generation / analysis / verification | 527.68 / 7.14 / 6.70 |
| Task 5 generation / analysis / verified packaging | 632.87 / 125.65 / 10.20 |
| **Whole eleven-stage pipeline** | **1,449.40 (24 min 9 s)** |

This total excludes environment/input preparation, the separate final digest and
negative checks, documentation and PR work. It is not a measured speedup against
another implementation. The raw run is `/tmp/qkd-task6-20261222/run` (resolved
as `/private/tmp/...` on macOS); it is temporary and must not be an archival
assumption. The compact [retained receipts](reproduction_results), full hash lock,
configuration pins and commands regenerate it. Numerical tables are already
retained in the Task 2–5 result directories rather than duplicated here.

The [environment](reproduction_results/environment.json),
[preparation](reproduction_results/preparation.json) and
[input-acquisition](reproduction_results/input-acquisition.json) records describe
what was actually installed and downloaded. Eight fresh stage receipts retain
source/input/output fingerprints and model accounting; absolute paths in those
receipts are historical provenance, not hard-coded implementation paths.

Preparation encountered one HTTP 504 downloading the archive; the configured
curl retry succeeded and the checksums matched. An initial target-manifest
preparation command used the host's older `python3`, which lacks
`hashlib.file_digest`; it exited before writing the target file. Repeating that
preparation under the pinned 3.12.12 interpreter succeeded. Neither event was
silently counted as a successful command or changed any scientific result.

Exact byte agreement is the test on this platform, not a promised property of
every BLAS, OS or CPU. Numerical mismatch elsewhere requires diagnosis; do not
silently substitute a wider tolerance. Gzip payload comparisons exclude only
container metadata. Commit/path/timing metadata are retained as new receipts;
numerical CSVs, settings, solver status, zero cases and both SVG forms are checked.

No compatible paired finite/asymptotic experiment has been added. The thesis and
pending asymptotic work remain context, and a claim that finite size alone
changes their rankings remains unsupported. Manuscript preparation must use
within-model finite-block comparisons and explicitly qualified historical
contrasts. This limitation is preserved rather than filled with a mismatched
reference or a new unvalidated asymptotic implementation.

Task 7 (manuscript/conclusions) and Task 8 (independent final review/release)
remain separate. Persistent Memory is unavailable; repository continuity notes
are authoritative. Draft PR #8 remains unmerged.
