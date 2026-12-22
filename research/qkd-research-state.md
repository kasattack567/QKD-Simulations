# Research continuity — finite-key

- Branch `finite-key`, separate worktree, from main `940607f`; draft
  [PR #8](https://github.com/kasattack567/QKD-Simulations/pull/8). Nothing merged.
- Latest instruction: finish one publication task at a time and report back.
  **Tasks 1–7 are complete** for the documented conditional simulation scope;
  see [scope](publication-scope.md), [tracker](publication-checklist.md) and
  [Task 2 evidence](finite-key/TASK2_VALIDATION.md). Do not start Task 8 automatically.
- Fairness means justified protocol-specific choices, not equal technology maturity.
- Entire 55-page thesis read in preceding work. Historical code/results preserved;
  floor stays 256 bit/s. No thesis reproduction PR reopened (#5 remains closed).
- Verified branch name `research/topology-performance-baseline`; #3/#4/#6/#7 are
  pending, not main. #7 is the asymptotic all-105/cost baseline. Separate #9 cost
  resolution found no tested winner flips but nonconverged break-even tails.
- [Workflow](finite-key/WORKFLOW.md), [results](finite-key/RESULTS.md): 54 link cases,
  840 topology cases (105 × 2 clocks × 2 protocols × 2 modes), 8,501 exact hop
  evaluations, 36 assumption sensitivities. No simultaneous traffic or latency.
- BB84 uses Lim v1 analytic three-intensity bounds plus conservative Serfling
  sampling; the separately corrected LP is retained as audit evidence, not the
  rate backend. GG02 uses independent trusted-heterodyne covariance, Gaussian
  regression PE and Pirandola finite-size terms. No dependency patched.
- Initial workflow validation: 30 tests; 36 QOSST noisy-point comparisons, 12 pure-loss analytic points,
  12 controlled decoy cases, 16 PE rectangles. 100,000 seeded regression repeats
  support 1%/1% confidence-bound coverage, not rare security-tail validation.
- Historical mixed-domain/grid checks found up to 20.94% BB84 / 40.60% GG02 gains.
  Task 4 now separates fixed-domain resolution from domain sensitivity; use the
  refined results below for subsequent work. Global optimality and wider-domain
  topology robustness remain unestablished.
- Original-grid model reaches at 10 seconds: BB84 174.852 km; GG02 70.791 km matched / 52.628 km
  deployed, under conservative network budget and 256 bit/s floor. Relay results
  use different resources; no equal-cost protocol advantage is supported.
- Task 2 closure: fixed-round/fixed-output BB84 acceptance mapping to Wiesemann
  et al., arXiv:2405.16578v3, Theorem 2 / Appendix A.2. New immutable planner
  accepts a predeclared key or aborts; no adaptive key extension. All 27 designs
  respect mapped caps; 21 positive designs retain at least 78 bits of slack.
- Independent GG02 benchmark: pinned softquanta/hetCVQKD author functions,
  commit 4e79f1865e6442f7f3bd22652b20b55d3c73ed26. All 12 positive stored cases
  agree after the documented conservative AEP difference; maximum 4.510e-7
  bits/use, tolerance 1e-5 reflecting reference float32 eigenvalues. PE bounds
  are held common; no full author decoder/data-pipeline run is claimed.
- Task 2 had 43 passing tests. The earlier alphabet consistency fix and 54 unchanged link
  results are retained. New benchmark tables and summary repeat byte-identically.
- Original Figure 4 mismatch remains an external reproducibility limitation:
  four trusted points outside plotted strokes. No root cause, publication error
  or successful reproduction is claimed. It is excluded as validating evidence,
  replaced by the independent published-author benchmark, not parameter fitting.
- Security scope: authenticated classical channel assumed; authentication costs
  not simulated; ideal source and basis-independent BB84 detector assumptions;
  trusted calibrated GG02 receiver and collective Gaussian scope. Nominal counts
  choose acceptance plans before a run; actual acceptance/decoding yield is not
  measured. Legacy expected-rate fields are nominal planning predictions, not
  unconditional realised throughput or device certificates.
- Task 8 remains open. Next recommended task is final review and release.
  The earlier wider-grid study changed domains and resolution simultaneously.
  Finite-key costs, optimisation convergence and publication conclusions are not
  established by Task 2. PR #8 stays draft; nothing merged.
- Memory tool unavailable; repository notes are authoritative. Historical outputs
  and manifests are preserved, with new records under finite-key/task2_validation_results.

- Task 3: [parameter review](finite-key/PARAMETER_REVIEW.md), 43 provenance rows
  cover 39 config leaves and four derivation inputs; 14 source records with
  inspected PDF fingerprints. Thesis source trail confirmed more precise than
  old param.md. Numerical baseline preserved; cv_hetro.py comments only (AST same).
- Corrected Wang title and classification of noise coefficients as model values;
  2 dB optics tied to Duplinskiy, not unspecified Kelsey; CV electronics 0.1 tied
  to Wang, not Zhang 2020. 1 ns dark-count window is an assumption. Clason system
  clock is 50 MHz, not the composite 1 GHz reference. No equal-maturity or joint
  device demonstration claim. Historical 'deployed' label means asymmetric
  engineering clock scenario, not a measured pair.
- 74 targeted link cases (62 equal-N, 12 clock cases) and five-point noise-envelope
  cross-check completed. Tables/summary repeat identically; 43 tests pass. Coupled
  efficiency/dark-count and beta/FER cases preserve reported pairs. Ranges are
  stress scenarios, not empirical priors or confidence intervals.
- At 25 km nominal rate ordering changes with clock scenario; at 75 km three
  separate changes make GG02 positive from a zero baseline. No universal ranking,
  all-105 robustness or cost conclusion is established. Do not retune a baseline
  to favour either protocol. Literature-anchored composite modelling is the
  fairness standard; saturation, duty cycle and true processing yield remain
  outside the nominal-rate prediction.

- Task 4: [optimisation review](finite-key/OPTIMISATION_REVIEW.md) and
  [compact evidence](finite-key/optimisation_results). Bounded Powell search retains
  original-grid candidates; independent nested grids/centre starts challenge it.
  Fixed physical baseline/domains are unchanged; wider domains are separate.
- 54 link cases × seven methods, 8,501 exact hop distances and 1,680 network rows
  cover all 105 topologies at standard/tight numerical settings. All declared
  numerical tolerances pass, zero solver failures; 51 tests pass. Complete link
  tables repeat byte-identically with one versus two workers. Final full audit
  took 602.3 s; link repeat 43.9 s. No controlled speedup or clean-environment
  release-reproduction claim.
- Original-grid-to-refined link gains: max 6.944% BB84 / 1.412% GG02. ANS changes
  from GG02 to BB84 under asymmetric-clock minimum-relay placement (totals 21/84).
  SPIRALIGHT matched/direct remains nominally GG02-leading but numerically close.
  No standard/tight winner, coverage, system-count or topology-order changes.
- Reaches: 175.1269 km BB84; 52.6405/70.7929 km GG02 at 100 MHz/1 GHz. Refinement
  changes minimum-relay bills in 19 BB84, 11 asymmetric GG02 and one matched GG02
  topologies. HIBERNIACANADA falls from 98 to 97 BB84 systems and loses 60.29% mean
  pair rate through longer hop geometry. This is not a worse fixed-link rate.
- No edge decision is ambiguous inside actual bisection brackets. A separate
  ±10 m reach band affects 2/14/16 relay edge occurrences; retain geometry
  sensitivity when interpreting costs. Wider domains improve some links much
  more, including two BB84 zero-to-positive cases; no wider-domain all-105
  robustness claim is supported.
- New analysis initially failed when pandas merged adjacent binary64 distances.
  Round-trip CSV parsing and a regression test preserve all hop IDs. Raw data were
  not dropped or averaged. Original models/config/results remain unchanged.
- Use Task 4 `tight` selections for the link/network reference. Task 5 below
  supplies cost designs with its separate parallel-block budget. Historical run_workflow.py still implements the original
  coarse grid; do not accidentally use it as the refined numerical baseline.
  Raw final audit: /tmp/qkd-task4-final; link repeat: /tmp/qkd-task4-repeat.
- Draft PR #8 remains the active finite-key PR. #7 and #9 were rechecked: both
  still open drafts, nothing merged. Memory remains unavailable; these notes,
  experiment index and evidence map are the durable record. Task 5 is now completed below.

- Task 5: [network/cost review](finite-key/NETWORK_COST_REVIEW.md),
  [compact evidence](finite-key/network_cost_results), parent `774e8b5`. All 105
  workbooks restored from the official archive and SHA-matched. 840 Task 4 network
  cases independently match maximum-spanning-forest path/rate/resource accounting.
- Seven parallel rows in six workbooks; five are exact endpoint/length repeats.
  Keep all nonzero rows in baseline; collapse exact duplicates only as sensitivity.
  Different-length routes remain distinct. Only Oxford's known zero loop removed.
- New cost study: 10 s per-system blocks, unchanged physics/domains/clocks, 256 bit/s
  floor, 13 equal per-edge targets 1e4–1e8 bit/s, six normalised site prices, R=.1/1/10
  and continuous break-even. No simultaneous routed demands, market prices or TCO.
  Uncapped and eight-channel scenarios are explicit independent-fibre resources.
- Parallel blocks counted: 1e7 predeclared block reserve gives per-block epsilon
  1e-15 at network target 1e-8, excluding authentication. Different from Task 4's
  allocation; do not overlay as identical link-security configurations. Maximum
  reported union 1.45912e-10. Trust assumptions/real processing yield remain outside.
- Protocol settings interpolate between bounded-search anchors; every candidate
  capacity is evaluated directly. A feasible-incumbent bound permits exhaustive
  integer hop search for this control policy and hardware/site objective. It is
  not global continuous protocol optimisation or a bound for priced fibre costs.
- 65,520 cost and 196,560 price cases, 2,267,274 direct candidate evaluations;
  59 tests pass. 1→0.5 km setting refinement changes no equal-price winner; max
  break-even shift 0.5681%, below 1% diagnostic. 106 near-parity/tied cases retained.
  3,360 independent loop/vector bill checks; all zero-site analytic crossings,
  capacities, block budgets and source/input/output checks pass.
- At equal hardware prices and 100 Mbit/s, matched-clock endpoint scenarios favour
  GG02 on all 105; asymmetric endpoints favour BB84 on all 105. At 10 kbit/s,
  both clocks' tested endpoint scenarios favour BB84. These are conditional
  resource-price predictions, not procurement advice or universal protocol ranking.
- Eight-channel limit changes eight equal-price outcomes (seven BB84→GG02, one
  BB84→tie). Collapsing exact duplicate rows changes bills up to 6.81%/6.05% but no
  tested equal-price winners; do not generalise this null result to other prices.
- Direct generation/audit: 636.9 s; final analysis: 141.6 s (timers after imports).
  Six numerical CSVs and summary repeat byte-identically after figure formatting.
  Raw: /tmp/qkd-task5-final; analysis: /tmp/qkd-task5-analysis-final. About 4.5 MB
  retained, with a verified changed-row overlay reconstructing all limited-channel
  primary fields. Full candidate frontiers stay outside Git and regenerate.
- Environment recovery was necessary: missing virtualenv descriptor/package files;
  `uv pip ... --reinstall -r requirements-workflow.txt` restored pinned packages.
  Old /tmp topology folder was empty; API download restored exact inputs at
  /tmp/qkd-task5-topologies. Failed attempts are recorded. No clean-env claim yet.
- Legacy cost/network comments wrongly referring to a 1 kbit/s default or guaranteed
  interpolation precision were corrected; executable ASTs and floor unchanged.
- Pending PR #9's asymptotic quantitative tail remains unvalidated and is excluded
  from paper thresholds. This direct finite-block study neither repairs nor validates
  that branch. Do not call finite/asymptotic differences causal finite-size effects
  without compatible parameterisations/reference runs.
- Active branch/PR remain `finite-key` / draft #8; no merge. Memory unavailable;
  these repository notes are authoritative. Next: Task 6 only, final reproducibility
  and compatible reference evidence, then manuscript and final review (Tasks 7–8).

- Task 6: [final reproduction](finite-key/REPRODUCIBILITY.md), scientific commit
  `0dc17fcf7d83b3c5727ef3511478d3a10a1bc012`; detached clean clone, new Python
  3.12.12 virtualenv, 32 hash-locked dependencies installed with no package-cache
  reuse. Fresh official archive and pinned author reference; all 105 workbook
  fingerprints match. Same Intel/macOS host, not cross-platform or HPC evidence.
- All 49 frozen output targets match exactly, including three decompressed
  frontier payloads and both figure forms. No model/configuration/domain change,
  tolerance widening or scientific correction needed. Original raw tables are
  only declared historical benchmarks; new Task 5 consumes new Task 4 outputs.
- 59 scientific tests pass; seven guard checks include changed/missing inputs,
  dirty source, incomplete execution, gzip metadata handling and rejection of a
  deliberately removed tight-method zero-key row. Numerical code remains frozen.
- Fresh evidence: 378 link rows, 8,501 exact hops, 1,680 network rows, 65,520 cost
  and 196,560 price cases. Retains 324 zero-mean network rows, 798 partial/zero
  coverage rows, 58 cost ties, and zero failures among 17,896 solver records.
  Tight link zeros: BB84 six / GG02 fifteen. These are scenario counts, not IID
  samples or operational reliability estimates.
- The seeded component experiment repeats exactly: 100,000 draws, seed 20261218,
  Clopper–Pearson 95% intervals at epsilon 0.01. Rare security tails remain
  analytic assumptions/proof scope, not validated by this Monte Carlo sample.
- Eleven-stage pipeline: 1,449.40 s (24 min 9 s), including imports and cold font
  cache; excludes environment preparation, final hash checks and documentation.
  Task 4 generation 527.68 s; Task 5 generation/analysis 632.87/125.65 s. No
  controlled speedup claim. Actual commands and all stage receipts are retained.
- Raw outputs: `/tmp/qkd-task6-20261222/run`; temp paths may disappear. Rebuild
  with the report recipe. Compact receipts under `finite-key/reproduction_results`
  preserve dependency/config/source/input/output hashes without duplicate cubes.
  Initial archive HTTP 504 retried successfully; host-python manifest helper
  failed on absent `hashlib.file_digest`, then succeeded under pinned Python.
- No compatible paired finite/asymptotic control was created. Do not attribute
  thesis/pending-branch ranking changes to finite size alone; limit manuscript
  claims accordingly. Earlier external Figure 4 mismatch remains disclosed.
- Branch `finite-key`, draft PR #8; #7/#9 still separate unmerged drafts. Persistent
  Memory unavailable; these notes remain authoritative. Task 7 is the next
  increment, only when requested; Task 8 final review/release remains open.

- Task 7: [manuscript package](paper/README.md), eight-page main PDF and four-page
  supplement (including references), four PDF/SVG figures and editable LaTeX/BibTeX.
  Generic A4 two-column 10 pt format; no target journal assumed. Qasim Bedford's
  authorship is from the thesis; no coauthors/current affiliation/declarations
  invented. These submission details remain for Task 8.
- Presentation code imports no rate model and checks ten inputs against Task 6's
  fingerprints. All 15 generated assets (figures, CSVs, facts) repeat exactly;
  42 numeric macros have source/selection records. A 21-row claim ledger and
  19 consulted bibliography records distinguish conditional findings, engineering
  observations, assumptions, negative findings and unsupported hypotheses.
- Figures: all 54 tight equal-state link cases including 6/15 BB84/GG02 zeros;
  direct coverage and 210 topology/clock relay ratios; all 156 median cost cells
  with 105 inputs each (min/max in CSV); all 29 declared nonbaseline 25-km physical
  sensitivity cases. The latter use their original within-study grids; 75-km
  zeros and all 74 cases remain in the source data. No all-topology hardware
  robustness or causal finite/asymptotic finding is inferred.
- Final PDF checks: 8/4 pages, zero overfull boxes/unresolved references, all text
  within page bounds; 14/5 underfull justification warnings retained and visually
  reviewed. All pages inspected in contact sheets; principal tables/figures and
  references checked at full size. This is agent self-review, not independent
  human scientific review. Unchanged main PDF repeated byte-identically with a
  fixed source timestamp. Scientific models/results and 256 bit/s floor unchanged.
- Tectonic 0.17.0 installed as a checksum-verified temporary binary; no system
  toolchain or scientific venv changed. PyMuPDF 1.26.7 reviews PDFs. Actual build
  commands, hashes, dependency/tool provenance and failed formatting/API attempts
  are recorded. No scientific rerun or new performance claim in Task 7.
- Draft PR #8 remains the active finite-key PR; #7/#9 stay separate drafts, not
  main. Persistent Memory is unavailable; repository records are authoritative.
  Next only when requested: Task 8, independent scientific review where feasible,
  manuscript/result cross-check, author/journal/declaration confirmation and
  identified archival release. No automatic merge or submission.
