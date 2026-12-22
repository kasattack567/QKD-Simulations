# Task 3 — parameter provenance and defensible fairness

**Task 3 is complete.** Every leaf of the executed finite-key configuration has
been classified and justified. Source attribution and hardware-combination claims
are corrected, sensitivity ranges are explicit, and a bounded link study checks
consequential assumptions. The numerical baseline is unchanged. This establishes
a defensible **literature-anchored composite engineering scenario**, not identical
technology maturity or a single jointly demonstrated device pair.

Records: [43-row provenance table](parameter-provenance.csv), covering 39
configuration leaves and four derivation inputs;
[14-source register](parameter_sources.json), including PDF hashes/locators and
the original thesis; [sensitivity configuration](parameter_review_config.json);
[74 link cases](parameter_review_results/links.csv);
[summary](parameter_review_results/summary.json).

The original thesis was consulted at PDF pp. 18–20 and 49–51. Its source trail is
more precise than the previous repository parameter note. No thesis reproduction
project was opened and no historical result was replaced.

## Decisions and corrections

| Issue in the previous repository description | Reviewed evidence and decision |
|---|---|
| Wang 2019 attached to the title of a different paper | Correct to **Realistic rate–distance limit of CV-QKD**, Optics Express 27, 13372–13386, Eq. 12. The original thesis already identifies this source correctly. |
| Two CV noise coefficients described as measurements | They are source simulation coefficients compared with measured total excess noise. Table 2 does not separately measure them. Keep their values; correct the evidence type. |
| CV electronic noise 0.1 attributed to Zhang 2020 | The baseline setting is supported by Wang. Zhang's Table I contains other electronic-noise values; use it as a range anchor, not as evidence for exactly 0.1. |
| Receiver optical loss attributed to unspecified “Kelsey 2026” | Use the thesis's identifiable primary reference, Duplinskiy 2017, for the approximately 2 dB optical scheme. This is a transferred design assumption, not an ID281 receiver measurement. |
| Detector parameters and 1 GHz presented as one deployed setup | Clason's system operates at 50 MHz. A separate DV field study supports 1 GHz. Keep the engineering clock scenario but remove the joint-demonstration implication. |
| Equal maturity tier asserted as a fact | Replace with explicit shared conditions, protocol-specific assumptions and sensitivity. No equality of maturity is claimed or required. |
| Modulation cap of 10 SNU treated as a general hardware limit | Keep it as the declared search domain; source examples motivate its scale, not a universal maximum. Domain expansion belongs to Task 4. |
| Dark-count band up to 70 counts/s attributed to Clason | The inspected detector specifications do not establish 70 counts/s. Retain it only as a clearly labelled engineering stress point. |

The source register provides exact references and the evidence table maps each
configuration value to them. [param.md](../../param.md) is updated accordingly;
changes in [cv_hetro.py](../../cv_hetro.py) are comments only.

## Why the baseline is reasonable, and what it represents

The purpose is a reproducible continuation of the thesis reference configuration;
newer or different equipment is represented by labelled sensitivities.

**Shared conditions.** Use the same fibre-loss law, length, topology geometry and
availability criterion. A representative 0.2 dB/km is a modelling value, not a
universal G.652 specification. Keep 256 bit/s as the operational availability
floor, separate from application demand. Equal emitted states and equal
acquisition time answer different resource questions; neither equates photon
energy, receiver complexity or post-processing effort.

The source models additionally assume uniform phase randomisation and an ideal
zero-intensity vacuum decoy for BB84 (the third intensity is fixed in the runner),
and ideal Gaussian modulation for GG02. These are protocol idealisations, not
measured source specifications. Source imperfections and finite vacuum extinction
are outside this baseline; the validity of the models is conditional on those
assumptions, as mapped in Task 2.

