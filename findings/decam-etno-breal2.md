---
id: decam-etno-breal2
name: "Extreme TNO Candidate Breal2 (12.1-yr DECam Arc)"
short_description: "WITHDRAWN (2026-12-19): same object as Paul Barbaste's PBFP08 (found 2026-11-13, on Skydex since 2026-12-09)"
claim: "WITHDRAWN (2026-12-19): The new-discovery claim is withdrawn. Breal2 is the same object as Paul Barbaste's PBFP08 (Skydex decam-archive-tnos-mpc-2026-11-15: found 2026-11-13, sent to the MPC 2026-11-15, on Skydex since 2026-12-09), which Gioele Cerati identified with GCT0124 in his catalogue (follow-up of 2026-12-16). 13 of our 19 DECam detections are the same exposures. MPC WAMO flags all 19 of our observations, submitted 2026-12-18, as near-duplicates and does not name the source. Our orbit (a = 310.14 ± 0.08 AU, e = 0.88153, q = 36.7422 AU, i = 20.0687°) agrees with theirs; our detections from 2019 May to 2025 May are, as far as we found, the first published positions after Barbaste's last (2019-02-06). Data, orbit and code are unchanged."
claim_type: new discovery
status: withdrawn
withdrawn: true
kind: extreme-trans-neptunian-object
uat:
  - Trans-Neptunian objects
  - Detached objects
  - Scattered disk objects
  - Orbit determination
moving: true
discoverer: "Josh Ludan (@JMRLudan), with AI agents (Claude, Gemini)"
discovered_date: "2026-12-18"
viewer: solar-orbit
coords:
  ra_deg: 214.333808
  dec_deg: -7.611212
  epoch_mjd: 60815.242697
identifiers:
  - "Breal2"
images:
  crosshair: false
  fov_arcsec: 12.0
  cutout_label: 'CTIO DECam (W84) single-exposure detections across 2013–2025 · 12.0" FOV (N up, E left)'
  scale_label: '2" (~56,000 km at 38.4 AU)'
  cutouts:
    - src: "findings/assets/decam-etno-breal2/epoch_2013_r.webp"
      label: "DECam r · 2013-04-16 · r=22.22 · SNR 15.5"
      crosshair: [0.50, 0.50]
    - src: "findings/assets/decam-etno-breal2/epoch_2016_z.webp"
      label: "DECam z · 2016-07-22 · z=22.25 · SNR 9.0"
      crosshair: [0.50, 0.50]
    - src: "findings/assets/decam-etno-breal2/epoch_2017_r.webp"
      label: "DECam r · 2017-03-02 · r=22.13 · SNR 17.6"
      crosshair: [0.50, 0.50]
    - src: "findings/assets/decam-etno-breal2/epoch_2018_i.webp"
      label: "DECam i · 2018-03-07 · i=22.00 · SNR 9.8"
      crosshair: [0.50, 0.50]
    - src: "findings/assets/decam-etno-breal2/epoch_2022_i.webp"
      label: "DECam i · 2022-05-23 · i=22.96 · SNR 8.9"
      crosshair: [0.50, 0.50]
    - src: "findings/assets/decam-etno-breal2/epoch_2025_r.webp"
      label: "DECam r · 2025-05-20 · r=22.26 · SNR 11.8"
      crosshair: [0.50, 0.50]
summary_rows:
  - label: Withdrawn (2026-12-19)
    value: "Same object as Paul Barbaste's PBFP08"
    dim: "Skydex decam-archive-tnos-mpc-2026-11-15 · found 2026-11-13 · MPC 2026-11-15 · on Skydex since 2026-12-09 · = Cerati GCT0124 · 13 of 19 exposures shared"
  - label: Barycentric orbit
    value: "a 310.14 ± 0.08 AU · q 36.7422 AU · e 0.88153"
    dim: "i = 20.0687°, Q = 583.5 AU, P = 5458 yr (MJD 60000.0)"
  - label: Verified arc
    value: "12.09 yr · 8 oppositions · 19 W84 obs"
    dim: "2013-04-15 to 2025-05-20 · 2D RMS 0.089″ (chi2 = 30.05/32)"
  - label: Blind LOOO
    value: "8 / 8 oppositions within 0.03″–0.12″ median"
    dim: "Drop 2013: 0.062″ · drop 2025: 0.064″"
  - label: Photometry & size
    value: "H_V = 6.89 · g-r = +0.63 · r-i = +0.37"
    dim: "D ~ 111–278 km (p_V = 0.25–0.04)"
  - label: MPC status
    value: "Flagged near-duplicate (19/19, MPC WAMO 2026-12-19)"
    dim: "Submission 2026-12-18T18:19:52.595_0000CQiY (accepted for processing 2026-12-18; WAMO does not name the source)"
