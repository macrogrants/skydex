---
id: five-multifacility-rubin-decam-etno-kbos
name: "2026 HD20, 2025 NW193, 2025 NX191, 2026 DF70, and 2026 ET175"
batch_count: 5
short_description: "Archival DECam pixels and ITF tracklets lock 3–4 opposition orbits (8.16–20.14 yr) for five Rubin TNOs"
claim: "Twelve newly measured Gaia DR3-anchored archival DECam (W84) pixel detections combined with five unlinked MPC Isolated Tracklet File entries (Subaru/HSC T09 H359486 and H462433; CFHT/Maunakea 568 AK8586; DECam W84 RL021Rg and RL00jwx) upgrade five single-opposition Rubin (X05/G37) trans-Neptunian worlds (2025 NW193, 2025 NX191, 2026 DF70, 2026 HD20, and 2026 ET175) to three- and four-opposition orbits spanning 8.161–20.139 yr (143 observations, global 10-body 1D RMS 0.0588–0.0930″, new W84 1D RMS 0.0307–0.0788″), led by extreme high-inclination 4-opp TNO 2026 HD20 (a = 98.0213 ± 0.0129 AU, Q = 165.17 AU, i = 39.7410°) and detached KBOs 2026 DF70 (q = 43.7198 AU) and 2026 ET175 (q = 40.8103 AU, four facilities)."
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
  ra_deg: 210.4580513
  dec_deg: -35.7069011
  epoch_mjd: 61234.04373334
identifiers:
  - "2026 HD20"
  - "K26H20D"
  - "RL00jwx"
  - "2025 NW193"
  - "K25NJ3W"
  - "H359486"
  - "2025 NX191"
  - "K25NJ1X"
  - "AK8586"
  - "2026 DF70"
  - "K26D70F"
  - "RL021Rg"
  - "2026 ET175"
  - "K26EH5T"
  - "H462433"
images:
  cutout: findings/assets/five-multifacility-rubin-decam-etno-kbos/hero.webp
  cutout_label: "Spotless archival DECam (W84) pixel recoveries versus blank Legacy Survey DR10 static sky (16″ × 16″, N-up, E-left)"
  figure: findings/assets/five-multifacility-rubin-decam-etno-kbos/orbits.webp
  figure_label: "Barycentric (a, q), (a, i), and unclipped 10-body astrometric residuals across all 143 observations (X05, G37, W84, T09, and 568)"
  crosshair: false
  fov_arcsec: 16
  scale_label: "16″ × 16″ per panel (8″ × 8″ zoom for 2025 NX191; North up, East left)"
summary_rows:
  - label: objects
    value: "5 TNOs (66–243 km)"
    dim: "H_V 7.18–8.26 · 2026 HD20, 2025 NW193, 2025 NX191, 2026 DF70, 2026 ET175"
  - label: arc upgrade
    value: "1 → 3–4 opp (8.161–20.139 yr)"
    dim: "110 X05/G37 + 21 ITF (T09/568/W84) + 12 spotless new W84 pixels"
  - label: lead orbits
    value: "a 98.02 AU (i 39.74°) · q 43.72 AU"
    dim: "2026 HD20 4-opp (Q 165.17 AU); 2026 DF70 & 4-facility 2026 ET175 detached"
  - label: astrometry
    value: "global RMS 0.0588–0.0930″"
    dim: "new W84 1D RMS 0.0307–0.0788″ · 4-opp LOOpO 0.069–1.313″"
  - label: controls
    value: "0 / 2,000 local ITF nulls (all 5)"
    dim: "DR10 blank (incl. cross-band) · 2 frames quarantined · 5/5 ADES dry-run OK"
viewer_data:
  export_pill: "5 Rubin TNOs · 3–4 opp · a=98.02 AU i=39.74° + 20.14 yr arc"
  orbits_file: findings/code/five-multifacility-rubin-decam-etno-kbos/orbits_5tnos.csv
  el:
    a: 98.021348
    e: 0.685015
    i: 39.740966
    node: 14.288373
    peri: 262.192266
    M0: 352.874453
    n: 0.00101628
    epoch: 2461158.620033
  obs_jd: [2456367.77698, 2456367.82582, 2456367.8878, 2458540.87088, 2459296.667752, 2461151.760164, 2461152.761448, 2461155.779989, 2461156.791823, 2461157.777055, 2461158.617727, 2461158.619232, 2461178.553094, 2461179.674666, 2461179.710994, 2461182.560764, 2461222.583012, 2461234.543733]
  nights:
    - [2456367.77698, 0, "W84"]
    - [2456367.82582, 0, "W84"]
    - [2456367.8878, 0, "W84"]
    - [2458540.87088, 0, "W84"]
    - [2459296.667752, 0, "W84"]
    - [2461151.760164, 1, "X05"]
    - [2461152.761448, 1, "X05"]
    - [2461155.779989, 1, "X05"]
    - [2461156.791823, 1, "X05"]
    - [2461157.777055, 1, "X05"]
    - [2461158.617727, 1, "X05"]
    - [2461158.619232, 1, "X05"]
    - [2461178.553094, 1, "X05"]
    - [2461179.674666, 1, "X05"]
    - [2461179.710994, 1, "X05"]
    - [2461182.560764, 1, "X05"]
    - [2461222.583012, 1, "X05"]
    - [2461234.543733, 1, "X05"]
