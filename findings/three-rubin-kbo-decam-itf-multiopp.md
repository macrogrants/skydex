---
id: three-rubin-kbo-decam-itf-multiopp
name: "2025 NZ551, 2026 HY20, and 2025 MR350"
batch_count: 3
short_description: "Archival DECam images and isolated tracklets lock 4–12 year orbits for three 135–320 km Rubin icy worlds"
claim: "Combining public MPC Isolated Tracklet File linkages (FR1D1Ij, t841810, IR7N1KY) with 15 newly measured Gaia DR3-anchored archival DECam (W84) detections extends three one-opposition Rubin (X05) trans-Neptunian candidates (2026 HY20, 2025 NZ551, and 2025 MR350) to 4–6 oppositions over 4.16–12.15 yr (RMS_1D 0.091–0.128″, 0/2,500 non-wrapping mover-like nulls)."
claim_type: precovery
status: candidate
kind: trans-neptunian-object
uat:
  - "Trans-Neptunian objects"
  - "Kuiper belt"
  - "Scattered disk objects"
moving: true
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
github:
  - "nnnvs"
affiliation: "Independent Researcher"
orcid: "0009-0007-9457-0096"
discovered_date: "2026-12-18"
viewer: solar-orbit
coords:
  ra_deg: 168.8820167
  dec_deg: -11.6404972
  epoch_mjd: 61178.062367
identifiers:
  - "2026 HY20"
  - "K26H20Y"
  - "FR1D1Ij"
  - "2025 NZ551"
  - "K25Nt1Z"
  - "t841810"
  - "2025 MR350"
  - "K25MZ0R"
  - "IR7N1KY"
images:
  cutout: findings/assets/three-rubin-kbo-decam-itf-multiopp/discovery_plate_3tnos.webp
  cutout_label: "Two-opposition raw DECam (W84) recoveries and blank DR10 references for all three worlds (N-up, E-left)"
  crosshair: false
  fov_arcsec: 16
  scale_label: "16″ × 16″ per panel (North up, East left)"
summary_rows:
  - label: objects
    value: "3 TNOs (135–320 km)"
    dim: "H_V 6.59–6.71 · 2026 HY20, 2025 NZ551, 2025 MR350"
  - label: arc upgrade
    value: "1 → 4–6 opp (4.2–12.2 yr)"
    dim: "63 X05 + 8 ITF (W84/T09) + 15 new W84 DECam"
  - label: lead orbit
    value: "2026 HY20: a 61.1 AU, e 0.42"
    dim: "q 35.5 AU, Q 86.7 AU, i 19.64° (4 opp, 12.15 yr)"
  - label: astrometry
    value: "RMS_1D 0.091–0.128″"
    dim: "8-planet N-body · cold LOOpO med 0.05–0.92″"
  - label: null controls
    value: "0 / 2,500 mover-like nulls"
    dim: "Non-wrapping DECam CCDs · p_prod 6.9e-10–3.3e-4"
viewer_data:
  export_pill: "3 Rubin TNOs · 4–6 opp · 4.16–12.15 yr"
  orbits_file: findings/code/three-rubin-kbo-decam-itf-multiopp/orbits_3tnos.csv
  el:
    a: 61.112822
    e: 0.419079
    i: 19.63764
    node: 223.89682
    peri: 204.38935
    M0: 54.64716
    n: 0.00206441
    epoch: 2460313.956648
  obs_jd: [2456740.526210, 2456740.587180, 2456740.646710, 2458543.767178, 2458577.524937, 2458641.495334, 2460006.785937, 2461150.588678, 2461150.589541, 2461150.589957, 2461151.602239, 2461152.618004, 2461154.654894, 2461173.523360, 2461173.523776, 2461173.524648, 2461173.525071, 2461173.525492, 2461173.525945, 2461173.526362, 2461173.526787, 2461173.527236, 2461173.527656, 2461173.528071, 2461173.528520, 2461178.562367]
  nights:
    - [2456740.526210, 0, "W84"]
    - [2456740.587180, 0, "W84"]
    - [2456740.646710, 0, "W84"]
    - [2458543.767178, 0, "W84"]
    - [2458577.524937, 0, "W84"]
    - [2458641.495334, 0, "W84"]
    - [2460006.785937, 0, "W84"]
    - [2461150.588678, 1, "X05"]
    - [2461150.589541, 1, "X05"]
    - [2461150.589957, 1, "X05"]
    - [2461151.602239, 1, "X05"]
    - [2461152.618004, 1, "X05"]
    - [2461154.654894, 1, "X05"]
    - [2461173.523360, 1, "X05"]
    - [2461173.523776, 1, "X05"]
    - [2461173.524648, 1, "X05"]
    - [2461173.525071, 1, "X05"]
    - [2461173.525492, 1, "X05"]
    - [2461173.525945, 1, "X05"]
    - [2461173.526362, 1, "X05"]
    - [2461173.526787, 1, "X05"]
    - [2461173.527236, 1, "X05"]
    - [2461173.527656, 1, "X05"]
    - [2461173.528071, 1, "X05"]
    - [2461173.528520, 1, "X05"]
    - [2461178.562367, 1, "X05"]