viewer_data:
  export_pill: "WITHDRAWN (= PBFP08) · Breal2 · Extreme TNO · a = 310.14 AU · q = 36.7422 AU · 12.09 yr · 8 opp"
  el:
    a: 310.142329
    e: 0.881531
    i: 20.068745
    node: 199.544817
    peri: 346.117238
    M0: 0.803620
    n: 0.00018057
    epoch: 2460000.5
  obs_jd:
    - 2456398.494022
    - 2456398.498133
    - 2456398.502419
    - 2456398.506517
    - 2457591.543115
    - 2457814.790799
    - 2457814.888441
    - 2457878.517379
    - 2457893.622920
    - 2458142.873778
    - 2458143.863055
    - 2458184.803391
    - 2458186.854995
    - 2458187.860665
    - 2458520.885190
    - 2458613.772741
    - 2459340.698251
    - 2459722.759553
    - 2460815.742697
reproduce:
  command: "python3 -I -B findings/code/decam-etno-breal2/verify.py"
  files:
    - path: findings/code/decam-etno-breal2/verify.py
      label: Standard-library verifier checking ADES rows, GM_SSB orbital identities, RMS, controls, and manifest
    - path: findings/code/decam-etno-breal2/astrometry.psv
      label: Public IAU ADES 2022 PSV astrometry (19 Gaia-DR3-calibrated W84 detections, 2013–2025)
    - path: findings/code/decam-etno-breal2/measurements.json
      label: Canonical GM_SSB 8-planet orbit, O-C residuals, LOOO validation, controls, and 2027 ephemeris
    - path: findings/code/decam-etno-breal2/searches.json
      label: MPCORB, MPChecker, ITF corridor, OrbitSift, Skydex, and static-sky control logs
    - path: findings/code/decam-etno-breal2/archive.json
      label: Public NOIRLab DECam exposure inventory and MPC submission receipt metadata
    - path: findings/code/decam-etno-breal2/manifest.json
      label: File byte sizes and integrity digests
  data_inputs: "Public NOIRLab Astro Data Archive CTIO DECam (W84) InstCal exposures and DQMasks (2013–2025), Legacy Survey DR10, ESA Gaia DR3, and Pan-STARRS1 DR2."
credit:
  observed_by: "CTIO Blanco 4 m / DECam (MPC W84) via NOIRLab Astro Data Archive"
  measured_by: "Josh Ludan, with AI agents (Claude, Gemini)"
  found_by: "Josh Ludan (@JMRLudan), with AI agents (Claude, Gemini) (first found by Paul Barbaste as PBFP08)"
data:
  survey: "CTIO DECam (NOIRLab Astro Data Archive)"
  release: "Public NOIRLab InstCal FITS + ESA Gaia DR3 + Pan-STARRS1 DR2"
  usage_rules: "100% public archival CTIO DECam (W84) observations; zero proprietary or embargoed datasets used."
