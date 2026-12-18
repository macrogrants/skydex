---
id: 2026-fs35-cfht-11yr-tno
name: "2026 FS35"
short_description: "Ultra-red distant icy world locked across 11 years in archival Canada-France-Hawaii Telescope images"
claim: "Two archival CFHT/MegaCam (568) precovery detections from June 2015 extend the 115-day Rubin (X05) arc of the ultra-red scattered-disk object 2026 FS35 to 11.087 yr (28 observations; RMS_1D = 0.0823″, χ²/dof = 0.759), locking a = 81.433 ± 0.263 AU, e = 0.57246 ± 0.00167, q = 34.816 ± 0.024 AU, Q = 128.05 ± 0.53 AU, and i = 15.49416° ± 0.00013°."
claim_type: precovery
status: candidate
kind: trans-neptunian-object
uat:
  - Trans-Neptunian objects
  - Scattered disk objects
  - Kuiper belt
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
    - src: "findings/assets/2026-fs35-cfht-11yr-tno/2015_06_10_cfht_g.webp"
      label: "2015-06-10 10:00 UTC · CFHT 1814034p ccd04 g · 345 s (MF 7.54σ)"
      crosshair: [0.5, 0.5]
    - src: "findings/assets/2026-fs35-cfht-11yr-tno/2015_06_12_cfht_r_blank_at_g.webp"
      label: "2015-06-12 r · same sky as 2015-06-10 (moved 63″ away, blank)"
      crosshair: [0.5, 0.5]
    - src: "findings/assets/2026-fs35-cfht-11yr-tno/2015_06_12_cfht_r.webp"
      label: "2015-06-12 09:18 UTC · CFHT 1814339p ccd04 r · 345 s (MF 8.62σ)"
      crosshair: [0.5, 0.5]
    - src: "findings/assets/2026-fs35-cfht-11yr-tno/2015_06_10_cfht_g_blank_at_r.webp"
      label: "2015-06-10 g · same sky as 2015-06-12 (moved 63″ away, blank)"
      crosshair: [0.5, 0.5]
  fov_arcsec: 24
  scale_label: '24" × 24" raw CFHT/MegaCam single-epoch (North up, East left)'
coords:
  ra_deg: 213.0668206
  dec_deg: -4.4016568
  epoch_mjd: 57183.41665208
identifiers:
  - "2026 FS35"
  - "K26F35S"
summary_rows:
  - label: arc
    value: "11.087 yr (2 opp)"
    dim: "28 obs (2 CFHT 568 + 26 Rubin X05)"
  - label: orbit
    value: "a = 81.433 AU, q = 34.82 AU"
    dim: "e = 0.5725, Q = 128.05 AU, i = 15.494°"
  - label: residuals
    value: "RMS 1D = 0.0823″"
    dim: "RMS 2D = 0.1164″, χ²/dof = 0.759"
  - label: controls
    value: "0 / 1,271 sky nulls"
    dim: "1/10,000 pair MC; combined FAP < 10⁻⁷"
  - label: size & color
    value: "H_V = 6.32 (D = 162–361 km)"
    dim: "g−r = +1.03 (+0.98 in 2015); H_MPC = 5.68"
viewer_data:
  export_pill: "2026 FS35 · 11-yr CFHT + Rubin SDO · a = 81.43 AU · q = 34.82 AU · Q = 128.05 AU"
  el:
    a: 81.433418
    e: 0.572456
    i: 15.49416
    node: 64.8032
    peri: 251.8532
    M0: 327.7766
    n: 0.0013421197
    epoch: 2461173.668773
  obs_jd:
    - 2457183.916652
    - 2457185.887823
    - 2461118.817900
    - 2461118.820479
    - 2461118.822604
    - 2461118.823057
    - 2461129.791636
    - 2461129.817618
    - 2461138.826170
    - 2461142.740653
    - 2461157.672987
    - 2461158.698320
    - 2461173.666692
    - 2461173.667108
    - 2461173.667525
    - 2461173.667972
    - 2461173.668402
    - 2461173.668818
    - 2461178.607009
    - 2461180.608030
    - 2461182.619396
    - 2461184.708109
    - 2461184.709031
    - 2461196.591334
    - 2461220.603436
    - 2461227.569910
    - 2461227.596328
    - 2461233.574629
