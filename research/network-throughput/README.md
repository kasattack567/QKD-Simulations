# Faster execution of the existing comparison

## Scope and decision

Question: can the same one-variable TNO objective run faster by using dense
constraint Jacobians in SciPy's trust-constr solver, and can the existing
105-topology runner be distributed without duplicate cases?

Comparison units: a deterministic **link calculation** for the numerical/timing
benchmark, and a **topology** with direct links or equal-hop trusted relay chains
for integration checks. This is a software-performance experiment, not new
experimental evidence favouring either QKD protocol. It does not attempt to
re-establish the thesis results.

The dense backend is now the default for Python calls and Slurm jobs, following
user acceptance of the measured rate differences on 2026-12-17. It is **not
bitwise equivalent**: the measured maximum link-rate difference was 0.038%.
Set `QKD_DV_OPTIMIZER=upstream` to reproduce the original optimiser, or pass
`optimizer_backend="upstream"` explicitly to `dv_rate`. Recorded historical
results and benchmark source hashes remain unchanged.

The local profile identifies sparse matrix construction inside TNO's optimiser
as a major overhead. Routing is a small fraction of this workload. Dense mode
keeps TNO's rate formula, trust-constr, two-point differences, BFGS, starting
intensity 0.5, bounds [0.1, 0.9], and stopping settings. It changes only constraint
Jacobian representation, selecting SciPy's dense QR path instead of sparse
augmented-system factorisation. Floating-point differences can change the
optimiser trajectory, explaining why agreement must be checked rather than
assumed. The BFGS/configuration objects are copied per call; upstream globals
are never modified. Implementation targets TNO 2.0.4; other versions require
revalidation before using dense mode.

## Thesis context and assumptions

The complete 55-page MSc thesis, including references and appendices, was read
for this increment. Its contribution is a deployment comparison: point-to-point
rates and sensitivity, controlled synthetic networks, six native-scale real
networks, trusted-node budgets, and normalised capital-cost break-even surfaces.
Its code and saved outputs are the starting evidence, not an unverified claim.
The thesis's main generalisation limits are its six-network sample, asymptotic
security, uncertain CV receiver-side excess noise, omitted optical node losses,
and capital-only costs. Receiver calibration/trust and reconciliation frame
failures also matter. Extending to all TopologyBench entries expands dataset
coverage; it does not establish statistical representativeness of all networks.

| Category | Setting and units | Provenance / fairness |
|---|---|---|
| Shared physics | Fibre attenuation 0.20 dB/km; native workbook lengths in km | Thesis Table 1; same geometry and fibre for both protocols |
| Shared operating conditions | 1 GHz matched clock; **256 bit/s** usability floor | Thesis §§3.3–3.4; one AES-256 key/s; not a finite-key security guarantee |
| DV receiver | SDE 0.92, optical loss 2 dB, total efficiency 0.58048; dark probability 3e-8/gate; intrinsic error 0.005 | Existing locked baseline; whole receiver, not bare detector, enters TNO |
| DV security/reconciliation | Fully asymptotic decoy BB84; perfect decoy estimation, vacuum contribution, efficient-basis limit; f=1.036 applied after optimisation at f=1 | Existing TNO model; no finite-key, dead-time or afterpulse correction added |
| CV receiver | Efficiency 0.60; electronic noise 0.10 SNU | Existing calibrated trusted receiver model |
| CV security/reconciliation | Asymptotic GG02, reverse reconciliation, collective Gaussian attacks, beta=0.95 | Existing QOSST trusted heterodyne calculator; not equal numerical detector parameters |
| CV excess noise | 0.005 + 0.0005/(eta*T), input-referred SNU | Thesis Wang-model decomposition; electronic noise stays separate |
| Optimisation variables | DV mu in [0.1,0.9] photons/pulse; CV VA in [0.01,10] SNU, 120-point grid + refinement | Same bounds/search settings as existing code; no protocol-favouring tuning |
| Implementation | Upstream or dense DV solver; unchanged CV; exact-rate memoisation in PR #3 runner | Solver backend is an implementation variable, not a physical parameter |
| Network/trust | Undirected widest paths; failed pairs count as zero; equal-hop edge subdivision; intermediate relays trusted with plaintext keys | Existing topology analysis; pair rates are not simultaneous multi-commodity throughput |
| Costs/latency | Not measured here | Runtime is simulator wall time, not QKD service latency or equipment cost |

Sensitivity inputs are in [config.json](config.json): 161 baseline distances,
41 distances around the baseline DV floor, and 64 seeded joint parameter draws.
The receiver/noise/error/reconciliation/attenuation bands come from thesis Table 1.
Dark probability is log-uniform; others are uniform and independent. These are
numerical stress tests, not a new uncertainty distribution or confidence interval
for protocol performance. Timing uses three paired repetitions with alternating
backend order; report medians and ranges, not unsupported confidence intervals.