reproduce:
  command: "python3 -I -W error findings/code/three-rubin-kbo-decam-itf-multiopp/verify.py"
  repo: null
  data_inputs: "Public NOIRLab DECam InstCal single-CCD FITS (W84; proposals 2014B-0404, 2019A-0305, 2019A-0332), live MPC get-obs (X05) and Isolated Tracklet File (W84/T09), ESA Gaia DR3 TAP, Legacy Survey DR10, Pan-STARRS1 DR2, and IMCCE SkyBoT."
  files:
    - path: findings/code/three-rubin-kbo-decam-itf-multiopp/verify.py
      label: "Zero-dependency stdlib verifier recomputing residuals, orbits, photometry, ADES checks, and nulls"
    - path: findings/code/three-rubin-kbo-decam-itf-multiopp/orbits_3tnos.csv
      label: "Barycentric elements (a, e, i, q, Q, node, peri, M), uncertainties, H_V, and null controls"
    - path: findings/code/three-rubin-kbo-decam-itf-multiopp/astrometry_3tnos.csv
      label: "All 86 observations (63 X05, 8 ITF, 15 new W84) with strict O − C residuals and FITS provenance"
    - path: findings/code/three-rubin-kbo-decam-itf-multiopp/audit_summary.json
      label: "Cold-start LOOO/LOOpO holdouts, 2,500-trial non-wrapping nulls, WAMO receipts, and caveats"
    - path: findings/code/three-rubin-kbo-decam-itf-multiopp/2026_HY20_W84_ades2022.psv
      label: "ADES 2022 PSV for 4 newly measured W84 DECam detections of 2026 HY20 (dry-run validated)"
    - path: findings/code/three-rubin-kbo-decam-itf-multiopp/2025_NZ551_W84_ades2022.psv
      label: "ADES 2022 PSV for 7 newly measured W84 DECam detections of 2025 NZ551 (dry-run validated)"
    - path: findings/code/three-rubin-kbo-decam-itf-multiopp/2025_MR350_W84_ades2022.psv
      label: "ADES 2022 PSV for 4 newly measured W84 DECam detections of 2025 MR350 (dry-run validated)"
credit:
  observed_by: "NSF-DOE Vera C. Rubin Observatory (X05); Subaru/HSC ITF observers (T09, t841810); CTIO Blanco 4 m / DECam archival observers (W84; ITF FR1D1Ij & IR7N1KY plus proposals 2014B-0404 PI D. Schlegel, 2019A-0305 PI A. Drlica-Wagner, and 2019A-0332 PI S. Sheppard)"
  measured_by: "Public MPC X05, T09, and W84 ITF astrometry as archived; 15 newly measured Gaia DR3-anchored archival DECam W84 detections by Nikhil Vinay Sharma"
  found_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent Researcher)"
data:
  survey: "NOIRLab DECam Public Archive (W84) + MPC Rubin Observatory (X05) & ITF (W84/T09) + Gaia DR3 + Legacy Survey DR10"
  release: "Public NOIRLab DECam InstCal CCDs, live MPC get-obs/WAMO/ITF/Distant.txt, Gaia DR3, Legacy Survey DR10, PS1 DR2, and IMCCE SkyBoT as of 2026-12-18"
  usage_rules: "100% public archival data (NOIRLab DECam, MPC, Gaia DR3, Legacy Survey DR10, Pan-STARRS1 DR2)."
known_check:
  date: "2026-12-18"
  sources:
    - "Live MPC get-obs and fresh MPCORB.DAT.gz / Distant.txt / Unusual.txt / CometEls.txt (confirmed 1-opposition X05 arcs only; 0 outer Solar System interlopers within 300″)"
    - "Live MPC WAMO on FR1D1Ij (W84, n=3), t841810 (T09, n=2), and IR7N1KY (W84, n=3): all 8 observations verified status 'I' with iau_desig null"
    - "IMCCE SkyBoT 300″ cones at all ITF epochs (0 TNO interlopers)"
    - "SkyDex findings/main and PRs, arXiv (incl. 2611.14330, 2611.38833, 2612.01499), Zenodo, Rubin Community, and GitHub (0 prior claims; 2026 HY20 appeared only as a rejected preliminary null in our own prior entry)"
  result: "0 prior claims across all sources; all three targets remain single-opposition in MPC and all three ITF tracklets remain unlinked (status I)."
