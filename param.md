# Evaluation parameters — literature-anchored engineering reference

The numeric baseline is preserved. It combines reported component values,
published model settings and explicit research assumptions; **it is not a single
jointly demonstrated hardware pair or a guarantee of equal technology maturity**.
Fairness means common operating scenarios, justified protocol-specific choices
and sensitivity to consequential assumptions.

The [Task 3 audit](research/finite-key/PARAMETER_REVIEW.md),
[complete parameter register](research/finite-key/parameter-provenance.csv) and
[source register](research/finite-key/parameter_sources.json) are authoritative
for provenance. The original thesis uses more precise references than the earlier
version of this repository note. No historical result or numeric baseline was
changed by this documentation correction.

| Parameter | Baseline | Audited basis and qualification |
|---|---:|---|
| Shared fibre attenuation | 0.20 dB/km | Common modelling value also used by Wang 2019; not a universal cable specification |
| DV detector efficiency | 0.92 | Lower efficiency of Clason's 92%/93% detector pair; component anchor |
| DV receiver optical loss | 2.0 dB | Duplinskiy 2017 receiver optics, transferred to the model; replaces the unspecified “Kelsey 2026” attribution |
| DV total receiver efficiency | 0.5804807569 | 0.92 × 10^(−2/10); composite detector/optics scenario |
| DV dark probability | 3e-8 per detector/window | ≤30 counts/s source specification evaluated at its upper limit and an **assumed 1 ns acceptance window** |
| DV intrinsic-error proxy | 0.005 | Clason's reported 0.5% QBER used as an alignment-floor proxy, not a separately measured intrinsic misalignment |
| DV EC inefficiency | 1.036 | Mueller et al. mean Cascade leakage factor; no decoder-throughput guarantee |
| CV effective efficiency | 0.60 | Wang 2019 prototype/model setting, transferred to the chosen coherent-receiver model |
| CV electronic noise | 0.10 SNU | Wang 2019 setting; not the Zhang 2020 measurement previously claimed here |
| CV transmitter/fibre noise | 0.005 input SNU | Wang 2019 **simulation coefficient**, compared with measured total noise |
| CV receiver residual numerator | 0.0005 output SNU | Wang 2019 **simulation coefficient**, not a separately measured component in Table 2 |
| CV reconciliation efficiency | 0.95 | Zhang 2019 field operating level; effective constant assumed here |
| DV/CV asymmetric clocks | 1 GHz / 100 MHz | Engineering scenario supported by separate clock demonstrations; Clason's complete system ran at 50 MHz |
| Matched clocks | 1 GHz / 1 GHz | Controlled normalisation scenario; not identical receiver performance demonstrated at that clock |

Finite-key success factors, block sizes, alphabets, PE splits, failure targets and
search grids are separately classified in the parameter register. They are not
hardware measurements. The 256 bit/s operational floor is retained and remains
separate from application demand.

## Model conventions

CV channel-input excess noise is
`xi(T) = 0.005 + 0.0005/(eta*T)`, following **Xuyang Wang et al., “Realistic
rate–distance limit of continuous-variable quantum key distribution,” Optics
Express 27, 13372–13386 (2019), Eq. 12**. The former note accidentally attached
the title of a different Wang paper to this reference.

Electronic noise remains separate. The finite-key heterodyne model uses the
rescaled quadrature variance `2 + 2*Vel + eta*T*xi`. No additional 3 dB splitting
loss is appended to a calculation already including heterodyne vacuum noise.
Transfer of homodyne-calibrated settings to the heterodyne scenario is an explicit
model assumption, not a claim of identical equipment. QOSST's native Bob-side
noise `xi_B = eta*T*xi/2` must not be inserted directly as the residual numerator.

DV uses `polarization_drift = arcsin(sqrt(error_proxy))`. The original asymptotic
wrapper applies its EC correction post hoc; the finite-key model accounts for
leakage directly and does not apply it twice. A detector count rate is converted
with the acceptance window, not automatically with the inverse signal clock.

## Sources consulted for the correction

- [Clason et al., 2026](https://arxiv.org/pdf/2606.06107v1), detector specification and clock.
- [Duplinskiy et al., 2017](https://arxiv.org/pdf/1709.06655), approximately 2 dB optics.
- [Mueller et al., industrial reconciliation](https://arxiv.org/pdf/2408.15758v1), leakage factor.
- [Wang et al., 2019](https://ioe.sxu.edu.cn/lab10/papers/10.1364OE.27.013372.pdf), model/noise settings.
- [Zhang et al., 2019](https://arxiv.org/pdf/1709.04618), beta/FER operating tradeoff.
- [Pietri et al., QOSST](https://arxiv.org/pdf/2404.18637), symbol clock, receiver calibration and conventions.
- [Dixon et al., 2015](https://inspirehep.net/files/cce3ff13878959b693e0f32c351e8013), 1 GHz field clock.

Further range anchors and exact PDF locators/hashes are in the source register.
Commercial reach specifications alone do not determine the noise decomposition
or validate this parameter combination.
