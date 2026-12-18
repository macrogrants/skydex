---
id: five-extreme-detached-tnos-decam-multifacility
name: "2026 EO139, 2015 FN494, 2026 DT67, 2026 FW37, and 2026 GT132"
batch_count: 5
short_description: "Archival DECam pixels and ITF tracklets lock 3–6 opp orbits (2.20–24.28 yr) for five TNOs, led by two a > 117 AU ETNOs"
claim: "Seventeen newly measured Gaia DR3-anchored archival DECam (W84) pixel detections combined with five unlinked MPC Isolated Tracklet File entries (KPNO Mayall 695 MB48734; Subaru/HSC T09 H275909, s241532, and H284296 [MPC alias RL025bC]; DECam W84 RL021SJ) upgrade five single-opposition Rubin (X05) and Subaru/HSC (T09) trans-Neptunian worlds (2026 EO139, 2015 FN494, 2026 DT67, 2026 FW37, and 2026 GT132) to three- to six-opposition orbits spanning 2.198–24.276 yr (117 observations, global 10-body 1D RMS 0.0629–0.1663″, new W84 1D RMS 0.0230–0.1594″), led by two extreme high-inclination TNOs (detached 6-opp 2026 EO139 with a = 117.2812 ± 0.0193 AU, q = 41.4049 AU, Q = 193.16 AU, i = 34.0383°, and 3-opp 2015 FN494 with a = 120.3484 ± 0.0520 AU, Q = 202.91 AU, i = 32.2752°), bright 5-opp Plutino 2026 DT67 (H_V = 6.70), and detached 4-opp KBO 2026 GT132 (q = 41.8232 AU)."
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
  ra_deg: 163.3063826
  dec_deg: -12.0139890
  epoch_mjd: 61180.06157591
identifiers:
  - "2026 EO139"
  - "K26ED9O"
  - "MB48734"
  - "2015 FN494"
  - "K15Fn4N"
  - "H275909"
  - "2026 DT67"
  - "K26D67T"
  - "s241532"
  - "2026 FW37"
  - "K26F37W"
  - "RL021SJ"
  - "2026 GT132"
  - "K26GD2T"
  - "H284296"
  - "RL025bC"
images:
  cutout: findings/assets/five-extreme-detached-tnos-decam-multifacility/hero.webp
  cutout_label: "Spotless archival DECam (W84) pixel recoveries versus blank Legacy Survey DR10 static sky (16″ × 16″, N-up, E-left)"
  figure: findings/assets/five-extreme-detached-tnos-decam-multifacility/orbits.webp
  figure_label: "Barycentric (a, q), (a, i), and unclipped 10-body astrometric residuals across all 117 observations (695, T09, W84, and X05)"
  crosshair: false
  fov_arcsec: 16
  scale_label: "16″ × 16″ per panel (North up, East left)"
summary_rows:
  - label: objects
    value: "5 TNOs (53–304 km)"
    dim: "H_V 6.70–8.74 · 2026 EO139, 2015 FN494, 2026 DT67, 2026 FW37, 2026 GT132"
  - label: arc upgrade
    value: "1 → 3–6 opp (2.198–24.276 yr)"
    dim: "86 X05/T09 + 14 ITF (695/T09/W84) + 17 spotless new W84 pixels"
  - label: lead orbits
    value: "a 117.28 & 120.35 AU (i 32–34°)"
    dim: "2026 EO139 6-opp detached (q 41.40 AU, Q 193.16 AU); 2015 FN494 (Q 202.91 AU)"
  - label: astrometry
    value: "global RMS 0.0629–0.1663″"
    dim: "new W84 1D RMS 0.0230–0.1594″ · 4-5 opp LOOpO 0.054–0.597″"
  - label: controls
    value: "0 / 2,000 local ITF nulls (all 5)"
    dim: "cross-band DR10 blank · 4 frames quarantined · 5/5 ADES dry-run OK"
viewer_data:
  export_pill: "5 TNOs · 3–6 opp · two a > 117 AU ETNOs + 24.28 yr arc"
  orbits_file: findings/code/five-extreme-detached-tnos-decam-multifacility/orbits_5tnos.csv
  el:
    a: 117.281210
    e: 0.646961
    i: 34.038285
    node: 323.031269
    peri: 220.889062
    M0: 358.591580
    n: 0.00077652
    epoch: 2461152.614739
  obs_jd: [2452313.70015, 2452313.79106, 2457095.62898, 2457399.826486, 2457813.668967, 2459965.822114, 2461106.767132, 2461108.703463, 2461140.635771, 2461140.673515, 2461143.609162, 2461152.613939, 2461154.656723, 2461162.609469, 2461172.589952, 2461172.614961, 2461180.561576]
  nights:
    - [2452313.70015, 0, "695"]
    - [2452313.79106, 0, "695"]
    - [2457095.62898, 0, "W84"]
    - [2457399.826486, 0, "W84"]
    - [2457813.668967, 0, "W84"]
    - [2459965.822114, 0, "W84"]
    - [2461106.767132, 1, "X05"]
    - [2461108.703463, 1, "X05"]
    - [2461140.635771, 1, "X05"]
    - [2461140.673515, 1, "X05"]
    - [2461143.609162, 1, "X05"]
    - [2461152.613939, 1, "X05"]
    - [2461154.656723, 1, "X05"]
    - [2461162.609469, 1, "X05"]
    - [2461172.589952, 1, "X05"]
    - [2461172.614961, 1, "X05"]
    - [2461180.561576, 1, "X05"]
