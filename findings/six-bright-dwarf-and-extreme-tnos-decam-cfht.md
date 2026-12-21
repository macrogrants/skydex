---
id: six-bright-dwarf-and-extreme-tnos-decam-cfht
name: "Six Bright Dwarf and Extreme TNO Orbit Locks"
batch_count: 6
short_description: "Archival DECam and CFHT images lock 4–12 year orbits for six distant icy worlds, including a dwarf-planet candidate"
claim: "Twenty-six Gaia DR3-anchored archival DECam (W84) and CFHT (568) detections lock 4.0–12.1 year, 3–7 opposition orbits for six unclaimed trans-Neptunian objects, led by dwarf-planet candidate 2025 LK15 (H_MPC 4.58; red-TNO H_V 4.93 ± 0.05, 307–686 km) and detached extreme TNO 2024 FX28 (a = 192.21 ± 0.06 AU, q = 45.073 ± 0.001 AU, Q = 339.3 AU, i = 27.06°)."
claim_type: precovery
kind: trans-neptunian-precovery
uat:
  - "Trans-Neptunian objects"
  - "Dwarf planets"
  - "Detached objects"
  - "Orbit determination"
moving: true
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
affiliation: "Independent Researcher"
orcid: "0009-0007-9457-0096"
discovered_date: "2026-12-19"
viewer: solar-orbit
coords:
  ra_deg: 289.926086
  dec_deg: -42.983658
  epoch_mjd: 59759.361766
identifiers:
  - "2025 LK15"
  - "K25L15K"
  - "2024 FX28"
  - "K24F28X"
  - "2019 EP10"
  - "K19E10P"
  - "2015 HT198"
  - "K15HJ8T"
  - "2014 HC211"
  - "K14HL1C"
  - "2017 FC261"
  - "K17FQ1C"
images:
  crosshair: false
  fov_arcsec: 13.9
  scale_label: "13.9″ × 13.9″ North-up East-left (Science | DR10 ref)"
  cutout_label: "Archival DECam (W84) and CFHT (568) detections paired with blank off-epoch Legacy Survey DR10 sky for all six TNOs"
  cutouts:
    - src: findings/assets/six-bright-dwarf-and-extreme-tnos-decam-cfht/2025_lk15.webp
      label: "2025 LK15 · Dwarf-planet candidate · 2022 W84 g (SNR 39.7 & 33.5) vs DR10 r"
    - src: findings/assets/six-bright-dwarf-and-extreme-tnos-decam-cfht/2024_fx28.webp
      label: "2024 FX28 · Detached ETNO (a 192.2 AU, q 45.1 AU) · 2018 r & 2021 i vs DR10"
    - src: findings/assets/six-bright-dwarf-and-extreme-tnos-decam-cfht/2019_ep10.webp
      label: "2019 EP10 · 7-opp multi-facility lock · 2022 CFHT 568 w & 2024 W84 VR vs DR10"
    - src: findings/assets/six-bright-dwarf-and-extreme-tnos-decam-cfht/2015_ht198.webp
      label: "2015 HT198 · Bright 7:4 resonant/classical · 2017 W84 VR & 2019 i vs DR10"
    - src: findings/assets/six-bright-dwarf-and-extreme-tnos-decam-cfht/2014_hc211.webp
      label: "2014 HC211 · High-q detached TNO (q 41.9 AU) · 2021 i & 2019 i vs DR10"
    - src: findings/assets/six-bright-dwarf-and-extreme-tnos-decam-cfht/2017_fc261.webp
      label: "2017 FC261 · High-i scattered TNO (i 33.3°) · 2018 r & 2023 r vs DR10"
