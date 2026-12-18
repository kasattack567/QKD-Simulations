# Paper evidence map

| Statement | Evidence | Classification |
|---|---|---|
| Installed QOSST lacks finite-key calculators | Module inventory and official calculator documentation linked in finite-key README | Established version-specific capability |
| TNO's finite-key implementation needs audit before comparison | probe_results.json, source constants and cited paper | Engineering finding; positive return is not proof of security |
| Trusted-heterodyne finite-key extension is feasible | Pirandola 2021 candidate construction and implementation plan | Research proposal, not validated implementation |
| Finite blocks change topology rankings or protocol advantage | None yet | Hypothesis; no paper claim permitted |

Use the asymptotic evidence from PR #7 separately. No finite-key numbers from the
diagnostic probe may be presented as secure-key rates or protocol-ranking evidence.

Reference follow-up: [budget/sampling audit](finite-key/REFERENCE.md) validates
arithmetic on controlled cases and rejects invalid allocations. This is an
engineering finding, not secure-rate evidence. The sample-population mapping and
finite-decoy LP remain unresolved; no finite-key comparison claim is supported.

[Finite-LP audit](finite-key/LP_AUDIT.md): confirmed objective, tail, interval and
count-unit discrepancies in pinned TNO 2.0.4. Engineering evidence only; no
protocol-effect or corrected-rate claim. Sampling proof mapping still unresolved.

[Corrected count bounds](finite-key/COUNT_BOUNDS.md) enclose all 18 known synthetic
counts and tighten with block size in the tested fixed-cutoff scenarios. This is
validated engineering evidence, not protocol advantage or full security evidence.
Floating-point coefficient uncertainty and phase-error mapping remain open.
