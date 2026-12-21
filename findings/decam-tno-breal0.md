---
id: decam-tno-breal0
name: "Three-Opposition Kuiper Belt Candidate Breal0 (2016–2019 DECam)"
short_description: "WITHDRAWN (2026-12-19): same object as GCT0092 in the GCT survey catalogue (Skydex gct-archive-407-tnos)"
claim: "WITHDRAWN (2026-12-19) as not a new discovery: Breal0 is GCT0092, a 3:2 plutino first reported in the GCT survey catalogue (Skydex gct-archive-407-tnos, posted 2026-12-10, 2009–2025 arc, marked as sent to the MPC by 2026-12-13), whose a, e, i and node (39.497 AU, 0.0464, 8.435°, 32.457°) match ours (39.4950 AU, 0.0451, 8.4351°, 32.476°), while its argument of perihelion (252.236° against our 246.59°, for which we publish no uncertainty) differs and it gives no epoch. Our 12 DECam positions (2016–2019) remain public in astrometry.psv, and MPC WAMO flags them as near-duplicates without naming the source."
claim_type: new discovery
status: withdrawn
withdrawn: true
kind: trans-neptunian-object
uat:
  - Trans-Neptunian objects
  - Classical Kuiper belt objects
  - Orbit determination
  - Astrometry
moving: true
discoverer: "Josh Ludan (@JMRLudan), with AI agents (Claude, Gemini)"
discovered_date: "2026-12-18"
viewer: solar-orbit
coords:
  ra_deg: 37.886739
  dec_deg: 16.408161
  epoch_mjd: 58486.081725
identifiers:
  - "Breal0"
images:
  crosshair: false
  fov_arcsec: 12.0
  cutout_label: 'CTIO DECam (W84) single-exposure detections across 2016–2019 · 12.0" FOV (N up, E left)'
  scale_label: '2" (~58,000 km at 39.9 AU)'
  cutouts:
    - src: "findings/assets/decam-tno-breal0/epoch_2016_z.webp"
      label: "DECam z · 2016-07-23 · z=22.94 · SNR 4.8"
      crosshair: [0.50, 0.50]
    - src: "findings/assets/decam-tno-breal0/epoch_2017_i.webp"
      label: "DECam i · 2017-07-02 · i=22.70 · SNR 5.6"
      crosshair: [0.50, 0.50]
    - src: "findings/assets/decam-tno-breal0/epoch_2018_r.webp"
      label: "DECam r · 2018-10-15 · r=22.79 · SNR 11.9"
      crosshair: [0.50, 0.50]
    - src: "findings/assets/decam-tno-breal0/epoch_2019_g.webp"
      label: "DECam g · 2019-01-03 · g=23.36 · SNR 7.0"
      crosshair: [0.50, 0.50]
summary_rows:
  - label: Withdrawn (2026-12-19)
    value: "Same object as GCT0092 (GCT survey)"
    dim: "Skydex gct-archive-407-tnos · on Skydex since 2026-12-10 · first observed 2009-10-15, 26 observations on 18 nights to 2025-10-29"
  - label: Barycentric orbit
    value: "a 39.4950 ± 0.0027 AU · q 37.71 ± 0.04 AU · e 0.0451"
    dim: "i = 8.4351°, Q = 41.3 AU, P = 248.0 yr (MJD 60000.0)"
  - label: Verified arc
    value: "2.45 yr · 3 oppositions · 12 W84 obs"
    dim: "2016-07-23 to 2019-01-03 · 2D RMS 0.130″ (chi2 = 18.55/18)"
  - label: Blind validation
    value: "4 / 4 calendar years within 0.20″–0.38″ median"
    dim: "Drop 2016: 0.378″ · drop 2017: 0.204″ · drop 2019: 0.203″"
  - label: Photometry & size
    value: "H_V = 7.11 · g-r = +0.86 ± 0.10"
    dim: "Red Kuiper belt surface · D ~ 101–252 km"
  - label: MPC status
    value: "Flagged near-duplicate (12/12, MPC WAMO 2026-12-19)"
    dim: "Submission 2026-12-18T18:19:52.595_0000CQiY (accepted for processing 2026-12-18; WAMO does not name the source)"
