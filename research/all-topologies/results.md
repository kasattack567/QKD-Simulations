# Results and review

## Executed coverage

At main `940607f` plus the source fingerprints in `results/metadata.json`, the
accepted PR #6 engine and PR #3 runner completed **all 105 workbooks**, both
protocols and both clock scenarios:

- **840** direct/reach-relay baseline cases.
- **16,380** cost-surface cases: 13 demands × 6 site prices × 2 clocks × 105.
- **8,610** cost-versus-system-price cases: 41 prices × 2 clocks × 105, at the
  original default demand 10 Mbit/s and site price 5.
- **105** parameter-uncertainty summaries using the original **1,024** samples.
- Three vector figures, complete machine-readable per-network tables, input and
  source fingerprints. Total checked-in outputs are a few MB, not workbook copies.

The main baseline/cost/uncertainty run took **247.992 s** (4 min 8 s) on the local
2-physical-core Intel laptop with two workers and numerical-library threads set
to one. Curve generation and verification are additional. This is one wall-time
observation, not an isolated speedup, HPC scaling or QKD service-latency result.

## Findings

All 105 native graphs reached full pair coverage under the reach-sized trusted
chains in both scenarios. Direct matched-clock pair coverage had median **5.128%**
for DV and **0.476%** for CV; direct coverage was incomplete for 82 and 103 networks,
respectively. Those counts/coverage values are unchanged at deployed clocks in
this dataset. CV direct rates fall by the expected factor ten with its clock.
This is a model/hardware-conditional comparison, not an intrinsic protocol ranking.

Total added relays across the 105 networks were **6,071 DV versus 21,018 CV** at
matched clocks, and **6,071 versus 21,029** at deployed clocks. Twelve networks
needed no added DV relay at baseline. Do not average CV/DV ratios after converting
these zero denominators to zero or silently dropping them. All original nodes
remain trusted regardless of the number of added relays.

For **100 Mbit/s per physical edge and zero site cost**, matched-clock break-even
DV/CV system-price ratios span **0.567–0.633** (median **0.585**). CV is cheaper at
equal system prices on all 105 networks. In the deployed-clock scenario the range
is **3.815–4.346** (median **4.288**), so DV is cheaper at equal system prices on all
105. At matched clocks and site price 20, the same high-demand comparison splits:
DV is cheaper on **103**, CV on **2**. No universal winner is supported.

Low-demand dispersion is much greater. At 10 kbit/s and site price 20, matched
break-even ratios span approximately **1–26.83**, median **23.12**. SANET ties
exactly at equal system prices; the bisection midpoint is 0.999787, so interpreting
`R* < 1` literally would misclassify this tie. Summary classifications therefore
use directly evaluated costs at R=1, with 1e-12 tolerance. This was reproduced
before correcting the summary logic. There are no censored/unbracketed cost
crossings on the executed grid. The all-105 spread must accompany medians; the
six-network thesis's narrower-spread discussion cannot be generalised wholesale.

Parameter sensitivity remains conditional on the original priors and clock.
Ninety-two networks have finite relay ratios for all 1,024 draws; nine never have
a positive DV relay budget; four have finite ratios on only 15, 30, 906 or 538
draws. Their ratio quantiles are **conditional on positive DV budget**, not full
uncertainty intervals. Separate DV/CV count quantiles and denominator counts are
provided. Legacy-design consistency and three output spot checks passed; the
historical sample execution environment cannot be reconstructed from a missing
manifest. No deployed-clock uncertainty inference was manufactured by scaling
those saved spans.

## Validation

[validation.json](results/validation.json) records **2,520** paired comparisons
against the original cost enumeration: all 105 networks, both clock scenarios,
both protocols, demand extremes and site prices 0/5/20. Systems, relays and costs
match exactly in those cases (maximum absolute cost difference **0**). Identical
DV clocks produce identical baseline DV outputs. Zero-site break-even values agree
with the analytic system-count ratio within the existing bisection tolerance.
The oracle and accelerated calls took 11.332 s and 4.832 s including preparation,
respectively, in one interleaved pass; this is not a repeated timing benchmark.

Seven focused tests pass: original enumeration, analytic parity, old/new
break-even, unrounded-q calculation, dominance/input validation, deployed direct
conversion, and zero-budget uncertainty. All new Python passes Ruff and compiles;
diff whitespace checks pass. The full available test suite on this branch is
these seven tests (other pending PR suites are not claimed as run here).
[review.json](results/review.json) checks source fingerprints, complete cost-curve
coverage, **210** curve/surface overlap cases and the exact SANET tie.

Before: cost model defaulted to six loaded workbooks, and the existing uncertainty
report propagated only six. After: an explicit topology mapping and a separate
all-105 entry point preserve original script defaults while exporting every
network. The cost accelerator removes only choices dominated in both hardware
and relay count and retains the lowest-hop tie choice. Rounded-q cache reuse is
not used in the new class. Physical equations and interpolation are unchanged.

## Limitations and reviewer checks

- Inspect the stored units/assumptions before interpreting protocol differences.
  No finite-key/security-parameter alignment, detector-model correction, noise-model
  sensitivity beyond the legacy priors, or independent rate-optimisation study.
- Verify the pinned external PR #3/#6 dependencies against recorded hashes.
  Main has not received their code; this PR does not duplicate or merge them.
- Cost interpolation, ceilings, original solver-error-to-zero handling, rounded
  per-case length caching and workbook geometry remain modelling/numerical limits.
  Agreement with the old cost enumerator validates engineering equivalence, not
  the interpolation's absolute accuracy or physical truth.
- Do not read network counts as independent trials, sampling error confidence
  intervals, operational prices or simultaneous user throughput. There is no
  latency, traffic contention, energy, discounted OPEX or fibre-lease model.
- Every cost surface point includes all 105 networks. No favourable subset,
  arbitrary floor change, protocol-specific topology rescaling or source overwrite.
- The footprint of required trusted original nodes is not included in added-relay
  counts. More relays is not a quantified attack probability.

**Recommended next increment:** test cost-table resolution sensitivity (0.5 km
versus a finer grid and exact-engine checks near changed integer decisions),
keeping the same 105 networks, physical assumptions and both clock scenarios.
The speed improvement makes this feasible; it can separate interpolation/ceiling
artefacts from scientific cost differences before paper claims are finalised.