reproduce:
  command: "python3 -I -W error findings/code/five-multifacility-rubin-decam-etno-kbos/verify.py"
  repo: null
  data_inputs: "Public NOIRLab DECam InstCal single-CCD FITS (W84; programs 2014B-0404, 2019A-0305, 2019B-0408, 2022A-597406, 2024A-463033), live MPC get-obs (X05/G37) and Isolated Tracklet File (T09 H359486, H462433; 568 AK8586; W84 RL021Rg, RL00jwx), Gaia DR3, Legacy Survey DR10, and IMCCE SkyBoT."
  files:
    - path: findings/code/five-multifacility-rubin-decam-etno-kbos/verify.py
      label: "Pure-stdlib 10-body N-body verifier recomputing all 5 orbits, 143 residuals, LOOpO holdouts, H_V photometry, and ADES checks"
    - path: findings/code/five-multifacility-rubin-decam-etno-kbos/orbits_5tnos.csv
      label: "Barycentric elements (a, e, q, Q, i, node, peri, M0), uncertainties, RMS, H_V, and diameter bounds"
    - path: findings/code/five-multifacility-rubin-decam-etno-kbos/astrometry_5tnos.csv
      label: "All 143 observations across X05, G37, W84, T09, and 568 with 10-body O − C residuals and observer vectors"
    - path: findings/code/five-multifacility-rubin-decam-etno-kbos/audit_summary.json
      label: "LOOpO holdouts, multi-Delta cold starts, 2,000-trial nulls, quarantined-frame ledger, DR10 ghost checks, and MPC dry-run receipts"
    - path: findings/code/five-multifacility-rubin-decam-etno-kbos/2025_NW193_W84_clean4.psv
      label: "Attribution-fixed ADES 2022 PSV for 4 spotless Gaia-DR3-anchored DECam W84 detections of 2025 NW193 (dry-run validated)"
    - path: findings/code/five-multifacility-rubin-decam-etno-kbos/2025_NX191_W84_clean1.psv
      label: "Quarantine-cleaned ADES 2022 PSV for 1 spotless Gaia-DR3-anchored DECam W84 detection of 2025 NX191 (dry-run validated)"
    - path: findings/code/five-multifacility-rubin-decam-etno-kbos/2026_DF70_W84_clean2.psv
      label: "Quarantine-cleaned ADES 2022 PSV for 2 spotless Gaia-DR3-anchored DECam W84 detections of 2026 DF70 (dry-run validated)"
    - path: findings/code/five-multifacility-rubin-decam-etno-kbos/2026_HD20_W84_clean2.psv
      label: "Upgraded 4-opp ADES 2022 PSV for 2 spotless Gaia-DR3-anchored DECam W84 detections of 2026 HD20 (dry-run validated)"
    - path: findings/code/five-multifacility-rubin-decam-etno-kbos/2026_ET175_W84_clean3.psv
      label: "Upgraded 4-opp ADES 2022 PSV for 3 spotless Gaia-DR3-anchored DECam W84 detections of 2026 ET175 (dry-run validated)"
credit:
  observed_by: "NSF-DOE Vera C. Rubin Observatory (X05); Lowell Discovery Telescope (G37); CTIO Blanco 4 m / DECam (W84; programs 2014B-0404, 2019A-0305, 2019B-0408, 2022A-597406, 2024A-463033; ITF RL021Rg, RL00jwx); Subaru/HSC (T09; ITF H359486, H462433); CFHT/Maunakea (568; ITF AK8586)"
  measured_by: "Public MPC X05, G37, T09, 568, and W84 ITF astrometry as archived; 12 newly measured Gaia DR3-anchored DECam (W84) pixel detections by Nikhil Vinay Sharma"
  found_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent Researcher)"
data:
  survey: "NOIRLab DECam (W84) + MPC Rubin Observatory (X05), LDT (G37), & ITF (T09/568/W84) + Gaia DR3 + Legacy Survey DR10"
  release: "Public DECam InstCal CCDs, live MPC get-obs/WAMO/ITF/distant_extended.json.gz, Gaia DR3, Legacy Survey DR10, and IMCCE SkyBoT as of 2026-12-18"
  usage_rules: "100% public open-archive data (NOIRLab, MPC, Gaia DR3, Legacy Survey DR10)."
