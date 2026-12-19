---
id: three-live-rubin-cosmos-tnos-dec-2026
name: "Three Live Rubin COSMOS Trans-Neptunian Objects"
batch_count: 3
short_description: "Five-night live Rubin Observatory detections uncover three unlinked outer Solar System worlds at 42–46 AU in COSMOS"
claim: "Five-night live Vera C. Rubin Observatory (X05) public alert-stream astrometry links 139 unlinked detections (ssObjectId = 0) into three novel trans-Neptunian objects in COSMOS at barycentric distances 42.05–46.38 AU (χ²/dof = 0.65–0.84), including high-inclination eccentric world NVST6003 (i = 26.70°, a ≥ 70 AU, e ≥ 0.36)."
claim_type: new discovery
kind: trans-neptunian-object
uat:
  - "Trans-Neptunian objects"
  - "Classical Kuiper belt objects"
  - "Scattered disk objects"
  - "Orbit determination"
moving: true
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
affiliation: "Independent Researcher"
orcid: "0009-0007-9457-0096"
discovered_date: "2026-12-19"
viewer: solar-orbit
coords:
  ra_deg: 150.14903810
  dec_deg: 3.62452859
  epoch_mjd: 61380.27094921
identifiers:
  - "NVST6001"
  - "NVST6003"
  - "NVST6004"
images:
  crosshair: false
  fov_arcsec: 4.2
  scale_label: "4.2″ × 4.2″ North-up East-left (Science | Template | Difference)"
  cutout_label: "Five-night Vera C. Rubin Observatory (X05) Science, Template, and Difference cutouts for NVST6001, NVST6003, and NVST6004"
  cutouts:
    - src: findings/assets/three-live-rubin-cosmos-tnos-dec-2026/nvst6001_5n.webp
      label: "NVST6001 · 5 nights (65 obs, 13.01 d) · r_bary 42.05 AU · i 15.31° · a ≥ 44 AU"
    - src: findings/assets/three-live-rubin-cosmos-tnos-dec-2026/nvst6003_5n.webp
      label: "NVST6003 · 5 nights (36 obs, 11.04 d) · r_bary 44.93 AU · i 26.70° · a ≥ 70 AU"
    - src: findings/assets/three-live-rubin-cosmos-tnos-dec-2026/nvst6004_5n.webp
      label: "NVST6004 · 5 nights (38 obs, 11.05 d) · r_bary 46.38 AU · i 12.81° · classical KBO"
summary_rows:
  - label: "Sample"
    value: "3 COSMOS TNOs (139 obs)"
    dim: "5 nights each · 11.0–13.0 d arcs · ssObjectId = 0"
  - label: "NVST6001"
    value: "r_bary 42.05 AU · i 15.31°"
    dim: "65 obs · a ≥ 44 AU (e ≥ 0.11) · χ²/dof 0.842"
  - label: "NVST6003"
    value: "r_bary 44.93 AU · i 26.70°"
    dim: "36 obs · a ≥ 70 AU (e ≥ 0.36; a ≤ 65 AU excl. >40σ)"
  - label: "NVST6004"
    value: "r_bary 46.38 AU · i 12.81°"
    dim: "38 obs · circular KBO a ≈ 46.8 AU (e ≈ 0.02, Δχ² +0.08)"
  - label: "ADES & SARC"
    value: "3/3 MPC dry-run valid"
    dim: "21/21 SARC format/parity rules pass · needs +1 night for 6n SARC"
viewer_data:
  el:
    a: 44.029033
    e: 0.1161789
    i: 15.314507
    node: 298.831984
    peri: 138.228244
    M0: 61.068915
    n: 0.00337588
    epoch: 2461383.825770
  obs_jd:
    - 2461380.770949
    - 2461380.798462
    - 2461382.783570
    - 2461382.808037
    - 2461383.824970
    - 2461391.797041
    - 2461391.802520
    - 2461393.737429
    - 2461393.776553
  orbits_file: findings/code/three-live-rubin-cosmos-tnos-dec-2026/orbits.csv
  orbits:
    - { label: "NVST6001", a: 44.029033, e: 0.1161789, i: 15.314507, node: 298.831984, peri: 138.228244, color: "#38bdf8" }
    - { label: "NVST6003", a: 70.000000, e: 0.3599563, i: 26.195294, node: 312.835342, peri: 203.072178, color: "#f59e0b" }
    - { label: "NVST6004", a: 46.800000, e: 0.0212735, i: 12.837245, node: 281.421705, peri: 298.276045, color: "#34d399" }
