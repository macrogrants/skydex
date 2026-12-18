---
id: three-4opp-rubin-decam-etno-kbos
name: "2025 OR345, 2025 NK563, and 2025 NV193"
batch_count: 3
short_description: "Archival DECam pixels and Subaru/DECam ITF tracklets lock 4-opposition orbits for an a=107.25 AU ETNO and two KBOs"
claim: "Seventeen newly measured Gaia DR3-anchored archival DECam (W84) pixel detections combined with five unlinked MPC Isolated Tracklet File entries (Subaru/HSC T09 t913005; DECam W84 RL021MS, HwRf1Nm, HwRt1W8, and HwRy1SF) upgrade three single-opposition Rubin (X05) trans-Neptunian worlds (2025 OR345, 2025 NK563, and 2025 NV193) to four-opposition orbits spanning 4.904–6.954 yr (89 observations, new W84 1D RMS 0.0317–0.0504″), including an extreme TNO at a = 107.2531 ± 0.0191 AU (Q = 180.23 AU) and a near-circular detached KBO at q = 46.1186 AU."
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
  ra_deg: 353.3838076
  dec_deg: 1.6371231
  epoch_mjd: 60915.19166167
identifiers:
  - "2025 OR345"
  - "K25OY5R"
  - "t913005"
  - "2025 NK563"
  - "K25Nu3K"
  - "RL021MS"
  - "2025 NV193"
  - "K25NJ3V"
  - "HwRf1Nm"
  - "HwRt1W8"
  - "HwRy1SF"
images:
  cutout: findings/assets/three-4opp-rubin-decam-etno-kbos/hero.webp
  cutout_label: "Spotless archival DECam (W84) pixel recoveries versus blank Legacy Survey DR10 static sky (16″ × 16″, N-up, E-left)"
  figure: findings/assets/three-4opp-rubin-decam-etno-kbos/orbits.webp
  figure_label: "Barycentric (a, q), (a, i), and 10-body astrometric residuals across all 89 observations (X05, W84, and T09)"
  crosshair: false
  fov_arcsec: 16
  scale_label: "16″ × 16″ per panel (North up, East left)"
summary_rows:
  - label: objects
    value: "3 TNOs (85–307 km)"
    dim: "H_V 6.68–7.72 · 2025 OR345, 2025 NK563, 2025 NV193"
  - label: arc upgrade
    value: "1 → 4 opp (4.904–6.954 yr)"
    dim: "49 X05 + 23 ITF (T09/W84) + 17 spotless new W84 pixels"
  - label: lead orbits
    value: "a 107.25 AU · q 46.12 AU"
    dim: "2025 OR345 ETNO (Q 180.23 AU); 2025 NK563 near-circular detached"
  - label: astrometry
    value: "new W84 RMS 0.0317–0.0504″"
    dim: "10-body global RMS_1D 0.0979–0.1767″ · LOOpO 0.010–0.485″"
  - label: controls
    value: "0 / 2,000 ITF nulls (all 3)"
    dim: "DES-DR1/LS-DR10 blank · 3 degraded frames quarantined · 3/3 ADES dry-run OK"
viewer_data:
  export_pill: "3 Rubin TNOs · 4-opp · a=107.25 AU ETNO + q=46.12 AU KBO"
  orbits_file: findings/code/three-4opp-rubin-decam-etno-kbos/orbits_3tnos.csv
  el:
    a: 107.253126
    e: 0.680407
    i: 7.971405
    node: 204.238106
    peri: 190.747844
    M0: 353.820336
    n: 0.00088793
    epoch: 2460902.657783
  obs_jd: [2458375.639597, 2459816.767657, 2459820.691470, 2459866.612298, 2460151.823039, 2460170.028830, 2460170.105830, 2460874.779841, 2460874.806136, 2460874.818621, 2460875.762541, 2460902.656763, 2460902.657203, 2460902.665884, 2460902.666327, 2460904.672940, 2460904.749865, 2460904.762496, 2460914.808198, 2460914.808657, 2460914.819663, 2460914.820131, 2460915.666977, 2460915.691662]
  nights:
    - [2458375.639597, 0, "W84"]
    - [2459816.767657, 0, "W84"]
    - [2459820.691470, 0, "W84"]
    - [2459866.612298, 0, "W84"]
    - [2460151.823039, 0, "W84"]
    - [2460170.028830, 0, "T09"]
    - [2460170.105830, 0, "T09"]
    - [2460874.779841, 1, "X05"]
    - [2460874.806136, 1, "X05"]
    - [2460874.818621, 1, "X05"]
    - [2460875.762541, 1, "X05"]
    - [2460902.656763, 1, "X05"]
    - [2460902.657203, 1, "X05"]
    - [2460902.665884, 1, "X05"]
    - [2460902.666327, 1, "X05"]
    - [2460904.672940, 1, "X05"]
    - [2460904.749865, 1, "X05"]
    - [2460904.762496, 1, "X05"]
    - [2460914.808198, 1, "X05"]
    - [2460914.808657, 1, "X05"]
    - [2460914.819663, 1, "X05"]
    - [2460914.820131, 1, "X05"]
    - [2460915.666977, 1, "X05"]
    - [2460915.691662, 1, "X05"]