known_check:
  date: "2026-12-18"
  sources:
    - "Live MPC get-obs, query-identifier, and distant_extended.json.gz (10,060 distant bodies): all five targets strictly 1-opp only"
    - "Live MPC WAMO on H359486 (T09, n=4), AK8586 (568, n=3), RL021Rg (W84, n=8), RL00jwx (W84, n=3), and H462433 (T09, n=3): 21/21 lines strictly status 'I' with iau_desig null"
    - "IMCCE SkyBoT 180″ cones at all archival ITF and DECam epochs: 0 other known Solar System bodies within 60″"
    - "SkyDex repository (16,375 files) and 367 PRs (incl. PRs #2200, #2208, #2209, #2238), GCT-407 (467 unscrambled rows, exact pole + PyERFA 1-param M0 test), arXiv:2611.38833v1 (all 8 ancillary files), arXiv:2611.14330v5 (23 PSVs), and live arXiv/Zenodo APIs"
  result: "0 prior claims across all checked catalogs, preprints, and repositories; all five targets remain single-opposition at the MPC and all five ITF tracklets remain unlinked (status I)."
reported_to: "not yet"
---

## Plain-language summary

Single-season Rubin Observatory discoveries leave distant icy worlds with uncertain orbits. Linking twelve archival Dark Energy Camera detections with five unlinked Subaru, Maunakea, and DECam tracklets locks 8.2–20.1 year orbits for five 66–243 km bodies, including a high-inclination world reaching 165 AU and two detached worlds beyond 40 AU perihelion.

## Introduction

Multi-opposition arcs convert short outer Solar System tracks into secure dynamical classes, breaking radial-velocity degeneracies to separate high-inclination bodies, scattered-disk worlds, and detached Kuiper belt objects (q > 40 AU).

## Methods

We linked public Rubin (X05) and Lowell (G37) astrometry with unlinked Isolated Tracklet File (ITF) entries from Subaru/HSC (T09), CFHT (568), and DECam (W84), then extracted NOIRLab DECam InstCal CCDs. Each CCD was re-anchored to Gaia DR3 stars (quadratic WCS, leave-one-out 0.0108–0.0222″) at mid-exposure UTC, calibrated to Gaia DR3 photometry, and vetted against multi-band Legacy Survey DR10 sky. Weighted 10-body (Sun, eight planets, Pluto) fits with IAU 2006A parallax and light-time iteration passed cold-start Leave-One-Opposition-Out (LOOpO) holdouts, multi-Δ cold starts, and 2,000-trial ITF nulls.

## Results

All five worlds lock with 0.0588–0.0930″ global 1D RMS, 0.0307–0.0788″ new-W84 RMS, 0/2,000 local nulls, and multi-Δ convergence within 6.7 × 10⁻⁵ AU.

| Object (ITF) | Opps & Facilities (Arc) | N | Bary. a / e / q / Q / i | RMS_1D (New W84) | H_V (D, p_V 0.20–0.04) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 2026 HD20 (RL00jwx) | 4-opp W84+X05 (13.324 yr) | 18 | 98.0213 / 0.68502 / 30.8752 / 165.17 / 39.7410° | 0.0684″ (0.0788″) | 8.26 (66–148 km) |
| 2025 NW193 (H359486) | 4-opp T09+W84+X05 (9.081 yr) | 27 | 74.4277 / 0.55081 / 33.4323 / 115.42 / 22.3684° | 0.0588″ (0.0543″) | 7.59 (90–202 km) |
| 2025 NX191 (AK8586) | 3-opp 568+W84+X05 (20.139 yr) | 17 | 67.8328 / 0.50754 / 33.4052 / 102.26 / 8.0111° | 0.0824″ (0.0307″) | 7.20 (108–241 km) |
| 2026 DF70 (RL021Rg) | 3-opp W84+X05 (9.065 yr) | 51 | 47.2044 / 0.07382 / 43.7198 / 50.69 / 3.2490° | 0.0638″ (0.0455″) | 7.24 (106–237 km) |
| 2026 ET175 (H462433) | 4-opp G37+T09+W84+X05 (8.161 yr) | 30 | 43.9388 / 0.07120 / 40.8103 / 47.07 / 5.0780° | 0.0930″ (0.0340″) | 7.18 (109–243 km) |

DECam frames lock four-opposition 2025 NW193 (8.5–17.8σ, LOOpO 0.069–0.188″), high-inclination 2026 HD20 (7.5–8.1σ, LOOpO 0.204–1.313″), and four-facility 2026 ET175 (9.5–14.5σ, LOOpO 0.229–0.325″), plus three-opposition 2025 NX191 (22.9σ) and detached 2026 DF70 (14.0–19.7σ).

## Discussion

Auditing quarantined 2018-09-04 N17 on 2025 NX191 (3.93σ outlier) and 2018-07-15 N4 on 2026 DF70 (2.1σ peak), and excluded weak 2021-03-17 N22 (2026 HD20) and 2018-05-15 g (2026 ET175). Same-band DR10 i on 2026 HD20 (2019-02-26) and DR10 r on 2026 ET175 (2018-05-15) show self-coadd ghosts, while other DR10 bands (g/r/z and g/i) confirm blank sky. Five cleaned ADES 2022 PSVs pass MPC validation; `verify.py` reproduces all results offline.
