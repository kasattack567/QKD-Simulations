# Publication scope and comparison rules

Status: Task 1 complete — study design, not validation of results.
Baseline reviewed: `finite-key` commit `2ff1bc6`; draft PR #8.
The user requested one of the eight publication tasks at a time. This document
sets the working scope for the remaining tasks; it does not mark them complete.

## Standard of fairness

The objective is the best defensible comparison of different technologies, with
explicit justification of hardware, assumptions and operating conditions. Equal
technology maturity or identical physical parameters are not prerequisites.
Match quantities that represent the same resource or condition; explain the
others. An unavoidable technological difference is a limitation to interpret,
not automatically a defect to fix. Implementation errors, inconsistent accounting
and unsupported claims still require correction.

## Research questions and comparison units

| Question | Unit | Evidence required before answering |
|---|---|---|
| RQ1: How do block length and operating conditions affect BB84 and GG02 key generation? | One link and one acquisition block | Validated block calculations; equal-state and equal-time scenarios; appropriate asymptotic references |
| RQ2: How do those link predictions translate into coverage, independently served pair rates and trusted infrastructure across all 105 topologies? | Topology, with a trusted chain/path serving one pair | Consistent input graphs, path rules, relay accounting and security/trust assumptions |
| RQ3: How do deployment clocks, required rate and relative infrastructure prices affect the cost tradeoff? | A topology provisioning scenario at a declared service target | Explicit demand, service abstraction, bill of resources, price assumptions and sensitivity |

These questions concern modelled configurations, not a universal ordering of
protocols. Monetary results describe scenarios rather than market quotations
unless prices are independently sourced and dated.

## Main-paper and supplementary scenarios

The intended deliverable is a roughly 7–8-page article plus reproducibility and
supplementary material. All 105 topologies remain in scope; aggregate figures
represent the whole collection and per-topology tables remain available.

| Scenario | Fixed comparison rule | Main paper | Supplementary evidence / current status |
|---|---|---|---|
| Finite block, equal emitted optical states | Same N and link distance; protocol-specific justified receivers and settings | Rate-versus-distance curves showing block-size effects | Existing N = 1e8, 1e10, 1e12 grid; full diagnostic tables; validation pending |
| Finite block, matched clock | Both protocols 1 GHz, 10 s acquisition, hence N = 1e10 | Controlled reference separating clock choice from modelled protocol behaviour | Idealised rate-normalisation scenario, not a claim that both selected devices operate at 1 GHz |
| Finite block, deployment clocks | BB84 1 GHz, GG02 100 MHz, 10 s acquisition | Primary deployment scenario, subject to source justification in Task 3 | N = 1e10 and 1e9 respectively; acquisition duration is not measured service latency |
| Direct networks | Original links and all 105 graphs, same availability rule | Coverage and pair-rate distributions | All per-topology results; zero/disconnected pairs retained |
| Trusted-relay networks | Same declared relay-placement rule applied to each protocol's rate curve | Rate and coverage together with hop systems and trusted-site counts | More infrastructure is explicitly charged; current equal-edge subdivision is an abstraction, not globally optimal siting |
| Asymptotic comparison | Same physical assumptions and compatible protocol parameterisation for the stated contrast | A compact reference alongside finite-block results | Full curves and matched-assumption controls; existing thesis and pending asymptotic research remain separately identified |
| Cost comparison | Same service target, topology and accounting boundary in each paired scenario | One compact cost/relative-price tradeoff figure covering all 105 topologies | Full demand/price sweeps and sensitivity; Task 5 now supplies conditional finite-key cost evidence |
| Model and parameter sensitivity | Declare ranges before interpreting winners | Only changes that materially affect conclusions | Full grids, confidence/seed records where stochastic, benchmarks and failure cases |

Baseline scenario values above reflect the existing configuration, not newly
validated hardware claims. Task 3 may change them for evidence-based reasons,
with the rationale and affected results recorded. Select any illustrative
individual topology by an outcome-independent rule (for example size/length
strata); keep the aggregate comparison on all 105.

Cost demand and price ranges must be specified in a separate configuration and
justified during Task 5 before drawing cost conclusions. They are not inferred
from the availability floor. This is a remaining experiment-design parameter,
not permission to choose scenarios after observing which protocol wins.

## Definitions and accounting boundaries