reproduce:
  command: "python3 -I -W error findings/code/three-4opp-rubin-decam-etno-kbos/verify.py"
  repo: null
  data_inputs: "Public NOIRLab DECam InstCal single-CCD FITS (W84; programs 2014B-0404, 2019A-0305, 2019A-0337, 2022A-388025, 2022B-297190), live MPC get-obs (X05) and Isolated Tracklet File (T09 t913005; W84 RL021MS, HwRf1Nm, HwRt1W8, HwRy1SF), Gaia DR3, DES DR1, Legacy Survey DR10, and IMCCE SkyBoT."
  files:
    - path: findings/code/three-4opp-rubin-decam-etno-kbos/verify.py
      label: "Pure-stdlib 10-body N-body verifier recomputing all 3 orbits, 89 residuals, LOOpO holdouts, H_V photometry, and ADES checks"
    - path: findings/code/three-4opp-rubin-decam-etno-kbos/orbits_3tnos.csv
      label: "Barycentric elements (a, e, q, Q, i, node, peri, M0), uncertainties, RMS, H_V, and diameter bounds"
    - path: findings/code/three-4opp-rubin-decam-etno-kbos/astrometry_3tnos.csv
      label: "All 89 observations across X05, W84, and T09 with 10-body O − C residuals and observer vectors"
    - path: findings/code/three-4opp-rubin-decam-etno-kbos/audit_summary.json
      label: "LOOpO holdouts, multi-Delta cold starts, 2,000-trial nulls, quarantined-frame ledger, SkyBoT notes, and MPC dry-run receipts"
    - path: findings/code/three-4opp-rubin-decam-etno-kbos/2025_OR345_W84_clean5.psv
      label: "Quarantine-cleaned ADES 2022 PSV for 5 spotless Gaia-DR3-anchored DECam W84 detections of 2025 OR345 (dry-run validated)"
    - path: findings/code/three-4opp-rubin-decam-etno-kbos/2025_NK563_W84_clean8.psv
      label: "Quarantine-cleaned ADES 2022 PSV for 8 spotless Gaia-DR3-anchored DECam W84 detections of 2025 NK563 (dry-run validated)"
    - path: findings/code/three-4opp-rubin-decam-etno-kbos/2025_NV193_W84_clean4.psv
      label: "Quarantine-cleaned ADES 2022 PSV for 4 spotless Gaia-DR3-anchored DECam W84 detections of 2025 NV193 (dry-run validated)"
credit:
  observed_by: "NSF-DOE Vera C. Rubin Observatory (X05); CTIO Blanco 4 m / DECam (W84; programs 2014B-0404, 2019A-0305, 2019A-0337, 2022A-388025, 2022B-297190; ITF tracklets RL021MS, HwRf1Nm, HwRt1W8, HwRy1SF); Subaru/HSC (T09, ITF tracklet t913005)"
  measured_by: "Public MPC X05, T09, and W84 ITF astrometry as archived; 17 newly measured Gaia DR3-anchored DECam (W84) pixel detections by Nikhil Vinay Sharma"
  found_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent Researcher)"
data:
  survey: "NOIRLab DECam (W84) + MPC Rubin Observatory (X05) & ITF (T09/W84) + Gaia DR3 + DES DR1 + Legacy Survey DR10"
  release: "Public DECam InstCal CCDs, live MPC get-obs/WAMO/ITF/distant_extended.json.gz, Gaia DR3, DES DR1, Legacy Survey DR10, and IMCCE SkyBoT as of 2026-12-18"
  usage_rules: "100% public open-archive data (NOIRLab, MPC, Gaia DR3, DES DR1, Legacy Survey DR10)."
