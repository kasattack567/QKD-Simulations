# Experiment index

| Record | Unit | Status |
|---|---|---|
| [Finite-key feasibility](finite-key/README.md) | Link block; installed-model audit | Historical nine diagnostic calls; not secure-rate evidence |
| [All-105 asymptotic comparison](https://github.com/kasattack567/QKD-Simulations/pull/7) | Topology | Pending separate PR; no finite-key evidence |
| [BB84 budget/sampling audit](finite-key/REFERENCE.md) | Abstract population | Seven tests; 188 exact cases; reference arithmetic |
| [Finite-decoy LP audit](finite-key/LP_AUDIT.md) | Count-estimation LP | Five discrepancies reproduced in pinned TNO |
| [Corrected count-bound solver](finite-key/COUNT_BOUNDS.md) | One-basis count block | 18 deterministic cases; rational dual bounds; not full key proof |
| [Finite-key workflow](finite-key/WORKFLOW.md) | Expected link block and trusted topology | Draft PR #8; 54 links, 840 topology cases, 36 sensitivities; 30 tests in the initial workflow |
| [Finite-key validation](finite-key/workflow_results/validation_manifest.json) | Numerical/statistical components | 12 decoy cases; 100,000 seeded Gaussian repeats; 16 PE rectangles; 24 grid checks show combined resolution/domain sensitivity |
| [Finite-key results](finite-key/RESULTS.md) | All 105 topologies | Historical grid snapshot; conditional predictions and unequal resources; later validation/numerics in Tasks 2–4 |
| [Task 2 block audit](finite-key/BLOCK_AUDIT.md) | Expected-data link block / published-figure benchmark | 37 tests; 54 unchanged link results; alphabet guard fixed; trusted benchmark mismatch unresolved in this historical audit; superseded by closure record |
| [Task 2 validation closure](finite-key/TASK2_VALIDATION.md) | Fixed BB84 design and trusted GG02 finite-rate functions | 43 tests; 27 mapped BB84 plans; 12 author-code cases; no nominal rate changes; older figure mismatch retained as limitation |
| [Task 3 parameter review](finite-key/PARAMETER_REVIEW.md) | Source provenance and controlled link scenarios | 14 source records; 43 parameter rows; 74 link cases; unchanged baseline; coupled dependencies and limitations documented |
| [Task 4 numerical review](finite-key/OPTIMISATION_REVIEW.md) | Link blocks and all 105 trusted topologies | 54 × seven link variants, 8,501 unique exact hops, 1,680 network rows; 51 tests; declared numerical tolerances pass; one original-grid winner flips, one comparison close; wider domains separate |
| [Task 5 network/cost review](finite-key/NETWORK_COST_REVIEW.md) | Trusted topology and nominal per-edge provisioning | 840 independent network checks; 65,520 cost / 196,560 price cases; direct capacities; 59 tests; parallel budgets, price/channel/input sensitivity; no market or global-optimum claim |
| [Task 6 final reproduction](finite-key/REPRODUCIBILITY.md) | Frozen link, topology and provisioning experiments | Fresh checkout/environment/inputs; 32 hash-locked dependencies; 49 exact output matches; all 105 topologies; 59 tests and seven guard checks; 24 min 9 s pipeline; same-platform conditional evidence |
| [Task 7 manuscript](paper/README.md) | Presentation and interpretation of frozen evidence | Eight-page main/four-page supplement; four vector figures; 42 traceable numeric facts; 21 claim records/19 sources; 15 assets repeat exactly; no new simulation or model changes |



Study-design record: [publication scope](publication-scope.md) completes Task 1
of the [eight-task tracker](publication-checklist.md). No new experiment or
validated scientific claim is attached to that documentation change.

Task 4's refined fixed-domain outputs are the link/network numerical reference;
Task 5 supplies the separately budgeted cost control policies. Earlier workflow snapshots remain historical evidence and are
not overwritten. See the retained hashes and complete run commands in the report.

Task 5 adds a separate conservative parallel-block budget and control-policy cost
experiment. Its finite-key price evidence does not validate the pending asymptotic
cost tail. Full commands, assumptions, compact reconstruction and raw-output
references are in the review and receipts.

Task 6 freezes scientific commit `0dc17fc` and reproduces the final Task 2–5
tables plus seeded component validation. [New receipts](finite-key/reproduction_results)
record actual commands, environment, zero/failure/tie cases and source/output
hashes; numerical cubes are not duplicated. It adds no new asymptotic model or
causal comparison with the thesis. Task 7 is next, not started automatically.

Task 7 is now complete. Its [validation](paper/validation.json) covers source/data
hashes, scenario counts, zero retention, repeated assets, citations and PDF
layout. The [claim ledger](paper/claim-ledger.csv) distinguishes conditional
findings, engineering observations, assumptions and excluded hypotheses. The
paper includes the final all-105 results without repeating the scientific run.
Task 8 remains the independent review/submission-metadata/archive step.
