# Six-topology thesis reproduction at 256 bit/s

The original scripts reproduce thesis Tables 2–3 at their printed precision.
All 60 checked metric cells match; all six edge counts agree. Relay counts match
exactly, totalling **143 for decoy BB84 and 727 for GG02 heterodyne**.
No simulation code, input workbook, parameter or optimiser was changed.

## Question, scope and provenance

Can the original six-topology scripts reproduce the thesis's direct coverage/rates
and trusted-relay budget under its actual operating conditions? The comparison unit
is a **topology**, with link rates and trusted-node chains as its constituents.
This checks reproducibility of the existing model, not its experimental accuracy.

Source: main at `940607fa5be39e00065b2fdcc72c74fb88ccf759`. Executed the existing
[direct analysis](../../Networks/topo_direct.py) and
[relay analysis](../../Networks/topo_realscale_relays.py), using the six unchanged
workbooks in [Networks](../../Networks). No replacement runner or new executable
code is included. The external user-supplied thesis PDF was read directly: Table 2
on PDF page 33 (printed page 29), Table 3 on PDF page 34 (printed page 30).
Its checksum, source/workbook hashes and effective configuration are in
[metadata.json](metadata.json).

**The thesis floor is 256 bit/s only.** No other floor was run in this increment.
The user's correction supersedes the earlier proposed floor sweep. Historical
off-scope results in pending PRs are not thesis/paper evidence. Some original code
comments/help strings still say 1 kbit/s; executable `REACHABLE_BPS` defaults to
256, and this run explicitly sets and verifies 256. Those stale comments are not
used as configuration or justification.

## Comparison conditions

