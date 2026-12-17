# Cost resolution findings

Both finer grids completed **16,380 topology/scenario cases each**, covering all
105 topologies and both clock regimes. This is a sensitivity experiment, not a
replacement of the earlier results or a physical-model adjustment.

| Spacing versus 0.5 km | Resource-count changes at equal system prices | Winner/tie changes at equal prices | Maximum absolute relative break-even change | 95th percentile change |
|---|---:|---:|---:|---:|
| 0.25 km | 1,052 / 16,380 | 0 | 8.970% | 0.0945% |
| 0.125 km | 1,169 / 16,380 | 0 | 19.794% | 0.1840% |

The 0.25→0.125 comparison still has a maximum break-even change of 19.794%,
although its 95th percentile is zero. Most cases are insensitive, but the tail is
**not converged**. The zero winner changes apply only at equal system prices and
the executed demand/site/clock grid. At other system prices a moved break-even
can change the winner. No general ranking-stability or interpolation-error bound
is established.

The largest shift is GAMBIA, matched clocks, demand 10,000 bit/s per edge and site
price 20: break-even DV/CV system price changes from **7.38561 to 5.92370**.
The stored CV rate table's last positive distance increases from 94.0 to 94.25 to
94.375 km with refinement. This can remove a trusted site on an edge even though
parallel hardware increases. The effect is therefore amplified by site cost; it
is not a change in the protocol parameters or solver.

A concrete GAMBIA edge is 188.577379 km. Its coarse selected CV subdivision uses
three hops of 62.859126 km. The fine table permits two hops of 94.288689 km. At that
longer hop the fine interpolation reports about 7,187.7 bit/s, while the direct
engine gives 11,859.9 bit/s at matched clocks. Even the finest tested table can
substantially underestimate rates near the steep cutoff and buy excess hardware.
This example supports further boundary refinement, not a new universal CV cost
advantage.

## Direct-engine diagnostics and validation

- **1,800 common table points per comparison match exactly**, covering both
  protocols and clock-specific tables. This isolates the observed changes to grid
  support/interpolation/ceilings rather than changes in engine values at shared
  distances.
- **48 targeted changed edge/scenario cases**, evaluated for both coarse and fine
  provisioning, produced **96 direct-engine checks**. No selected provision missed
  its target beyond 1e-8 relative tolerance. The minimum fine-case capacity margin
  was +1.341%; this is not a global provisioning guarantee.
- Maximum selected fine-table rate discrepancy was **39.395%**, an underestimate
  near the cutoff. Coarse cases had tiny interpolation errors at their much shorter
  selected hops; this does not make coarse provisioning more accurate or optimal.
- The deterministic targeted sample contains **only CV**, **five distinct physical
  edge lengths** and **14 distinct protocol/clock/hop engine inputs**. It is neither
  independent sampling nor a DV accuracy check. No statistical CI is appropriate.
- Full case counts, unique scenario keys, all-105 coverage, interior break-even
  status and the zero-site analytic system-count ratio passed for all three grids.
  See [validation.json](results/validation.json) and
  [source_checks.json](results/source_checks.json).
- The imported PR #7 provisioning/adapter tests passed (seven tests); new scripts
  pass Ruff and compile. The failed first comparison and indexing correction are
  documented in [README.md](README.md).

The second invocation took **308.434 s**, including imported completed 0.25 km
outputs, all 0.125 km calculations and the direct-engine diagnostics. This excludes
the first 0.25 km run and is **not total experiment time or a speedup claim**.
Environment remains Python 3.12.12, NumPy 1.26.4, SciPy 1.17.1, QOSST 0.10.0,
TNO 2.0.4; numerical-library threads were set to one. No cluster/GPU execution.

## Interpretation and next step

Established within this model: equal-price winners/ties survive the two tested
refinements, while some numerical break-even claims do not. The main high-demand
clock-dependent comparison from PR #7 remains intact on the tested grids; exact
cost numbers near the CV cutoff need further work. More trusted sites versus more
parallel systems is a consequential discrete tradeoff, not merely smooth rate
error. Neither table refinement nor a finite-key extension should be used to tune
a preferred protocol outcome.

Recommended next **cost** increment: conservative adaptive refinement or direct
engine checks at candidate hops near the reach cutoff and integer capacity
boundaries, with paired validation and all-105 reruns. Do not silently replace
published/stored 0.5 km outputs with the finest grid or claim convergence.
The separate **finite-key** next step is the BB84 security-budget/phase-error audit
in [PR #8](https://github.com/kasattack567/QKD-Simulations/pull/8), before CV-layer
implementation and all-topology finite-key claims.

Reviewer checks: preserve the same floor/clocks/receiver assumptions; inspect
GAMBIA and the selected-hop concentration; do not generalise zero equal-price
flips to other price ratios; distinguish imported completed data from reruns; keep
pending PR dependencies explicit. The new work makes no finite-key, absolute-cost,
latency, traffic-contention or general-attack security claim.
