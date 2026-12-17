---
id: roman-lmc-leavitt
name: First NASA Roman Space Telescope (0.62–2.13 μm) Period–Luminosity Calibration and Sub-Arcsecond Crowding Audit of 424 LMC Bar
short_description: First empirical Roman 2.13 μm Leavitt & Wesenheit calibration across 424 LMC Bar pulsators, 2.57× RRc crowding...
claim: First NASA Roman Space Telescope (PID 1041, 0.62–2.13 μm across all 18 WFI detectors) empirical Period–Luminosity and Wesenheit calibration of 424 unique LMC Bar pulsating standard candles (96 Classical Cepheids, 321 RR Lyrae, 6 Type II Cepheids, 1...
claim_type: new discovery
kind: extragalactic-cepheids-rr-lyrae
uat:
- Cepheid variable stars
- RR Lyrae variable stars
- Large Magellanic Cloud
moving: false
discoverer: Wilson Ching Wai Fung (@wilsoncwfung)
discovered_date: '2026-12-15'
viewer: figure
images:
  figure: findings/assets/roman-lmc-leavitt/figure1.webp
  figure_caption: Multi-panel verification figure for LMC Bar 424-Star Roman Leavitt Law & Crowding Audit (Project Wren / AAS85299).
  survey: auto
  cutout: findings/assets/roman-lmc-leavitt/cutout.webp
  cutout_label: LMC Bar 424-Star Roman Leavitt Law & Crowding Audit cutout (N up, E left)
coords:
  ra_deg: 80.476
  dec_deg: -69.424
identifiers:
- LMC Bar 424-Star Roman Leavitt Law & Crowding Audit
- AAS85299
summary_rows:
- label: RNAAS / Registry
  value: AAS85299
  dim: '2026-12-15'
- label: Unique 3-Band Pulsators
  value: 424 (96 Cep, 321 RRL, 6 T2C, 1 ACEP)
- label: Cep-F F213 Leavitt Law
  value: slope −3.368±0.081, RMS 0.092 mag
- label: Cep-F Hybrid W(F213,BP−RP)
  value: slope −3.365±0.072, RMS 0.080 mag
- label: Cep-1O F213 / W hyb
  value: RMS 0.086 / 0.077 mag (n=32)
- label: RRab F213 / W 213
  value: slope −2.523±0.175, W_213 RMS 0.119 mag
reproduce:
  files:
  - path: findings/code/roman-lmc-leavitt/summary.json
    label: Derived measurements, metrics & prior-art audit JSON
  data_inputs: NASA Roman Space Telescope WFI Commissioning (Public Commissioning S3 Archive (stpubdata.s3.amazonaws.com/roman/public/))
credit:
  observed_by: NASA Roman Space Telescope / STScI Commissioning Team
  measured_by: Wilson Ching Wai Fung (Project Wren)
  found_by: Wilson Ching Wai Fung (@wilsoncwfung)
data:
  survey: NASA Roman Space Telescope WFI Commissioning
  release: Public Commissioning S3 Archive (stpubdata.s3.amazonaws.com/roman/public/)
  usage_rules: Public non-embargoed archival data
known_check:
  date: '2026-12-15'
  sources:
  - Pietrzyński et al. (2019)
  - Ripepi et al. (2022, 2015)
  - Cusano et al. (2021)
  - NASA Roman PID 1041
  result: Geometric LMC DEB distance μ = 18.477 ± 0.026 mag
reported_to: Research Notes of the AAS (RNAAS), submitted 2026-12-15, AAS85299 (administratively withdrawn 2026-12-16 under RNAAS 1-at-a-time queue rule; queued for sequential resubmission)
batch_count: 424
---

## Plain-language summary
First NASA Roman Space Telescope (PID 1041, 0.62–2.13 μm across all 18 WFI detectors) empirical Period–Luminosity and Wesenheit calibration of 424 unique LMC Bar pulsating standard candles (96 Classical Cepheids, 321 RR Lyrae, 6 Type II Cepheids, 1....

## Submission & Priority Record
- **Original discovery & submission date:** `2026-12-15`
- **Formal submission record:** Research Notes of the AAS (RNAAS), submitted 2026-12-15, AAS85299 (administratively withdrawn 2026-12-16 under RNAAS 1-at-a-time queue rule; queued for sequential resubmission)
- **Author:** Wilson Ching Wai Fung (ORCID `0009-0008-2810-6612`, `@wilsoncwfung`), Project Wren.

## Methods & Results
Analyzing public NASA Roman Space Telescope Wide Field Instrument commissioning data (PID 1041; two 66.4 s passes per band in F062, F146, and F213 across all 18 detectors, 0.28 deg²) in the dense Large Magellanic Cloud Bar, I present the first empirical Roman 0.62–2.13 μm Period–Luminosity (Leavitt Law) calibration and sub-arcsecond crowding audit of 424 unique pulsating standard candles (96 Classical Cepheids [61 F, 32 1O, 3 multi-mode], 321 RR Lyrae [227 RRab, 90 RRc, 4 RRd], 6 Type II Cepheids, and 1 Anomalous Cepheid). In F213 (2.13 μm; 7.7–9.2 mmag repeatability), Roman recovers tight Leavitt relations across two decades in period (0.25–13.3 d): Fundamental Cepheids follow slope −3.368 ± 0.081 (RMS = 0.092 mag; M_F213(10 d) = −3.74 AB; hybrid Wesenheit W(F213, G_BP−G_RP) RMS = 0.080 mag), First-Overtone Cepheids −3.428 ± 0.094 (0.086 mag; W_hyb = 0.077 mag), Type II Cepheids −2.374 ± 0.325 (0.255 mag; W_213 = 0.192 mag), RRab −2.523 ± 0.175 (0.125 mag; W_213 = 0.119 mag), and RRc −2.346 ± 0.175 (0.071 mag; W_213 = 0.067 mag). Summing resolved 0.12"–1.20" PSF neighbors directly proves that 71.0% (225/317) of single-mode RR Lyrae and 20.4% (19/93) of Cepheids suffer ≥ 0.05 mag F213 blending inside a 1.2" ground-seeing disk, with Roman 0.11" resolution slashing RRab Wesenheit scatter from 0.177 to 0.119 mag (p = 5.9×10⁻¹⁰) and RRc scatter 2.57× from 0.173 to 0.067 mag (p = 2.4×10⁻⁸), verified directly on raw Level-2 pixels of OGLE-LMC-CEP-1600 and three RRab blends (−1.30 to −1.69 mag). Across the 25.9 min F062 and 17.7 min F146 inter-pass baselines, RRab stars also exhibit a coherent multi-band pulsation correlation (ρ = +0.254, p = 1.11×10⁻⁴; null field control ρ = +0.093, p = 0.18).

| Metric | Value |
| --- | --- |
| `Unique 3-Band Pulsators` | 424 (96 Cep, 321 RRL, 6 T2C, 1 ACEP) |
| `Cep-F F213 Leavitt Law` | slope −3.368±0.081, RMS 0.092 mag |
| `Cep-F Hybrid W(F213,BP−RP)` | slope −3.365±0.072, RMS 0.080 mag |
| `Cep-1O F213 / W_hyb` | RMS 0.086 / 0.077 mag (n=32) |
| `RRab F213 / W_213` | slope −2.523±0.175, W_213 RMS 0.119 mag |
| `RRc F213 / W_213` | slope −2.346±0.175, W_213 RMS 0.067 mag |
| `1.2" Blends (≥0.05 mag F213)` | 71.0% RR Lyrae · 20.4% Cepheids |
| `0.11" Space vs 1.2" Gain` | RRc 2.57× (p=2.4×10⁻⁸); RRab p=5.9×10⁻¹⁰ |

## Prior-Art Audit & Caveats
- **Pietrzyński et al. (2019):** Geometric LMC DEB distance μ = 18.477 ± 0.026 mag
- **Ripepi et al. (2022, 2015):** Ground VISTA VMC K_s (0.8"–1.0" seeing) Cepheid & T2Cep PLs
- **Cusano et al. (2021):** Ground VISTA VMC K_s LMC RR Lyrae PLZ relations
- **NASA Roman PID 1041:** First 0.11" space-based 0.62–2.13 μm LMC Bar PL & crowding audit

**Caveats:** In 66.4 s PID 1041 exposures, cores saturate brighter than F062 ≈ 17.35, F146 ≈ 17.95, and F213 ≈ 15.75 AB; while 18/61 Cep-F trigger the F213 SATURATED bit, up-the-ramp fitting preserves 7.7 mmag repeatability, and restricting strictly to unsaturated F213 ≥ 15.75 AB (P ≤ 4.8 d) gives slope −3.238 ± 0.171 (RMS = 0.090) and W_hyb RMS = 0.059 mag. Among 317 single-mode RR Lyrae, 317/317 are unsaturated in F062/F213 and 316/317 in F146 (one red-blended RRab saturates F146 at 17.70 AB). The 0.12"–1.20" catalog blend sum is a conservative lower limit omitting companions < 0.12" and fainter unresolved stars; F146 carries a −0.009 mag visit-level field drift between passes.
