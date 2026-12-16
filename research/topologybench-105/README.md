# Full TopologyBench baseline and initial optimisation

Completed 105/105 official real-topology workbooks (420 direct/relay protocol cases). The six previously committed workbooks are byte-for-byte identical to those in the official archive.

- Data: [TopologyBench, Zenodo record 13921775](https://doi.org/10.5281/zenodo.13921775), real_topologies.zip, verified MD5 bcb92010a9116f575851781436528eb0.
- Audit: 105 workbooks, 41 warnings and one invalid length. Oxford edge row 26 was a zero-length self-loop from node 18 to itself. The runner removes that self-loop before analysis, leaving the workbook unchanged. All other source distances are retained, including warnings about links shorter than the great-circle distance and duplicate endpoints. Those warnings require investigation before publication.
- Configuration: 1 GHz matched clocks, 1 kbit/s usability floor, DV BB84 and CV GG02 heterodyne, native fibre distances and reach-sized relays. Each topology/protocol/mode has independent rounded-rate and span caches, as in the profiling harness. This avoids cache carry-over between networks. The cache still uses the first exact distance encountered for each rounded bin within a case.
- Initial implementation: parallel independent workbooks, with optional memoisation of identical underlying engine calls within a worker. Numerical formulas and per-case cache behaviour are unchanged.

## Reproduce

Download and unzip the real-topology archive to a directory containing the 105 TOP_*.xlsx files. Use Python 3.12 and the dependencies in requirements.txt.

```bash
QKD_REACHABLE_BPS=1000 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MPLBACKEND=Agg python Networks/run_topologybench.py DATA_DIR baseline.jsonl --workers 8
QKD_REACHABLE_BPS=1000 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MPLBACKEND=Agg python Networks/run_topologybench.py DATA_DIR cached.jsonl --workers 8 --reuse-exact-rates
```

Both runs completed: 38.774 s baseline, 27.536 s cached, 1.41x observed wall-clock ratio. All 420 result dictionaries were exactly equal. These are exploratory single-run wall times with some concurrent diagnostic work, not a controlled repeated maximum-speed benchmark. The serial versus parallel speedup has not been established on the full dataset.

## Descriptive baseline results

Equal weighting per topology (not per node pair pooled across the dataset):

| Metric | DV | CV heterodyne |
|---|---:|---:|
| Mean direct pair coverage | 32.07% | 6.91% |
| Networks with full direct pair coverage | 18 | 2 |
| Networks with full relayed pair coverage | 105 | 105 |
| Total trusted relays | 6,713 | 21,024 |
| Mean direct pair rate (Mbit/s) | 1.236 | 1.829 |
| Mean relayed pair rate (Mbit/s) | 1.253 | 3.369 |

These are preliminary simulation outputs, not validated publication conclusions. The original six results need comparison to thesis tables using the same data, package versions, and settings. Homodyne, cost, uncertainty and deployed clocks have not been run across all 105 networks.

## Performance finding

Cold profiling on CESNET and SAGO isolated repeated TNO BB84 intensity optimisation as the main cost. TNO optimises a single intensity using a general trust-region constrained solver. A trial of bounded scalar optimisation of the same objective (including endpoints and the existing post-hoc reconciliation penalty) across 241 distances from 0 to 400 km took 0.876 s versus 4.830 s (5.51x in the engine-only diagnostic). However, maximum relative change above the floor was 15.39%, with five floor classification differences at 255.5–257.5 km. The faster solver is not used in the runner. This may reflect the existing solver's convergence tolerance near low rates; investigate against a dense intensity reference before proposing a numerical method change. No claim of a maximum attainable speedup is made.

The four existing focused audit/profile tests passed. The full baseline/cached equality is a separate integration check. See results.csv, audit.json and run_metadata.json.
