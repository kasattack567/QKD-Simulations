# All-topology comparison

## Question and scope

Do the thesis's coverage, reach-sized trusted-relay and normalised cost findings
persist across all 105 native-scale TopologyBench networks, and where do they vary?
The comparison unit is **one topology**. Costs assume an identical demand on each
physical edge, not routed user traffic. This extends the existing analyses rather
than reproducing the six-network thesis as a separate research exercise.

This branch starts from main `940607f`. Pending PR #3 supplies its existing workbook
runner at `7f12570fe38072d58b738ebd8296830b88cd7665`; pending PR #6 supplies the
user-accepted dense engine at `46b93e461c1b358b96a8647a11e6cad7f923c7c6`.
Neither is represented as merged into main. Their code is imported explicitly,
not copied into this PR. PR #4's uncertainty-resume changes are not duplicated;
this experiment only reads the original, immutable saved samples. PR #5 remains
closed. Memory tools were unavailable; repository continuity notes are authoritative.

## Coverage inventory

| Existing analysis | Extension/output | Scope |
|---|---|---|
| Native-scale direct edges and widest paths | `results/baseline.csv` | 105 × 2 protocols × 2 clocks |
| Reach-sized trusted chains and widest paths | Same table | 105 × 2 protocols × 2 clocks |
| Cost surface, break-even and provisioning resources | `results/costs.csv` | 105 × 13 demands × 6 site prices × 2 clocks |
| Cost-price curves and distance-rate diagnostic | `results/cost_curves.csv`, SVG | All 105; 41 system-price ratios, both clocks |
| Across-network cost spread and exceptions | `results/cost_spread.csv`, SVG | Every cost scenario; full range and 5–95% interval |
| Parameter uncertainty in relay budgets | `results/uncertainty.csv` | All 105, original 1,024 matched-clock samples |
| Point-to-point and one-parameter sweeps | Existing scripts/results | Independent of topology; no reason to duplicate 105 times |
| Synthetic user counts, shapes, areas and seeds | Existing synthetic experiments | Different comparison unit; not a 105-backbone experiment |

No additional homodyne study, deployed-clock parameter uncertainty, cost uncertainty,
finite-key calculation, node-failure study, service latency or simultaneous-demand
routing is claimed. These were not the topology-dependent headline analyses being
extended. All new baseline/cost calculations use heterodyne GG02 and the accepted
dense DV solver. Legacy uncertainty outputs retain their original solver.

## Assumptions and fairness

The whole 55-page MSc thesis was reviewed in the preceding increment; this work
uses its methods and cost interpretation (§§3–6, especially PDF pages 36–38).
Detailed configuration is in [config.json](config.json), with units/provenance in
[parameters.csv](parameters.csv). No physical parameters were tuned to improve a
protocol's ranking. Native workbook lengths, the same attenuation and the same
256 bit/s operational floor apply to both. Receiver efficiencies, noise conventions
and reconciliation parameters remain protocol-specific: numerical equality would
not mean physical equivalence.

BB84 uses TNO's fully asymptotic decoy estimator: infinite pulses and decoys,
optimised signal intensity, ideal yield estimation, no practical finite-decoy
allocation or finite-key penalty. The wrapper's efficient-basis convention,
vacuum credit and post-hoc reconciliation correction remain unchanged. GG02 uses
QOSST's asymptotic reverse reconciliation and trusted heterodyne receiver model,
Gaussian collective-attack calculation, channel-input noise and optimised modulation.
Neither result is a matched composable finite-key security guarantee. Receiver
side channels, dead time, afterpulsing, channel coexistence and node insertion losses
are not modelled. Reconciliation factors differ in definition (DV larger is worse;
CV larger is better). The 256 bit/s floor is operational, not a security parameter.

Matched clocks are a hypothetical 1 GHz for both; deployed clocks here mean the
**thesis scenario** (DV 1 GHz, CV 100 MHz), not a claim about today's best hardware.
Direct pair coverage and rates use the clock-specific floor. The adapter explicitly
converts direct per-channel rates using the requested clock because the original
direct plotting function pins its output conversion to 1 GHz. All-pairs means
include unreachable zero-rate pairs. Widest-path rates treat each pair separately;
they do not allocate competing traffic. Intermediate original nodes and added
relays are trusted; added relay counts omit the original trusted nodes and are not
an attack probability. Disconnected input graphs remain disconnected.

Costs minimise `n*ceil(demand/rate(L/n))*system_price + (n-1)*site_price` per edge.
All physical edges receive the same service target, including disconnected
components. Each hop has independent Tx/Rx systems, equal subdivisions, and
unlimited parallel channels; installed fibre and wavelength availability are free.
Relays are not shared between physical edges. CV system price is one; the reported
break-even is DV/CV system price. This is a normalised hardware/site scenario,
not an absolute market-price estimate or discounted lifetime operating budget.
The site term is a lump-sum equivalent; there is no time horizon, energy or lease
model. Karavias et al. motivate cost normalisation, but their switched PM/EB ILP is
**not** the trusted-chain BB84/GG02 model here.