reproduce:
  command: "python3 -I -W error findings/code/five-extreme-detached-tnos-decam-multifacility/verify.py"
  repo: null
  data_inputs: "Public NOIRLab DECam InstCal single-CCD FITS (W84; programs 2013A-0360, 2014B-0404, 2015A-0608, 2016A-0104, 2016B-0301, 2019A-0305, 2020A-0399, 2020B-0279, 2021A-0149, 2022B-297190), live MPC get-obs (X05/T09) and Isolated Tracklet File (695 MB48734; T09 H275909, s241532, H284296/RL025bC; W84 RL021SJ), Gaia DR3, Legacy Survey DR10, and IMCCE SkyBoT."
  files:
    - path: findings/code/five-extreme-detached-tnos-decam-multifacility/verify.py
      label: "Pure-stdlib 10-body N-body verifier recomputing all 5 orbits, 117 residuals, LOOpO holdouts, H_V photometry, and ADES checks"
    - path: findings/code/five-extreme-detached-tnos-decam-multifacility/orbits_5tnos.csv
      label: "Barycentric elements (a, e, q, Q, i, node, peri, M0), uncertainties, RMS, H_V, and diameter bounds"
    - path: findings/code/five-extreme-detached-tnos-decam-multifacility/astrometry_5tnos.csv
      label: "All 117 observations across 695, T09, W84, and X05 with 10-body O − C residuals and observer vectors"
    - path: findings/code/five-extreme-detached-tnos-decam-multifacility/audit_summary.json
      label: "LOOpO holdouts, multi-Delta cold starts, 2,000-trial nulls, quarantined-frame ledger, DR10 ghost checks, and MPC dry-run receipts"
    - path: findings/code/five-extreme-detached-tnos-decam-multifacility/2026_EO139_W84_clean4.psv
      label: "Quarantine-cleaned, attribution-fixed ADES 2022 PSV for 4 spotless DECam W84 detections of 2026 EO139 (dry-run validated)"
    - path: findings/code/five-extreme-detached-tnos-decam-multifacility/2015_FN494_W84_clean3.psv
      label: "Quarantine-cleaned ADES 2022 PSV for 3 spotless DECam W84 detections of 2015 FN494 (dry-run validated)"
    - path: findings/code/five-extreme-detached-tnos-decam-multifacility/2026_DT67_W84_clean4.psv
      label: "Quarantine-cleaned, attribution-fixed ADES 2022 PSV for 4 spotless DECam W84 detections of 2026 DT67 (dry-run validated)"
    - path: findings/code/five-extreme-detached-tnos-decam-multifacility/2026_FW37_W84_clean3.psv
      label: "Spotless ADES 2022 PSV for 3 Gaia-DR3-anchored DECam W84 detections of 2026 FW37 (dry-run validated)"
    - path: findings/code/five-extreme-detached-tnos-decam-multifacility/2026_GT132_W84_clean3.psv
      label: "Spotless ADES 2022 PSV for 3 Gaia-DR3-anchored DECam W84 detections of 2026 GT132 (dry-run validated)"
credit:
  observed_by: "NSF-DOE Vera C. Rubin Observatory (X05); Subaru/HSC (T09; discovery of 2015 FN494; ITF H275909, s241532, H284296/RL025bC); CTIO Blanco 4 m / DECam (W84; programs 2013A-0360, 2014B-0404, 2015A-0608, 2016A-0104, 2016B-0301, 2019A-0305, 2020A-0399, 2020B-0279, 2021A-0149, 2022B-297190; ITF RL021SJ); KPNO Mayall 4 m (695; ITF MB48734)"
  measured_by: "Public MPC X05, T09, 695, and W84 ITF astrometry as archived; 17 newly measured Gaia DR3-anchored DECam (W84) pixel detections by Nikhil Vinay Sharma"
  found_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent Researcher)"
data:
  survey: "NOIRLab DECam (W84) + MPC Rubin Observatory (X05), Subaru/HSC (T09), KPNO Mayall (695), & ITF + Gaia DR3 + Legacy Survey DR10"
  release: "Public DECam InstCal CCDs, live MPC get-obs/WAMO/ITF/distant_extended.json.gz, Gaia DR3, Legacy Survey DR10, and IMCCE SkyBoT as of 2026-12-18"
  usage_rules: "100% public open-archive data (NOIRLab, MPC, Gaia DR3, Legacy Survey DR10)."