viewer_data:
  export_pill: "WITHDRAWN (= GCT0092) · Breal0 · 3-opp TNO · a = 39.495 AU · e = 0.0451 · i = 8.44° · 2.45 yr"
  el:
    a: 39.494952
    e: 0.045103
    i: 8.435111
    node: 32.476242
    peri: 246.588228
    M0: 124.646124
    n: 0.00397359
    epoch: 2460000.5
  obs_jd:
    - 2457592.911728
    - 2457936.941635
    - 2458070.681323
    - 2458339.916221
    - 2458339.917615
    - 2458368.858464
    - 2458406.708545
    - 2458424.749462
    - 2458426.731622
    - 2458427.714913
    - 2458485.581492
    - 2458486.581725
reproduce:
  command: "python3 -I -B findings/code/decam-tno-breal0/verify.py"
  files:
    - path: findings/code/decam-tno-breal0/verify.py
      label: Standard-library verifier checking ADES rows, GM_SSB orbital identities, RMS, controls, and manifest
    - path: findings/code/decam-tno-breal0/astrometry.psv
      label: Public IAU ADES 2022 PSV astrometry (12 Gaia-DR3-calibrated W84 detections, 2016–2019)
    - path: findings/code/decam-tno-breal0/measurements.json
      label: Canonical GM_SSB 8-planet orbit, O-C residuals, LOOO validation, controls, and 2027 ephemeris
    - path: findings/code/decam-tno-breal0/searches.json
      label: MPCORB, MPChecker, ITF corridor, OrbitSift, Skydex, and static-sky control logs
    - path: findings/code/decam-tno-breal0/archive.json
      label: Public NOIRLab DECam exposure inventory and MPC receipt metadata
    - path: findings/code/decam-tno-breal0/manifest.json
      label: File byte sizes and integrity digests
  data_inputs: "Public NOIRLab Astro Data Archive CTIO DECam (W84) InstCal exposures and DQMasks (2016–2019), Legacy Survey DR10, ESA Gaia DR3, and Pan-STARRS1 DR2."
credit:
  observed_by: "CTIO Blanco 4 m / DECam (MPC W84) via NOIRLab Astro Data Archive"
  measured_by: "Josh Ludan, with AI agents (Claude, Gemini)"
  found_by: "Josh Ludan (@JMRLudan), with AI agents (Claude, Gemini) (first reported in the GCT survey as GCT0092, Skydex gct-archive-407-tnos, 2026-12-10)"
data:
  survey: "CTIO DECam (NOIRLab Astro Data Archive)"
  release: "Public NOIRLab InstCal FITS + ESA Gaia DR3 + Pan-STARRS1 DR2"
  usage_rules: "100% public archival CTIO DECam (W84) observations; zero proprietary or embargoed data used."
known_check:
  date: "2026-12-18"
  sources: "MPC MPCORB (1,601,563 orbits), live MPChecker, MPC ITF (2012–2026 corridor), OrbitSift, Skydex"
  result: |
    Zero matches across MPCORB, live MPChecker, MPC ITF (0 hits within 30" of any detection and 0 hits
    within 25" of the 2012–2026 ephemeris corridor), OrbitSift, and Skydex (1,585 findings, 635 follow-ups,
    14 open PRs). All 12 W84 observations were accepted by MPC (2026-12-18T18:19:52.595_0000CQiY).
    See findings/code/decam-tno-breal0/searches.json.
    Recheck 2026-12-19: the Skydex check above compared names and entry coordinates, not the orbital elements in batch
    catalogues. The GCT survey entry gct-archive-407-tnos (posted 2026-12-10; linked with OrbitSift) lists GCT0092 with elements
    matching ours but posts no positions for it; our OrbitSift check returned no match for it either.
    MPC WAMO (2026-12-19) flags all 12 of our observations as near-duplicates and does not name the source.
reported_to: "IAU Minor Planet Center, 2026-12-18, Submission ID 2026-12-18T18:19:52.595_0000CQiY (12/12 W84 obs accepted; Helpdesk archival verification ticket MPCHLP-7560 filed; status as of 2026-12-18). MPC WAMO 2026-12-19: all 12 flagged near-duplicate (source not named)."
---

> **WITHDRAWN (2026-12-19):** `Breal0` is `GCT0092` (Skydex `gct-archive-407-tnos`); see Corrections.