summary_rows:
  - label: "Sample"
    value: "6 TNOs (26 archival obs)"
    dim: "3–7 oppositions · 4.0–12.1 yr arcs"
  - label: "Lead dwarf (2025 LK15)"
    value: "H_V 4.93 ± 0.05 (307–686 km)"
    dim: "H_MPC 4.58 · W84 g & Rubin Lg ΔH_g = 0.035 mag"
  - label: "Extreme TNO (2024 FX28)"
    value: "a 192.21 AU · q 45.073 AU"
    dim: "Q 339.3 AU · i 27.06° · 6-opp 9.11 yr arc"
  - label: "Astrometry"
    value: "Archival RMS 0.024″–0.091″"
    dim: "Gaia DR3 tied · 22 ADES PSVs · χ²/dof 0.24–0.80"
  - label: "Validation"
    value: "Branch shifts ≤ 1.10σ"
    dim: "Cold-start LOOOs clean · 0 SkyBoT/ITF hits"
viewer_data:
  el:
    a: 43.709611
    e: 0.1139936
    i: 22.742154
    node: 346.065632
    peri: 243.590707
    M0: 48.406386
    n: 0.00341295
    epoch: 2461156.881212
  obs_jd:
    - 2459759.862567
    - 2459838.549793
    - 2460835.869011
    - 2460836.870116
    - 2460836.896444
    - 2461154.877525
    - 2461154.877995
    - 2461156.881212
    - 2461157.868330
    - 2461191.755912
    - 2461191.757302
    - 2461199.762695
    - 2461205.735384
    - 2461228.778861
    - 2461228.805497
  orbits_file: findings/code/six-bright-dwarf-and-extreme-tnos-decam-cfht/orbits.csv
  orbits:
    - { label: "2025 LK15", a: 43.709611, e: 0.1139936, i: 22.742154, node: 346.065632, peri: 243.590707, color: "#38bdf8" }
    - { label: "2024 FX28", a: 192.207361, e: 0.7654963, i: 27.063964, node: 348.847463, peri: 150.892907, color: "#f59e0b" }
    - { label: "2019 EP10", a: 44.114067, e: 0.1037605, i: 21.097726, node: 166.359268, peri: 149.652616, color: "#34d399" }
    - { label: "2015 HT198", a: 43.591848, e: 0.0844730, i: 11.616379, node: 295.051622, peri: 77.461647, color: "#a78bfa" }
    - { label: "2014 HC211", a: 46.296566, e: 0.0945250, i: 17.186427, node: 16.901639, peri: 11.009799, color: "#fb7185" }
    - { label: "2017 FC261", a: 65.897464, e: 0.4730010, i: 33.338664, node: 192.028845, peri: 275.250697, color: "#facc15" }
