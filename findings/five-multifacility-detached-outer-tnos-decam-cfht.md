---
id: five-multifacility-detached-outer-tnos-decam-cfht
name: "2026 EJ177, 2026 EZ177, 2025 OO343, 2026 HX26, and 2025 LV5"
batch_count: 5
short_description: "Archival DECam and CFHT pixels with ITF tracklets lock 3–5 opp (7.03–13.30 yr) multi-facility orbits for five TNOs"
claim: "Thirteen newly measured Gaia DR3-anchored archival DECam (W84; 12 pixels) and CFHT/MegaCam (568; 1 pixel) detections combined with five unlinked MPC Isolated Tracklet File entries (Subaru/HSC T09 H350546; KPNO Mayall 695 MA59624; DECam W84 Fi1f1Iu, S011497, and Hw1M1KE) upgrade five single-opposition Rubin Observatory (X05) trans-Neptunian worlds (2026 EJ177, 2026 EZ177, 2025 OO343, 2026 HX26, and 2025 LV5) to three- to five-opposition orbits spanning 7.025–13.297 yr (105 observations, global 10-body 1D RMS 0.0643–0.1387″, new-pixel 1D RMS 0.0215–0.1061″, all 20 cold-start LOOpO holdouts 0.44σ–2.38σ), led by bright detached 4-opp 2026 EJ177 (H_MPC = 6.20, H_V = 6.59, q = 46.1934 ± 0.0042 AU, i = 19.8822°), 5-opp four-facility detached 2026 EZ177 (q = 42.4326 ± 0.0027 AU across 568+695+W84+X05), and high-inclination outer/near-ETNO 2025 OO343 (a = 75.2285 ± 0.0156 AU, Q = 113.17 AU, i = 25.7158°)."
claim_type: precovery
status: candidate
kind: trans-neptunian-object
uat:
  - "Trans-Neptunian objects"
  - "Kuiper belt"
  - "Orbit determination"
moving: true
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
github:
  - "nnnvs"
affiliation: "Independent Researcher"
orcid: "0009-0007-9457-0096"
discovered_date: "2026-12-18"
viewer: solar-orbit
coords:
  ra_deg: 234.9844831
  dec_deg: 0.9289208
  epoch_mjd: 61220.09557438
identifiers:
  - "2026 EJ177"
  - "K26EH7J"
  - "H350546"
  - "RL025d7"
  - "2026 EZ177"
  - "K26EH7Z"
  - "MA59624"
  - "RL025Pf"
  - "2025 OO343"
  - "K25OY3O"
  - "Fi1f1Iu"
  - "RL00TS3"
  - "RL01yAr"
  - "2026 HX26"
  - "K26H26X"
  - "S011497"
  - "RL025MK"
  - "2025 LV5"
  - "K25L05V"
  - "Hw1M1KE"
  - "RL00jqm"
images:
  cutout: findings/assets/five-multifacility-detached-outer-tnos-decam-cfht/hero.webp
  cutout_label: "Archival DECam (W84) and CFHT/MegaCam (568) pixel recoveries versus blank Legacy Survey DR10 static sky (16″ × 16″, N-up, E-left)"
  figure: findings/assets/five-multifacility-detached-outer-tnos-decam-cfht/orbits.webp
  figure_label: "Barycentric (a, q), (a, i), and cold-start LOOpO Mahalanobis residuals across all 5 locks and 20 oppositions"
  crosshair: false
  fov_arcsec: 16
  scale_label: "16″ × 16″ per panel (North up, East left)"
summary_rows:
  - label: objects
    value: "5 TNOs (62–319 km)"
    dim: "H_V 6.59–8.40 · 2026 EJ177, 2026 EZ177, 2025 OO343, 2026 HX26, 2025 LV5"
  - label: arc upgrade
    value: "1 → 3–5 opp (7.025–13.297 yr)"
    dim: "67 X05 + 25 ITF (695/T09/W84) + 13 strict-purity pixels (12 W84 + 1 CFHT 568)"
  - label: lead orbits
    value: "q 46.19 & 42.43 AU · a 75.23 AU"
    dim: "2026 EJ177 (H_MPC 6.20, i 19.88°); 4-fac 2026 EZ177; 2025 OO343 (Q 113.17 AU, i 25.72°)"
  - label: astrometry
    value: "global RMS 0.0643–0.1387″"
    dim: "new-pixel 1D RMS 0.0215–0.1061″ · 20/20 cold-start LOOpO 0.44σ–2.38σ"
  - label: controls
    value: "13/13 DR10 blank · 25/25 WAMO I"
    dim: "2 nearby MBAs disclosed · 6/6 ADES 2022 PSVs dry-run & lint clean"
