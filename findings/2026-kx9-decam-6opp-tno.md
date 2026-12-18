---
id: 2026-kx9-decam-6opp-tno
name: "2026 KX9"
short_description: "Distant tilted Kuiper Belt object locked across six oppositions and nine years in archival DECam images"
claim: "Six Gaia-DR3-anchored archival DECam (W84) precovery detections from 2017–2024 extend the 44-day Rubin (X05) arc of 2026 KX9 to six oppositions over 8.959 yr (18 observations; RMS_1D = 0.0614″, χ²/dof = 1.041), locking a = 47.9789 ± 0.0031 AU, e = 0.187133 ± 0.000030, q = 39.0005 ± 0.0036 AU, and i = 25.68522° ± 0.00010°."
claim_type: precovery
status: candidate
kind: trans-neptunian-object
uat:
  - Trans-Neptunian objects
  - Kuiper belt
  - Classical Kuiper belt objects
  - Orbit determination
moving: true
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
github:
  - "nnnvs"
affiliation: "Independent Researcher"
orcid: "0009-0007-9457-0096"
discovered_date: "2026-12-18"
viewer: solar-orbit
images:
  cutouts:
    - src: "findings/assets/2026-kx9-decam-6opp-tno/2017a_r_s12.webp"
      label: "2017-07-27 04:35 UTC · DECam S12 r (6.91σ)"
      crosshair: [0.5, 0.5]
    - src: "findings/assets/2026-kx9-decam-6opp-tno/2017b_g_s3.webp"
      label: "2017-09-17 00:16 UTC · DECam S3 g (13.13σ)"
      crosshair: [0.5, 0.5]
    - src: "findings/assets/2026-kx9-decam-6opp-tno/2019_i_n18.webp"
      label: "2019-09-08 01:36 UTC · DECam N18 i (6.35σ)"
      crosshair: [0.5, 0.5]
    - src: "findings/assets/2026-kx9-decam-6opp-tno/2021_i_s27.webp"
      label: "2021-08-30 05:02 UTC · DECam S27 i (8.12σ)"
      crosshair: [0.5, 0.5]
    - src: "findings/assets/2026-kx9-decam-6opp-tno/2023_z_s5.webp"
      label: "2023-08-26 02:28 UTC · DECam S5 z (9.87σ)"
      crosshair: [0.5, 0.5]
    - src: "findings/assets/2026-kx9-decam-6opp-tno/2024_i_s17.webp"
      label: "2024-09-08 00:12 UTC · DECam S17 i (10.24σ)"
      crosshair: [0.5, 0.5]
  fov_arcsec: 16
  scale_label: '16" × 16" raw DECam single-epoch (North up, East left)'
coords:
  ra_deg: 317.2752924
  dec_deg: -6.3153929
  epoch_mjd: 58013.01102551
identifiers:
  - "2026 KX9"
  - "K26K09X"
summary_rows:
  - label: arc
    value: "8.959 yr (6 opp)"
    dim: "18 obs (12 X05 + 6 W84, 2017–2026)"
  - label: orbit
    value: "a = 47.9789 AU, q = 39.00 AU"
    dim: "e = 0.18713, i = 25.685°, P = 332.1 yr"
  - label: residuals
    value: "RMS 1D = 0.0614″"
    dim: "RMS 2D = 0.0869″, χ²/dof = 1.041"
  - label: controls
    value: "0 / 1,385 nulls (≥3/6)"
    dim: "LOOO 2026 blind median 0.326″ (+1.00σ)"
  - label: size
    value: "H_V = 5.54 (H_MPC = 5.23)"
    dim: "D = 232–518 / 267–598 km (p_V = 0.20–0.04)"
viewer_data:
  export_pill: "2026 KX9 · 6-Opp DECam + Rubin TNO · a = 47.98 AU · q = 39.00 AU · i = 25.69°"
  el:
    a: 47.978925
    e: 0.187133
    i: 25.68522
    node: 298.0602
    peri: 180.3937
    M0: 218.6478
    n: 0.0029676965
    epoch: 2460531.544667
  obs_jd:
    - 2457961.691067
    - 2458013.511026
    - 2458734.566986
    - 2459456.709721
    - 2460182.602977
    - 2460561.508150
    - 2461189.927625
    - 2461190.890243
    - 2461218.835605
    - 2461218.864013
    - 2461221.814227
    - 2461221.843691
    - 2461230.834015
    - 2461230.859753
    - 2461232.842076
    - 2461232.871630
    - 2461233.795945
    - 2461233.820846