reported_to: "not yet"
---

## Plain-language summary

Early Vera C. Rubin Observatory observations are uncovering hundreds of icy worlds beyond Neptune, yet single-season arcs leave their centuries-long paths uncertain. Combining unlinked archival tracklets from the Minor Planet Center with 15 newly measured positions in public Dark Energy Camera images locks 4-to-12-year orbits for three 135–320 km trans-Neptunian worlds, including an eccentric body reaching 87 AU.

## Introduction

Single-opposition arcs cannot separate classical Kuiper Belt objects from resonant or detached bodies. Pairing Rubin (X05) arcs with Isolated Tracklet File (ITF) pairs and raw CTIO 4 m Dark Energy Camera (DECam, W84) pixels tests whether two-opposition linkages survive blind multi-opposition verification.

## Methods

We linked public Rubin (X05) astrometry to three unlinked ITF tracklets—FR1D1Ij (W84, 2014), t841810 (T09, 2023), and IR7N1KY (W84, 2021)—with an eight-planet barycentric N-body integrator. Guided blindly by each two-opposition ephemeris, we searched public NOIRLab DECam CCDs, re-anchoring every frame to proper-motion-propagated Gaia DR3 stars (86–1,816 stars/CCD, 0.015–0.042″ WCS scatter) at mid-exposure UTC. Every lock passed cold-start Leave-One-Opposition-Out (LOOpO) holdouts, Legacy Survey DR10 and Pan-STARRS1 static-sky checks, and 2,500 non-wrapping shifted-orbit nulls on the same CCDs.

## Results

Fifteen newly measured blank-sky DECam detections lock all three bodies across 4–6 oppositions (4.16–12.15 yr) with 0.091–0.128″ 1D RMS and 0/2,500 mover-like null hits per target (product bounds 6.9×10⁻¹⁰ to 3.3×10⁻⁴).

| Object (ITF) | Opp (Arc) | N (X05/ITF/W84) | Bary. a / e / q / i | RMS_1D (χ²/dof) | H_V (D, p_V 0.20–0.04) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 2026 HY20 (FR1D1Ij) | 4 (12.15 yr) | 26 (19/3/4) | 61.113 / 0.4191 / 35.502 / 19.638° | 0.0914″ (0.94) | 6.71 (135–302 km) |
| 2025 NZ551 (t841810) | 6 (7.99 yr) | 24 (15/2/7) | 47.551 / 0.1120 / 42.225 / 9.096° | 0.1154″ (1.52) | 6.62 (141–314 km) |
| 2025 MR350 (IR7N1KY) | 4 (4.16 yr) | 36 (29/3/4) | 42.308 / 0.0881 / 38.580 / 15.241° | 0.1280″ (1.79) | 6.59 (143–320 km) |

Dropping Subaru/HSC tracklet t841810 on 2025 NZ551 cold-predicts it to 0.0764″ across five other oppositions. Blind 2019 (three nights) and 2023 DECam detections rescue 2026 HY20 into a detached/scattering orbit (Q = 86.72 AU), and cold-start LOOpO on 2025 MR350 hits ≤ 0.188″ median on every opposition. Full tables, null logs, and dry-run-validated ADES 2022 PSVs accompany `orbits_3tnos.csv` and `verify.py`.

## Discussion

Three archival frames sit below 5σ—2024-08-24 on 2025 MR350 (4.70σ) and 2019-04-04/2019-06-06 on 2026 HY20 (4.29σ; 2019-06-06 has pkFrac ratio 3.59)—though each opposition is anchored by ≥ 5.9σ detections and ≤ 0.34″ holdouts. On 2025 NZ551, the 2021-08-17 DELVE i-band frame entered DR10 i-band only (6.08σ self-coadd ghost; g/r/z blank), while 2026 HY20's 2023-03-03 detection (r = 23.15) overlies a fainter DR10 source (r = 25.42). Live MPC WAMO queries confirm status "I" on t841810, FR1D1Ij, and IR7N1KY; formal MPC submission and multi-Myr dynamical integrations are the decisive next steps.