reproduce:
  command: "python3 -I -W error findings/code/six-bright-dwarf-and-extreme-tnos-decam-cfht/verify.py"
  repo: null
  data_inputs: "Public CTIO/DECam (W84) InstCal FITS via NOIRLab Astro Data Lab, CFHT/MegaCam (568) archival FITS via CADC, live IAU MPC astrometry (X05/W84), ESA Gaia DR3, Legacy Survey DR10, and IMCCE SkyBoT."
  files:
    - path: findings/code/six-bright-dwarf-and-extreme-tnos-decam-cfht/verify.py
      label: "Zero-dependency stdlib verifier checking all 22 PSVs, 6 orbits, 152 residuals, photometry, and LOOO diagnostics"
    - path: findings/code/six-bright-dwarf-and-extreme-tnos-decam-cfht/orbits.csv
      label: "10-body barycentric orbital elements (>=6 decimals) and uncertainties for all 6 TNOs"
    - path: findings/code/six-bright-dwarf-and-extreme-tnos-decam-cfht/catalog.csv
      label: "Per-object summary of oppositions, arcs, RMS, chi2/dof, branch shifts, LOOO, and photometry"
    - path: findings/code/six-bright-dwarf-and-extreme-tnos-decam-cfht/pixels.csv
      label: "All 26 Gaia DR3-anchored archival DECam (W84) and CFHT (568) detections with exposure and PSF metadata"
    - path: findings/code/six-bright-dwarf-and-extreme-tnos-decam-cfht/residuals.csv
      label: "All 152 per-observation O-C residuals (126 MPC + 26 archival) from 10-body barycentric fits"
    - path: findings/code/six-bright-dwarf-and-extreme-tnos-decam-cfht/looo_and_diagnostics.json
      label: "Cold-start LOOO holdouts, seed branch shifts, 2024 FX28 no-2024 fit, and 2025 LK15 5-band photometry"
    - path: findings/code/six-bright-dwarf-and-extreme-tnos-decam-cfht/psvs/2025_LK15_W84_2022_g1_ades2022.psv
      label: "ADES 2022 PSV: 2025 LK15 W84 2022-09-16 g"
    - path: findings/code/six-bright-dwarf-and-extreme-tnos-decam-cfht/psvs/2025_LK15_W84_2022_g2_ades2022.psv
      label: "ADES 2022 PSV: 2025 LK15 W84 2022-06-29 g"
    - path: findings/code/six-bright-dwarf-and-extreme-tnos-decam-cfht/psvs/2024_FX28_W84_2017_g3_ades2022.psv
      label: "ADES 2022 PSV: 2024 FX28 W84 2017-04-22 g"
    - path: findings/code/six-bright-dwarf-and-extreme-tnos-decam-cfht/psvs/2024_FX28_W84_2018_g2_ades2022.psv
      label: "ADES 2022 PSV: 2024 FX28 W84 2018-03-15 r"
    - path: findings/code/six-bright-dwarf-and-extreme-tnos-decam-cfht/psvs/2024_FX28_W84_2020_2021_g1_ades2022.psv
      label: "ADES 2022 PSV: 2024 FX28 W84 2020–2021 i (4 obs)"
    - path: findings/code/six-bright-dwarf-and-extreme-tnos-decam-cfht/psvs/2019_EP10_W84_2015_g3_ades2022.psv
      label: "ADES 2022 PSV: 2019 EP10 W84 2015-04-17 r"
    - path: findings/code/six-bright-dwarf-and-extreme-tnos-decam-cfht/psvs/2019_EP10_W84_2017_g2_ades2022.psv
      label: "ADES 2022 PSV: 2019 EP10 W84 2017-03-01 r"
    - path: findings/code/six-bright-dwarf-and-extreme-tnos-decam-cfht/psvs/2019_EP10_W84_2018_g5_ades2022.psv
      label: "ADES 2022 PSV: 2019 EP10 W84 2018-02-23 r"
    - path: findings/code/six-bright-dwarf-and-extreme-tnos-decam-cfht/psvs/2019_EP10_568_2022_g1_ades2022.psv
      label: "ADES 2022 PSV: 2019 EP10 CFHT 568 2022-02-25 w"
    - path: findings/code/six-bright-dwarf-and-extreme-tnos-decam-cfht/psvs/2019_EP10_W84_2024_g4_ades2022.psv
      label: "ADES 2022 PSV: 2019 EP10 W84 2024-03-17 VR"
    - path: findings/code/six-bright-dwarf-and-extreme-tnos-decam-cfht/psvs/2015_HT198_W84_2017_g1_ades2022.psv
      label: "ADES 2022 PSV: 2015 HT198 W84 2017-05-01 VR"
    - path: findings/code/six-bright-dwarf-and-extreme-tnos-decam-cfht/psvs/2015_HT198_W84_2019_g4_ades2022.psv
      label: "ADES 2022 PSV: 2015 HT198 W84 2019-07-15 z"
    - path: findings/code/six-bright-dwarf-and-extreme-tnos-decam-cfht/psvs/2015_HT198_W84_2019_g5_ades2022.psv
      label: "ADES 2022 PSV: 2015 HT198 W84 2019-02-26 i"
    - path: findings/code/six-bright-dwarf-and-extreme-tnos-decam-cfht/psvs/2015_HT198_W84_2023_g2_ades2022.psv
      label: "ADES 2022 PSV: 2015 HT198 W84 2023-06-16 g"
    - path: findings/code/six-bright-dwarf-and-extreme-tnos-decam-cfht/psvs/2015_HT198_W84_2024_g3_ades2022.psv
      label: "ADES 2022 PSV: 2015 HT198 W84 2024-01-29 i"
    - path: findings/code/six-bright-dwarf-and-extreme-tnos-decam-cfht/psvs/2014_HC211_W84_2019_g1_ades2022.psv
      label: "ADES 2022 PSV: 2014 HC211 W84 2019-05-13 i (2 obs)"
    - path: findings/code/six-bright-dwarf-and-extreme-tnos-decam-cfht/psvs/2014_HC211_W84_2021_g3_ades2022.psv
      label: "ADES 2022 PSV: 2014 HC211 W84 2021-05-02 i"
    - path: findings/code/six-bright-dwarf-and-extreme-tnos-decam-cfht/psvs/2014_HC211_W84_2023_g2_ades2022.psv
      label: "ADES 2022 PSV: 2014 HC211 W84 2023-04-16 r"
    - path: findings/code/six-bright-dwarf-and-extreme-tnos-decam-cfht/psvs/2017_FC261_W84_2018_g4_ades2022.psv
      label: "ADES 2022 PSV: 2017 FC261 W84 2018-03-12 r"
    - path: findings/code/six-bright-dwarf-and-extreme-tnos-decam-cfht/psvs/2017_FC261_W84_2019_g1_ades2022.psv
      label: "ADES 2022 PSV: 2017 FC261 W84 2019-02-16 i"
    - path: findings/code/six-bright-dwarf-and-extreme-tnos-decam-cfht/psvs/2017_FC261_W84_2020_g2_ades2022.psv
      label: "ADES 2022 PSV: 2017 FC261 W84 2020-02-07 i"
    - path: findings/code/six-bright-dwarf-and-extreme-tnos-decam-cfht/psvs/2017_FC261_W84_2023_g3_ades2022.psv
      label: "ADES 2022 PSV: 2017 FC261 W84 2023-03-02 r"