viewer_data:
  export_pill: "5 TNOs · 3–5 opp · DECam + CFHT + Subaru + KPNO + Rubin"
  orbits_file: findings/code/five-multifacility-detached-outer-tnos-decam-cfht/orbits_5gold.csv
  el:
    a: 47.528309
    e: 0.028086
    i: 19.882234
    node: 153.116043
    peri: 340.036830
    M0: 97.336493
    n: 0.00301000
    epoch: 2461147.846213
  obs_jd: [2456882.491064, 2457109.811794, 2457574.76806, 2457574.78282, 2457574.81331, 2457574.82692, 2457574.83779, 2461100.862276, 2461138.87692, 2461156.813905, 2461156.814376, 2461161.720167, 2461180.76298, 2461198.690956, 2461199.711492, 2461211.638035, 2461220.563739, 2461220.595574]
  nights:
    - [2456882.491064, 0, "W84"]
    - [2457109.811794, 0, "W84"]
    - [2457574.76806, 0, "T09"]
    - [2457574.78282, 0, "T09"]
    - [2457574.81331, 0, "T09"]
    - [2457574.82692, 0, "T09"]
    - [2457574.83779, 0, "T09"]
    - [2461100.862276, 1, "X05"]
    - [2461138.87692, 1, "X05"]
    - [2461156.813905, 1, "X05"]
    - [2461156.814376, 1, "X05"]
    - [2461161.720167, 1, "X05"]
    - [2461180.76298, 1, "X05"]
    - [2461198.690956, 1, "X05"]
    - [2461199.711492, 1, "X05"]
    - [2461211.638035, 1, "X05"]
    - [2461220.563739, 1, "X05"]
    - [2461220.595574, 1, "X05"]
reproduce:
  command: "python3 -I -W error findings/code/five-multifacility-detached-outer-tnos-decam-cfht/verify.py"
  repo: null
  data_inputs: "Public NOIRLab DECam InstCal single-CCD FITS (W84; programs 2014B-0404, 2015A-0371, 2016A-0189, 2019A-0337, 2021A-0117, 2022A-246202, 2022A-597406, 2026B-483149), CADC CFHT/MegaCam calibrated FITS (568; program 18BH09, obs 2368191), live MPC get-obs (X05) and Isolated Tracklet File (T09 H350546; 695 MA59624; W84 Fi1f1Iu, S011497, Hw1M1KE), Gaia DR3, Legacy Survey DR10, and IMCCE SkyBoT."
  files:
    - path: findings/code/five-multifacility-detached-outer-tnos-decam-cfht/verify.py
      label: "Pure-stdlib 10-body verifier recomputing all 5 orbits, 105 residuals, LOOpO holdouts, H_V photometry, and 6 ADES PSVs"
    - path: findings/code/five-multifacility-detached-outer-tnos-decam-cfht/orbits_5gold.csv
      label: "Full-precision (>=6 decimal) DOP853 barycentric elements, uncertainties, RMS, chi2/dof, H_V, and diameter bounds"
    - path: findings/code/five-multifacility-detached-outer-tnos-decam-cfht/astrometry_5gold.csv
      label: "All 105 observations across 568, 695, T09, W84, and X05 with 10-body O − C residuals and topocentric vectors"
    - path: findings/code/five-multifacility-detached-outer-tnos-decam-cfht/summary_5gold.json
      label: "Full-precision states, cold-start LOOpO holdouts, pixel/WCS/DR10 metrics, MBA disclosures, and MPC dry-run receipts"
    - path: findings/code/five-multifacility-detached-outer-tnos-decam-cfht/2026_EJ177_W84.psv
      label: "ADES 2022 PSV for 2 DECam W84 precovery pixels of 2026 EJ177 (dry-run validated)"
    - path: findings/code/five-multifacility-detached-outer-tnos-decam-cfht/2026_EZ177_W84.psv
      label: "ADES 2022 PSV for 2 DECam W84 precovery pixels of 2026 EZ177 (dry-run validated)"
    - path: findings/code/five-multifacility-detached-outer-tnos-decam-cfht/2026_EZ177_568.psv
      label: "ADES 2022 PSV for 1 CFHT/MegaCam 568 precovery pixel of 2026 EZ177 (dry-run validated)"
    - path: findings/code/five-multifacility-detached-outer-tnos-decam-cfht/2025_OO343_W84.psv
      label: "ADES 2022 PSV for 2 DECam W84 precovery pixels of 2025 OO343 (dry-run validated)"
    - path: findings/code/five-multifacility-detached-outer-tnos-decam-cfht/2026_HX26_W84.psv
      label: "ADES 2022 PSV for 2 DECam W84 precovery pixels of 2026 HX26 (dry-run validated)"
    - path: findings/code/five-multifacility-detached-outer-tnos-decam-cfht/2025_LV5_W84.psv
      label: "ADES 2022 PSV for 4 DECam W84 precovery/recovery pixels of 2025 LV5 (dry-run validated)"