known_check:
  date: "2026-12-18"
  sources: "MPC MPCORB (1,601,563 orbits), live MPChecker, MPC ITF (2012–2026 corridor), OrbitSift, Skydex"
  result: |
    Zero matches across MPCORB, live MPChecker, MPC ITF (0 hits within 30" of any detection and 0 hits
    along the 2012–2026 ephemeris corridor within 25"), OrbitSift, and Skydex (1,585 findings, 635 follow-ups,
    14 open PRs; a benign 98.7' cone proximity to main-belt asteroid 10757 is unrelated). All 19 W84 obs
    were accepted for processing by the MPC (2026-12-18T18:19:52.595_0000CQiY). See findings/code/decam-etno-breal2/searches.json.
    Recheck 2026-12-19: the Skydex check above did not find Paul Barbaste's PBFP08
    (decam-archive-tnos-mpc-2026-11-15; found 2026-11-13, sent to the MPC 2026-11-15, on Skydex since
    2026-12-09), which is the same object, nor Gioele Cerati's follow-up identifying it with GCT0124
    (gct-catalogue-cross-identification, 2026-12-16). 13 of our 19 detections are the same DECam exposures.
    MPC WAMO (2026-12-19) flags all 19 of our observations as near-duplicates and does not name the source.
reported_to: "IAU Minor Planet Center, 2026-12-18, Submission ID 2026-12-18T18:19:52.595_0000CQiY (19/19 W84 obs accepted for processing; Helpdesk archival verification ticket MPCHLP-7560 filed; provisional designation pending). MPC WAMO 2026-12-19: all 19 flagged near-duplicate (source not named)."
---

> **WITHDRAWN (2026-12-19):** Not a new discovery: `Breal2` is Paul Barbaste's `PBFP08`, on Skydex since `2026-12-09`. See Corrections below; the data, orbit and code are unchanged.

## Plain-language summary

Nineteen archival images from the Dark Energy Camera taken between `2013` and `2025` trace an icy world, first reported by Barbaste as `PBFP08`, swinging out to `584 AU` from the Sun every `5,458` years.

## Introduction

`Breal2` first appeared as a five-night `2018` `i`-band tracklet in our archival DECam outer-Solar-System search before iterative linking recovered seven additional oppositions back to `2013` and forward to `2025`.

## Methods

We extracted single-exposure NOIRLab DECam (`W84`) InstCal FITS cutouts across `2013–2025`, measured PSF centroids tied CCD-by-CCD to Gaia DR3 (`0.012″–0.015″` median plate RMS) with exact mid-exposure UTC timestamps, and calibrated `g, r, i, z` photometry against Pan-STARRS1 DR2. Orbits were fitted with an 8-planet `DOP853` N-body integrator (`Mercury–Neptune`, barycentric elements using total Solar System mass `GM_SSB`), while archival detections were audited against NOIRLab DQMasks, Legacy Survey DR10 (`SNR = -2.33` to `+1.83`), and deeper off-epoch DECam control frames (`SNR = -0.51` to `+0.63`) to reject static background stars and cosmic rays.

## Results

All `19` clean `W84` detections across eight oppositions (`2013`, `2016`, `2017`, `2018`, `2019`, `2021`, `2022`, `2025`) lock a single barycentric orbit (`2D RMS = 0.089″`, `χ²/dof = 30.05/32`), with blind leave-one-opposition-out predictions matching every held-out season within `0.030″–0.117″` median (`0.062″` dropping `2013`; `0.064″` dropping `2025`). Multi-band photometry gives moderately red outer-Solar-System colors (`g - r = +0.63 ± 0.12`, `r - i = +0.37 ± 0.08`) and `H_V = 6.89` (equivalent diameter `111–278 km` for geometric albedos `0.25–0.04`), with the object receding past its `2011.0` perihelion (`r_h = 39.3 AU` in `2025`).

| Quantity (Barycentric `GM_SSB`, MJD 60000.0 TDB) | Value | Notes |
|---|---|---|
| Semi-major axis `a` / Aphelion `Q` | `310.14 ± 0.08 AU` / `583.5 AU` | `P = 5458 yr`, `T_p = 2011.0` |
| Eccentricity `e` / Perihelion `q` | `0.88153 ± 0.00003` / `36.7422 ± 0.0002 AU` | `i = 20.0687°`, `ϖ = 185.66°` |
| Arc / Fit residuals | `12.09 yr` (`19` `W84` obs, `8` opps) | `2D RMS = 0.089″`, `χ²/dof = 30.05/32` |

## Relation to PBFP08

Our orbit agrees with Barbaste's (`a = 309.9 AU`, `e = 0.881`, `i = 20.1°`, `q = 36.7 AU`; `28` positions, `2013–2019`) and with Cerati's `GCT0124` (`a = 310.08 AU`; `25` unpublished positions on `21` nights). As far as we found, our `2019-05-10` to `2025-05-20` detections are the first published positions after Barbaste's last (`2019-02-06`); the MPC flags them as near-duplicates too.

## Discussion

With `q = 36.74 AU` and `a = 310.1 AU`, `Breal2` sits near the transition between Neptune-scattering and detached extreme TNOs (`ϖ = 185.7°`). Three archival candidates were excluded during vetting (two static background blends on `2016-07-21` and `2022-05-23`, plus one `2021-05-06` cosmic ray); all detections come from one observatory (`W84`). A `2027` recovery ephemeris is in `measurements.json`.

## Corrections

- **2026-12-19 (Withdrawn):** `Breal2` is Paul Barbaste's `PBFP08` (Skydex `decam-archive-tnos-mpc-2026-11-15`: found `2026-11-13`, sent to the MPC `2026-11-15`, on Skydex since `2026-12-09`), which Gioele Cerati identified with `GCT0124` (`2026-12-16`). `13` of our `19` detections are the same exposures. MPC WAMO flags all `19` of our observations as near-duplicates and does not name the source.