**DV receiver.** Use a high-efficiency SNSPD component anchor, a separately
sourced optical-loss budget, and an ideal balanced active-basis receiver model.
The low/high-efficiency detector pairs reported by
[Clason et al.](https://arxiv.org/pdf/2606.06107v1) have different dark-count
specifications; they are not interchangeable extrema of one detector. Our coupled
sensitivity cases preserve those pairs. Observed link QBER is only a proxy for
the alignment floor; it is not an isolated misalignment measurement. Applying
one effective efficiency/error model to both bases is an explicit abstraction,
not reproduction of the source's passive-basis apparatus.

The dark probability uses `p_dark ≈ rate * window`: the retained 30 counts/s
upper bound and assumed 1 ns window give 3e-8 per detector. A timing acceptance
window is not automatically the inverse clock. Clock checks keep that window
fixed. Source data do not establish its exact value for the composite receiver;
changes to it require jointly considering signal acceptance. No unsupported
signal-efficiency gain from narrowing the window is included.

**CV receiver and noise.** The source settings and residual-noise law in
[Wang et al.](https://ioe.sxu.edu.cn/lab10/papers/10.1364OE.27.013372.pdf) give a
transparent representative configuration. Transferring these settings to the
heterodyne model is explicit. Electronics remain separate from the untrusted
receiver residual; that residual is not silently reclassified as trusted. Use
the model's shot-noise convention, including its heterodyne vacuum contribution.
The source components are phenomenological and are not a universal noise floor
for newer hardware.

[QOSST](https://arxiv.org/pdf/2404.18637) reinforces the need to include the whole
receiver path in efficiency and to distinguish its native Bob-side noise from
channel-input noise. Its measured global efficiencies differ between its VOA
and fibre configurations. Consequently the sensitivity includes 0.413 rather
than treating the thesis's 0.56–0.68 range as exhaustive. This does not replace
the baseline with the least efficient available receiver.

**Reconciliation.** [Mueller et al.](https://arxiv.org/pdf/2408.15758v1) supports
using a practical leakage factor instead of the ideal Shannon value; it does not
validate a GHz-throughput decoder. Its bare leakage factor is kept separate from
verification costs already included by the finite-key calculation. CV beta and
DV fEC describe different quantities and are not forced to match numerically.
[Zhang et al. 2019](https://arxiv.org/pdf/1709.04618) supports a beta/FER operating
pair near the nominal CV choice, but in a different receiver and clock setup.
Constant beta and success over all distances remain model assumptions.

[Hajomer et al.](https://arxiv.org/pdf/2305.08156) supplies actual coupled
reconciliation alternatives. Importing only its beta/FER pair in a sensitivity
case does not reproduce its whole receiver, noise budget, modulation or fibre.
The paper also distinguishes measured operation from projected improvements;
those are not treated as interchangeable evidence.

**Clocks and finite blocks.** The separate
[Dixon field study](https://inspirehep.net/files/cce3ff13878959b693e0f32c351e8013)
provides an anchor for 1 GHz DV operation, with different detectors and EC
performance. QOSST and Hajomer support a 100 MBaud CV signal-clock scenario;
[Pi et al.](https://arxiv.org/pdf/2212.11534) demonstrates why 100 MHz is not a
fundamental CV limit. None establishes the entire baseline at both clock rates.
The historical CSV identifier `deployed` therefore means **asymmetric engineering
clock scenario**, not a measured pair of deployed systems. Preserve both clock
readings and per-state rates in the paper.

The clocks count emitted quantum signal states, not raw ADC samples or decoder
throughput. Pilot/calibration duty cycle, detector saturation/recovery,
cryogenic availability and processing bottlenecks are not simulated. The
10-second network acquisition assumes stable parameters during that interval.
Equal-N studies at large blocks imply different and potentially long acquisition
times; nominal stationarity is assumed, not demonstrated. Rates retain Task 2's
nominal planning interpretation.

## Sensitivity ranges and coupling rules

| Quantity | Reviewed range / cases | Status and rationale |
|---|---|---|
| Shared attenuation | 0.19–0.23 dB/km | Engineering perturbation around the common baseline, not a measured population confidence interval |
| DV receiver insertion | 2–3.5 dB | Separate optical-design anchors: Duplinskiy and Chen; detector setting held fixed for this controlled check |
| DV detector alternatives | (SDE, dark upper limit) = (0.80,1), (0.90,20), (0.81,2) | Paired component values from Clason; common model optics/basis assumptions retained |
| DV error-floor proxy | 0.005–0.018 | Different reported QBER conditions motivate stress; no inference of a pure alignment-noise distribution |
| DV EC factor | 1.036–1.20 | Leakage-efficiency anchors from Mueller and Dixon; no equivalent timing claim |
| CV effective efficiency | 0.413–0.68 | Heterogeneous source receivers; intermediate 0.56 also tested |
| CV electronics | 0.01–0.27 SNU | Transferred homodyne anchors: Fossier and rounded Zhang 2020 upper value; not a calibrated heterodyne confidence band |
| CV constant excess term | 0.002–0.007 SNU | Thesis-derived engineering envelope around the published model coefficient |
| CV output-residual numerator | 0.0001–0.002 SNU | Engineering envelope; neither separate measurements nor an empirical prior |
| CV beta | 0.90–0.96 | Controlled information-efficiency sensitivity; fixed-success variants are not asserted hardware operating points |
| Coupled CV (beta, success) | (0.9091,1), (0.925,0.41), (0.931,0.20) | Reported decoder tradeoff choices; only those two fields transferred |
| Nominal success | 0.5, 0.9, 0.99 | Explicit assumption sensitivity; DV 0.9 is not an empirical acceptance yield |
| Security target and alphabet | 1e-8/1e-10/1e-12; D=256/1024/4096 | Existing model-design sensitivity, not hardware measurements |
| Acquisition duration | 1–100 s around 10 s | Candidate final-run stationarity/resource sensitivity; not executed in this Task 3 study |

The two excess-noise envelopes bracket all five reported Table 2 mean values
under its loss/efficiency conventions; see the
[arithmetic cross-check](parameter_review_results/noise_envelope.csv). This is
only an envelope check. It neither establishes independent component confidence
intervals nor a distribution over possible hardware. Reported standard deviations
are retained as descriptive source data, not converted into confidence intervals.

One-at-a-time changes answer controlled model questions. They must not be sampled
as independent hardware priors or combined into a “best of everything” device.
The coupled cases address two known dependencies; they are not an exhaustive
hardware covariance model. Different receiver noise/calibration, clock bandwidth
and reconciliation operating points can remain correlated in real equipment.

## Executed checks and findings

Comparison unit: a link at 25 or 75 km. The fixed-state study uses N=1e10;
the clock study uses 10 seconds and computes N from the clock for each protocol.
The same original 36/48 candidate grids and 1e-10 link target are retained, with
settings reoptimised within those fixed grids for each case. No range was chosen
after seeing a winner and the baseline was not replaced by a favourable case.

**74 cases completed:** 62 fixed-N cases and 12 clock cases. Selected 25-km
nominal rates, in Mbit/s:

| Clock scenario | BB84 | GG02 |
|---|---:|---:|
| Matched 1 GHz / 1 GHz | 28.224 | 72.699 |
| Asymmetric 1 GHz / 100 MHz | 28.224 | 6.116 |
| Component-clock check 50 MHz / 100 MHz | 0.986 | 6.116 |

These are scenario predictions, not measurements. The last row changes clocks
and block counts while retaining the other baseline values; it does not recreate
Clason's or QOSST's complete systems. It illustrates why the clock convention
must accompany a rate comparison.

At fixed N and 25 km, transferring the coupled CV decoder choices changes the
nominal rate relative to baseline by approximately −16.5%, −62.1% and −80.9%.
At 75 km, the reference GG02 zero-key case becomes positive in three separately
specified scenarios: attenuation 0.19, efficiency 0.68, or residual numerator
0.0001. Other cases remain zero. These outcomes prevent a blanket claim that
all conclusions are insensitive to parameter choice. They do not determine
all-105 topology ranking stability, cost, or optimisation convergence.

All data are deterministic; no random seed, repetitions for statistical estimation
or statistical confidence interval applies. A repeat run gives byte-identical
CSV tables and summary. Runtime/environment, source/config/output hashes and the
parent commit are in the [manifest](parameter_review_results/manifest.json).

## Reproduction, review and stopping point

Exact final commands from this branch, with Python 3.12.12 and the existing
workflow environment:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /tmp/qkd-resume-venv/bin/python research/finite-key/run_parameter_review.py /tmp/qkd-task3-final
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /tmp/qkd-resume-venv/bin/python research/finite-key/run_parameter_review.py /tmp/qkd-task3-final-repeat
/tmp/qkd-resume-venv/bin/ruff check research/finite-key/*.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /tmp/qkd-resume-venv/bin/python -m unittest discover -s research/finite-key -p 'test_*.py' -v
```

Use a fresh output directory and replace the interpreter path on another machine.
The source register records inspected PDF fingerprints; PDFs are not committed.
Two DTU download URLs returned HTTP 403, so the author arXiv manuscript was used.
MuPDF emitted colour-space warnings for that PDF; the parameter text was checked
against the primary published table. Incorrect search-title metadata for another
PDF was resolved from its actual contents. No failed fetch is listed as a
successful local download. Early sensitivity outputs were superseded after adding
configuration guards and the noise-envelope cross-check.

The baseline JSON is byte-identical to the preceding commit; the original wrapper
has an identical parsed Python AST after comment corrections. Existing source
manifests are not overwritten. The 43 finite-key tests still pass. Local links,
source IDs, all 39 configuration leaves, derived receiver efficiency and dark
probability, table hashes, scenario uniqueness and clock/block-count consistency
have been checked. This is a parameter/design review, not a rerun of the thesis
or all topologies. Memory tools remain unavailable; repository notes preserve
continuity.

Task 3 is closed to the agreed standard: values have traceable support or an
explicit assumption label; composite setups and coupling limits are clear; and
consequential ranges have targeted evidence. No claim of perfect maturity
matching, a jointly realised baseline, or universal protocol superiority follows.
The next task is **4: optimisation and numerical accuracy**. Tasks 4–8 remain
open, including wider robustness, network/cost validation and final paper claims.