credit:
  observed_by: "NSF-DOE Vera C. Rubin Observatory (X05); CTIO Blanco 4 m / DECam (W84; programs 2014B-0404, 2015A-0371, 2016A-0189, 2019A-0337, 2021A-0117, 2022A-246202, 2022A-597406, 2026B-483149; ITF Fi1f1Iu, S011497, Hw1M1KE); CFHT 3.6 m / MegaCam (568; program 18BH09); Subaru/HSC (T09; ITF H350546); KPNO Mayall 4 m (695; ITF MA59624)"
  measured_by: "Public MPC X05, T09, 695, and W84 ITF astrometry as archived; 13 newly measured Gaia DR3-anchored DECam (W84) and CFHT/MegaCam (568) pixel detections by Nikhil Vinay Sharma"
  found_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent Researcher)"
data:
  survey: "NOIRLab DECam (W84) + CADC CFHT/MegaCam (568) + MPC Rubin (X05), Subaru/HSC (T09), KPNO Mayall (695), & ITF + Gaia DR3 + Legacy Survey DR10"
  release: "Public DECam InstCal CCDs, CADC CFHT/MegaCam calibrated frames, live MPC get-obs/WAMO/ITF/distant_extended.json.gz, Gaia DR3, Legacy Survey DR10, and IMCCE SkyBoT as of 2026-12-18"
  usage_rules: "100% public open-archive data (NOIRLab, CADC, MPC, Gaia DR3, Legacy Survey DR10)."
known_check:
  date: "2026-12-18"
  sources:
    - "Live MPC get-obs and distant_extended.json.gz (10,060 distant bodies): all five targets strictly 1-opp only"
    - "Live MPC WAMO on H350546 (T09, n=5), MA59624 (695, n=2), Fi1f1Iu (W84, n=3), S011497 (W84, n=3), and Hw1M1KE (W84, n=12): 25/25 lines strictly status 'I' with iau_desig null"
    - "IMCCE SkyBoT 60″ cones across all 18 archival pixel and ITF epochs: 0 known TNOs within 60″; two nearby non-contaminating MBAs disclosed ((256651) 2007 WZ57 at 6.22″–7.63″ W on 2025 LV5 2021-09-05; 2012 VA13 at 13.26″ on 2026 EZ177 2015-02-24)"
    - "SkyDex repository (origin/main 47177546) and live open PRs, GCT-407 (467 rows, pole + exact 1-param M0 check), arXiv:2611.38833v1, arXiv:2611.14330v5, and live arXiv/Zenodo APIs"
  result: "0 prior claims across all checked catalogs, preprints, and repositories; all five targets remain single-opposition at the MPC and all five ITF tracklets remain unlinked (status I)."
reported_to: "not yet"
---

## Plain-language summary

