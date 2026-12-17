---
id: rubin-galplane-tno-j1907-2327
name: "Rubin Gal-Plane TNO J1907-2327"
short_description: "Bright ~243–556 km Kuiper Belt object candidate emerging from the Milky Way Bulge"
claim: "A bright 1-opposition trans-Neptunian object candidate detected across 3 Rubin r-band nights (r = 21.66–21.80, 5.0-day arc) at Galactic latitude b = −13.8°. An 8-planet barycentric fit places it at r_bary = 45.0–45.2 AU (43.0–47.0 AU prograde bound; H_V = 5.39–5.44, D ≈ 243–556 km for p_V = 0.20–0.04) with empirical global E_false ≈ 2–3×10⁻⁵."
claim_type: new discovery
status: candidate
kind: trans-neptunian-object
uat:
  - Trans-Neptunian objects
  - Kuiper belt
  - Classical Kuiper belt objects
moving: true
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
discovered_date: "2026-12-16"
viewer: figure
coords:
  ra_deg: 286.8552298
  dec_deg: -23.4550061
  epoch_mjd: 61234.287258
identifiers:
  - "T2_priorityA_galplane_0009"
  - "DiaSource 170644227613001990"
  - "DiaSource 170661895669285725"
  - "DiaSource 170666258647745126"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/rubin-galplane-tno-j1907-2327/epoch1-2026-07-09-r.webp
      label: "2026-07-09 05:34 UTC · Rubin r = 21.80 · SNR 35.5"
    - src: findings/assets/rubin-galplane-tno-j1907-2327/epoch2-2026-07-13-r.webp
      label: "2026-07-13 06:53 UTC · Rubin r = 21.67 · SNR 15.4"
    - src: findings/assets/rubin-galplane-tno-j1907-2327/epoch3-2026-07-14-r.webp
      label: "2026-07-14 05:39 UTC · Rubin r = 21.66 · SNR 32.8"
  fov_arcsec: 6
  scale_label: '1.0" (~32,000 km at 45 AU)'
  figure: findings/assets/rubin-galplane-tno-j1907-2327/diagnostic.webp
  figure_caption: "Four-panel diagnostic: (A) 8-planet MU_SSB forced-bound RMS valley isolating r_bary = 43.0–47.0 AU (nominal 45.17 AU); (B) 2013–2027 Galactic latitude passage explaining zero archival precovery; (C) 2027-07-15 Rubin opposition recovery box (~36'–42' × 5'); (D) 3-epoch r-band photometry, H_V/diameter range, and empirical global FAP."
summary_rows:
  - label: distance
    value: "45.0–45.2 AU (nominal)"
    dim: "43.0–47.0 AU prograde bound · i = 3.7°–6.3°"
  - label: size (inferred)
    value: "D ≈ 243–556 km"
    dim: "H_V = 5.39–5.44 (H_r = 5.13–5.18) · p_V = 0.20–0.04"
  - label: arc & sky
    value: "3 Rubin r nights · 5.00 d"
    dim: "r = 21.66–21.80 · b = −13.8° · β = −0.9°"
  - label: empirical FAP
    value: "E_false ≈ 2–3×10⁻⁵"
    dim: "global across 13,437 Priority-A seeds"
  - label: 2027 recovery
    value: "RA 287.81°–288.57°, Dec −23.45° to −23.36°"
    dim: "2027-07-15 LOV ~36'–42' × 5' (nom. 288.12°, −23.42°)"
reproduce:
  command: "python3 findings/code/rubin-galplane-tno-j1907-2327/verify.py"
  files:
    - path: findings/code/rubin-galplane-tno-j1907-2327/astrometry.csv
      label: "Exact 3-epoch Rubin PPDB/Fink astrometry, photometry, and quality flags"
    - path: findings/code/rubin-galplane-tno-j1907-2327/orbit_and_recovery.json
      label: "8-planet MU_SSB fit, distance scan, FAP inputs, archival audit, and 2027 ephemeris"
    - path: findings/code/rubin-galplane-tno-j1907-2327/verify.py
      label: "Zero-dependency Python stdlib verification script"
  repo: null
  data_inputs: "Public Rubin PPDB HATS catalog (data.lsdb.io), live public Fink LSST alert broker & cutouts (api.lsst.fink-portal.org), and public NOIRLab DECam InstCal archive (astroarchive.noirlab.edu)."
credit:
  observed_by: "NSF-DOE Vera C. Rubin Observatory (LSSTCam, X05); public DECam archival search via CTIO/NOIRLab"
  measured_by: "Rubin LSST Science Pipelines (public PPDB and Fink alert stream)"
  found_by: "Nikhil Vinay Sharma (@nnnvs)"
