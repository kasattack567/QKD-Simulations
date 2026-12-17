# Execution log

Commands were run from the feature worktree. `PY` below denotes the actual
interpreter `/tmp/qkd-resume-venv/bin/python` (Python 3.12.12); the path is an
execution record, not an implementation dependency. `ruff` was version 0.17.7.

```bash
sysctl -n hw.logicalcpu hw.physicalcpu hw.memsize
# 4 logical CPUs, 2 physical CPUs, 8589934592 bytes RAM
curl -L --fail --max-time 45 https://zenodo.org/api/records/13921775 -o /tmp/qkd-topology-record.json
curl -L --fail --max-time 60 https://zenodo.org/api/records/13921775/files/real_topologies.zip/content -o /tmp/qkd-real-topologies.zip
```

The archive was checked with Python `hashlib.md5` and extracted using
`zipfile.ZipFile.extractall('/tmp/qkd-topologybench')`. The PDF was read with
pypdf 7.4.0, page-by-page text extraction of all 55 pages.

```bash
git show origin/research/topology-performance-baseline:Networks/profile_topologies.py > /tmp/qkd-profile-topologies.py
PYTHONPATH=Networks QKD_REACHABLE_BPS=256 MPLBACKEND=Agg OPENBLAS_NUM_THREADS=1 \
  "$PY" /tmp/qkd-profile-topologies.py --names TATANID --output /tmp/qkd-throughput-profile.json

git show origin/research/topology-performance-baseline:Networks/run_topologybench.py > /tmp/qkd-run-topologybench.py
PYTHONPATH=Networks QKD_REACHABLE_BPS=256 QKD_DV_OPTIMIZER=upstream MPLBACKEND=Agg \
  OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 "$PY" /tmp/qkd-run-topologybench.py \
  /tmp/qkd-topologybench /tmp/qkd-throughput-upstream-105.jsonl --workers 1 --reuse-exact-rates
PYTHONPATH=Networks QKD_REACHABLE_BPS=256 QKD_DV_OPTIMIZER=dense MPLBACKEND=Agg \
  OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 "$PY" /tmp/qkd-run-topologybench.py \
  /tmp/qkd-topologybench /tmp/qkd-throughput-dense-105.jsonl --workers 2 --reuse-exact-rates

OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 "$PY" research/network-throughput/benchmark_optimizer.py \
  --config research/network-throughput/config.json --output /tmp/qkd-dense-benchmark
"$PY" research/network-throughput/summarise.py --timings /tmp/qkd-dense-benchmark/timings.csv \
  --upstream /tmp/qkd-throughput-upstream-105.jsonl --dense /tmp/qkd-throughput-dense-105.jsonl \
  --output research/network-throughput/results

OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 "$PY" -m unittest discover -s tests -v
/tmp/qkd-resume-venv/bin/ruff check Parameter_sensitivity/dv_optimizer.py tests research/network-throughput/*.py
bash -n research/network-throughput/run_slurm.sh
git diff --check
```

The exported branch resolved to `7f12570fe38072d58b738ebd8296830b88cd7665`.
Neither full-topology run is a controlled one-variable timing comparison: they
use different worker counts, and early upstream execution overlapped exploratory
link checks. Treat their wall times as operational observations. The subsequent
three-repetition link benchmark runs without another simulation scheduled by this
session and alternates backend order. OS load remains uncontrolled.

Exploratory scripts `/tmp/qkd-dense-probe.py` and `/tmp/qkd-dense-grid.py` tested
12 distances and then 266 cases; their timing is superseded by the committed
benchmark. They first exposed the dense/upstream numerical difference. No claim
that results are exactly preserved is made.

Corrected inspection/tool failures: importing nonexistent
`qosst_skr.gaussian_trusted` raised `ModuleNotFoundError`; the actual module names
were read from the repository. Reading nonexistent
`research/topologybench-105/performance.md` with `git show` failed; the existing
record is `research/topology-performance-baseline.md`. Initial Ruff checks found
import ordering, explicit subprocess-check and dictionary-style issues, corrected
before the final check. The web tool could not open the Zenodo record initially;
the recorded curl API/archive downloads succeeded. No cluster submission or GPU
benchmark was attempted.
