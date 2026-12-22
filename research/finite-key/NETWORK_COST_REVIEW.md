# Task 5 — trusted networks and finite-key provisioning cost

Research question: how do the finite-block link models translate into trusted
network resources and relative provisioning costs when the same nominal service
target is purchased? Units: (1) an independently served original-node pair for
network verification; (2) a topology provisioning scenario imposing the same
nominal target on every retained physical edge for cost. These are different
service abstractions; neither means simultaneous all-pairs traffic.

## Assumptions and provenance

The original MSc thesis (see its [source record](network_cost_sources.json)), Equation 14 and Sections 3.8/4.5,
provides the per-edge hardware/site model. Its cost discussion was reread rather
than its simulations rerun. The [source register](network_cost_sources.json)
records its PDF fingerprint and the consulted literature. Karavias et al.,
[ONDM 2025](https://opendl.ifip-tc6.org/db/conf/ondm2025/ondm2025/1571117952.pdf),
Sections II.A–C, provides methodological precedent for comparing component cost
at declared equal targets and relative prices. Their PM/entanglement switching
and trust model differs; none of their numerical costs or conclusions is imported
as a BB84/GG02 result.

The [Task 2](TASK2_VALIDATION.md) conditional security/formula validation and
[Task 3](PARAMETER_REVIEW.md) physical provenance remain applicable. BB84 retains
its ideal phase-randomised source/basis-independent detector assumptions; GG02
retains calibrated trusted heterodyne reception and its documented collective
Gaussian scope. Reconciliation, noise, detector and source assumptions are not
retuned. A common numerical failure ceiling does not make the two security/trust
models identical. All rates are success-weighted nominal planning predictions. Actual
acceptance/decoding yield, authentication consumption, finite processing capacity,
latency and operational service guarantees remain outside this model.

Original and inserted sites are trusted. Additional trust assumptions cannot be
replaced by monetary site prices. Every physical-hop transmitter/receiver pair
processes its own finite block. Parallel systems use separate independent fibre
channels, as in the thesis's accounting; linear capacity addition is an ideal
resource assumption, not a measured multiplexing experiment.

| Setting | Value and unit | Provenance / fairness rationale |
|---|---|---|
| Physical parameters and protocol domains | Unchanged [baseline](workflow_config.json) | Task 3 sources; Task 4 fixed-domain accuracy |
| Clocks | Matched 1 GHz/1 GHz; asymmetric 1 GHz/100 MHz (BB84/GG02) | Existing engineering scenarios, not jointly demonstrated devices |
| Acquisition | 10 s per system, N = clock × 10 s | Equal acquisition duration; not billing period or latency |
| Per-system availability | 256 bit/s | Thesis convention; distinct from requested capacity and security |
| Per-edge nominal targets | 13 log-spaced points, 1e4–1e8 bit/s | Same target grid as pending PR 7; service choices, not measured traffic |
| CV system price | 1 normalised unit per Tx/Rx pair | Reference unit, not a currency quote |
| BB84/CV system price | 0.1, 1, 10; continuous break-even bracket 1e-4–1e4 | Scenario sensitivity, not an inferred price distribution |
| Inserted site price | 0, 1, 2, 5, 10, 20 CV-system units | Thesis/pending cost grid; common accounting scope for both protocols |
| Parallel-channel availability | Uncapped and at most eight per hop | Explicit resource stress scenario; eight is not a claimed physical standard |
| Network model-failure target | 1e-8 per 10 s network batch, excluding authentication | Same stated network target as before |
| Predeclared physical-block reserve | 10,000,000 active system blocks per network batch | Common conservative engineering reserve; all reported bills must fit |
| Per-system block target | 1e-15 = 1e-8 / 1e7 | Counts every parallel system; differs explicitly from Task 4's nonparallel allocation |
| Design-distance domain | 0–200 km per hop | Covers positive cost-study ranges; actual shorter distances are evaluated, not clamped |
| Setting-policy spacing | 1 km and nested 0.5 km | Same accuracy study for both protocols; capacities themselves are never interpolated |

Prices are scenario-relative: a 1 GHz CV system may cost differently from a
100 MHz system. Holding a price ratio fixed across clock scenarios is a sensitivity
control, not a claim of a price-neutral hardware upgrade. The common site term
prices secured housing; protocol-specific device/cooling hardware belongs in its
system coefficient. Shared cooling economies and other nonlinear costs are absent.

The reserve is a declared upper limit, not an estimate of deployed hardware.
Every published price point and break-even bill checks total systems × 1e-15
against 1e-8; no selected design outside the reserve is assigned a valid result.
This bound applies to one network and one batch, not its lifetime, the union of
all 105 alternative networks, or compromised trusted sites. Site counts alone
cannot account for parallel finite blocks. Task 4's network audit keeps its
original per-block target; the cost study uses the separately declared reserve.

Installed fibre is free in the objective, but the required parallel fibre-km
inventory is reported. Original trusted buildings are common installed assets,
excluded from incremental prices and retained in the topology inventory.
Insertion loss, site sharing across different edges, geography/land availability,
subsea relay feasibility, fibre lease, energy and lifetime OPEX are not modelled.
Free mid-span siting can be unrealistic for long/global networks; this is a
conditional resource comparison, not a procurement or buildability claim.

## Network/input verification

The official [TopologyBench catalog](https://topologybench.github.io/) identifies
105 real core optical topologies. The restored real-topology archive matches its
recorded MD5 and every input workbook matches its earlier SHA-256. The existing
loader is reused; original files and geometry are unchanged. Independent workbook
inspection checks sheet selection, node-ID uniqueness/order, complete endpoints,
provided lengths, dropped rows, connected components, isolates and pair counts.
No geographic fallback or unexplained row loss is accepted.

All 105 retained graphs are connected. Oxford's one zero-length self-loop remains
the only removed row. Seven parallel rows occur across six workbooks; five are
exact repeated undirected endpoint/length triples, while two have different
lengths. The baseline keeps every nonzero row. Network widest paths choose the
best route, rather than summing capacities of parallel rows. Cost imposes a
separate target and bill on every retained row. A separate sensitivity collapses
only exact duplicates and keeps different-length alternatives; it does not assert
that the duplicates are erroneous or overwrite the source data.

An independent maximum-spanning-forest implementation reproduces all 840 refined
Task 4 topology cases. It checks mean pair rates including zeros, pair/edge
coverage, integer systems/sites and model-failure sums. Denominators use the
original nodes' unordered pairs, n(n−1)/2; inserted sites are not new users.
Controlled tests additionally cover isolated nodes, parallel edges, equal-floor
edges and widest-path bottlenecks. Bridge counts refer only to the simple graph
projection and are not a simulated failure-robustness or security result.

## Provisioning and numerical method

For an original edge of length L, n equal hops and m parallel pairs per hop use
n m systems, n−1 added sites and m L quantum-fibre-km. Its cost is
`system_price * n*m + site_price * (n-1)`. A site houses the parallel hardware;
it is charged once, not once per channel. All endpoint Tx/Rx hardware is already
included in systems. For each candidate n, direct model capacity r(L/n) gives
`m = ceil(target/r)`, with an explicit product check preventing an integer-boundary
shortfall. Each system must also clear the 256 bit/s availability convention.

The [bounded-search implementation](optimisation.py) supplies refined design
candidates on a 0.5 km distance grid at the new block budget. The 1 km control
policy uses every second anchor. Only normalised protocol settings interpolate
between anchors (logarithmic modulation); each actual candidate distance then
calls the finite-block model directly. Thus each rate corresponds to an explicit
implementable nominal design, not an interpolated capacity. This is a declared
control policy, not a claim of a global continuous protocol optimum. A separate
72-case, outcome-independent distance-rank diagnostic compares selected policy
rates with full bounded optimisation.

For a feasible incumbent using S systems and n0 ≤ S hops, any n > S uses at
least n systems and n−1 sites, so is dominated for every positive system price
and nonnegative site price. The search therefore evaluates **every** admissible
integer hop count through a proven finite bound. Seeds at the configured spans
only establish this bound; they do not restrict the final hop counts. The
incumbent meets the largest target and the stricter channel cap, so the bound
also covers all smaller targets and the uncapped case. This bound applies to the
stated hardware/site objective, not an extension that prices fibre or other terms.
No rate-monotonicity
assumption is required. Dominated system/site choices are removed before price
sweeps; positive-price costs remain exact for this policy and placement class.

Per-edge demands make the topology objective separable. Break-even R solves
`C_BB84(R) = C_GG02`, with CV system price one; R above the crossing favours GG02.
The cost is a continuous increasing lower envelope of affine functions of R.
Bisection records both endpoints (relative width ≤1e-5). At zero site price,
its bracket must enclose the analytic CV/BB84 system-count ratio. Equal-price
winners are classified from actual costs, not rounded crossing values. Declared
decimal prices preserve exact ties and the lowest-hop tie rule.

The two policy spacings are compared over every topology, clock, demand, site
price and channel cap. The predeclared quantitative diagnostic threshold is 1%
for break-even movement; any crossing/winner changes and numerical ambiguity are
retained rather than described as universally converged. Price weights are not
tuned to favour either protocol. Results have no Monte Carlo confidence intervals;
topology quantiles describe this collection, not an independent random sample.

## Results

The calculation covers **65,520 cost cases** and **196,560 relative-price cases**
across all 105 topologies, two clocks, two control resolutions, 13 service targets,
six site prices and two channel-availability scenarios. The full calculation
includes 1,203 bounded-search anchors and **2,267,274 direct candidate capacity
evaluations**, excluding seed/anchor model calls. No final capacity is interpolated.
All published bills meet their nominal target, channel restriction and reserved
model-failure budget. The largest reported union is **1.45912e-10**, below 1e-8;
reserve utilisation is therefore at most 1.46%. The reserve was not loosened
post hoc to favour either protocol.

The [primary cost cube](network_cost_results/primary_costs.csv) retains all
16,380 fine-policy, uncapped scenarios. The
[eight-channel changed-row overlay](network_cost_results/eight_channel_changes.csv)
reconstructs the corresponding complete limited-channel cube: replace primary
rows with matching topology/clock/demand-ID/site-price keys where an overlay row
exists; all other retained values are identical. Reconstruction is verified.
[Scenario summaries](network_cost_results/scenario_summary.csv) and
[price summaries](network_cost_results/price_summary.csv) include every group;
full raw tables/frontiers remain reproducible outside Git. About 4.5 MB of compact
evidence is retained, rather than millions of raw candidate rows.

At **equal system prices**, using the 0.5 km policy and uncapped parallel systems:

| Clock scenario | Nominal target per edge | Site price | BB84 / GG02 wins (of 105) | Median break-even R* |
|---|---:|---:|---:|---:|
| Matched | 10 kbit/s | 0 | 105 / 0 | 2.125 |
| Asymmetric | 10 kbit/s | 0 | 105 / 0 | 2.833 |
| Matched | 10 kbit/s | 20 | 105 / 0 | 24.625 |
| Asymmetric | 10 kbit/s | 20 | 105 / 0 | 39.517 |
| Matched | 100 Mbit/s | 0 | 0 / 105 | 0.353 |
| Asymmetric | 100 Mbit/s | 0 | 105 / 0 | 2.930 |
| Matched | 100 Mbit/s | 20 | 0 / 105 | 0.704 |
| Asymmetric | 100 Mbit/s | 20 | 105 / 0 | 5.348 |

These endpoints were part of the declared grid; they are not a selection of
favourable individual topologies. The
[vector figure](network_cost_results/cost_tradeoffs.svg) shows medians and
25th–75th percentile bands across the 105 topologies, with the channel cap as a
separate curve. Bands describe this dataset, not statistical confidence. Actual
system prices need not equal one another; R above R* favours GG02 and below it
favours BB84 under the same site-price scenario. No market-price inference follows.

**Numerical adequacy.** At equal hardware prices, the largest 1→0.5 km policy
change is **0% in BB84 cost**,
**0.3165% in GG02 cost**, and **0.5681% in break-even ratio**, below the predeclared
1% diagnostic tolerance. No equal-price winner changes across those policies.
Across all 98,280 paired price cases at R=0.1,1,10, the largest cost changes are
0.0306% BB84 and 0.3165% GG02, with no winner changes. This does not guarantee
stability at arbitrary prices lying between the slightly moved crossovers.
The largest crossing movement occurs for GTSCZECHREPUBLIC, matched clocks,
10 Mbit/s and site price 10. It is a maximum over the executed cases, not a
representative-sample estimate. The 72 high-demand, unit-site, distance-rank
checks find a largest policy-rate deficit of 1.03e-7 relative to the bounded
search. This diagnostic does not establish global optimality at every distance.

There are **106 near-parity/tied fine-policy comparisons** inside a 1% cost
margin: 54 uncapped and 52 eight-channel cases. They are listed in
[the close-case table](network_cost_results/close_or_policy_sensitive_cases.csv),
not asserted as strong winners. All break-even values are bracketed and every
zero-site bracket encloses the analytic system-count ratio. Decimal price ties
preserve the lowest-hop resource rule; rounded break-even midpoints do not set
winner labels.

**Resource sensitivity.** At equal prices the uncapped designs use up to 32 BB84
and 36 GG02 parallel systems per hop. The common eight-channel limit changes
**eight** of the 16,380 equal-price comparisons: seven BB84 leads become GG02 leads
and one becomes an exact tie. These occur under matched clocks at approximately
21.54 or 46.42 Mbit/s and site price 10 or 20. It also moves price crossovers in
other scenarios; the eight flips must not be generalised to every price ratio.
Thus free/unlimited fibre availability is consequential, even though it is a
shared assumption. Report fibre-km and added sites with hardware counts, rather
than calling a higher-rate relayed network economically superior by itself.

**Input interpretation.** Collapsing the five exact repeated rows across five
affected workbooks changes costs but gives **zero** tested equal-price winner
changes. The largest bill reductions are 6.81% BB84 and 6.05% GG02. Different-length
parallel routes remain present in both interpretations. The full
[sensitivity table](network_cost_results/duplicate_row_sensitivity.csv) preserves
these null ranking findings and nonzero quantitative changes. The authoritative
[workbook inventory](network_cost_results/topology_inventory.csv) records every
exception; original input files are untouched. The duplicate-row winner check is
at equal system prices and is not a claim of invariance at arbitrary prices.

**What this resolves and excludes.** The pending asymptotic cost-resolution PR #9
found no tested equal-price winner flips but up to 19.794% break-even movement;
its quantitative tail remains unvalidated. Those exact asymptotic price thresholds
are excluded as paper evidence. This increment uses direct finite-block capacities
and verifies its own accuracy; it does not repair, merge or validate that separate
branch, or transfer its results to finite keys. Differences from thesis/asymptotic
costs cannot be attributed solely to finite-size penalties without a controlled
comparison of protocol parameterisations, acquisition and security budgets.

Task 5 is complete for the declared nominal per-edge, hardware/site scope.
This supports conditional tradeoff claims and reproducible resource bills, not
universal protocol preference, assured operational throughput, buildability or
lifetime cost. Tasks 6–8 remain open; the next increment is final reproducible
experiments with frozen configurations and compatible references.

## Reproduction and attempted commands

Use the [pinned workflow dependencies](requirements-workflow.txt) and fresh output
paths. From the finite-key worktree:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 \
  python research/finite-key/run_network_cost.py DATA_DIRECTORY TASK4_RAW_OUTPUT FRESH_RAW_OUTPUT --workers 2
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 \
  python research/finite-key/analyse_network_cost.py FRESH_RAW_OUTPUT DATA_DIRECTORY FRESH_ANALYSIS_OUTPUT
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 \
  python -m unittest discover -s research/finite-key -p 'test_*.py' -v
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 \
  python research/finite-key/package_network_cost.py FRESH_RAW_OUTPUT FRESH_ANALYSIS_OUTPUT FRESH_COMPACT_OUTPUT
ruff check research/finite-key/*.py
git diff --check
```

Local commands use `/tmp/qkd-resume-venv/bin/python`, recovered inputs at
`/tmp/qkd-task5-topologies`, prior raw evidence `/tmp/qkd-task4-final`, fresh
raw output `/tmp/qkd-task5-final` and fresh analysis output
`/tmp/qkd-task5-analysis-final`. The initial analysis is preserved at
`/tmp/qkd-task5-analysis`. Manifests record exact arguments, source/input/output
fingerprints, versions, worker/thread settings, block budgets and actual times.
Original input archives and large candidate frontiers are not committed.

Execution initially failed because the saved virtual environment lacked its
`pyvenv.cfg`; several package files were also missing. A fresh `python -m venv
/tmp/qkd-task5-venv` attempt failed in `ensurepip`. Restoring the missing descriptor
identified the installed Python 3.12.12 interpreter but imports still failed.
`uv pip install --python /tmp/qkd-resume-venv/bin/python --reinstall -r
research/finite-key/requirements-workflow.txt` restored the pinned packages.
It warned about missing previous RECORD files; subsequent import/version checks
and all existing tests passed. This is repaired-environment execution, not Task
6's clean-environment reproduction.

The old temporary topology folder was empty, so its inventory correctly failed.
The official Zenodo web-page tool also failed; the official record API and archive
download succeeded. Archive and all 105 workbook hashes were verified before use.
A preliminary read-only workbook probe hit an empty-row IndexError; the persistent
audit explicitly handles blank rows and validates actual records. Initial lint
findings were fixed. These failures are not reported as successful commands.

The rate/frontier generator's recorded time was 636.9 s (two workers). The
first complete cost analysis took 205.0 s and the final rerun 141.6 s. These timers start after imports and
exclude environment recovery, downloads, tests and review; they are not total
turn duration or a controlled speedup benchmark. The figure initially inherited
large fonts from legacy plotting globals; it was isolated in a local plotting
context and inspected via a PNG rendered by the same plotting function. Direct
SVG preview was unsupported. A complete final analysis rerun verifies that this
presentation correction leaves all six numerical CSV tables and the summary
byte-identical. All **59 tests** pass. The final source/output verifier passes;
its [receipt](network_cost_results/verification.json) records complete coverage,
constraints and retained-file hashes. The retained SVG is structurally identical to the inspected preview's
vector output after trailing-whitespace normalisation. Persistent Memory is unavailable; repository continuity notes are
the durable record.

The [packaging/verifier](package_network_cost.py) checks source/input/output
hashes, complete case coverage, bill arithmetic, nominal capacities, resource and
budget limits, analytic zero-site crossings and exact channel-overlay rebuilding.
The new tests compare pruned choices with exhaustive enumeration, including
nonmonotone rates; check parallel-count boundaries, fibre/site/security accounting,
exact decimal price ties and independent path handling. Legacy cost/network
comments that incorrectly described a 1 kbit/s default or guaranteed interpolation
accuracy are corrected; their executable ASTs and the actual 256 bit/s default
are unchanged. Neither historical simulations nor protocol models are rewritten.
The staged whitespace check flagged Matplotlib's trailing SVG spaces; packaging
removes only trailing line whitespace and verifies that parsed SVG structure/data
are unchanged. Raw and normalised SVG fingerprints are distinguished in the receipts.

Review service units, all parallel blocks in the budget, row interpretation,
unchanged physics, explicit control-policy accuracy, integer search bound,
resource ties, zero-site analytic crossings and conditional cost conclusions.