reproduce:
  command: "python3 -I -W error findings/code/2026-fs35-cfht-11yr-tno/verify.py"
  files:
    - path: findings/code/2026-fs35-cfht-11yr-tno/verify.py
      label: Stdlib-only verification script for astrometry, residuals, photometry, nulls, and ADES parity
    - path: findings/code/2026-fs35-cfht-11yr-tno/astrometry_28obs.csv
      label: Exact 28-observation astrometry and O−C residuals (2 CFHT 568 + 26 Rubin X05)
    - path: findings/code/2026-fs35-cfht-11yr-tno/orbit_and_audit.json
      label: Barycentric/heliocentric elements, LOOO holdouts, non-wrapping nulls, empirical pair FAP, photometry, and anti-scoop receipts
    - path: findings/code/2026-fs35-cfht-11yr-tno/2026_FS35_568_ades2022.psv
      label: Schema-clean ADES 2022 PSV astrometry for both archival CFHT 568 detections
  repo: null
  data_inputs: "Public CADC CFHT/MegaCam exposures 1814034p (ccd04 g.MP9401) and 1814339p (ccd04 r.MP9601) from program 15AP07 with CADC MegaPipe / S. Gwyn .head astrometry; public MPC Rubin observations of 2026 FS35 (MPEC 2026-T09, X05); Gaia DR3; Pan-STARRS1 DR2; and Legacy Survey DR10."
credit:
  observed_by: "Vera C. Rubin Observatory (X05, MPEC 2026-T09); CFHT 3.6-m / MegaCam (568) program 15AP07 (PI Pierre-Alain Duc, OBSERVER QSO Team; CADC MegaPipe / S. Gwyn .head)"
  measured_by: "Nikhil Vinay Sharma (@nnnvs) for Gaia-DR3-anchored CFHT 568 astrometry and PS1 DR2 photometry; Vera C. Rubin Observatory for published X05 observations"
  found_by: "Nikhil Vinay Sharma (@nnnvs)"
data:
  survey: "CADC CFHT/MegaCam Public Archive (568), Vera C. Rubin Observatory / MPC (X05), Gaia DR3, Pan-STARRS1 DR2, Legacy Survey DR10"
  release: "Public CFHT/MegaCam exposures 1814034p and 1814339p (CADC MegaPipe .head), live MPC observations (MPEC 2026-T09), Gaia DR3, PS1 DR2, and Legacy Survey DR10 as of 2026-12-18"
  usage_rules: "All archival CFHT/MegaCam exposures, MPC observations, Gaia DR3 astrometry, PS1 DR2 photometry, and Legacy Survey DR10 reference products are public open-access archive data."
known_check:
  date: "2026-12-18"
  sources:
    - "Live MPC get-obs & MPEC 2026-T09 (confirmed strictly 1-opp, 26 X05 obs, 2026-03-19 to 2026-07-12, 0 pre-2026 obs)"
    - "Fresh MPCORB.DAT.gz (1,600,921 objects), Distant.txt (9,697), Unusual.txt (43,493), CometEls.txt (985), and itf.txt.gz (8,932,888 lines)"
    - "IMCCE SkyBoT at 2015-06-10 and 2015-06-12 (only 2026 FS35 itself at 0.674″/0.808″; 0 outer Solar System interlopers)"
    - "SkyDex repository & 2,174 PRs, Cerati/OrbitSift/GCT-407 catalogs, Belzedar94, VizieR OSSOS/DES, arXiv, Zenodo, and Rubin Community"
  result: "2026 FS35 holds only 26 single-opposition 2026 Rubin (X05) observations at the MPC with zero pre-2026 astrometry, zero unlinked ITF matches, zero interlopers, and zero prior precovery claims across all checked catalogs and repositories."
reported_to: "not yet"
---