reproduce:
  command: "python3 -I -W error findings/code/three-live-rubin-cosmos-tnos-dec-2026/verify.py"
  repo: null
  data_inputs: "Public Vera C. Rubin Observatory (X05) LSST alert stream via ALeRCE TAP and Fink LSST portal (DiaSource tables and Science/Template/Difference FITS cutouts, Dec 2026), live IAU MPC catalogs (MPCORB, Distant, Unusual, Comets, ITF), IMCCE SkyBoT, and VizieR static catalogs."
  files:
    - path: findings/code/three-live-rubin-cosmos-tnos-dec-2026/verify.py
      label: "Zero-dependency stdlib verifier checking all 3 SARC-compliant PSVs, 139 residuals, correlated chi2/dof, a-bounds, and photometry"
    - path: findings/code/three-live-rubin-cosmos-tnos-dec-2026/catalog.csv
      label: "Five-night summary table of arcs, barycentric distances, orbit bounds, RMS, chi2/dof, and multi-band photometry"
    - path: findings/code/three-live-rubin-cosmos-tnos-dec-2026/orbits.csv
      label: "Representative bound 8-planet barycentric orbital elements (>=6 decimals) for 3D viewer"
    - path: findings/code/three-live-rubin-cosmos-tnos-dec-2026/residuals.csv
      label: "All 139 verbatim X05 observations with per-observation 8-planet O-C residuals"
    - path: findings/code/three-live-rubin-cosmos-tnos-dec-2026/diagnostics.json
      label: "Profile semimajor-axis scans, MBA/Trojan/Centaur rejections, blind 4n->N5 residuals, colors, and MPC dry-run receipts"
    - path: findings/code/three-live-rubin-cosmos-tnos-dec-2026/psvs/NVST6001_X05.psv
      label: "Rubin SARC-compliant ADES 2022 PSV for NVST6001 (65 obs, 5 nights; MPC submit_psv_test valid)"
    - path: findings/code/three-live-rubin-cosmos-tnos-dec-2026/psvs/NVST6003_X05.psv
      label: "Rubin SARC-compliant ADES 2022 PSV for NVST6003 (36 obs, 5 nights; MPC submit_psv_test valid)"
    - path: findings/code/three-live-rubin-cosmos-tnos-dec-2026/psvs/NVST6004_X05.psv
      label: "Rubin SARC-compliant ADES 2022 PSV for NVST6004 (38 obs, 5 nights; MPC submit_psv_test valid)"
credit:
  observed_by: "Vera C. Rubin Observatory (X05; Simonyi Survey Telescope — LSSTCam; public alert stream via ALeRCE and Fink)"
  measured_by: "LSST Science Pipelines verbatim public DiaSource astrometry and photometry; linked and packaged into ADES 2022 by Nikhil Vinay Sharma"
  found_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent Researcher)"
data:
  survey: "Vera C. Rubin Observatory (X05) public LSST alert stream (Fink LSST portal and ALeRCE TAP)"
  release: "Live public COSMOS alerts through 2026-12-19 UTC"
  usage_rules: "100% public unauthenticated Rubin alert-stream DiaSource tables and FITS cutouts (NSF/DOE Vera C. Rubin Observatory)."
