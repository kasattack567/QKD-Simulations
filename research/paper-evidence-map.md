# Candidate paper claims and evidence

| Candidate statement | Classification | Evidence / restriction |
|---|---|---|
| Uncertainty runs must bind seed, complete LHS size and operating floor to saved samples | Established engineering finding | [Reproduction and regression tests](uncertainty-resume/README.md); baseline accepted an incompatible continuation |
| Provenance checks preserve existing calculated link results | Bounded regression claim | Paired baseline/full/resumed experiment; applies only to tested configurations and CSV precision |
| The topology extension stores results for 105 networks | Branch coverage observation | [PR #3](https://github.com/kasattack567/QKD-Simulations/pull/3), 420 rows / 105 distinct files inspected; not merged, not a validation of inputs |
| Either protocol is superior in deployment or cost | Unsupported by this increment | No deployment, service, finite-key, cost or trust-sensitivity experiment here |
| Thesis and extension relay ratios differ because of the usability floor alone | Hypothesis | Requires matched-engine six-topology reruns; existing PR table is insufficient |
| A prefix of the fixed LHS supports the existing uncertainty intervals | Unresolved statistical question | [SciPy LHS definition](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.qmc.LatinHypercube.html); do not infer convergence from this two-row test |

Protocol model references consulted are linked in the experiment's assumptions.
Hardware parameter citations remain inherited, not independently verified here.
External Memory is unavailable; this file is the durable repository fallback.

User correction: thesis/paper comparisons use 256 bit/s only. Historical
1,000 bit/s cases are excluded; no further runs at that floor are authorised.
