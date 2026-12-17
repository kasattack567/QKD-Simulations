# Research continuity — 17 December 2026

- Current branch: `research/thesis-topology-reproduction`, from main `940607f`.
- Result: original direct and relay scripts at 256 bit/s reproduce thesis Tables
  2–3: 60 metric comparisons pass at printed precision; relay counts match exactly.
  Totals: DV 143, CV 727. See [the experiment record](README.md).
- No simulation implementation changes or replacement runner. Both original entry
  points exited 0. No full uncertainty inference, cost or 105-topology run here.
- User instruction: **256 bit/s only**; do not run further 1,000 bit/s scenarios.
  The existing project code is the original thesis code and should be reused.
- PR #4 was corrected to withdraw the alternate-floor follow-up and restrict its
  future experiment configuration to 256. Historical outputs were preserved and
  explicitly excluded from thesis/paper evidence.
- PR #3 is still pending on `research/topology-performance-baseline`. Its stored
  105-topology coverage was checked previously, but its off-scope-floor results do
  not validate the thesis baseline. Neither pending PR is part of main.
- Memory tools are unavailable. These notes sit with the experiment to avoid
  duplicating the shared continuity files proposed in pending PR #4.
- [PR #5](https://github.com/kasattack567/QKD-Simulations/pull/5) is open for review,
  not merged. Evidence commit: `c96838c`. Implementation and workbooks remain
  byte-identical to main.

Next increment: validate the existing 105-topology runner's six-topology subset
against this baseline at 256 bit/s, then use that runner for the remaining networks.
Keep the workbook-integrity warnings and rounded-cache order effects visible.