known_check:
  date: "2026-12-19"
  sources:
    - "Live IMCCE SkyBoT (-observer=X05, 1800″ at first/mid/last epochs): 0 TNOs, Centaurs, or comets"
    - "Live MPCORB (1.60M objects), Distant.txt (10,320), Unusual.txt (43,520), Comets, Dec 18–19 DOUs, and fresh ITF (8.93M lines): 0 narrow-cone matches (<=600″), 0 Dec 2026 X05 COSMOS ITF tracklets, and 61 wide-cone (<=25°) uncertain suspects rejected via joint N-body fits (RMS >= 3.05″, >30σ)"
    - "Live SkyDex main (19,249 files) and open PRs, Rubin Community, and Gaia DR3 (0/15 nights within 5″): 0 prior claims"
  result: "All 3 five-night COSMOS TNOs (139 detections) are novel and unclaimed."
reported_to: "not yet"
---

## Plain-language summary

We linked 139 unassociated December 2026 Rubin Observatory alerts into three new icy worlds orbiting 42–46 AU from the Sun in COSMOS. Each is tracked across five nights against blank template sky and passes all parallax, orbital, and catalog checks for novel trans-Neptunian objects.

## Introduction

Slow outer Solar System bodies move less than an arcsecond during short visits, leaving genuine trans-Neptunian objects (TNOs) unlinked in live Rubin alert streams. Multi-night topocentric linking recovers these faint worlds in real time.

## Methods

We searched public December 2026 Rubin (X05) COSMOS alerts from ALeRCE TAP and Fink using an exact Cerro Pachón parallax linker validated with reversed-parallax and time-shuffled controls (zero false positives). All 139 detections carry ssObjectId = 0, zero dipoles, TAI-to-UTC (−37.000 s) timestamps, and verbatim Fink astrometric covariances and PSF photometry. We visually verified North-up East-left Science, Template, and Difference cutouts on all 15 object-nights, fit 8-planet barycentric N-body orbits (0.01″ floor), and cleared all targets against live SkyBoT, fresh MPCORB (narrow and 25° wide-cone N-body linkage), ITF, Gaia DR3, and SkyDex.

## Results

All three worlds lie firmly beyond Neptune at 42.05–46.38 AU, rejecting main-belt (4 AU), Trojan (5.2 AU), and Centaur (25 AU) orbits at >8,450σ, >6,070σ, and >398σ, with blind 4-night predictions matching night five (2026-12-19 UTC) to 0.15″–0.22″ median separation. Red colors (g − r = 0.43–0.59, r − i = 0.35–0.46) and H_V = 7.38–7.46 imply ~96–222 km diameters (p_V = 0.20–0.04).

|Object|Obs (Nights, Arc)|r_bary (AU)|i / Ω (°)|Honest a, e Bound|RMS_2D / χ²/dof|
|:---|:---|:---|:---|:---|:---|
|NVST6001|65 (5n, 13.01 d)|42.05|15.31 / 298.83|a ≥ 44 AU, e ≥ 0.11|0.147″ / 0.842|
|NVST6003|36 (5n, 11.04 d)|44.93|26.70 / 313.23|a ≥ 70 AU, e ≥ 0.36|0.145″ / 0.653|
|NVST6004|38 (5n, 11.05 d)|46.38|12.81 / 281.26|a ≈ 46.8 AU, e ≈ 0.02|0.150″ / 0.804|

## Discussion

Over 11–13 day arcs, distance and orbital plane are tightly constrained while upper semimajor-axis tails remain degenerate: NVST6001 matches a mildly eccentric classical KBO (a = 44.0 AU, e = 0.11, Δχ² = 0.00), NVST6004 fits a near-circular classical orbit (a = 46.8 AU, e = 0.02, Δχ² = +0.08), and only high-inclination NVST6003 rules out a ≤ 65 AU (>40σ, Δχ² = +1,679), indicating a scattered or detached orbit with a ≥ 70 AU. All three ADES 2022 PSVs pass all 21 Rubin SARC format/parity rules and live MPC submit_psv_test validation (zero warnings) at five nights (χ²/dof = 0.65–0.84 ≤ 2.0); one additional COSMOS night within 30 days will reach the 6-night SARC tno-window threshold for signing and MPC submission, and early 2027 arcs will unlock HSC-SSP UltraDeep and DECam precovery (especially for NVST6004, 0.69° from COSMOS center).