Both engines are deterministic and asymptotic. DV uses TNO's fully asymptotic decoy
BB84 model (infinite-decoy limit); CV uses Gaussian-modulated GG02 with reverse
reconciliation and trusted heterodyne detection. The original wrappers retain the
DV post-hoc reconciliation correction and CV input-referred excess-noise model.
The quantum channel is untrusted; the CV detector model is trusted. These are
analytic security-rate abstractions, not attack executions or device-side-channel
tests. No finite-key, finite-block composability or practical finite-decoy claim is
made. Primary model references consulted: [Attema et al. (2021)](https://link.springer.com/article/10.1007/s11128-021-03078-0)
and the [QOSST calculator documentation](https://qosst-skr.readthedocs.io/en/stable/skr/api.html).

| Category | Quantity | Fixed value | Unit | Provenance / comparison rationale |
|---|---|---|---|---|
| Shared physical | Fibre attenuation | 0.20 | dB/km | Original shared engine baseline |
| Shared data | Edge lengths | Native workbook values | km | Same graph and length for each protocol; no rescaling or repair |
| Shared scenario | Usability floor | 256 | bit/s | Thesis Table 2 and §4.4.2; explicit environment setting |
| Shared scenario | Clocks | 1e9 for both | pulse or symbol/s | Thesis matched-clock comparison, not deployed CV hardware |
| DV physical | Detector efficiency / receiver loss | 0.92 / 2.0 | fraction / dB | Total receiver efficiency 0.5804807561; original wrapper |
| DV physical | Dark-count probability / intrinsic QBER | 3e-8 / 0.005 | per gate / fraction | Original wrapper, QBER encoded through drift |
| DV protocol | Error-correction overhead | 1.036 | dimensionless | Post-hoc correction; not equated to CV beta |
| CV physical | Detection efficiency / electronic noise | 0.60 / 0.10 | fraction / SNU | Original trusted-detector model |
| CV physical | Excess-noise coefficients, Alice+fibre / Bob | 0.005 / 0.0005 | SNU | Input noise = 0.005 + 0.0005/(eta*T) |
| CV protocol | Reconciliation efficiency | 0.95 | fraction | Distinct protocol-specific quantity |
| Optimisation | DV intensity | TNO default optimiser | photons/pulse | Original objective and correction order retained |
| Optimisation | CV modulation variance | 0.01–10 | SNU | Original 120-point grid and local refinement |
| Implementation | Reach search | 60 bisection iterations, 0.5–400 | km | Original rounded rate cache and graph order retained |

Physical values are inherited for reproduction from [the shared engine](../../Parameter_sensitivity/sens_common.py)
and [parameter note](../../param.md); this increment does not independently validate
their hardware citations. Matching clocks and channels does not make differing
receiver assumptions physically equivalent.

The direct case adds no relays but permits widest-path routing over surviving
backbone edges. Rates are bottleneck capacities averaged over **all** unordered
node pairs, with disconnected pairs contributing zero. They are not simultaneous
multi-commodity throughput, application goodput or latency. The relay case splits
each edge into `ceil(length/reach)` equal hops and sums the inserted nodes; these
relays are fully trusted. Counts do not represent total hardware, all existing
trusted nodes, shared relay-site optimisation or monetary cost. Longer relayed
paths use their minimum hop rate. No traffic contention or cost scenario is tested.

## Results

| Topology | Edges | Thesis / reproduced DV relays | Thesis / reproduced CV relays |
|---|---:|---:|---:|
| TATANID | 180 | 43 / 43 | 288 / 288 |
| SAGO | 17 | 0 / 0 | 13 / 13 |
| GERMANY50 | 88 | 12 / 12 | 133 / 133 |
| CESNET | 19 | 0 / 0 | 19 / 19 |
| LAYER42 | 7 | 49 / 49 | 148 / 148 |
| RNPBRAZIL | 12 | 39 / 39 | 126 / 126 |
| Total | 323 | 143 / 143 | 727 / 727 |

Printed hop spans reproduce 277.5 km (DV) and 94.4 km (CV). The ratio of total
inserted relays is 727/143 = 5.0839, consistent with the thesis's displayed 5.1.
Ratios for SAGO and CESNET are undefined because DV adds no relays; the script
prints `inf` with an explanatory note, rather than a meaningful finite ratio.

[comparison.csv](comparison.csv) records 36 Table 2 comparisons (link coverage,
pair coverage, mean rate for 12 topology/protocol pairs) and 24 Table 3 comparisons
(relay count and printed mean rate). Counts compare exactly; percentages compare
at 0.1 percentage point; rates compare at three significant digits. Edge counts
were also checked for all six graphs. [thesis_targets.csv](thesis_targets.csv) is
the independently transcribed reference table. [topo_direct_summary.csv](topo_direct_summary.csv)
retains the original script's full-precision outputs; the original relay CLI prints
only three-significant-digit rates, so higher-precision relay agreement is not claimed.

Notable checks: TATANID direct DV link/pair coverage reproduces 78.9%/21.8%; the
no-key outcomes for LAYER42 and RNPBRAZIL reproduce for both protocols. No discrepancy
was detected at the stated precision. Original simulator effects, including rounded
caching and exception handling, are preserved rather than independently validated.

One deterministic run per original script; no random seeds, repetitions or confidence
intervals are applicable to this table-reproduction check. No parameter sensitivity,
deployed-clock run, runtime benchmark or 105-topology rerun was performed. This
agreement is a validated baseline for subsequent work, not a new superiority claim.

## Exact execution and reproduction

Python 3.12.12, NumPy 1.26.4, SciPy 1.17.1, QOSST-SKR 0.10.0, TNO 2.0.4;
all installed versions are in [requirements-lock.txt](requirements-lock.txt).
The existing `/tmp/qkd-resume-venv` environment was reused; `uv pip install --python
/tmp/qkd-resume-venv/bin/python pypdf` installed the PDF reader. The original thesis
environment is not known exactly; agreement is established in this recorded one.

Both script invocations exited 0. Direct stderr was empty. Relay stderr contains
only the expected noninteractive-Agg `plt.show()` warning; saving succeeded.
The two processes ran independently and concurrently. Their runtimes are not compared.
Generated figures were saved outside the checkout and are not committed: the original
direct PNG and an SVG produced through the existing relay `--save` option.

The actual working directory was `/tmp/qkd-thesis256.LSwqgr`. These commands express
the executed arguments with `repo_root` replacing this machine's checkout path:

```bash
# Start at the repository root. For another machine, create a Python 3.12 venv
# and install research/thesis-topology-reproduction/requirements-lock.txt.
repo_root="$PWD"
run_dir=$(mktemp -d /tmp/qkd-thesis256.XXXXXX)
cd "$run_dir"
env -u QKD_ENGINE_DIR QKD_REACHABLE_BPS=256 QKD_DV_CLOCK_HZ=1e9 QKD_CV_CLOCK_HZ=1e9 MPLBACKEND=Agg OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /tmp/qkd-resume-venv/bin/python "$repo_root/Networks/topo_direct.py" > direct.stdout.txt 2> direct.stderr.txt
env -u QKD_ENGINE_DIR QKD_REACHABLE_BPS=256 QKD_DV_CLOCK_HZ=1e9 QKD_CV_CLOCK_HZ=1e9 MPLBACKEND=Agg OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /tmp/qkd-resume-venv/bin/python "$repo_root/Networks/topo_realscale_relays.py" --cv heterodyne --criterion reach --save "$run_dir/relay.svg" > relay.stdout.txt 2> relay.stderr.txt
```

The metadata check imported the original modules with the same QKD environment and
asserted floor = 256 and both clocks = 1e9. Final review checks source/workbook hashes
against the recorded revision and verifies that the diff contains only research
records. Numerical stdout is preserved alongside the CSVs. The diagnostic stderr
replaces this machine's absolute checkout prefix with `<checkout>`; the original
log's hash is retained in metadata. No synthetic unit tests
were added for this records-only increment; execution of both original entry points
is the integration check.

## Follow-up

Use this six-topology result as the acceptance baseline for the existing pending
105-topology workflow, at **256 bit/s only**. First require its six-topology subset
to reproduce these results under the same pinned environment, then extend coverage
with the existing runner. Do not duplicate simulation code or treat the old
off-scope-floor results as thesis reproduction. Existing workbook warnings and
rounded-cache order sensitivity remain separate scientific limitations.
