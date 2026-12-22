---
id: decam-dtn0022
name: DTN0022
short_description: "47-82 km classical Kuiper belt object, 3 seasons in archival DECam images"
subtitle: "TNO candidate · a = 43.4 AU · e = 0.091 · i = 10.2 deg · DECam 2020-2025"
claim: "Candidate classical Kuiper belt object (DTN0022) found by an AI-run shift-and-stack search of public CTIO DECam (W84) images and seen on 6 nights from 2020 to 2025. One orbit fits all 12 reported positions: a = 43.4 AU, e = 0.091, i = 10.2 deg (barycentric), H_V ~ 9.3 (roughly 47-82 km for albedo 0.15 to 0.05)."
claim_type: discovery
status: reported
kind: trans-neptunian-object
moving: true
discoverer: "Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-22"
viewer: solar-orbit
coords:
  ra_deg: 353.7958939
  dec_deg: -2.4708379
  epoch_mjd: 59143.03968
identifiers:
  - DTN0022
  - "MPC submission 2026-12-22T13:06:06.467_0000CRWv"
  - "Zenodo doi:10.5281/zenodo.25527709"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-dtn0022/stack_20201020.webp
      label: "DECam VR · 2020-10-20 · frames stacked along the orbit · object in the circle"
    - src: findings/assets/decam-dtn0022/stack_20210905.webp
      label: "DECam VR · 2021-09-05 · frames stacked along the orbit · object in the circle"
    - src: findings/assets/decam-dtn0022/stack_20211003.webp
      label: "DECam VR · 2021-10-03 · frames stacked along the orbit · object in the circle"
    - src: findings/assets/decam-dtn0022/empty_20211003_20210905.webp
      label: "same sky · 2021-09-05 · stacked with the same motion · empty"
  cutout_label: "CTIO DECam (W84) archival images · all frames of one night median-stacked along the orbit · 24\" stamps (N up, E left) · red circle marks the predicted place"
  fov_arcsec: 24
summary_rows:
  - label: orbit
    value: "a 43.4 AU · e 0.091 · i 10.2 deg"
    dim: "q 39.4 AU · Q 47.3 AU · P ~ 285 yr · classical Kuiper belt object"
  - label: data
    value: "6 nights, 2020, 2021, 2025"
    dim: "12 positions reported to the MPC · residuals rms 0.14\", max 0.29\""
  - label: brightness
    value: "H_V ~ 9.3"
    dim: "roughly 47-82 km for albedo 0.15 to 0.05"
  - label: known check
    value: "no match in MPCORB or the ITF"
    dim: "2026-12-22"
  - label: reported
    value: "MPC, 2026-12-22"
    dim: "submission 2026-12-22T13:06:06.467_0000CRWv"