credit:
  observed_by: "CTIO/DECam (W84; NOIRLab Astro Data Lab proposals 2014B-0404, 2017A-0389, 2018A-0273, 2019A-0272, 2019A-0305, 2020A-0399, 2021A-0149, 2024A-463033), CFHT/MegaCam (568; CADC proposal 22AH14, PI R. Wainscoat), and Vera C. Rubin Observatory (X05; IAU MPC)"
  measured_by: "Public Rubin X05 and discovery W84 astrometry as archived at IAU MPC; Gaia DR3-registered archival DECam W84 and CFHT 568 astrometry by Nikhil Vinay Sharma"
  found_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent Researcher)"
data:
  survey: "CTIO/DECam (NOIRLab Astro Data Lab), CFHT/MegaCam (CADC), Vera C. Rubin Observatory (IAU MPC), Gaia DR3, and Legacy Survey DR10"
  release: "Public archival exposures, live MPC astrometry, Distant.txt, ITF, Gaia DR3, DR10, and SkyBoT as of 2026-12-19"
  usage_rules: "100% public archival data (NOIRLab, CADC, IAU MPC, ESA Gaia DR3, Legacy Survey DR10)."
known_check:
  date: "2026-12-19"
  sources:
    - "Live MPC get-obs, Distant.txt (10,320 objects), and ITF (8.93M lines): 0 overlapping archival oppositions, 0 duplicate split-arc collisions within 5°–25°, and 0 ITF matches within 120″ (±2 d)"
    - "Live SkyDex main and open PRs (designation + coordinate scans across 932 TNO files), arXiv, Zenodo, and Rubin Community: 0 prior claims for all 6 objects"
    - "Live IMCCE SkyBoT 600″ topocentric queries across all 26 archival epochs: 0 interlopers within 15″"
  result: "All 6 objects and all 26 archival precovery detections are novel and unclaimed."
reported_to: "not yet"
---

## Plain-language summary