data:
  survey: "NSF-DOE Vera C. Rubin Observatory (public alert stream / PPDB); NOIRLab DECam archival check"
  release: "Public Rubin PPDB HATS (data.lsdb.io), public Fink LSST alert cutouts (api.lsst.fink-portal.org), and public NOIRLab AstroArchive DECam InstCal frames"
  usage_rules: "All astrometry, photometry, and alert cutouts are public Rubin LSST alert-stream / PPDB products from data.lsdb.io and api.lsst.fink-portal.org (no proprietary DP2 data); archival DECam frames are public NOIRLab AstroArchive releases."
known_check:
  date: "2026-12-16"
  sources:
    - "IMCCE SkyBoT (X05, 180 arcsec)"
    - "MPC Distant.txt and MPC ITF (8.96M observations)"
    - "ESA Gaia DR3 TAP (120 arcsec)"
    - "Fink LSST broker all-time conesearch"
    - "rubin.community/latest.json"
    - "Skydex findings"
  result: "0 known Solar System objects within 180 arcsec in SkyBoT (X05) or MPC Distant/ITF; 0 Gaia DR3 stars within 2.5 arcsec of any epoch; 0/3 diaSourceIds present in rubin.community/latest.json."
reported_to: "not yet"
---

## Plain-language summary

Using public Rubin Observatory alerts, we found a bright icy world candidate orbiting roughly 45 times farther from the Sun than Earth in the Kuiper Belt. Having spent the past decade crossing the dusty, crowded Milky Way bulge, it escaped earlier surveys and awaits confirmation when Rubin revisits this sky in mid-2027.

## Introduction

Bright trans-Neptunian object (TNO) surveys avoided low Galactic latitudes because stellar crowding and extinction degrade image subtraction and linking. Early Rubin observations near the Galactic bulge (b = −13.8°) are now uncovering bright outer Solar System bodies emerging from the Milky Way plane.

## Methods

We harvested blank-sky singletons from the public Rubin Prompt Products Database (PPDB), applied the −37.0 s TAI-to-UTC correction to `midpointMjdTai`, and linked slow opposition movers across nights. We vetted all three epochs against live Fink cutouts, Gaia DR3, SkyBoT (X05), the Minor Planet Center Isolated Tracklet File, and public Rubin trackers, then fitted an 8-planet barycentric N-body orbit and forced-bound distance scan. Empirical accidental-linkage rates came from live Fink r-band densities across 13,437 Priority-A seeds, alongside a 13-year archival DECam pixel precovery audit.

## Results

Rubin detected the candidate on all three r-band nights covering this field during 2026 July 9–14 (5.00-day arc; motion −66.63″/d in RA, −8.65″/d in Dec), showing clean point sources on blank templates with steady brightness (r = 21.66–21.80 mag). An 8-planet barycentric fit constrains the prograde bound distance to 43.0–47.0 AU (nominal 45.0–45.2 AU, inclination 3.7°–6.3°; forced-bound fits at ≤35 AU or ≥65 AU fail with RMS ≥ 4.8″), with empirical global false-alarm expectation ~2–3×10⁻⁵. Its inferred H_r = 5.13–5.18 (H_V = 5.39–5.44 for V − r = +0.26, G = 0.15) implies D ≈ 243–556 km for standard TNO albedos (p_V = 0.20–0.04).

| UTC Epoch | MJD (UTC) | RA, Dec (deg) | r (AB mag) | SNR / Rel. |
|---|---|---|---|---|
| 2026-07-09 05:34:42.58 | 61230.232437 | 286.9370992, −23.4452464 | 21.803 ± 0.030 | 35.5 / 0.99985 |
| 2026-07-13 06:53:39.09 | 61234.287258 | 286.8552298, −23.4550061 | 21.667 ± 0.069 | 15.4 / 0.99993 |
| 2026-07-14 05:39:21.24 | 61235.235662 | 286.8361645, −23.4572654 | 21.664 ± 0.033 | 32.8 / 0.99834 |

## Discussion

Because this candidate rests on a single-opposition 5.0-day arc—without detections in two +38 min i-band visits where local blank-sky alert yield vanished—semi-major axis and eccentricity remain degenerate, so Minor Planet Center submission awaits a second opposition. Backward integration explains the lack of precoveries: the object crossed the Galactic Equator in 2013–2014 (b ≈ +0.6° / −0.5° across clones, nominal +0.3° / −0.8°) behind heavy Bulge dust, while 2024 DECam imaging left a 0.12° gap at r = 45.35–45.55 AU. On 2027 July 15, the recovery box spans ~36′–42′ × 5′ (RA 287.81°–288.57°, Dec −23.45° to −23.36°, nominal 288.12°, −23.42°), well inside one LSSTCam field; astrometry, orbital tables, and `verify.py` live in `findings/code/rubin-galplane-tno-j1907-2327/`.
