# Paper evidence map

| Candidate statement | Evidence | Classification / limit |
|---|---|---|
| Original thesis compares six native-scale topologies, trusted-node budgets and normalised capital costs | Full MSc thesis, especially §§3–6, original code and saved results | Established thesis scope; no claim of population representativeness |
| Existing extension covers 105 workbooks and 420 protocol/mode cases | PR #3 runner, inventory and saved results | Pending branch; historical floor differs; not accepted main evidence |
| Sparse solver overhead dominates DV runtime on this laptop | TATANID profile in this increment | Engineering observation, not a protocol disadvantage |
| Dense linear algebra can reduce execution time | [Performance record](network-throughput/results.md) | Dense default accepted by user; rate changes preclude exact-equivalence claim |
| Work can be partitioned across cluster tasks | Slurm launcher and local 105-input partition test | Engineering capability; no measured cluster/GPU speedup |
| Finite-key penalties, node loss, noise provenance and operating costs could affect protocol comparison | Thesis limitations and cited engine assumptions | Future work; direction/magnitude require matched modelling, not assertion |

Simulator wall time is not QKD throughput or latency. Pairwise widest-path rates
are not simultaneous network-service throughput. No new protocol winner or cost
claim is inferred from this engineering increment.
