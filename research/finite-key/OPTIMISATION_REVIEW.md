# Task 4 — optimisation and numerical accuracy

Cost follow-up: [Task 5](NETWORK_COST_REVIEW.md) now supplies direct-capacity
provisioning with an explicit parallel-block budget. Use that study for cost;
Task 4 remains the fixed-domain link/network numerical reference.

Research question: at unchanged physical assumptions and operating domains, is
parameter-search resolution adequate for nominal link rates and conclusions
across all 105 trusted topologies? Comparison units are a finite emitted-state
link block and a topology's independently served pair bottlenecks. Wider
operating domains are a separate sensitivity experiment.

## Scope and fixed assumptions

The [baseline configuration](workflow_config.json) and historical results are
preserved. Security/trust, finite-block models, reconciliation assumptions,
noise/detector models and abstraction limits remain those of the
[Task 2 validation](TASK2_VALIDATION.md), [parameter review](PARAMETER_REVIEW.md)
and [publication scope](../publication-scope.md). No mathematical security bound
or physical parameter is changed. Rates are success-weighted nominal planning
predictions; acceptance/decoding yield is not measured.

Network comparisons retain all 105 manifest-matched inputs, the documented
Oxford self-loop exception, independent-pair widest paths, trusted original and
inserted nodes, equal subdivision, the common conservative composition budget,
10 s acquisition, 256 bit/s availability and both clock scenarios. Authentication
costs, traffic contention and latency remain outside scope. More relay resources
are not an equal-cost advantage. Finite-key cost interpretation is Task 5;
separate asymptotic cost-resolution PR #9 is not duplicated here.

## Experimental controls and numerical method

| Variable | Fixed domain | Separate wider domain | Unit / rationale |
|---|---|---|---|
| BB84 signal intensity | 0.4–0.8 | 0.3–0.9 | Mean photons per pulse; original research search bounds |
| BB84 weak decoy intensity | 0.1–0.2 | 0.05–0.25 | Mean photons per pulse; ordered below signal throughout |
| BB84 X-basis probability | 0.7–0.95 | 0.6–0.975 | Probability, same source/receiver choice |
| BB84 signal probability | 0.6–0.8 | 0.5–0.9 | Probability; vacuum remains one quarter of non-signal probability |
| GG02 modulation | 0.01–10 | 0.005–20 | SNU; logarithmic search coordinate |
| GG02 PE fraction | 0.05–0.2 | 0.025–0.3 | Fraction of emitted optical symbols revealed |

Fixed endpoints come directly from the existing workflow; wider endpoints come
from the already recorded [earlier validation design](validation_config.json).
They are research domains, not demonstrated universal hardware limits. Intensity
zero for the vacuum, vacuum share, alphabet, success factors and every physical
parameter remain fixed. Varying these is a modelling experiment, not numerical
resolution. Neither protocol gets a retuned physical baseline.

[Configuration](optimisation_config.json) separates accuracy settings from model
implementation. The following comparisons use the same inputs for both protocols:

1. Original grids, then two nested midpoint levels at identical bounds: BB84
   36 → 225 → 2,025 points; GG02 48 → 155 → 549. Modulation midpoints are geometric;
   other midpoints are arithmetic. Old grid points and endpoints are retained.
2. A deterministic bounded Powell search from the best original grid/corner
   point, then a tighter solve from the retained incumbent. Variables are
   normalised to [0,1]. Every evaluated candidate is retained if it improves the
   objective, including a candidate found before solver failure. Failure status
   is recorded and never converted to a successful zero-key outcome.
3. An additional centre start on all 54 link cases checks sensitivity to the
   local-search start. Both dense grids and this check are independent challenges
   to solver convergence, not proofs of global optimality.
4. Wider-domain searches include the best fixed-domain point, preventing loss
   of the known attainable incumbent. They are labelled separately and are not
   used to retune the topology baseline.
5. Standard and tight searches each recompute operational reach, relay geometry
   and exact physical-hop rates across all 105 topologies. No interpolation or
   rounded-distance table supplies final network rates. Duplicate link requests
   are evaluated once; two worker processes and single-threaded BLAS bound runtime.