Thirteen archival DECam and CFHT/MegaCam pixel detections linked with five unlinked Isolated Tracklet File entries lock 7.0–13.3 year orbits across 3–5 oppositions for five 62–319 km Kuiper belt worlds, led by bright detached 2026 EJ177 (q = 46.19 AU), four-facility 2026 EZ177, and high-inclination 2025 OO343 (Q = 113.17 AU).

## Introduction

Multi-opposition baselines break distance-eccentricity degeneracies in single-season Rubin (X05) trans-Neptunian object (TNO) orbits, separating detached bodies (q > 40 AU) from eccentric outer worlds.

## Methods

We linked public Rubin (X05) astrometry with unlinked Subaru/HSC (T09), KPNO (695), and DECam (W84) Isolated Tracklet File (ITF) entries, then extracted NOIRLab DECam InstCal and CADC CFHT/MegaCam CCDs. Each frame was re-anchored to Gaia DR3 (quadratic WCS, LOO 0.0089–0.0395″) at mid-exposure UTC, morphology-vetted (ellipticity 0.118–0.419, SNR 5.73–27.69), and verified blank across Legacy Survey DR10 (g/r/i/z). Weighted 10-body (Sun, eight planets, Pluto) DOP853 fits with IAU 2006A parallax and light-time iteration passed cold-start Leave-One-Opposition-Out (LOOpO) holdouts on every opposition.

## Results

All five TNOs lock with 2–4 archival pixels each, 0.0643–0.1387″ global 1D RMS, 0.0215–0.1061″ new-pixel RMS, χ²/dof 0.455–0.890, and all 20 cold-start LOOpO holdouts within 0.44σ–2.38σ.

| Object (ITF) | Opps & Facilities (Arc) | N | Bary. a / e / q / Q / i | RMS_1D (New) | H_V (D, p_V 0.20–0.04) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 2026 EJ177 (H350546) | 4-opp T09+W84+X05 (11.877 yr) | 18 | 47.5283 / 0.02809 / 46.1934 / 48.86 / 19.8822° | 0.0661″ (0.0215″) | 6.59 (143–319 km) |
| 2026 EZ177 (MA59624) | 5-opp 568+695+W84+X05 (13.297 yr) | 17 | 45.4061 / 0.06549 / 42.4326 / 48.38 / 3.0430° | 0.1199″ (0.1061″) | 7.16 (110–246 km) |
| 2025 OO343 (Fi1f1Iu) | 3-opp W84+X05 (10.982 yr) | 17 | 75.2285 / 0.50435 / 37.2873 / 113.17 / 25.7158° | 0.1096″ (0.0360″) | 7.84 (80–180 km) |
| 2026 HX26 (S011497) | 4-opp W84+X05 (12.290 yr) | 20 | 59.7603 / 0.41688 / 34.8473 / 84.67 / 10.3579° | 0.0643″ (0.0634″) | 8.40 (62–139 km) |
| 2025 LV5 (Hw1M1KE) | 4-opp W84+X05 (7.025 yr) | 33 | 47.7630 / 0.30096 / 33.3885 / 62.14 / 14.5007° | 0.1387″ (0.0752″) | 7.29 (104–232 km) |

DECam r frames (7.25σ; 2015 LOOpO 0.058″) lock bright detached 2026 EJ177 (H_MPC 6.20); DECam VR (5.73σ, 14.98σ) plus CFHT gri/w (7.24σ) lock 5-opp 2026 EZ177 (archival LOOpO 0.173–0.330″); bright DECam VR frames (22.14σ/27.69σ, V = 23.51/23.49, 24 h shift) lock 2025 OO343; W84 g/r frames lock 2026 HX26 (0.170″/0.151″); four W84 frames (2021 triplet + 2026 i, 0.047″) lock 2025 LV5.

## Discussion

SkyBoT found zero TNO interlopers within 60″ and two nearby non-contaminating main-belt asteroids: (256651) 2007 WZ57 at 6.22″–7.63″ W of 2025 LV5 on 2021-09-05 (receding off-frame West) and 2012 VA13 at 13.26″ from 2026 EZ177 on 2015-02-24 (outside cutout). All six ADES 2022 PSVs passed `submit_psv_test` dry-run validation and strict linting (0 errors, 0 warnings) and are ready for live MPC submission; `verify.py` reproduces all results offline.
