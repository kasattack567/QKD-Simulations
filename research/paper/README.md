# Task 7 — manuscript and supplementary evidence

**Task 7 complete:** the main PDF has eight pages, the supplement four. All
presentation checks pass: 15 generated assets repeat exactly; 42 numerical facts,
21 claim records and 19 citations resolve; all 105 topologies remain in each
network/cost scenario. There are no overfull boxes or unresolved references.
The final TeX logs retain 14 main / five supplement underfull justification
warnings, inspected visually; a warning-free build is not claimed.

This directory contains the journal manuscript, supplement, vector figures and
machine-readable evidence links. It continues the `finite-key` draft PR, not main.
The scientific implementation and parameters are unchanged. Task 8's independent
review, submission metadata and archival release remain separate.

The intended main format is eight A4 pages including references, two columns,
10 pt text, without assuming a journal template. Qasim Bedford's name is taken
from the supplied thesis; no coauthors, current affiliation, funding declaration
or conflict statement have been invented. Those details need confirmation before
submission. The original thesis informed the writing and context, not a new
thesis-reproduction experiment.

## Deliverables

- [Main manuscript](manuscript.pdf), with editable [LaTeX](manuscript.tex).
- [Supplement](supplement.pdf), with editable [LaTeX](supplement.tex).
- [Bibliography](references.bib) and [consulted-source register](sources-consulted.json).
- [Claim ledger](claim-ledger.csv): findings, engineering observations and excluded
  claims linked to exact data or citations.
- [Generated numerical facts](assets/facts.json): 42 source/selection/value records
  used directly by the manuscript through [LaTeX macros](assets/facts.tex).
- Four vector figures, in [PDF and SVG](assets), plus compact link points, all-105
  relay ratios, resource summaries, parameter responses and all 156 cost cells
  with median/minimum/maximum/count. The complete original numerical cubes remain
  in the [finite-key evidence](../finite-key), not duplicated here.
- [Validation receipt](validation.json), [asset manifest](assets/manifest.json),
  and [typesetting tool record](toolchain.json).

## What the paper concludes

The comparison unit changes the interpretation. Direct pair coverage, nominal
pair rate under minimum-reach relaying, and cost at the same per-edge capacity
are distinct metrics. Matched-clock GG02 relay rates are higher on every topology
but require more systems/sites. Equal-target costs depend on clock, demand,
relative prices and channel constraints. Parameter and numerical sensitivities
prevent those conditional findings from becoming a universal protocol ordering.

The main paper explicitly retains zero ties, the ANS numerical winner change,
SPIRALIGHT's close comparison, the largest geometry-driven rate decrease, channel
constraint changes, parameter-sensitive zero-to-positive cases and null duplicate
winner changes. Exceptional named networks diagnose recorded effects; they are
not selected as representative sample networks. Figures use the entire declared
case collection rather than a chosen favourable topology.

No causal finite-size claim relative to the thesis is made: no compatible paired
asymptotic control exists in this branch. The independent author-code check holds
PE inputs common; the older trusted-figure mismatch stays disclosed. Rate success
weights are assumed, not measured acceptance/decoder yields. The manuscript does
not claim operational throughput, latency, market prices, joint hardware maturity,
global continuous optimality or device security certification.

## Build and check

Use Python 3.12.12 and the numerical/plotting versions in the existing
[reproduction lock](../finite-key/requirements-reproduction.lock). The optional
PDF review program additionally uses PyMuPDF 1.26.7; keep that document-review
environment separate from the strict 32-package scientific reproduction venv.
Tectonic 0.17.0 builds LaTeX/BibTeX; the executed release archive and binary hashes
are in the toolchain record. Its first run downloads TeX resources. No compiler
binary, TeX cache or large generated scientific output is committed.

From the repository root, using an environment containing the locked plotting
packages and a Tectonic executable on PATH:

```sh
PAPER_BUILD=$(mktemp -d "${TMPDIR:-/tmp}/qkd-paper.XXXXXX")
OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python \
  research/paper/build_assets.py "$PAPER_BUILD/assets"
SOURCE_DATE_EPOCH=1797938516 tectonic --keep-logs --keep-intermediates --outdir "$PAPER_BUILD" \
  research/paper/manuscript.tex
SOURCE_DATE_EPOCH=1797938516 tectonic --keep-logs --keep-intermediates --outdir "$PAPER_BUILD" \
  research/paper/supplement.tex
python research/paper/verify_manuscript.py "$PAPER_BUILD" \
  --asset-repeat "$PAPER_BUILD/assets" --report "$PAPER_BUILD/validation.json"
```

The builder requires a new output directory, verifies every scientific input
against Task 6's frozen fingerprints, and imports no rate model. The verifier
compares the regenerated assets with the tracked assets actually included by
LaTeX. A mismatch must be resolved explicitly before using the PDF. PDF outputs
are checked for page count, text bounds, missing references and overfull boxes;
text and layout also receive visual review. Underfull justification warnings are
reported rather than presented as a completely warning-free build.

The scientific experiment is a separate operation. Use the
[Task 6 recipe](../finite-key/REPRODUCIBILITY.md) to regenerate model results. It
freezes scientific source `0dc17fc` and records 24 min 9 s on its specified host.
Task 7 does not rerun that experiment or claim a new simulation result. The
scientific tests reported in the manuscript are the executed Task 6 tests.

## Evidence and review record

Numerical source: `0dc17fcf7d83b3c5727ef3511478d3a10a1bc012`.
Input/reproduction evidence: `b647a8dd83e7387d92e3c88ddae18d934f29e2da`.
The asset receipt records exact source, configuration, input and output hashes.
The source register separates newly consulted primary bibliographic sources from
earlier inspected parameter PDFs. Persistent Memory is unavailable; the repository
continuity notes remain the durable record.

The [build record](build-record.json) contains the actual executed commands,
environment and attempt history. `SOURCE_DATE_EPOCH` is the evidence commit's
timestamp. An unchanged main manuscript also reproduced byte-identically as PDF
under that timestamp. All page contact sheets and the principal full-size pages
were visually inspected by the assistant: parameter tables, plots, captions,
references and supplement/version identifiers are legible without clipping.
This is self-review, not the independent human review reserved for Task 8.
Retained TeX logs have trailing whitespace removed for Git hygiene. The build
record preserves both raw and retained hashes; validation hashes describe the raw
build logs. Their token sequence and warnings are unchanged.

Attempt record: no LaTeX engine was initially installed. The official Tectonic
release was downloaded to a temporary directory and checked against its release
digest. A preliminary inspection selected a historical CSV column name absent
from the parameter table; it failed and was corrected to the actual nominal-rate
column. The first figure build failed at Matplotlib's keyword-only colorbar
labels API; the corrected builder completed. The first supplement had overfull
lines and an almost-empty fifth page, which were corrected before delivery.
The source register records inaccessible publisher pages and the author/primary
fallbacks actually consulted. No failed attempt is evidence of a passing check.

Next: Task 8 only when requested. It should check the complete manuscript against
code/results, obtain qualified independent review where feasible, confirm
authorship/affiliations/declarations and journal format, resolve material findings
and identify/archive the release version. Nothing is merged or submitted by Task 7.
