# QKD research continuity — 17 December 2026

- Main inspected/fetched: `940607fa5be39e00065b2fdcc72c74fb88ccf759`.
- Active increment: `fix/uncertainty-resume-provenance`; see the
  [experiment record](uncertainty-resume/README.md) and
  [draft PR #4](https://github.com/kasattack567/QKD-Simulations/pull/4).
  Implementation commit: `bcb1faa`; not merged. Draft awaits scientific review.
- Reproduced an engineering defect: a CSV accepted rows from changed seeds and
  usability floors. New guard preserves files and rejects incompatible provenance.
- Validation: 13 focused tests; four real-engine seed/floor cases with baseline,
  guarded uninterrupted and guarded resumed CSVs identical. See paired records and
  environment lock in the experiment directory. No full uncertainty inference run.
- Memory tools are unavailable. These repository notes are the fallback; no claim
  is made that external Memory was read or updated.
- No repository/ancestor AGENTS instructions were found. Main contains no prior
  research continuity notes. Read the thesis's uncertainty discussion (PDF pages
  27–28; printed pages 23–24), which reports 1,024 samples and reach uncertainty.
  This small regression experiment does not reproduce those numerical conclusions.

## Pending work distinct from main

[Draft PR #3](https://github.com/kasattack567/QKD-Simulations/pull/3) uses the branch
`research/topology-performance-baseline`, not `research/topology-perfomance-baseline`.
Its head is `7f12570fe38072d58b738ebd8296830b88cd7665`; it is not merged into main.
Inspected its runner, audit/profiling log, README, results and run metadata.
The runner enumerates `TOP_*.xlsx`, clears per-case caches, evaluates DV/CV heterodyne
in direct/reach-relay modes and explicitly removes Oxford's zero-length self-loop.
The stored CSV has 420 rows over 105 distinct filenames; this confirms stored
coverage, not an independent rerun or the validity of all input workbooks.
Metadata reports 420 equal baseline/cached cases, but the stored table has only one
scientific result set. Its metadata source revision is `b9c34c0`, distinct from the
PR head. Do not turn single timings into a validated speedup claim.

PR #3 records a floor mismatch: thesis 256 bit/s versus extension 1,000 bit/s.
For the six thesis topologies it reports BB84 relay totals 143 versus 165, and GG02
727 versus 727. These are **PR findings**, not independently rerun here. It also
records 41 workbook warnings. No 105-topology cost, homodyne or deployed-clock
comparison is established by that extension.

## User correction and next task

The thesis uses **256 bit/s only**. The user explicitly rejected further
1,000 bit/s runs on 17 December 2026. Historical off-scope results are retained
only as an audit trail, not thesis or paper evidence.
Run the existing original scripts for the six bundled topologies at 256 bit/s;
do not write a new simulation runner. Compare their outputs directly with thesis
Tables 2–3, recording the environment and source/workbook hashes. Open questions include rounded-cache
order effects, silent engine-error zeros, full-LHS versus prefix inference, source
provenance of physical parameters, and consistent security/rate normalization.
