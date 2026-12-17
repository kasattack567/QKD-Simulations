#!/usr/bin/env bash
# Use the existing PR #3 runner; do not duplicate its topology analysis.
# Submit from the repository root after setting the four required paths below.
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --time=00:30:00
#SBATCH --output=qkd-%A_%a.log
set -euo pipefail
: "${QKD_PYTHON:?Set an absolute path to the environment Python}"
: "${QKD_TOPOLOGY_RUNNER:?Set the path to the existing run_topologybench.py}"
: "${QKD_TOPOLOGY_DATA:?Set the absolute directory of TopologyBench workbooks}"
: "${QKD_OUTPUT_DIR:?Set a new or existing output directory}"

# Use zero-based contiguous arrays, e.g. --array=0-7%4, or a single batch job.
index=${SLURM_ARRAY_TASK_ID:-0}
count=${SLURM_ARRAY_TASK_COUNT:-1}
if (( index < 0 || index >= count )) ||
   (( ${SLURM_ARRAY_TASK_MIN:-0} != 0 )) ||
   (( ${SLURM_ARRAY_TASK_MAX:-0} != count - 1 )); then
    echo 'Use a contiguous zero-based Slurm array.' >&2
    exit 2
fi
shopt -s nullglob
files=("${QKD_TOPOLOGY_DATA}"/TOP_*.xlsx)
if (( ${#files[@]} == 0 || count > ${#files[@]} )); then
    echo 'No input workbooks, or more array tasks than workbooks.' >&2
    exit 2
fi
shard=$(mktemp -d "${TMPDIR:-/tmp}/qkd-shard.XXXXXX")
trap 'rm -rf -- "$shard"' EXIT
for ((i=index; i<${#files[@]}; i+=count)); do
    # Resolve input so symlinks remain valid inside the temporary shard.
    ln -s "$(cd "$(dirname "${files[i]}")" && pwd)/$(basename "${files[i]}")" "$shard/"
done
mkdir -p "$QKD_OUTPUT_DIR"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export MPLBACKEND=Agg QKD_REACHABLE_BPS=256
export QKD_DV_CLOCK_HZ=1e9 QKD_CV_CLOCK_HZ=1e9
export QKD_DV_OPTIMIZER="${QKD_DV_OPTIMIZER:-upstream}"
export QKD_ENGINE_DIR="${PWD}/Parameter_sensitivity"
export PYTHONPATH="${PWD}/Networks${PYTHONPATH:+:$PYTHONPATH}"
output="$QKD_OUTPUT_DIR/${SLURM_ARRAY_JOB_ID:-${SLURM_JOB_ID:-local}}-${index}.jsonl"
"$QKD_PYTHON" - "$output.manifest.json" "$shard" <<'PY'
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys

sources = [Path(os.environ['QKD_TOPOLOGY_RUNNER'])]
sources += list(Path('Parameter_sensitivity').glob('*.py'))
sources += list(Path('Networks').glob('*.py'))
manifest = {
    'revision': subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
    'python': sys.version,
    'platform': platform.platform(),
    'environment': {k: v for k, v in os.environ.items()
                    if k in ('QKD_DV_OPTIMIZER', 'QKD_ENGINE_DIR', 'QKD_REACHABLE_BPS',
                             'QKD_DV_CLOCK_HZ', 'QKD_CV_CLOCK_HZ',
                             'SLURM_CPUS_PER_TASK', 'SLURM_ARRAY_TASK_ID',
                             'OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS')},
    'sources_sha256': {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
    'inputs_sha256': {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                      for p in sorted(Path(sys.argv[2]).glob('TOP_*.xlsx'))},
}
with open(sys.argv[1], 'x') as f:
    json.dump(manifest, f, indent=2)
    f.write('\n')
PY
"$QKD_PYTHON" "$QKD_TOPOLOGY_RUNNER" "$shard" \
    "$output" \
    --workers "${SLURM_CPUS_PER_TASK:-1}" --reuse-exact-rates