## Existing branches and dataset

Base main: `940607fa5be39e00065b2fdcc72c74fb88ccf759`.
The existing [PR #3](https://github.com/kasattack567/QKD-Simulations/pull/3), branch
`research/topology-performance-baseline` (correct spelling), supplies the audit,
profile and 105-network runner. Its head inspected here is
`7f12570fe38072d58b738ebd8296830b88cd7665`; these changes are **not in main**.
It already provides process workers and worker-local exact-rate memoisation.
This increment does not duplicate that implementation. Its previous results
used a different floor and are not evidence for the present 256 bit/s comparison.
[PR #4](https://github.com/kasattack567/QKD-Simulations/pull/4) remains separate
uncertainty-resume provenance work. The unnecessary thesis-reproduction
[PR #5](https://github.com/kasattack567/QKD-Simulations/pull/5) was closed at the
user's request; nothing from it was merged or copied into this increment.

105 workbooks were downloaded from the official
[TopologyBench record](https://zenodo.org/records/13921775), `real_topologies.zip`,
896114 bytes, MD5 `bcb92010a9116f575851781436528eb0`. Raw workbooks and full run
traces stay outside Git. The existing runner explicitly removes Oxford's single
zero-length self-loop; it keeps other source lengths, including questionable
ones flagged by the prior audit. No geometry is repaired for this timing study.

## Reproduction and HPC

Use Python 3.12 and [requirements.txt](requirements.txt). From the repository root:

```bash
python -m pip install -r research/network-throughput/requirements.txt
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m unittest discover -s tests -v
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python research/network-throughput/benchmark_optimizer.py \
  --config research/network-throughput/config.json --output /tmp/qkd-dense-benchmark
```

The output directory must be new. It contains all paired observations and a
configuration/source/environment manifest. No performance assertion is encoded
as a flaky wall-clock unit test. Existing caller caches must be cleared between
backend comparisons; environment variables should be set before starting Python.

Until PR #3 is accepted, export its runner without modifying this branch:

```bash
git show 7f12570fe38072d58b738ebd8296830b88cd7665:Networks/run_topologybench.py > /tmp/qkd-run-topologybench.py
PYTHONPATH=Networks MPLBACKEND=Agg OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
  QKD_REACHABLE_BPS=256 QKD_DV_OPTIMIZER=dense python /tmp/qkd-run-topologybench.py \
  /tmp/qkd-topologybench /tmp/qkd-dense-105.jsonl --workers 2 --reuse-exact-rates
```

Use `QKD_DV_OPTIMIZER=upstream` for the unchanged scientific baseline. Set both
`QKD_DV_CLOCK_HZ` and `QKD_CV_CLOCK_HZ` to `1e9` if inherited environment settings
might differ. Each invocation must write to a new output path.

[run_slurm.sh](run_slurm.sh) uses that same runner. Set absolute paths in
`QKD_PYTHON`, `QKD_TOPOLOGY_RUNNER`, `QKD_TOPOLOGY_DATA`, and `QKD_OUTPUT_DIR`, then
submit from the repository root:

```bash
sbatch --array=0-7%4 --cpus-per-task=2 research/network-throughput/run_slurm.sh
```

This example permits four simultaneous two-process jobs, with eight disjoint
shards in total. Choose counts within the cluster allocation; every task must
see the same immutable source/data tree. One BLAS/OpenMP thread per process
avoids oversubscription. Output and source/input provenance are separate per
shard and existing files are refused. The default backend is dense;
export `QKD_DV_OPTIMIZER=upstream` for the original optimiser. A single batch job also works.
No cluster connection was available: only local shard assignment/launch tests
were executed. This is not a measured HPC scaling claim. CPU job-level
parallelism is appropriate here; no GPU performance claim is made.

## Sources consulted

- [SciPy trust-constr documentation](https://docs.scipy.org/doc/scipy/reference/optimize.minimize-trustconstr.html): Jacobian formats and sparse/dense factorisation choices. Installed source checked at SciPy 1.17.1.
- [QOSST SKR model](https://qosst-skr.readthedocs.io/en/stable/introduction/skr.html) and installed 0.10.0 source: security-model dependencies and asymptotic assumptions.
- [Slurm job arrays](https://slurm.schedmd.com/job_array.html): array indices, concurrency limits and per-task output conventions.
- The full original thesis and installed TNO 2.0.4 source: objective, optimiser settings and comparison baseline. No new physical assumptions are introduced.

See [results.md](results.md) for executed commands, measured outcomes and the
default-selection decision. Next increment: measure parallel scaling on the
available hardware or a cluster allocation. An independent optimiser accuracy
benchmark remains useful follow-up, not a prerequisite for the accepted default.
