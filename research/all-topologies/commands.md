# Commands attempted

Executed from the repository worktree on 2026-12-17. Temporary paths below are
execution locations, not hard-coded requirements; substitute fresh paths.

```bash
git fetch origin
git switch -c research/all-topology-comparison origin/main
mkdir -p /tmp/qkd-accepted-engine
git show 46b93e4:Parameter_sensitivity/sens_common.py > /tmp/qkd-accepted-engine/sens_common.py
git show 46b93e4:Parameter_sensitivity/dv_optimizer.py > /tmp/qkd-accepted-engine/dv_optimizer.py
# Existing /tmp/qkd-run-topologybench.py is the pinned PR #3 export documented in README.
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 /tmp/qkd-resume-venv/bin/python research/all-topologies/run.py /tmp/qkd-topologybench research/all-topologies/results --engine-dir /tmp/qkd-accepted-engine --topology-runner /tmp/qkd-run-topologybench.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /tmp/qkd-resume-venv/bin/python research/all-topologies/validate.py /tmp/qkd-topologybench research/all-topologies/results
MPLBACKEND=Agg /tmp/qkd-resume-venv/bin/python research/all-topologies/summarise.py research/all-topologies/results
OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /tmp/qkd-resume-venv/bin/python research/all-topologies/curves.py /tmp/qkd-topologybench research/all-topologies/results
/tmp/qkd-resume-venv/bin/python research/all-topologies/review.py research/all-topologies/results
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /tmp/qkd-resume-venv/bin/python -m unittest discover -s tests -v
/tmp/qkd-resume-venv/bin/ruff check Cost/cost_batch.py research/all-topologies/*.py tests/test_cost_batch.py
git diff --check
```

Initial Ruff attempts flagged import order/dict construction and one dictionary
iteration; these were corrected and final checks passed. A seed-design check
against 4,096 draws returned false; the complete 1,024-point design matched every
saved parameter (seed 20260805). Three original-engine evaluations matched saved
outputs at CSV precision. These were checks of saved data, not a new thesis-
reproduction experiment.

`/tmp/qkd-resume-venv/bin/python -m pip freeze` failed because this uv environment
has no pip module. `uv pip freeze --python /tmp/qkd-resume-venv/bin/python` succeeded
and supplied requirements.txt. No failed command is counted as successful.

The first spread summary used a rounded break-even midpoint for parity; SANET's
stored R*=0.999787 despite exact equal R=1 costs exposed the problem. The summary
was corrected to classify directly evaluated R=1 costs, rerun, and checked by
review.py. Simulation tables were not altered to force a tie or ranking.

The first staged diff check exposed trailing whitespace in Matplotlib SVG paths.
`python research/all-topologies/normalise.py research/all-topologies/results`
canonicalised SVG whitespace and CSV line endings. Curves were regenerated after
CSV normalisation to record the canonical rate-table fingerprint, followed by
normalisation again and final review/lint/compile/staged-diff checks.
