# Paper evidence map

| Candidate statement | Classification | Specific support / limit |
|---|---|---|
| Original six-topology results reproduce in a pinned environment at 256 bit/s | Validated reproduction | [60 matching cells](comparison.csv), [raw direct CSV](topo_direct_summary.csv), [relay stdout](relay.stdout.txt), [source/environment](metadata.json) |
| The model needs 143 added DV relays and 727 added CV relays across these six backbones | Validated under the recorded assumptions | Table 3 comparison; fully trusted equal-hop relays, matched 1 GHz clocks, original receivers and optimiser |
| Those totals imply a monetary cost ratio, deployment superiority or simultaneous network throughput ratio | Unsupported | Site/equipment prices, finite-key behaviour, device constraints and competing traffic are not evaluated |
| The 105-topology extension reproduces the thesis | Not established | Existing runner must first match the six-topology acceptance baseline at 256 bit/s |
| Alternative usability floors belong in the thesis comparison | Rejected scope | User explicitly requires 256 bit/s only; prior off-scope cases are excluded |

This is reproducibility evidence, not a new security proof or independent validation
of physical parameter citations. Model sources consulted are linked in [the record](README.md).
