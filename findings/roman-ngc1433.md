---
id: roman-ngc1433
name: Seven-Band 0.62–2.13 μm Roman WFI Photometry, Fourier Bar Structure & Dust-Lane Attenuation of NGC 1433
short_description: Double-barred resonant spiral · 7-band H⁻ bump · 64° bar twist · 5%–15% optical bar suppression · WC19 dust-lane...
claim: First homogeneous 7-band 0.62–2.13 μm Roman WFI multi-ring radial SED, multi-wavelength m = 2 Fourier bar decomposition, and purely geometric leading-edge bar dust-lane attenuation curve across NGC 1433
claim_type: new discovery
kind: double-barred-multi-ringed-spiral
uat:
- Barred spiral galaxies
- Spiral galaxies
- Interstellar dust
moving: false
discoverer: Wilson Ching Wai Fung (@wilsoncwfung)
discovered_date: '2026-12-16'
viewer: figure
images:
  figure: findings/assets/roman-ngc1433/figure1.webp
  figure_caption: Multi-panel verification figure for NGC 1433 (Roman PID 1089) (Project Wren / AAS85343).
  survey: auto
  cutout: findings/assets/roman-ngc1433/cutout.webp
  cutout_label: NGC 1433 (Roman PID 1089) cutout (N up, E left)
coords:
  ra_deg: 55.506174
  dec_deg: -47.221922
identifiers:
- NGC 1433 (Roman PID 1089)
- AAS85343
summary_rows:
- label: RNAAS / Registry
  value: AAS85343
  dim: '2026-12-16'
- label: distance mpc
  value: '18.63'
- label: scale pc arcsec
  value: '90.32'
- label: n bands
  value: '7'
- label: color grad 062 213 mag
  value: '-0.436'
- label: bar twist deg
  value: '64.0'
reproduce:
  files:
  - path: findings/code/roman-ngc1433/summary.json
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
  date: '2026-12-16'
  sources:
  - Buta (1986, ApJS 61, 631)
  - Erwin (2004) / Buta et al. (2001)
  - Combes et al. (2013, A&A 558, A124)
  - Lee et al. (2023, ApJL 944, L17)
  result: Optical morphology & resonance rings of NGC 1433; no continuous 0.62–2.13 μm Roman WFI photometry.
reported_to: Research Notes of the AAS (RNAAS), submitted 2026-12-16, AAS85343 (administratively withdrawn 2026-12-16 under RNAAS 1-at-a-time queue rule; queued for sequential resubmission)
---

## Plain-language summary
First homogeneous 7-band 0.62–2.13 μm Roman WFI multi-ring radial SED, multi-wavelength m = 2 Fourier bar decomposition, and purely geometric leading-edge bar dust-lane attenuation curve across NGC 1433.

## Submission & Priority Record
- **Original discovery & submission date:** `2026-12-16`
- **Formal submission record:** Research Notes of the AAS (RNAAS), submitted 2026-12-16, AAS85343 (administratively withdrawn 2026-12-16 under RNAAS 1-at-a-time queue rule; queued for sequential resubmission)
- **Author:** Wilson Ching Wai Fung (ORCID `0009-0008-2810-6612`, `@wilsoncwfung`), Project Wren.

## Methods & Results
Unseamed seven-band 0.62–2.13 μm Roman WFI commissioning frames (PID 1089, wfi02; Visit 1 + Visit 2 repeatability |Δμ| ≤ 0.014 mag) map the entire ~6.5' double-barred resonant spiral NGC 1433 (d = 18.63 ± 1.86 Mpc, 1" = 90.32 pc) out to r_ell = 200" (18.1 kpc). Across five dynamical zones, F062 − F213 shifts blueward by −0.44 mag from the nucleus (+0.429 ± 0.085) to the outer pseudoring R₁' (−0.007 ± 0.085), while F158 − F213 stays flat (−0.630 to −0.694 mag) around the 1.58 μm H⁻ stellar bump. Azimuthal m = 2 Fourier profiles resolve the 64° secondary-to-primary bar twist (PA₂ = 31.8°–34.3° to 96.6°–98.2°) and 5%–15% optical dust suppression of bar strength (4.5σ–10.1σ in paired differences). Strictly 180° point-symmetric leading-minus-trailing bar strips recover a seven-band dust-lane attenuation curve (ΔA_V = 0.050 ± 0.008 mag, χ² = 1.25/5 under Wang & Chen 2019; independent Visit 2 check +4.6σ).

| Metric | Value |
| --- | --- |
| `distance_mpc` | 18.63 |
| `scale_pc_arcsec` | 90.32 |
| `n_bands` | 7 |
| `color_grad_062_213_mag` | -0.436 |
| `bar_twist_deg` | 64.0 |
| `f213_bar_a2` | 0.614 |
| `f062_bar_suppression_pct` | 5–15% |
| `dust_lane_dAv_wc19` | 0.05 |

## Prior-Art Audit & Caveats
- **Buta (1986, ApJS 61, 631):** Optical morphology & resonance rings of NGC 1433; no continuous 0.62–2.13 μm Roman WFI photometry.
- **Erwin (2004) / Buta et al. (2001):** Double-bar classification & H-band nuclear bar; no homogeneous 7-band optical-to-NIR Fourier suppression.
- **Combes et al. (2013, A&A 558, A124):** ALMA CO molecular inflow in nuclear ring; complementary to Roman optical-to-NIR stellar/dust maps.
- **Lee et al. (2023, ApJL 944, L17):** PHANGS-JWST inner ~2' NIRCam/MIRI core; Roman WFI uniquely maps the full ~6.5' multi-ring disk in 7 bands.

**Caveats:** Eastern detector-edge margin is 158.5" (14.3 kpc), leaving 7 surviving sky sectors in 205"–255". Inside r ≤ 3", 12 F129 and 15 F158 pixels flag SATURATED with finite ramp-fit recovery; masking them shifts nuclear medians by ≤ 0.0024 mag. Strip-averaged ΔA_V = 0.050 mag represents the geometric floor diluted over 5" × 40" strips relative to narrow 1"–2" shock lanes (Δ(F062 − F213) ≳ +0.3 mag).
