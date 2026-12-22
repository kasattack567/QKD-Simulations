# Expected-data finite-key results — 18 December 2026

Cost follow-up: [Task 5](NETWORK_COST_REVIEW.md) now supplies direct-capacity
provisioning with an explicit parallel-block budget. Use that study for cost;
Task 4 remains the fixed-domain link/network numerical reference.

Latest numerical assessment: [Task 4 review](OPTIMISATION_REVIEW.md). It separates
fixed-domain resolution from wider ranges and provides refined all-105 results.
Use its `tight` selections for subsequent paper/cost work. The coarse-grid
workflow/results below are preserved historical snapshots; one asymmetric-relay
protocol winner changes after refinement and a matched-direct case is close.

Read [model assumptions and reproducibility](WORKFLOW.md) before interpreting
these predictions. [Machine-readable summary](workflow_results/summary.json),
[all 840 network cases](workflow_results/networks.csv),
[54 link cases](workflow_results/links.csv) and
[36 sensitivity cases](workflow_results/sensitivity.csv) are available.
These are numerical model results under recorded grids, not certified secure
rates or globally optimised protocol rankings.

## Reach, trust and resources

With 10-second blocks, the common topology failure-budget allocation and the
256 bit/s operational floor:

| Scenario | BB84 reach (km) | GG02 reach (km) |
|---|---:|---:|
| Matched 1 GHz clocks | 174.852 | 70.791 |
| Deployed 1 GHz / 100 MHz | 174.852 | 52.628 |

The full [curve figure](workflow_results/finite_key_rates.svg) distinguishes
per-optical-state link results from acquisition-normalised network curves. Their
failure targets differ; do not overlay them as the same security configuration.

| Clock / mode | BB84 higher mean pair rate | GG02 higher | Equal |
|---|---:|---:|---:|
| Matched / direct | 43 | 37 | 25 |
| Deployed / direct | 80 | 0 | 25 |
| Matched / inserted relays | 0 | 105 | 0 |
| Deployed / inserted relays | 20 | 85 | 0 |

All 25 direct ties are zero-rate networks. Relay cases provide complete pair
coverage for all 105 loaded graphs. **The relayed comparisons use different
resources:** median physical systems are 95 for BB84, 213 for matched-clock GG02
and 284 for deployed-clock GG02. More GG02 relay sites make shorter hops; these
rows cannot establish an equal-cost advantage. Direct-network median pair
coverage is 0.0303 for BB84 and zero for GG02 in both clock regimes. See
[network summary](workflow_results/network_summary.csv) and
[coverage distributions](workflow_results/network_coverage.svg). Medians are
computed independently across networks, not from one representative network.

The highest recorded conditional union bound is 9.683e-11, below the intentionally
loose 1e-8 topology/block-collection cap. It excludes authentication and relies on
the link model assumptions. It is not a security certificate or an annual budget.

## Sensitivity and negative results

The [nested/wider optimisation check](workflow_results/grid_sensitivity.csv)
raises positive BB84 rates by up to 20.94% and GG02 by up to 40.60% over the tested
24 cases. BB84 at N=1e8, 100 km changes from zero to positive. GG02's largest
change occurs at zero distance when modulation extends beyond the original
10-SNU cap. Therefore the operating-grid results are **not converged global
optima**, and topology ranking stability under refinement is unestablished.
These outcomes are retained rather than retuning one protocol's headline run.

The [known-count experiment](workflow_results/analytic_decoy.csv) encloses the
true vacuum/single-photon contributions in all 12 tested expected channels.
The [Gaussian regression experiment](workflow_results/regression_coverage.csv)
finds slope-bound failure 1.018% (95% CI 0.957–1.082%), variance-bound failure
0.977% (0.917–1.040%), and joint failure 1.982% (1.897–2.070%). Those are consistent
with respective 1%, 1%, 2% analytic bounds. Seed 20261218; 100,000 repetitions.
This is not validation of security-tail frequencies near 1e-14 by simulation.

The PE corner is the minimum on all 16 checked rectangles. QOSST agrees with the
independent covariance calculation at 36 noisy points; pure-loss agreement is
checked against an analytic formula at 12 points because QOSST itself raised a
math-domain error at that boundary. Thirty unit tests pass, including prior LP
and sampling audits. All 54 link rows rerun serially are byte-identical to the
two-process study; source and output hashes verify. Published full finite-key figure/table reproduction and
independent security-proof validation remain outstanding.

## Paper use

Supportable: conditional link/block curves; clock-dependent reach and coverage;
resource counts needed for these trusted-relay scenarios; optimisation sensitivity;
and numerical implementation findings. Unsupported: universal superiority,
equal-cost relay advantage, finite-versus-asymptotic topology-ranking changes
without a controlled paired comparison, or full composable certification.

Recommended next task: an independent proof/benchmark review of both complete
block constructions. Complete that and the optimisation convergence study before
promoting exploratory rankings to journal conclusions.