## Plain-language summary
We traced 2026 FS35, a deeply red icy world spotted nearly 59 times farther from the Sun than Earth by the Vera C. Rubin Observatory in 2026, 11 years back into two Canada-France-Hawaii Telescope images from June 2015. Extending its track locks an eccentric 734-year scattered-disk orbit swinging from 35 to 128 AU for a body roughly 160–360 km wide.

## Introduction
Distant scattered-disk objects beyond 55 AU trace giant-planet migration, yet single-opposition discovery arcs leave semi-major axis and aphelion uncertain. Tracing 2026 FS35 (115-day Rubin X05 arc) back to 2015 pins its barycentric orbit to 0.3% precision and resolves its true size.

## Methods
We combined all 26 published MPC Rubin observations (2026 March 19–July 12) with two archival 345 s CFHT/MegaCam (568, program 15AP07) exposures from 2015 June 10 and 12 on ccd04. We anchored CADC MegaPipe .head solutions to 23 and 17 proper-motion-propagated Gaia DR3 stars (RUWE≤1.35, leave-one-out WCS 1D precision 0.0159″ and 0.0468″), calibrated AB photometry to Pan-STARRS1 DR2, and fit an 8-planet barycentric N-body orbit vetted by four cold starts (45–75 AU), cold-start leave-one-observation-out (LOOO) holdouts, dual-survey DR10/PS1 pixel blankness, 3,000 non-wrapping sky-shifted nulls, and 10,000 empirical pair-matching trials (`findings/code/2026-fs35-cfht-11yr-tno/`).

## Results
All 28 observations span 11.087 yr across two oppositions (2015, 2026) and converge from every cold start to RMS_1D=0.0823″, RMS_2D=0.1164″, and χ²/dof=0.759 (0.10″ weight). The locked barycentric orbit has a=81.433±0.263 AU, e=0.57246±0.00167, q=34.816±0.024 AU, Q=128.05±0.53 AU, i=15.49416°±0.00013°, Ω=64.8032°, and ω=251.8532° (period 734.4 yr).

|UTC Midpoint|Exp/CCD/Band|MF SNR|PS1 AB|O−C (RA, Dec)|
|---|---|---|---|---|
|2015-06-10T09:59:58.739Z|1814034p ccd04 g|7.54σ|25.05±0.18|(+0.0584″, −0.0354″)|
|2015-06-12T09:18:27.874Z|1814339p ccd04 r|8.62σ|24.08±0.14|(−0.0586″, +0.0350″)|

Cold-start 2026 X05-only extrapolation blindly lands 0.733″ (0.019σ along-LOV) from the 2015-06-10 detection, while cold-start LOOO predicts each held-out 2015 night to 0.138″. Both detections match stellar PSFs (FWHM ratios 0.81 and 1.20; peak ratios 1.38 and 0.90) on blank opposite-night sky (ap SNR −0.39 and −2.41), with 0/1,271 non-wrapping sky controls, 1/10,000 empirical 1σ-LOV pair-match trials, and combined FAP<10⁻⁷. Ultra-red colors (g−r=+1.03 in 2026 vs. +0.98±0.23 in 2015) yield 0.004 mag 11-year H_V parity (6.323 vs. 6.327); MPC's H_MPC=5.68 is biased bright by 0.64 mag from red i/z/y bands, whereas calibrated H_V=6.32 implies D=162–361 km for p_V=0.20–0.04 (vs. 217–486 km from H_MPC).

## Discussion
This recovery locks two oppositions; the other eight 2015 CFHT exposures placed 2026 FS35 off the northern mosaic edge, and 1814339p sits 29.8 px (5.58″) inside the ccd04 active area. A PS1 catalog entry 1.32″ from the 2015-06-12 position is a single-epoch y-band artifact (nDet=1, qualityFlag=32), with blank PS1 and DR10 pixels at both epochs. Archival 2013–2019 DECam frames (including 37×40 s 2014 VR and 2016 z) plus two 2014-04-02 Subaru/HSC g exposures offer a clear next test for a third-opposition lock alongside MPC ADES submission (`2026_FS35_568_ades2022.psv`).