The objective is the model's raw key length per emitted state, before final
zero clipping and integer output rounding. This avoids the final zero-key flat
region but does not remove internal count floors or CV information clipping.
Actual reported rates always use the unchanged model's integer key output.
Grid incumbents protect against local-solver regression; numerical agreement
with dense grids is assessed separately. See the
[SciPy Powell documentation](https://docs.scipy.org/doc/scipy-1.17.0/reference/optimize.minimize-powell.html)
consulted for bound and termination semantics. The environment uses SciPy 1.17.1.

Predeclared practical agreement is max(0.5% of the larger rate, 1e-9 bits/use)
for links/hops, and max(0.5%, 1 bit/s) for topology mean rates. A reach discrepancy
above 0.01 km requires attention; bisection brackets are at most 0.0001 km wide.
The absolute tolerance corresponds to 1 bit/s at 1 GHz (0.1 bit/s at 100 MHz),
well below the 256 bit/s availability floor. Coverage, hop counts, zero status
and ranking changes are counted explicitly rather than hidden in rate tolerance.
A cross-protocol nonzero margin smaller than the sum of the two rate accuracy
budgets is labelled numerically close. These are practical numerical budgets,
not statistical confidence intervals or certified optimisation-error bounds.

The 54 link cases use N=1e8,1e10,1e12 at 0,10,25,50,75,100,150,200,250 km and
failure target 1e-10. Network blocks are BB84 1e10 and GG02 1e9/1e10 with their
original common per-hop budget, 2.6622296173044927e-14 (1e-8 divided by
375,625 physical-hop blocks). This is distinct from the 1e-10 link-study
target; the two studies are not overlaid as the same security configuration. No random samples or seeds are used. A separate
repeat run tests deterministic link-table reproduction.

## Results and interpretation

The [link comparisons](optimisation_results/link_comparisons.csv),
[all 1,680 network rows](optimisation_results/networks.csv),
[420 protocol comparisons](optimisation_results/rankings.csv),
[topology ordering comparisons](optimisation_results/topology_ordering.csv) and
[machine-readable summary](optimisation_results/summary.json) retain positive,
zero, null and close outcomes. The 1,680 rows are 105 topologies × two clock
scenarios × two protocols × two relay modes × two numerical settings.

**Fixed-domain accuracy.** Relative to the original grid, positive link rates
increase by up to **6.944% BB84** and **1.412% GG02**, with no zero-to-positive
change in these 54 fixed-domain link cases. The maximum gains occur at
N=1e10/50 km and N=1e8/25 km, respectively. No dense-grid or independent-start
challenge exceeds the declared numerical tolerance. Tight-versus-standard
agreement is empirical accuracy evidence, not a global-optimality proof.

The original coarse grid is therefore not adequate for fine winner/resource
claims. For subsequent paper/cost work, use the `tight` selections from
[the new runner](run_optimisation_review.py) or
[paired_search](optimisation.py), with the fixed original domains. Historical
`run_workflow.py` deliberately still reproduces its original grid results;
those snapshots are not silently replaced by new optimisation results.

**All-105 protocol comparisons.** Counts below use the exact sign of the nominal
mean pair-rate difference; the numerically close case is qualified separately.

| Clock scenario / placement | Original BB84 / GG02 / ties | Refined BB84 / GG02 / ties |
|---|---:|---:|
| Asymmetric / direct | 80 / 0 / 25 | 80 / 0 / 25 |
| Asymmetric / minimum reach relays | 20 / 85 / 0 | 21 / 84 / 0 |
| Matched / direct | 43 / 37 / 25 | 43 / 37 / 25 |
| Matched / minimum reach relays | 0 / 105 / 0 | 0 / 105 / 0 |

All 25 direct ties remain zero-rate cases. ANS changes from GG02 to BB84 in the
asymmetric relay scenario: original mean pair rates are approximately
88,300 / 89,920 bit/s (BB84 / GG02), refined rates 93,946 / 91,327 bit/s.
SPIRALIGHT in the matched direct scenario remains nominally GG02-leading,
868,871 / 870,860 bit/s, but the difference is inside the combined numerical
accuracy budget. Treat that comparison as close, not a robust protocol winner.
No other nonzero protocol margin is inside that budget.

Standard-to-tight refinement changes no protocol winner, coverage or system
count and reverses no same-protocol topology ordering. Original-grid-to-tight
refinement does reverse some same-protocol ordering: up to 40 of 5,460 topology
pairs in the BB84 relay scenario. Thus “all rankings were already stable” would
be false even though aggregate protocol-win counts mostly persist.

**Geometry is consequential.** The [before/after network table](optimisation_results/network_comparisons.csv)
records changed system counts in 19 BB84 relay topologies, 11 asymmetric-clock
GG02 relay topologies and one matched-clock GG02 relay topology. GEANT2 gains
one reachable original-node pair under direct BB84. A longer reach is not
necessarily a larger mean pair rate when the placement rule minimises hop count:
HIBERNIACANADA drops from 98 to 97 BB84 systems and from about 10,569 to
4,197 bit/s mean pair rate, a 60.29% decrease. At fixed hop distances the retained
grid incumbent cannot reduce the key rate, and max-min aggregation is monotone
in edge rates. This decrease comes from changed relay geometry, not worse
protocol performance at fixed geometry. The analogous largest GG02 relay rate
decrease is 9.52% in the asymmetric scenario. Cost/service interpretation remains
Task 5; this study does not change the placement policy to improve a preferred
protocol's result.

**Reach and discrete thresholds.** Tight operational reaches are approximately
175.1269 km BB84, 52.6405 km GG02 at 100 MHz and 70.7929 km GG02 at 1 GHz.
The largest standard/tight reach discrepancy is 0.229 m; bisection brackets are
at most 0.077 m wide. No input edge has an ambiguous direct/relay decision inside
those brackets. However, widening them by the predeclared ±10 m numerical budget
makes 2, 14 and 16 edge occurrences, respectively, sensitive to relay count.
The same band makes one GG02 direct edge at 100 MHz and three at 1 GHz
sensitive to availability. These occur across the original topology inputs,
including repeated physical lengths; they are not counts of statistically independent observations.
The [geometry table](optimisation_results/reach_geometry.csv) retains all 105
cases for each numerical setting and deployment. The ±10 m band is a sensitivity
scenario, not an asserted uncertainty distribution. Use the recorded bracket
and exact lengths for discrete resource bills.

**Domains remain a limitation.** Of 21 positive BB84 fixed-domain cases, the
weak-decoy upper boundary is selected in 15 and the signal-probability upper
boundary in eight. Of 12 positive GG02 cases, six select the upper modulation
boundary and eight the lower PE-fraction boundary (within 0.002 normalised
coordinate). These boundaries are not evidence of numerical failure, but they
show that operating-domain assumptions matter. Wider domains add up to 92.88%
over the refined fixed-domain BB84 rate at N=1e8/75 km and 40.60% for GG02 at
N=1e12/0 km. BB84 also becomes positive at N=1e8/100 km and N=1e10/200 km,
with 3.0402e-5 and 1.6407e-7 bits/use. Wider domains are not adopted as a new
baseline, and all-105 robustness to wider domains is **not** established.

Decision: fixed-domain numerical accuracy is adequate at the declared practical
standard after refinement, with the SPIRALIGHT comparison labelled close.
Headline claims must retain the stated operating bounds and relay policy.
Numerical convergence does not establish equal-cost advantage, hardware
feasibility, unconditional operational yield or a global optimum.

## Verification outcome

The final full run completed in **602.3 s** with two workers; the independent
one-worker link repeat completed in **43.9 s**. The complete 378-row link table
(including settings and solver diagnostics) is byte-identical between worker
counts. These are observed run durations, not a controlled speedup benchmark.
All 51 finite-key tests pass. Research Python lint/parsing, Git whitespace,
source/config/output hashes, baseline identity, all 105 input hashes, scenario
coverage, shared per-hop budget and the numerical tolerances pass.

There are **zero solver failures**. Across all 8,501 exact hop distances,
standard/tight relative rate differences are at most 0.0824% BB84 and 0.1211%
GG02. Across 840 paired network cases the maximum is 0.0546%; no zero status,
coverage or system-count change occurs. These are observed differences, not
certified upper bounds on the unknown global optimum. The dense-grid and
independent-start link challenges also pass the declared accuracy budgets.

[Run receipt](optimisation_results/run_manifest.json),
[analysis receipt](optimisation_results/analysis_manifest.json),
[repeat receipt](optimisation_results/repeat_manifest.json) and
[retained-file hashes](optimisation_results/retained_manifest.json) identify the
executed source and outputs. The parent commit is
`511de2abaea2aca080cc5314957e40d1f6174458`; source hashes identify the added code
executed before this increment's commit. About 0.6 MB of compact records is
retained in Git. Full hop/settings and curve records remain in the raw output
folder, with hashes and complete regeneration commands retained.

Task 4 is complete for the stated conditional, fixed-domain numerical scope.
Tasks 5–8 remain open. The next increment is Task 5, network and finite-key cost
interpretation, using refined rates and explicit resource/service targets.
Persistent Memory is unavailable; repository continuity records are authoritative.

## Reproduction and review

Use the pinned [workflow environment](requirements-workflow.txt), Python 3.12.12,
and a fresh output directory. All input workbook hashes must match the original
manifest; the runner rejects changed inputs. Commands from the worktree root:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 \
  python research/finite-key/run_optimisation_review.py TOPOLOGY_DIRECTORY FRESH_OUTPUT --workers 2
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 \
  python research/finite-key/analyse_optimisation_review.py FRESH_OUTPUT
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 \
  python -m unittest discover -s research/finite-key -p 'test_*.py' -v
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 \
  python research/finite-key/verify_optimisation_review.py FRESH_OUTPUT
ruff check research/finite-key/*.py
git diff --check
```

Exact local execution used `/tmp/qkd-resume-venv/bin/python`, input directory
`/tmp/qkd-topologybench`, and fresh run directories `/tmp/qkd-task4-review`
(exploratory), `/tmp/qkd-task4-final` (final) and `/tmp/qkd-task4-repeat`
(link repeat). The final runner command was:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 \
  /tmp/qkd-resume-venv/bin/python research/finite-key/run_optimisation_review.py \
  /tmp/qkd-topologybench /tmp/qkd-task4-final --workers 2
```

The one-worker repeat used the same runner and input directory with output
`/tmp/qkd-task4-repeat --workers 1 --links-only`; its complete link CSV was
compared byte-for-byte with the final run. The final analysis and verifier used
`/tmp/qkd-resume-venv/bin/python`, the script paths shown above, and
`/tmp/qkd-task4-final`. All commands were run from this finite-key worktree.

The exploratory run completed in 526.9 s. Its first analysis failed with
`ValueError: Index contains duplicate entries, cannot reshape`: pandas' default
float parser collapsed 16 standard/tight records whose distances differed by
one binary64 step. For example `142.85999999999999` and `142.86` became the same
value. Re-reading with `float_precision="round_trip"` preserved all 8,501 distinct
hop IDs; a regression test covers this exact pair. No raw record was dropped,
averaged or rounded to bypass the failure. The exploratory partial derived table
was retained as `link_comparisons.partial` before rerunning its analysis.

Review also tightened literal-grid incumbent retention, so a log/exp coordinate
round trip cannot alter its integer key. All 54 link rates remained identical
after that improvement. The final full simulation was rerun with the final
source, explicit reach-geometry sensitivity and configuration validation. Initial
lint findings (imports and adjacent-pair iteration) were corrected. Unexecuted or
failed commands are not counted as passes.

The run manifest records the parent commit, source/config hashes, workbook
hashes, versions, exact arguments, worker count, actual elapsed time and output
hashes. Full exact-hop settings remain outside Git; compact link, reach, network,
ranking and summary records are retained. This is a deterministic numerical
study; confidence intervals would not describe its optimisation uncertainty.

Review domains/units, retained incumbents, failure reporting, zero cases,
fixed-budget comparison, discontinuous relay-count changes and the distinction
between fixed-domain numerical error and wider-domain sensitivity. Existing
high-precision/model-reference tests remain applicable because model arithmetic
is unchanged. No claimed global optimum, equal-cost ranking or device-security
certificate follows from Task 4.