reproduce:
  command: "python3 -I -W error findings/code/2026-kx9-decam-6opp-tno/verify.py"
  files:
    - path: findings/code/2026-kx9-decam-6opp-tno/verify.py
      label: Stdlib-only verification script for astrometry, residuals, photometry, nulls, and ADES parity
    - path: findings/code/2026-kx9-decam-6opp-tno/astrometry_18obs.csv
      label: Exact 18-observation astrometry and O−C residuals (6 W84 + 12 X05)
    - path: findings/code/2026-kx9-decam-6opp-tno/orbit_and_audit.json
      label: Barycentric/heliocentric elements, LOOO holdouts, 2,500-trial nulls, photometry, and forensic audit
    - path: findings/code/2026-kx9-decam-6opp-tno/2026_KX9_W84_ades2022.psv
      label: Schema-clean ADES 2022 PSV astrometry for all six archival W84 detections
  repo: null
  data_inputs: "Public NOIRLab DECam InstCal exposures 662641 (S12 r), 678256 (S3 g), 894403 (N18 i), 1027528 (S27 i), 1234845 (S5 z), and 1325606 (S17 i); public MPC observations of 2026 KX9 (MPEC 2026-Y33, X05); Gaia DR3; Pan-STARRS1 DR2; and Legacy Survey DR10."
credit:
  observed_by: "Vera C. Rubin Observatory (X05, MPEC 2026-Y33); CTIO Blanco 4-m / DECam (W84) programs 2014B-0404 (PI D. Schlegel; obs. A. Walker, A. Dey, J. Najita, S. Dey, A. Zenteno, Fuentes) and 2019A-0305 (PI A. Drlica-Wagner; obs. E. Neilsen, C. Martinez-Vazquez, D. James)"
  measured_by: "Nikhil Vinay Sharma (@nnnvs) for Gaia-DR3-anchored W84 empirical-PSF astrometry and PS1 DR2 photometry; Vera C. Rubin Observatory for published X05 observations"
  found_by: "Nikhil Vinay Sharma (@nnnvs)"
data:
  survey: "NOIRLab DECam Public Archive (W84), Vera C. Rubin Observatory / MPC (X05), Gaia DR3, Pan-STARRS1 DR2, Legacy Survey DR10"
  release: "Public DECam InstCal frames (2017–2024), live MPC observations (MPEC 2026-Y33), Gaia DR3, PS1 DR2, and Legacy Survey DR10 as of 2026-12-18"
  usage_rules: "All archival DECam images, MPC observations, Gaia DR3 astrometry, PS1 DR2 photometry, and Legacy Survey DR10 reference products are public open-access archive data."
known_check:
  date: "2026-12-18"
  sources:
    - "Live MPC get-obs & MPEC 2026-Y33 (confirmed strictly 1-opp, 12 X05 obs, 2026-05-29 to 2026-07-12, 0 pre-2026 obs)"
    - "Fresh MPCORB.DAT.gz (1,600,921 objects), Distant.txt (9,697), Unusual.txt (43,493), CometEls.txt (985), and itf.txt.gz (8,932,888 lines)"
    - "IMCCE SkyBoT across 10 epochs (2014–2026, 270″ radius, 0 KBO/TNO/Centaur/Comet interlopers)"
    - "SkyDex repository & PRs, Cerati/OrbitSift archival catalogs, VizieR DES/OSSOS/Sheppard TNO catalogs, arXiv, Zenodo, and Rubin Community"
  result: "2026 KX9 holds only 12 single-opposition 2026 Rubin (X05) observations at the MPC with zero pre-2026 astrometry, zero unlinked ITF matches, and zero prior archival precovery claims across all checked catalogs and repositories."
reported_to: "not yet"
---

## Plain-language summary
We traced 2026 KX9, a bright icy world spotted by the Vera C. Rubin Observatory in mid-2026, nearly nine years back into six archival Dark Energy Camera images from 2017 to 2024. Locking its path across six oppositions reveals a steeply tilted orbit near the outer classical Kuiper Belt for a body roughly 230–600 km wide depending on reflectivity.