## Plain-language summary

Twelve archival Dark Energy Camera images from `2016` to `2019` trace a red icy body near `39.5 AU`, first reported as `GCT0092` in the GCT survey catalogue (Skydex `gct-archive-407-tnos`). Our three-opposition orbit matches that catalogue's longer `2009–2025` orbit.

## Introduction

Low-eccentricity objects near `a ≈ 39.5 AU` sit in a dynamically sensitive region shaped by Neptune's `3:2` resonance and the `ν_8` secular resonance. `Breal0` was initially detected over four nights (`21.0 d`) in late `2018` DECam data before targeted archival linking extended its arc across three consecutive oppositions back to `2016 July`.

## Methods

We measured Gaia-DR3-calibrated PSF centroids (`0.012″–0.015″` plate RMS) and Pan-STARRS1 DR2 magnitudes across `12` single-exposure NOIRLab DECam (`W84`) cutouts in `g, r, i, z` (`2016–2019`), fitting an 8-planet `DOP853` N-body orbit (`GM_SSB` barycentric elements). All archival detections passed NOIRLab DQMask vetting, and all three `2016–2017` precovery epochs (`2016-07-23 z`, `2017-07-02 i`, `2017-11-13 g`) passed same-band off-epoch DECam blank-sky controls (`90–250 s`, `SNR = -0.37` to `+0.45`).

## Results

At epoch `MJD 60000.0 TDB`, the `12` clean `W84` detections lock a three-opposition orbit (`2.45 yr`, `2D RMS = 0.130″`, `χ²/dof = 18.55/18`) with `a = 39.4950 ± 0.0027 AU`, `e = 0.0451 ± 0.0010`, `q = 37.71 ± 0.04 AU`, and `i = 8.4351°`. Blind leave-one-year-out fits recover every held-out year within `0.203″–0.378″` median (`0.378″` dropping `2016`; `0.204″` dropping `2017`; `0.203″` dropping `2019`), and `g, r, i, z` photometry shows a red surface (`g - r = +0.86 ± 0.10`, `H_V = 7.11`, equivalent diameter `101–252 km` for `p_V = 0.25–0.04`).

| Quantity (Barycentric `GM_SSB`, MJD 60000.0 TDB) | Value | Notes |
|---|---|---|
| Semi-major axis `a` / Eccentricity `e` | `39.4950 ± 0.0027 AU` / `0.0451 ± 0.0010` | `q = 37.71 ± 0.04 AU`, `Q = 41.3 AU`, `P = 248.0 yr` |
| Inclination `i` / Colors | `8.4351° ± 0.0005°` / `g - r = +0.86 ± 0.10` | `H_V = 7.11` (`D ≈ 101–252 km`) |
| Arc / Fit residuals | `2.45 yr` (`12` `W84` obs, `3` opps) | `2D RMS = 0.130″`, `χ²/dof = 18.55/18` |

## Discussion

Although `a = 39.49 AU` lies near the `3:2` Plutino semi-major axis, its low eccentricity (`e = 0.045`) and `2.45`-year arc leave its resonant versus inner-classical status open from our arc alone. During vetting we excluded `c4d_180908_062515_r` (bad column `0.6 px` from PSF center) and four `2025-10-29` candidates matching static stars (`+2.1` to `+13.2σ`) in a `2020-01-03` `150 s` `VR` control; all our detections come from `W84`. A `2027` recovery ephemeris is in `measurements.json`.

## Corrections

- **2026-12-19 (Withdrawn):** same object as `GCT0092` in the GCT survey catalogue (Skydex `gct-archive-407-tnos`, `2026-12-10`, sent to the MPC by `2026-12-13`): `a`, `e`, `i` and node match; its argument of perihelion (`252.236°` against our `246.59°`) differs and it gives no epoch. Its `2009–2025` arc classes it as a `3:2` plutino and ends on `2025-10-29`, the night of the four candidates we rejected (Discussion); one may have been the object, and we have not re-measured them. Our `2026-12-18` check compared names and coordinates, not catalogue elements; that entry posts no positions for it. MPC WAMO flags all `12` observations as near-duplicates without naming the source. Removed: the `2027` recovery sentence.
