# Prevent incompatible uncertainty runs from being combined

**Scope correction (17 December 2026):** the thesis uses 256 bit/s only.
The user rejected further 1,000 bit/s runs. The historical results below retain
what was actually executed, but their off-scope floor cases are not thesis or
paper evidence. The current configuration now runs only 256 bit/s; historical
metadata retains its original configuration. Do not rerun the historical matrix.

## Question and scope

Can interrupted uncertainty sampling resume without mixing designs or operating
conditions, while preserving the existing BB84 and GG02 calculations?
The comparison unit is a **link**: crossover distance, usable reach and reach ratio.
This is a reproducibility increment, not evidence for a protocol ranking.

Baseline: main at `940607fa5be39e00065b2fdcc72c74fb88ccf759`. The old sampler
accepted one row with seed 10/floor 256 bit/s followed by a row from seed 11/floor
1,000 bit/s in the same CSV (fixed design size 4). This was reproduced with a mocked
forward model before editing; it isolates bookkeeping from the QKD engines.
The old guard checked only column names and row count. Changing the LHS size is
also incompatible: the strata depend on the complete design size, as described in
the [SciPy LHS documentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.qmc.LatinHypercube.html).

## Assumptions and comparability

Both arms use deterministic asymptotic analytic rates, with no finite-key or
composable finite-block security claim. DV uses TNO's fully asymptotic decoy BB84
model (infinite decoy limit), with intensity optimisation followed by the existing
post-hoc reconciliation penalty. It is not a practical finite-decoy implementation.
See [Attema et al. (2021)](https://link.springer.com/article/10.1007/s11128-021-03078-0)
for the model and asymptotic limits. CV uses Gaussian-modulated GG02, reverse
reconciliation and trusted heterodyne detection, with the Gaussian Holevo-bound
calculation described by the [QOSST API](https://qosst-skr.readthedocs.io/en/stable/skr/api.html).
The quantum channel is treated as available to Eve; trusted detection does not
make receiver-referred excess noise in the channel model trusted. Neither wrapper
models device side channels or an explicit attack execution. This increment does
not establish equal security guarantees beyond these inherited model assumptions.

Attenuation uses `T = 10**(-alpha*L/10)`. Detector parameters are protocol specific;
DV efficiency and CV efficiency, and DV reconciliation overhead and CV efficiency,
are not forced to share numeric values. The two clocks are matched hypothetically
at 1 GHz. Rates therefore describe that scenario, not deployed 100 MHz CV hardware.
The common usability floor is applied to each link's bit/s output.

The following inputs are inherited from [the sampler](../../Parameter_sensitivity/uncertainty_analysis.py)
and [the engine wrapper](../../Parameter_sensitivity/sens_common.py), not newly
fitted or independently validated hardware values. The physical provenance claims
in [the original parameter note](../../param.md) still need a separate source audit.

| Category | Quantity | Value / sampling range | Unit | Fairness rationale |
|---|---|---|---|---|
| Shared physical | Fibre attenuation | uniform 0.19–0.23 | dB/km | Same draw for both arms |
| DV physical | Total receiver efficiency | uniform 0.411–0.731 | fraction | Includes receiver loss; not CV efficiency |
| DV physical | Dark counts | log-uniform 1–70 | counts/s | Converted by fixed 1 ns gate to per-gate probability |
| DV physical | Intrinsic QBER | uniform 0.005–0.018 | fraction | Encoded as polarization drift by existing wrapper |
| DV protocol | Error-correction overhead | uniform 1.036–1.20 | dimensionless | Not the inverse of a forced shared CV draw |
| CV physical | Detector efficiency | uniform 0.56–0.68 | fraction | Protocol-specific receiver |
| CV physical | Electronic noise | uniform 0.01–0.27 | SNU | Trusted detector model |
| CV physical | Receiver-side excess noise coefficient | uniform 0.0001–0.002 | SNU | Input referred through division by eta*T |
| CV physical | Alice+fibre excess-noise floor | fixed 0.005 | SNU | Same fixed baseline in all variants |
| CV protocol | Reconciliation efficiency | uniform 0.90–0.96 | fraction | Distinct from DV leakage multiplier |
| Optimisation | CV modulation variance | 0.01–10; 120-point grid plus local search | SNU | Existing search unchanged |
| Optimisation | DV signal intensity | TNO optimiser defaults | photons/pulse | Existing search and post-hoc correction unchanged |
| Operating scenario | Both clocks | 1e9 | pulses or symbols/s | Hypothetical equal clock, not equal hardware cost |
| Operating scenario | Usability floor | 256 and 1,000 | bit/s | Sensitivity cases, each held fixed across variants |
| Implementation | Reach/crossover bisection | 14 iterations; existing brackets | km | Same numerical resolution across variants |
| Implementation | LHS design | seeds 10, 11; size 4; first 2 rows evaluated | — | Paired inputs; not a complete two-point LHS |

Independent priors are inherited assumptions, not evidence that hardware properties
are independent or that uncertainty bounds are conservative. The seeds test design
reproducibility; two rows per seed are insufficient for distribution estimates or
confidence intervals. Equality is checked exactly at the existing CSV precision
(10 significant digits), not as a statistical hypothesis test.

No topology, relay allocation, traffic demand, network service, latency, cost,
resource budget or trust sensitivity is simulated here. Existing downstream relay
calculations assume fully trusted nodes; they are not validated by this experiment.
Clock-scaled link rates are not application throughput. No new vector figure is
needed for this equality check; the paired machine-readable table is the evidence.

## Implementation and recovery

A JSON sidecar binds a CSV to its full design hash, seed, design size, priors, floor,
clock, detection, source hashes and Python/numerical package versions. Increasing
the evaluated prefix is allowed; changing the underlying design is not. Every saved
input row is checked against the deterministic design before append or analysis.
Incomplete/malformed rows and infinite outputs fail closed. Existing NaN markers
for undefined model outputs remain supported. Analysis verifies the sampling seed
from the sidecar independently of the bootstrap seed.

The CSV and sidecar are exclusively created. Neither legacy data nor an orphaned
sidecar is overwritten. Keep legacy files and their original code/environment;
generate a new run in a different directory. There is intentionally no automatic
migration that guesses absent metadata. An interruption during evaluation can
resume; a partial final write requires inspection and recovery from a known-good
copy. Only one writer per run is supported; this is not a concurrent database.

Source/platform checks are deliberately conservative: even a source comment or OS
change can reject a resume. The sidecar does not authenticate results, checksum
output values, detect malicious modification, or record downstream topology inputs.
Installed package versions do not identify locally patched package source. The
existing wrappers can turn engine exceptions into zeros; this guard does not fix
that scientific risk. Existing NaN statistics and incomplete-LHS inference are also
outside this change.

## Reproduction

Use a clean Python 3.12 environment. The tested environment and source fingerprints
are recorded in [metadata](results/metadata.json); experimental configuration is
separate in [config.json](config.json). Exact commands used on this machine:

```bash
uv venv --python 3.12 /tmp/qkd-resume-venv
uv pip install --python /tmp/qkd-resume-venv/bin/python -r requirements.txt ruff
PYTHONDONTWRITEBYTECODE=1 /tmp/qkd-resume-venv/bin/python -m unittest discover -s tests -v
/tmp/qkd-resume-venv/bin/ruff check Parameter_sensitivity/uncertainty_provenance.py tests/test_uncertainty_provenance.py research/uncertainty-resume/run.py
PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /tmp/qkd-resume-venv/bin/python research/uncertainty-resume/run.py research/uncertainty-resume/config.json research/uncertainty-resume/results
```

For a rerun, replace the final output argument with a fresh directory; the runner
refuses to overwrite one. It loads the baseline sampler from the pinned Git revision
and uses the unchanged engine wrapper in the current checkout. Three variants are
compared: baseline uninterrupted, guarded uninterrupted, guarded one-row then resume.
All variants use the same installed engines, isolating the provenance change from
dependency changes. This is not a recreation of the thesis's software environment.
For matching package versions, install [requirements-lock.txt](requirements-lock.txt)
instead of the broad repository requirements. The recorded source revision is the
pre-commit main revision; the dirty-tree status and exact source hashes identify the
tested implementation. Committing these files does not change those source hashes.

The initial sandbox commands `git status --short`, `git branch -a` and
`python3 --version` failed with an invalid Xcode developer path. An escalated
environment allowed the initial reproduction. After permissions changed, the first
`PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v` used Apple's
Python 3.9 and failed to import NumPy. A fresh explicit Python 3.12 environment was
then installed. Neither failed attempt is a successful validation.

## Results and review

Results are recorded in [the paired table](results/results.csv), with 24 rows:
four seed/floor cases × two samples × three execution variants. All four cases
passed byte-for-byte equality between the three CSVs, including their input columns
and all four output columns. No NaN occurred in these small real-engine cases.
The final run used Python 3.12.12, NumPy 1.26.4, SciPy 1.17.1, QOSST-SKR 0.10.0
and TNO 2.0.4. These are not identical to PR #3's recorded SciPy 1.17.0 environment.

| Check | Outcome |
|---|---|
| Baseline seed 10 / 256 bit/s continued with seed 11 / 1,000 bit/s | Accepted before fix (mocked outputs), demonstrating contamination risk |
| Incompatible seed/design/floor/prior/version/source; malformed rows; missing metadata | Rejected in regression tests without modifying files or evaluating another sample |
| Interrupted evaluation, valid resume, undefined NaN outputs | Supported in tests |
| Final focused suite | 13 tests passed |
| Real-engine before/after/resume comparison | 4/4 cases identical at CSV precision |
| Lint | New files pass; modified legacy module has 8 existing findings versus 10 before, no new findings |
| Compilation and whitespace | Four Python files compile; `git diff --check` passes |

The first real-engine run also passed. Final review then reproduced an introduced
package-import failure (`python -c 'import Parameter_sensitivity.uncertainty_analysis'`).
The helper imports were moved after path setup, a regression test was added, and
the complete small experiment and focused suite were rerun. Only final-run results
are committed. Initial lint findings in new files were corrected; existing findings
in the legacy analysis were not suppressed or broadly rewritten.

As a controlled sensitivity observation in these **four parameter vectors only**,
raising the floor from 256 to 1,000 bit/s reduces DV reach by 18.41–28.08 km and CV
reach by 0–0.01825 km (the latter maximum is one bisection step). Crossover distances
are unchanged, as expected because their definition does not use the floor. This
does not establish a general protocol advantage or explain PR #3's topology results.
The main result is null with respect to numerical change: provenance checks preserve
the tested outputs. No speedup claim is made from the printed, import-sensitive times.

Reviewer checks: confirm no changes to the physical model or priors; compare all
three variants per seed/floor; verify incompatible runs leave both files unchanged;
confirm legacy data is preserved; retain the distinction between a reproducibility
test and a security or protocol-performance result.

Next increment: run the existing original topology scripts at 256 bit/s only
and compare their outputs with the thesis tables. No replacement runner is needed.
