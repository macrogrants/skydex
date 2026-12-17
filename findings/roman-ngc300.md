---
id: roman-ngc300
name: Near-Infrared TRGB Calibration, Color-Magnitude Slope & Disk-to-Halo Break Across NGC 300 (Roman PID 1089)
short_description: 190,920 resolved stars · β₁₅₈=−0.406 · R_break=7.58 kpc (Δχ²=477) · 4.4σ outer-halo TRGB beyond 12.5 kpc
claim: First direct Roman WFI F158 & F184 near-infrared TRGB color-magnitude calibration and continuous panoramic detection of NGC 300's disk-to-halo structural and metallicity break out to 17 kpc
claim_type: new discovery
kind: nearby-resolved-spiral-galaxy
uat:
- Spiral galaxies
- Red giant tip
- Stellar populations
moving: false
discoverer: Wilson Ching Wai Fung (@wilsoncwfung)
discovered_date: '2026-12-16'
viewer: figure
images:
  figure: findings/assets/roman-ngc300/figure1.webp
  figure_caption: Multi-panel verification figure for NGC 300 (Roman PID 1089) (Project Wren / AAS85354).
  survey: auto
  cutout: findings/assets/roman-ngc300/cutout.webp
  cutout_label: NGC 300 (Roman PID 1089) cutout (N up, E left)
coords:
  ra_deg: 13.7228
  dec_deg: -37.6844
identifiers:
- NGC 300 (Roman PID 1089)
- AAS85354
summary_rows:
- label: RNAAS / Registry
  value: AAS85354
  dim: '2026-12-16'
- label: distance mpc
  value: '1.88'
- label: clean resolved stars
  value: '190920'
- label: trgb slope f158
  value: '-0.406'
- label: trgb slope f184
  value: '-0.464'
- label: trgb M f158 ab
  value: '-4.35'
reproduce:
  files:
  - path: findings/code/roman-ngc300/summary.json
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
  - Bland-Hawthorn et al. (2005, ApJ 629, 239)
  - Vlajić et al. (2009, ApJ 697, 361)
  - Jang et al. (2020, A&A 640, L19)
  - Madore et al. (2018) / Hoyt et al. (2018)
  result: Ground-based outer disk to 14.4 kpc modeled as single exponential; Roman resolves clear R_break = 7.58 kpc (Δχ² = 477).
reported_to: Research Notes of the AAS (RNAAS), submitted 2026-12-16, AAS85354 (administratively withdrawn 2026-12-16 under RNAAS 1-at-a-time queue rule; queued for sequential resubmission)
---

## Plain-language summary
First direct Roman WFI F158 & F184 near-infrared TRGB color-magnitude calibration and continuous panoramic detection of NGC 300's disk-to-halo structural and metallicity break out to 17 kpc.

## Submission & Priority Record
- **Original discovery & submission date:** `2026-12-16`
- **Formal submission record:** Research Notes of the AAS (RNAAS), submitted 2026-12-16, AAS85354 (administratively withdrawn 2026-12-16 under RNAAS 1-at-a-time queue rule; queued for sequential resubmission)
- **Author:** Wilson Ching Wai Fung (ORCID `0009-0008-2810-6612`, `@wilsoncwfung`), Project Wren.

## Methods & Results
A single 18-detector NASA Roman Space Telescope commissioning visit (PID 1089, r0108903038001; F062, F158, F184) resolves 190,920 Milky-Way-cleaned individual stars continuously across the Sculptor Group spiral NGC 300 (d = 1.88 ± 0.06 Mpc, 0.11" = 1.0 pc) from its core out to R_ell = 17 kpc (Exposure 1 vs 2 repeatability NMAD = 0.015–0.023 mag). After per-chip ePSF-to-aperture (0.80") normalization and Galactic dereddening (E(B−V) = 0.011 mag), five uncrowded outer-disk color slices calibrate Roman's near-infrared TRGB slopes (β₁₅₈ = −0.406 ± 0.056, β₁₈₄ = −0.464 ± 0.067) and intrinsic zero points (F158₀ = 22.024 ± 0.017, F184₀ = 21.963 ± 0.017 AB mag; M_F158,0 = −4.35, M_F184,0 = −4.41 at μ₀ = 26.37). Rectified T₁₅₈ remains constant within σ = 0.023 mag across 3.0–16.5 kpc, including a completeness-clean 4.4σ (2.6×) outer-halo TRGB cliff at 12.5–16.5 kpc. Exact 0.05' chip-hull star counts decisively favor a disk-to-halo break at R_break = 7.58 ± 0.19 kpc (Rd = 0.91 / 6.32 kpc, Δχ² = 477 vs single exponential) coinciding with a flat +1.269 ± 0.005 mag metal-poor halo color floor beyond 8.8 kpc.

| Metric | Value |
| --- | --- |
| `distance_mpc` | 1.88 |
| `clean_resolved_stars` | 190920 |
| `trgb_slope_f158` | -0.406 |
| `trgb_slope_f184` | -0.464 |
| `trgb_M_f158_ab` | -4.35 |
| `trgb_M_f184_ab` | -4.41 |
| `trgb_radial_std_mag` | 0.023 |
| `halo_trgb_sigma` | 4.4 |

## Prior-Art Audit & Caveats
- **Bland-Hawthorn et al. (2005, ApJ 629, 239):** Ground-based outer disk to 14.4 kpc modeled as single exponential; Roman resolves clear R_break = 7.58 kpc (Δχ² = 477).
- **Vlajić et al. (2009, ApJ 697, 361):** Outer-disk abundance flattening beyond ~9 kpc; Roman extends continuous RGB color floor (+1.269 mag) out to 17 kpc.
- **Jang et al. (2020, A&A 640, L19):** Sparse HST pointings indicating outer halo break; Roman maps all 190,920 stars across 0.28 deg² continuously.
- **Madore et al. (2018) / Hoyt et al. (2018):** NIR JHK TRGB color slopes in IC 1613 & LMC; here calibrated directly in Roman WFI F158 & F184 passbands.

**Caveats:** Commissioning romancal 1.2.0 ePSF-to-aper08 offsets (+0.03 to +0.07 mag on outer lateral chips wfi04/13) were empirically removed across the 16 outer detectors while leaving crowded core chips wfi01/10 unperturbed. Maximum-likelihood TRGB fits are restricted strictly to T₁₅₈ ≤ 22.75 to avoid faint completeness roll-off beyond 22.85 mag. Absolute AB zero points carry the ±0.07 mag uncertainty of NGC 300's Cepheid distance modulus.