known_check:
  date: "2026-12-18"
  sources:
    - "Live MPC get-obs, query-identifier, and distant_extended.json.gz (10,060 distant bodies): all five targets strictly 1-opp only"
    - "Live MPC WAMO on MB48734 (695, n=2), H275909 (T09, n=3), s241532 (T09, n=2), RL021SJ (W84, n=3), and H284296/RL025bC (T09, n=4): 14/14 lines strictly status 'I' with iau_desig null"
    - "IMCCE SkyBoT 60″ cones across all 26 archival DECam and ITF epochs: 0 known TNOs within 60″ and 0 Solar System bodies within 21.5″ of any new W84 detection"
    - "SkyDex repository (origin/main 0c6273a7 & 3d07fa27) and 200 recent PRs + all 14 open PR diffs, GCT-407 (467 unscrambled rows, exact pole + PyERFA 1-param M0 test), arXiv:2611.38833v1 (all 8 ancillary files), arXiv:2611.14330v5 (23 PSVs), and live arXiv/Zenodo APIs"
  result: "0 prior claims across all checked catalogs, preprints, and repositories; all five targets remain single-opposition at the MPC and all five ITF tracklets remain unlinked (status I)."
reported_to: "not yet"
---

## Plain-language summary

Single-season discoveries leave distant icy worlds with uncertain orbits. Linking seventeen archival Dark Energy Camera detections with five unlinked Kitt Peak, Subaru, and DECam tracklets locks 2.2–24.3 year orbits for five 53–304 km worlds, led by two extreme high-inclination bodies reaching 193 and 203 AU and a detached Kuiper belt object beyond 41 AU perihelion.

## Introduction

Multi-opposition arcs break radial-velocity degeneracies in outer Solar System orbits, separating extreme trans-Neptunian objects (ETNOs, a > 100 AU), detached bodies (q > 40 AU), and resonant Plutinos.

## Methods

We linked public Rubin (X05) and Subaru/HSC (T09) astrometry with unlinked Isolated Tracklet File (ITF) entries from KPNO (695), Subaru/HSC (T09), and DECam (W84), then extracted DECam InstCal CCDs. Each CCD was re-anchored to Gaia DR3 (quadratic WCS, leave-one-out 0.0066–0.0195″) at mid-exposure UTC, calibrated to Gaia DR3 photometry, and checked against multi-band Legacy Survey DR10 sky. Weighted 10-body (Sun, eight planets, Pluto) fits with IAU 2006A parallax and light-time iteration passed cold-start Leave-One-Opposition-Out (LOOpO) holdouts, multi-Δ cold starts, and 2,000-trial ITF nulls.

## Results

All five worlds lock with 0.0629–0.1663″ global 1D RMS, 0.0230–0.1594″ new-W84 RMS, 0/2,000 local nulls, and multi-Δ convergence within 2.7 × 10⁻⁴ AU.

| Object (ITF) | Opps & Facilities (Arc) | N | Bary. a / e / q / Q / i | RMS_1D (New W84) | H_V (D, p_V 0.20–0.04) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 2026 EO139 (MB48734) | 6-opp 695+W84+X05 (24.276 yr) | 17 | 117.2812 / 0.64696 / 41.4049 / 193.16 / 34.0383° | 0.1663″ (0.1594″) | 7.73 (85–189 km) |
| 2015 FN494 (H275909) | 3-opp T09+W84 (2.198 yr) | 43 | 120.3484 / 0.68600 / 37.7897 / 202.91 / 32.2752° | 0.1087″ (0.1371″) | 8.74 (53–119 km) |
| 2026 DT67 (s241532) | 5-opp W84+T09+X05 (10.368 yr) | 19 | 39.2602 / 0.24653 / 29.5815 / 48.94 / 10.2283° | 0.0737″ (0.0473″) | 6.70 (136–304 km) |
| 2026 FW37 (RL021SJ) | 4-opp W84+X05 (13.035 yr) | 23 | 55.0267 / 0.36746 / 34.8066 / 75.25 / 11.1069° | 0.0629″ (0.0230″) | 7.63 (88–198 km) |
| 2026 GT132 (H284296) | 4-opp T09+W84+X05 (9.280 yr) | 15 | 47.6128 / 0.12160 / 41.8232 / 53.40 / 9.2991° | 0.0749″ (0.0484″) | 7.40 (98–220 km) |

DECam frames lock 6-opp detached ETNO 2026 EO139 (LOOpO 0.105–0.428″, 2015–2023; 2.308″ at 2002 695), 3-opp ETNO 2015 FN494 (LOOpO 0.331″/1.789″; 2.67″ 53-min r→i→z motion), 5-opp Plutino 2026 DT67 (0.132–0.240″), 4-opp 2026 FW37 (0.054–0.089″), and detached 2026 GT132 (H284296, alias RL025bC; 0.083–0.597″).

## Discussion

Auditing quarantined four marginal frames (2026 EO139: 2018-02-07 z, 2021-02-19 i; 2015 FN494: 2016-03-09T03:04 i; 2026 DT67: 2017-01-26T06:35 i). Same-band DR10 coadds and same-night g pairs (2026 EO139 2016-01-12; 2026 DT67 2016-01-17) show self-coadd ghosts, while independent DR10 bands confirm blank sky. All five ADES 2022 PSVs passed `submit_psv_test` dry-runs and await MPC archival submitter verification; `verify.py` reproduces all results offline.