known_check:
  date: "2026-12-18"
  sources:
    - "Live MPC get-obs, query-identifier, and distant_extended.json.gz (9,697 distant bodies): all three targets strictly 1-opp X05 only"
    - "Live MPC WAMO on t913005 (T09, n=2), RL021MS (W84, n=3), and HwRf1Nm/HwRt1W8/HwRy1SF (W84, n=18): 23/23 lines strictly status 'I' with iau_desig null"
    - "IMCCE SkyBoT 120″ cones at all archival epochs (0 TNO interlopers; benign inner MBA (74941) 18.40″ away on 2025 OR345 2023-07-26)"
    - "SkyDex repository (16,319 files, 9,292 PSV lines) and 563 PRs (incl. PR #2200), GCT-407 (467 unscrambled rows, exact pole + 1-param M0 test), arXiv:2611.38833v1 (all 7 ancillary files), arXiv:2611.14330v5 (23 PSVs), and live arXiv/Zenodo APIs"
  result: "0 prior claims across all checked catalogs, preprints, and repositories; all three targets remain single-opposition at the MPC and all five ITF tracklets remain unlinked (status I)."
reported_to: "not yet"
---

## Plain-language summary

Single-season Rubin Observatory tracks leave newly discovered icy worlds with uncertain paths. Combining seventeen archival Dark Energy Camera pixel detections with five unlinked Subaru and DECam tracklets locks four-opposition orbits spanning 4.9 to 7.0 years for three 85–307 km bodies, including an extreme trans-Neptunian object reaching 180 AU at aphelion and a detached world at 46.1 AU perihelion.

## Introduction

Multi-opposition linkages turn short outer Solar System tracks into secure dynamical classes. Four-opposition baselines break radial-velocity degeneracies and separate extreme trans-Neptunian objects (ETNOs, a > 100 AU) and detached worlds (q > 40 AU) from scattered-disk interlopers.

## Methods

We linked public Rubin (X05) astrometry with unlinked Isolated Tracklet File (ITF) sightings from Subaru/HSC (T09) and DECam (W84) plus NOIRLab DECam InstCal CCDs. Each CCD was re-anchored to Gaia DR3 stars (quadratic WCS, leave-one-out scatter 0.0136–0.0241″) at mid-exposure UTC, calibrated to Gaia DR3 V, and vetted against Legacy Survey DR10 and pre-2018 DES DR1 static sky. Weighted 10-body (Sun, eight planets, Pluto) barycentric fits with IAU 2006A parallax and light-time iteration were tested via cold-start Leave-One-Opposition-Out (LOOpO) holdouts and 2,000-trial ITF nulls.

## Results

All three worlds lock across four oppositions with 0.0317–0.0504″ new-W84 1D RMS, 0/2,000 local and global ITF nulls, and multi-Δ convergence within 3.2 × 10⁻⁵ AU.

| Object (ITF) | Facilities (Arc) | N | Bary. a / e / q / Q / i | RMS_1D (New W84) | H_V (D, p_V 0.20–0.04) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 2025 OR345 (t913005) | W84+T09+X05 (6.954 yr) | 24 | 107.2531 / 0.68041 / 34.2773 / 180.23 / 7.9714° | 0.1767″ (0.0504″) | 7.72 (85–190 km) |
| 2025 NK563 (RL021MS) | W84+X05 (4.904 yr) | 23 | 47.8233 / 0.03565 / 46.1186 / 49.53 / 2.3510° | 0.0979″ (0.0378″) | 6.68 (137–307 km) |
| 2025 NV193 (3 W84 ITF) | W84+X05 (6.035 yr) | 42 | 58.8553 / 0.38363 / 36.2764 / 81.43 / 5.1074° | 0.1628″ (0.0317″) | 6.96 (121–270 km) |

Five 2018–2023 DECam frames (8.0–12.6σ; DES DR1 blank at 2018-09-14) and T09 t913005 lock 2025 OR345 at a = 107.2531 ± 0.0191 AU (LOOpO 0.229″ in 2018, 0.086–0.163″ in 2022, 0.181″ on 2023 W84, 0.422–0.485″ on T09; 0.01 mag H_V parity). Eight 2020/2022 DECam VR frames (8.5–14.6σ) plus RL021MS lock 2025 NK563 as a near-circular detached KBO (q = 46.1186 AU, χ²/dof = 0.681, LOOpO 0.010–0.144″). Four 2020–2022 DECam frames (8.3–15.1σ) plus 18 2019 ITF rows lock 2025 NV193 (LOOpO 0.021–0.236″).

## Discussion

Pixel auditing quarantined three degraded DECam frames: bifurcated 2018-08-12 frames 764602 and 764603 on 2025 OR345, and edge-striped frame 1129241 (44.8 px from border) on 2025 NK563. Asteroid (74941) lies 18.40″ (70 px) from 2025 OR345 on 2023-07-26 with zero confusion, and T09 carries a −0.4″ declination offset. All three cleaned ADES 2022 PSVs pass MPC dry-run validation; `verify.py` reproduces every orbit, holdout, and PSV offline. Formal MPC submission and multi-Myr integrations follow.