We recovered 26 archival sightings in public DECam and CFHT images that lock 4–12 year orbits for six trans-Neptunian objects recently observed by Rubin Observatory. The batch features bright dwarf-planet candidate 2025 LK15 (~307–686 km) and ultra-extreme detached world 2024 FX28, reaching 339 AU from the Sun while staying beyond 45 AU.

## Introduction

Two-opposition trans-Neptunian objects (TNOs) recovered by Rubin Observatory often retain wide orbital uncertainties that hinder dynamical classification and occultation targeting. Multi-year archival precoveries turn sparse arcs into precision multi-opposition orbits.

## Methods

We searched public CTIO/DECam (W84, NOIRLab) and CFHT/MegaCam (568, CADC) exposures for unclaimed bright (H ≤ 6.6) and detached or extreme TNOs, measuring 26 detections across 2015–2024. Each CCD was tied to Gaia DR3 stars (20–110 stars, leave-one-out 0.009″–0.043″), verified blank in orthogonal Legacy Survey DR10 sky and IMCCE SkyBoT (0 interlopers < 15″), packaged into 22 strict-public ADES 2022 PSVs, and fit cold-start with 126 live MPC observations using a 10-body barycentric integrator.

## Results

All six TNOs upgrade from 2 to 3–7 oppositions (4.02–12.08 yr arcs) with archival pixel RMS 0.024″–0.091″, χ²/dof = 0.24–0.80, and seed branch shifts ≤ 1.10σ. Highlights include 2025 LK15 (two 2022 W84 g detections, SNR 39.7 and 33.5), detached extreme TNO 2024 FX28 (a = 192.21 ± 0.06 AU, q = 45.073 ± 0.001 AU, Q = 339.3 AU, i = 27.06°), and 7-opposition three-facility lock 2019 EP10 (W84 + 568 + X05).

|Object|Opps (Arc)|Bary. a (AU)|q / Q (AU)|i (°)|PIX RMS / χ²/dof|
|:---|:---|:---|:---|:---|:---|
|2025 LK15|3 (4.02 yr)|43.7096 ± 0.0007|38.727 / 48.692|22.742|0.024″ / 0.80|
|2024 FX28|6 (9.11 yr)|192.207 ± 0.057|45.073 / 339.341|27.064|0.050″ / 0.73|
|2019 EP10|7 (11.11 yr)|44.1141 ± 0.0021|39.537 / 48.691|21.098|0.057″ / 0.76|
|2015 HT198|6 (11.20 yr)|43.5918 ± 0.0007|39.910 / 47.274|11.616|0.091″ / 0.53|
|2014 HC211|5 (12.08 yr)|46.2966 ± 0.0030|41.920 / 50.673|17.186|0.090″ / 0.53|
|2017 FC261|6 (9.16 yr)|65.8975 ± 0.0064|34.728 / 97.067|33.339|0.075″ / 0.24|

## Discussion

For 2025 LK15, live MPC catalogs give H_MPC = 4.58 (discovery H_V = 4.70, D = 341–763 km at p_V = 0.20–0.04), but 7/13 Rubin observations are Ly-band (plus 1 Lz) where solar-like offsets bias H_MPC bright by ~0.35 mag; red-TNO colors (g − r = +0.74) unify all 15 five-band observations at H_V = 4.93 ± 0.05 (D = 307–686 km), with 2022 W84 g (21.52, 21.66) matching Rubin Lg (21.656) to ΔH_g = 0.035 mag. For 2024 FX28, two legacy 2024 W84 discovery points carry 0.555″ and 0.342″ residuals; excluding 2024, our 2017–2021 W84 plus 2026 X05 fit yields a = 192.205 AU, RMS_1D = 0.0584″, and all cold-start LOOOs ≤ 1.75σ. Four archival frames (across three objects) imprint same-band DR10 self-coadd ghosts while remaining blank in orthogonal bands; formal MPC submission and optical/NIR photometry will finalize ephemerides and albedos.