## Introduction
Short single-opposition arcs leave distant trans-Neptunian orbits degenerate, blurring classical, resonant, and detached populations. Extending the 44-day Rubin (X05) discovery arc of 2026 KX9 (H_MPC=5.23) across public pre-discovery exposures fixes its barycentric elements to 0.006% precision.

## Methods
We combined all 12 published MPC Rubin observations (2026 May 29–July 12) with six public DECam (W84) single-epoch CCDs re-anchored to 240–327 Gaia DR3 stars (RUWE≤1.35, leave-one-out WCS 1D precision 0.0091″–0.0173″) via empirical PSF fitting and Pan-STARRS1 DR2 AB photometry. We fit an 8-planet barycentric N-body orbit vetted by six cold starts (25–100 AU), cold-start leave-one-opposition-out (LOOO) predictions, Legacy Survey DR10 and PS1 static-sky checks, and 2,500 non-wrapping sky-shifted nulls (`findings/code/2026-kx9-decam-6opp-tno/`).

## Results
All 18 observations span 8.959 yr across six oppositions (2017, 2019, 2021, 2023, 2024, 2026) and converge to a unique global minimum (0.000000 AU cold-start spread) with RMS_1D=0.0614″, RMS_2D=0.0869″, and χ²/dof=1.041. The locked barycentric orbit has a=47.9789±0.0031 AU, e=0.187133±0.000030, q=39.0005±0.0036 AU, Q=56.9574±0.0029 AU, i=25.68522°±0.00010°, Ω=298.0602°, and ω=180.3937° (period 332.12 yr).

|UTC Midpoint|Exp/CCD/Band|SNR|PS1 AB|O−C (RA, Dec)|
|---|---|---|---|---|
|2017-07-27T04:35:08Z|662641 S12 r|6.91σ|22.97±0.14|(+0.0515″, +0.0291″)|
|2017-09-17T00:15:53Z|678256 S3 g|13.13σ|23.24±0.09|(−0.0675″, +0.1027″)|
|2019-09-08T01:36:28Z|894403 N18 i|6.35σ|22.78±0.16|(−0.0269″, −0.1674″)|
|2021-08-30T05:02:00Z|1027528 S27 i|8.12σ|22.40±0.13|(+0.0263″, −0.0264″)|
|2023-08-26T02:28:17Z|1234845 S5 z|9.87σ|22.04±0.11|(+0.0296″, +0.1089″)|
|2024-09-08T00:11:44Z|1325606 S17 i|10.24σ|22.41±0.10|(+0.0585″, −0.1086″)|

Holding out all 12 Rubin observations in cold-start LOOO blindly predicts the 2026 opposition to median 0.326″ (+1.00σ along-LOV), while sky-shifted nulls with live DR10 static veto give 0/1,385 ≥3/6 hits versus 6/6 observed. Band-matched PS1 photometry gives H_r=5.45, H_i=5.02 (0.34 mag cross-opposition spread), and Lupton H_V=5.54, yielding D=232–518 km for p_V=0.20–0.04 (267–598 km from H_MPC=5.23), reaching 500+ km only at dark albedo (p_V≈0.04–0.05).

## Discussion
On 2019-09-08 (N18 i), two of three DR10 i-band exposures came from that night so 2026 KX9 self-imprinted in DR10 i (+6.10σ) while DR10 g/r/z and PS1 i remain blank; dropping 2019 gives 5-opposition RMS_1D=0.0540″ and Δa=−0.00074 AU. On 2024-09-08 (S17 i), a faint i=24.20 PSF star lies 2.85″ away with zero bleed at the target (DR10 i=−0.09σ, PS1 i=+0.98σ). Three lower-significance archival detections—a 2014-06-26 i-band pair spanning 12.04 yr (5.38σ and 5.90σ at airmass 1.75 with 0.39″ intra-night scatter) and 2018-09-14 z (4.35σ)—corroborate the track but remain quarantined outside the primary fit; formal MPC ADES submission (`2026_KX9_W84_ades2022.psv`) and dynamical integration near the 2:1 outer edge will finalize classification.