The original 0.5 km cost rate table and log-linear interpolation are retained;
sub-0.5 km hops use the 0.5 km rate. Ceiling changes can amplify interpolation error;
this increment validates the accelerated calculation against the original table
model, not against an exact continuous-distance optimum. Break-even bisection
retains tolerance 1e-3; status labels distinguish boundary/unbracketed outputs.

## Dataset and sample handling

The official real-topology archive has MD5 `bcb92010a9116f575851781436528eb0`.
`inventory.csv` records SHA-256 per workbook. Exactly IDs 1–105 are required.
Only the known Oxford zero-length self-loop is removed, as in PR #3; other
nonfinite/nonpositive lengths are errors. PR #3's 41 audit warnings remain context,
not repaired geometry. Do not infer 105 statistically independent or representative
samples of all deployed networks, or absolute real installed fibre distances.

The saved parameter CSV matches a complete scrambled Latin hypercube of 1,024
points with seed **20260805** under the original priors (not the script's default
4,096-point design). All parameter rows are checked; original-engine evaluation of
rows 0, 511 and 1023 agrees at saved precision at 256 bit/s. There is no historical
execution manifest, so these checks establish consistency, not authentication of
all saved outputs. Recomputed budgets use `sum(max(ceil(L/span)-1,0))`.
P05/median/P95 are prior-induced sensitivity quantiles, not confidence intervals
for a network population. Independent parameter bands and shared fibre attenuation
are retained. No bootstrap confidence is claimed for the LHS design. Ratios with
zero DV budget are omitted and the valid/zero counts are reported; never silently
replace those ratios with zero. No stochastic rerun or new seed was needed.

## Reproduction

Use Python 3.12 and [requirements.txt](requirements.txt). Work from repository root;
choose fresh output and dependency directories. Download/extract
[real_topologies.zip](https://zenodo.org/api/records/13921775/files/real_topologies.zip/content)
from [the dataset record](https://zenodo.org/records/13921775), and check its MD5.
Fetch the pending research branches before exporting their pinned files:

```bash
mkdir -p /tmp/qkd-accepted-engine
git show 46b93e461c1b358b96a8647a11e6cad7f923c7c6:Parameter_sensitivity/sens_common.py > /tmp/qkd-accepted-engine/sens_common.py
git show 46b93e461c1b358b96a8647a11e6cad7f923c7c6:Parameter_sensitivity/dv_optimizer.py > /tmp/qkd-accepted-engine/dv_optimizer.py
git show 7f12570fe38072d58b738ebd8296830b88cd7665:Networks/run_topologybench.py > /tmp/qkd-run-topologybench.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 python research/all-topologies/run.py DATA_DIR NEW_OUTPUT --engine-dir /tmp/qkd-accepted-engine --topology-runner /tmp/qkd-run-topologybench.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python research/all-topologies/normalise.py NEW_OUTPUT
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python research/all-topologies/validate.py DATA_DIR NEW_OUTPUT
python research/all-topologies/summarise.py NEW_OUTPUT
python research/all-topologies/curves.py DATA_DIR NEW_OUTPUT
python research/all-topologies/normalise.py NEW_OUTPUT
python research/all-topologies/review.py NEW_OUTPUT
python -m unittest discover -s tests -v
```

The runner refuses an existing output directory and writes `status=complete` only
at successful completion; failed directories are not resumed. It records config,
source/input hashes, versions, threads, command, Git revision and dirty state.
Two worker processes reuse PR #3's exact-rate cache; rounded caches are cleared
per case as before. This is laptop multiprocessing, not a measured HPC/GPU result.
The cost accelerator caches nondominated integer choices. For nonnegative site
prices, a more-relay choice with no fewer systems cannot win; lowest-hop ties
match the original. Precise cost ratios replace the legacy rounded-q cache in the
new opt-in class. Original scripts keep their original defaults and six-network
figures; this suite is the all-105 entry point.

## Sources actually consulted

- MSc thesis, repository original source and saved parameter results.
- [TopologyBench project](https://topologybench.github.io/) and
  [Zenodo record](https://zenodo.org/records/13921775): dataset extent and checksum.
- [TNO BB84 documentation](https://tno-quantum.github.io/documentation/content/packages/packages/tno.quantum.communication.qkd_key_rate/quantum/bb84.html):
  fully asymptotic versus finite-decoy/finite-key estimators.
- [Karavias et al., ONDM 2025](https://opendl.ifip-tc6.org/db/conf/ondm2025/ondm2025/1571117952.pdf):
  cost minimisation and normalisation; distinct protocol and network model.
- QOSST 0.10.0 installed source and the repository wrapper define the unchanged CV
  implementation. Its online documentation was inaccessible during this increment;
  no new claims are based on that failed fetch.

See [results.md](results.md) for measured findings, limitations and reviewer checks.

Generated CSV line endings and SVG trailing spaces are normalised for Git;
numerical values are unchanged. SVG IDs/date metadata need not be byte-identical
between rendering runs; CSV results are the scientific record.