viewer_data:
  export_pill: "a = 43.4 AU · e = 0.091 · i = 10.2 deg · H_V ~ 9.3"
  el:
    a: 43.3532
    e: 0.09115
    i: 10.1651
    node: 175.1665
    peri: 103.2701
    M0: 65.7120
    n: 0.003455121
    epoch: 2459143.54048
  obs_jd:
    - 2459143.539681
    - 2459143.596397
    - 2459143.650124
    - 2459463.622978
    - 2459463.653142
    - 2459463.682449
    - 2459491.530920
    - 2459491.589268
    - 2459491.646806
    - 2460960.619858
    - 2460962.631449
    - 2460974.630140
  nights:
    - [2459143.539681, 0, W84]
    - [2459143.596397, 0, W84]
    - [2459143.650124, 0, W84]
    - [2459463.622978, 0, W84]
    - [2459463.653142, 0, W84]
    - [2459463.682449, 0, W84]
    - [2459491.530920, 0, W84]
    - [2459491.589268, 0, W84]
    - [2459491.646806, 0, W84]
    - [2460960.619858, 0, W84]
    - [2460962.631449, 0, W84]
    - [2460974.630140, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-dtn0022/astrometry.psv
      label: "ADES PSV astrometry reported to the MPC (12 DECam positions)"
    - path: findings/code/decam-dtn0022/orbit.json
      label: "Fitted barycentric state vector and covariance"
  repo: "https://doi.org/10.5281/zenodo.25527709"
  data_inputs: "DECam InstCal images from the NOIRLab Astro Data Archive: programs 2019A-0337 (DEEP) and 2025B-213846"
credit:
  observed_by: "CTIO 4-m Blanco DECam: DEEP program 2019A-0337 (PI D. Trilling) and 2025B-213846"
  measured_by: "Danielius Stasiulis with Claude (Anthropic)"
  found_by: "Danielius Stasiulis with Claude (Anthropic)"
data:
  survey: "CTIO 4-m Blanco DECam (W84)"
  release: "DECam InstCal via the NOIRLab Astro Data Archive"
  usage_rules: "Public archival data"
known_check:
  date: "2026-12-22"
  sources:
    - "MPC orbit file (MPCORB, full) and Distant.txt, 19 Dec 2026, propagated to every reported epoch"
    - "MPC Isolated Tracklet File (ITF), 19 Dec 2026, along the orbit within 60 days of each season"
    - "Our own earlier MPC reports (all files)"
  result: "No known object within 120 arcsec or 3 sigma of the orbit at any reported epoch. MPCORB: nearest distant object 510 arcsec. ITF: nothing within 120 arcsec in 2020 or 2021 (nearest 158 arcsec); in 2025 one tracklet passes 51-107 arcsec away on 2025-10-26, but it is 2.5 mag brighter and moves about 14 arcsec/h relative to this orbit, so it is a different object. The DEEP survey images contain it, so unpublished detections by other teams cannot be ruled out."
reported_to: "IAU Minor Planet Center, 2026-12-22, submission 2026-12-22T13:06:06.467_0000CRWv"
---

## Evidence
- An AI-run shift-and-stack search (Claude, Anthropic, working under my direction) found it in public CTIO DECam (W84) images from the DEEP survey (2020 and 2021) and 2025 DECam fields near Neptune.
- It is seen on 6 nights in 3 seasons (2020, 2021, 2025). Its 2025 tracklet (2025-10-12/14/26) was tied by a two-season search to a detection on 2021-10-03; a cloud of orbits from that fit, carried to every other searched night, landed on detections on 2021-09-05 and 2020-10-20 (link chi2 7.08 and 2.24), and the same cloud moved to 10 and 13 shifted places gave no link on either night. Each 2020 and 2021 night was then measured again on three separate groups of exposures (S/N 6.5-16 per group), and the joint fit of all 12 positions is consistent.
- One n-body orbit fits all 12 reported positions: chi2 2.7 for 18 degrees of freedom, rms 0.14", largest residual 0.29".
- It moves at about 3-4"/h, as a body beyond Neptune should; main-belt asteroids in these fields move 20-35"/h.
- The cutouts show the object in the circle on each stacked night and the same sky empty on another night.

## Measured
Reported to the IAU Minor Planet Center on 2026-12-22 (submission 2026-12-22T13:06:06.467_0000CRWv; ADES PSV in `findings/code/decam-dtn0022/astrometry.psv`). 2020-10-20, 2021-09-05 and 2021-10-03: three positions per night, each from its own group of exposures stacked along the motion; 2025: one shift-and-stack position per night from the search pipeline. Errors are random 1-sigma terms in arcsec.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | astCat |
|---|---|---|---|---|---|
| 2020-10-21T00:57:08.456Z | 353.7958939 | -2.4708379 | 0.0730 | 0.0720 | UNK |
| 2020-10-21T02:18:48.741Z | 353.7950351 | -2.4712705 | 0.0690 | 0.0780 | UNK |
| 2020-10-21T03:36:10.687Z | 353.7942152 | -2.4716159 | 0.0650 | 0.0660 | UNK |
| 2021-09-06T02:57:05.294Z | 355.9085312 | -1.7893265 | 0.0900 | 0.1300 | UNK |
| 2021-09-06T03:40:31.449Z | 355.9079589 | -1.7896287 | 0.0980 | 0.1330 | UNK |
| 2021-09-06T04:22:43.563Z | 355.9073974 | -1.7898452 | 0.0880 | 0.1470 | UNK |
| 2021-10-04T00:44:31.518Z | 355.4054424 | -2.0265363 | 0.0710 | 0.0680 | UNK |
| 2021-10-04T02:08:32.766Z | 355.4043958 | -2.0270396 | 0.0590 | 0.0650 | UNK |
| 2021-10-04T03:31:24.010Z | 355.4033801 | -2.0275004 | 0.0590 | 0.0680 | UNK |
| 2025-10-12T02:52:35.764Z | 0.5415700 | -0.8458800 | 0.3000 | 0.3000 | UNK |
| 2025-10-14T03:09:17.185Z | 0.5075300 | -0.8616900 | 0.3000 | 0.3000 | UNK |
| 2025-10-26T03:07:24.060Z | 0.3173100 | -0.9499800 | 0.3000 | 0.3000 | UNK |

## Inferred
- Orbit (barycentric osculating): a = 43.35 AU, e = 0.091, i = 10.17 deg; perihelion 39.4 AU, aphelion 47.3 AU, period about 285 years. Fitted with our own n-body code; the MPC will refit it.
- Class: classical Kuiper belt object.
- Brightness: H_V ~ 9.3 from stacked VR fluxes with V - VR = 0.25 assumed. Size roughly 47-82 km for albedo 0.15 to 0.05.

## Confidence
Real: 96%, a judgment based on the multi-season orbit fit, the shifted-sky controls and the separate measurement of each night. First to find it: about 45%, a judgment; it is not in MPCORB or the ITF, but the DEEP team searched the 2020 and 2021 nights and may hold it unreported, and other teams' private lists cannot be checked.

## Left out
Nights where the object fell in a CCD gap, on a chip edge or below the detection limit are not reported. Magnitudes are diagnostic and are not in the MPC report.

## Open questions
- The MPC's own checks, including near-duplicates among reports that are not yet public.
- Other public candidate lists (Huang et al., Skydex, Giorgi 2026) have not yet been checked for this object.
- Recovery would need a large telescope and stacking: the object is far below single-exposure limits.

## Reproduce
`findings/code/decam-dtn0022/astrometry.psv` holds the exact MPC report lines for this object; `orbit.json` holds the fitted state vector and covariance. The images are public in the NOIRLab Astro Data Archive under the programs listed above. Orbit fits, cutouts, check tables and code: Zenodo doi:10.5281/zenodo.25527709.

## Corrections