| Quantity | Definition / reporting rule |
|---|---|
| Conditional key length | Integer extractable bits in a successfully processed modelled block; report the relevant assumptions |
| Expected model rate | Success-weighted bits divided by emitted optical states; mean-count predictions are not measured transcript averages |
| Acquisition-normalised rate | Expected bits divided by acquisition seconds; excludes processing/classical delays unless explicitly modelled |
| Link availability | Expected rate at least **256 bit/s**, the existing operational criterion; report underlying rates and zero-key cases separately |
| Reach | Distance satisfying the declared rate criterion, block, clock and security model; not a protocol constant |
| Pair rate | Maximum path bottleneck under the existing independently served pair / steady-state buffering abstraction |
| Pair coverage | Fraction of unordered distinct original-node pairs satisfying availability; original endpoints define the denominator after relay insertion |
| Mean pair rate | Mean over every unordered original-node pair, including zeros; not simultaneous aggregate network throughput |
| Physical hop systems | Physical QKD hop links required by the scenario; translate into an explicit equipment bill before pricing |
| Trusted sites | Additional relay locations counted separately from hop systems and existing trusted nodes; not interchangeable with device count |
| Cost | Sum of declared unit costs times consistently counted resources for the same service target; state CAPEX/OPEX and infrastructure inclusions/exclusions |
| Robustness | Sensitivity to named model, physical or price assumptions; no claim about unmodelled faults or adversarial behaviour |

The 256 bit/s floor is neither a default demand for every cost scenario nor a
claim that an application receives that rate continuously. Network failure
accounting covers a declared collection of link blocks and trust model; it does
not imply an unlimited-lifetime security guarantee.

## Rules governing interpretation

1. Separate shared physical conditions, protocol-specific hardware, implementation
   settings and optimisation variables in the parameter record. Do not force
   detector efficiency, reconciliation or noise quantities to have equal numbers.
2. State attack scope, source/receiver trust, calibration, finite/asymptotic regime
   and authentication treatment beside the relevant result. A shared epsilon
   label alone does not make security claims equivalent. Existing exclusions
   bound the claim and must not be described as implemented protections.
3. Call a contrast a finite-block penalty only when the underlying protocol and
   accounting are compatible. An infinite-decoy asymptotic BB84 curve versus a
   three-intensity finite curve also changes decoy assumptions; fixed sampling
   and decoding-success losses do not disappear merely because N grows.
4. Use separate controlled and deployment comparisons. Clock-normalised plots
   cannot establish matched hardware maturity; deployment plots include the
   consequences of the chosen clocks and receivers.
5. Distinguish resolution refinement at fixed bounds from expanding admissible
   parameter ranges. Different optimisation variables and evaluation counts are
   acceptable; demonstrate adequate accuracy for each protocol's claimed result.
6. Report resource counts beside relay rates. Higher rates with more trusted
   systems are not evidence of equal-cost superiority. Define independently
   served pair demand separately from simultaneous traffic demand.
7. Show zero, null and ambiguous outcomes. Quantify stochastic variation when
   simulated; deterministic topology collections do not automatically constitute
   independent statistical samples of all real networks.
8. Tie claims to validated tables, configurations and consulted sources. A mismatch
   with a benchmark requires an explanation or a restricted claim, not parameter
   adjustment solely to make curves agree. Preserve historical thesis evidence.

## Exclusions from this paper's completion requirement

The paper does not require a new security theorem, device certification, identical
technology maturity, a proof of global design optimality, or distributed HPC if
local execution is practical. It also does not claim simultaneous multicommodity
traffic, first-key latency, geographic relay siting feasibility, or measured
operating costs without corresponding models/data. New implementations of these
features would be separate scope, not prerequisites silently added during review.

The finite-key cost comparison and justified security/formula mapping are within
scope and are now documented in Tasks 5 and 2 respectively. Final reproduction,
manuscript interpretation and review remain in Tasks 6–8. Exclusions do not excuse an incorrect result or
an unstated assumption that materially changes a headline conclusion.

## Paper structure and completion evidence

Allocate roughly one page to motivation/questions, two to models and justified
assumptions, three to link/network/cost results, and one to sensitivities,
limitations and conclusions; adapt the balance to the journal template and
reference space. Prefer a parameter/assumption table and approximately four
composite figures over separate plots for 105 networks. Place full configurations,
per-topology tables and detailed numerical audits in supplementary material.

Task 1 is finished when its five design decisions are recorded:

- [x] Research questions and comparison units.
- [x] Main-paper versus supplementary scenarios, including all 105 topologies.
- [x] Equal-state, matched-clock and deployment-clock meanings.
- [x] 256 bit/s availability rule separated from service demand.
- [x] Metrics and explicit boundaries on throughput, latency, resources and cost.

These are design decisions, not newly executed experiments. The remaining task
statuses and completion conditions are in [publication-checklist.md](publication-checklist.md).

Task 6 evidence boundary: the final finite-key experiments are now
[frozen and reproduced](finite-key/REPRODUCIBILITY.md). The intended paired
asymptotic comparison above has not been established under compatible controls.
It must not support a causal finite-size claim in the manuscript. Historical
thesis/pending-branch results can supply explicitly qualified context; the
validated within-model block-length, clock, topology and cost comparisons remain
the quantitative evidence. This records a limitation, not a new asymptotic model.
