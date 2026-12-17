# Paper evidence map

| Candidate statement | Evidence | Classification / limit |
|---|---|---|
| Original thesis compares six native-scale topologies, trusted-node budgets and normalised capital costs | Full MSc thesis, especially §§3–6, original code and saved results | Established thesis scope; no claim of population representativeness |
| Existing extension covers 105 workbooks and 420 protocol/mode cases | PR #3 runner, inventory and saved results | Pending branch; historical floor differs; not accepted main evidence |
| Sparse solver overhead dominates DV runtime on this laptop | TATANID profile in this increment | Engineering observation, not a protocol disadvantage |
| Dense linear algebra can reduce execution time | [Performance record](https://github.com/kasattack567/QKD-Simulations/blob/research/network-throughput/research/network-throughput/results.md) | Dense default accepted by user; rate changes preclude exact-equivalence claim |
| Work can be partitioned across cluster tasks | Slurm launcher and local 105-input partition test | Engineering capability; no measured cluster/GPU speedup |
| Finite-key penalties, node loss, noise provenance and operating costs could affect protocol comparison | Thesis limitations and cited engine assumptions | Future work; direction/magnitude require matched modelling, not assertion |

Simulator wall time is not QKD throughput or latency. Pairwise widest-path rates
are not simultaneous network-service throughput. No new protocol winner or cost
claim is inferred from this engineering increment.

## New evidence, pending all-topology PR

| Candidate statement | Evidence | Limit |
|---|---|---|
| All 105 have baseline/cost/legacy-uncertainty coverage | [Results](https://github.com/kasattack567/QKD-Simulations/blob/research/all-topology-comparison/research/all-topologies/results.md), inventory and validation JSON | Pending branch, not main |
| Cost ranking changes with clock and site assumptions | 100 Mbit/s rows in costs.csv and cost_spread.csv | Asymptotic normalised per-edge-demand scenario, not universal protocol ranking |
| Low-demand cost spread cannot be hidden by a median | 10 kbit/s site-price-20 rows in cost_spread.csv | Descriptive benchmark set, not population CI |
| Cached provisioning preserves original table-model outputs | 2,520 oracle cases in validation.json | No exact-engine interpolation guarantee |
| Saved uncertainty can be propagated to 105 without new engine runs | uncertainty.csv and sample/design checks | Matched clocks; no original execution manifest; ratios conditional on nonzero DV budget |

The preceding performance-only increment made no protocol/cost claim. This new
increment supplies the conditional model findings above, with caveats.

## Resolution sensitivity evidence

| Candidate statement | Evidence | Limit |
|---|---|---|
| Equal-price rankings/ties survive two refinements | cost-resolution/results/validation.json, 16,380 cases per grid | Executed grid and R=1 only |
| Some break-even values are not converged | Up to 19.794% change; GAMBIA changed-case record | No universal quantitative-cost claim |
| Changes arise from tabulation rather than shared engine values | 1,800 common points match exactly at each refinement | Does not prove off-grid accuracy |
| Near-cutoff interpolation can over-provision hardware | Targeted exact_hops.csv example | CV-only selection, five edge lengths; not an error-frequency estimate |
| Finite-key comparison is ready for scientific use | No evidence; PR #8 identifies prerequisites | Future work, not established |
