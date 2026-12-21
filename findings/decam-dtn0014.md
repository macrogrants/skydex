---
id: decam-dtn0014
name: DTN0014
short_description: "59-101 km classical Kuiper belt object, 3 seasons in archival DECam images"
subtitle: "TNO candidate · a = 45.7 AU · e = 0.020 · i = 5.5 deg · DECam 2021-2025"
claim: "Candidate classical Kuiper belt object (DTN0014) found by an AI-run shift-and-stack search of public CTIO DECam (W84) images and seen on 6 nights from 2021 to 2025. One orbit fits all 9 reported positions: a = 45.7 AU, e = 0.020, i = 5.5 deg (barycentric), H_V ~ 8.8 (roughly 59-101 km for albedo 0.15 to 0.05)."
claim_type: discovery
status: reported
kind: trans-neptunian-object
moving: true
discoverer: "Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-19"
viewer: solar-orbit
coords:
  ra_deg: 356.3735283
  dec_deg: -3.7451658
  epoch_mjd: 59493.02985
identifiers:
  - DTN0014
  - "MPC submission 2026-12-19T13:19:53.576_0000CQxV"
  - "Zenodo doi:10.5281/zenodo.25419280"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-dtn0014/stack_20211005.webp
      label: "DECam VR · 2021-10-05 · frames stacked along the orbit · object in the circle"
    - src: findings/assets/decam-dtn0014/empty_20211005_20210908.webp
      label: "same sky · 2021-09-08 · stacked with the same motion · empty"
  cutout_label: "CTIO DECam (W84) archival images · all frames of one night median-stacked along the orbit · 24\" stamps (N up, E left) · red circle marks the predicted place"
  fov_arcsec: 24
summary_rows:
  - label: orbit
    value: "a 45.7 AU · e 0.020 · i 5.5 deg"
    dim: "q 44.8 AU · Q 46.6 AU · P ~ 309 yr · classical Kuiper belt object"
  - label: data
    value: "6 nights, 2021, 2022, 2025"
    dim: "9 positions reported to the MPC · residuals rms 0.17\", max 0.24\""
  - label: brightness
    value: "H_V ~ 8.8"
    dim: "roughly 59-101 km for albedo 0.15 to 0.05"
  - label: known check
    value: "no match in MPCORB, ITF or public DECam candidate lists"
    dim: "2026-12-19"
  - label: reported
    value: "MPC, 2026-12-19, held until the MPC verifies the submitter of archival data"
    dim: "submission 2026-12-19T13:19:53.576_0000CQxV"
viewer_data:
  export_pill: "a = 45.7 AU · e = 0.020 · i = 5.5 deg · H_V ~ 8.8"
  el:
    a: 45.7174
    e: 0.01977
    i: 5.5395
    node: 16.1648
    peri: 189.0956
    M0: 153.7524
    n: 0.003190605
    epoch: 2460960.62066
  obs_jd:
    - 2459493.529848
    - 2459493.585716
    - 2459493.640794
    - 2459815.750294
    - 2459815.816712
    - 2460916.806440
    - 2460960.619858
    - 2460962.631449
    - 2460974.630140
  nights:
    - [2459493.529848, 0, W84]
    - [2459493.585716, 0, W84]
    - [2459493.640794, 0, W84]
    - [2459815.750294, 0, W84]
    - [2459815.816712, 0, W84]
    - [2460916.806440, 0, W84]
    - [2460960.619858, 0, W84]
    - [2460962.631449, 0, W84]
    - [2460974.630140, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-dtn0014/astrometry.psv
      label: "ADES PSV astrometry as reported to the MPC (9 DECam positions)"
    - path: findings/code/decam-dtn0014/orbit.json
      label: "Fitted barycentric state vector and covariance"
  repo: "https://doi.org/10.5281/zenodo.25419280"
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
  date: "2026-12-19"
  sources:
    - "MPC orbit file (MPCORB, full, 1.6 million orbits) and Distant.txt, 19 Dec 2026, propagated to every reported epoch"
    - "MPC Isolated Tracklet File (ITF), all stations since 2019, 19 Dec 2026"
    - "OpenRSI/Huang decam-tno-candidates (Hugging Face, revision 8a4843a7), Skydex findings (main, 19 Dec 2026), Giorgi 2026 Kuiper Belt catalogue tables (Zenodo 25157200)"
    - "X search for prior claims (Grok), 19 Dec 2026"
  result: "No known or listed object within 120 arcsec or 3 sigma of the orbit at any epoch (nearest 228 arcsec). The DEEP survey images contain it, so unpublished detections by other teams cannot be ruled out."
reported_to: "IAU Minor Planet Center, 2026-12-19, submission 2026-12-19T13:19:53.576_0000CQxV, held until the MPC verifies the submitter of archival data, together with DTN0010-DTN0016"
---

## Evidence
- An AI-run shift-and-stack search (Claude, Anthropic, working under my direction) found it in public CTIO DECam (W84) images from the DEEP survey and from 2025 DECam fields near Neptune.
- It is seen on 6 nights in 3 seasons (2021, 2022, 2025). Each later season was linked with a fixed rule (orbit chi2 and bound-orbit limits); the same linking run on 24 shifted copies of the sky gave no false links in the checks made for this set.
- One n-body orbit fits all 9 reported positions: chi2 3.8 for 14 degrees of freedom, rms 0.17", largest residual 0.24".
- It moves at about 2.5-3"/h, as a body beyond Neptune should; main-belt asteroids in these fields move 20-35"/h.
- The cutouts show the object in the circle on each stacked night and the same sky empty on another night.

## Measured
Positions reported to the MPC (ADES PSV in `findings/code/decam-dtn0014/astrometry.psv`). 2019-2022: two or three positions per night, each from its own group of exposures stacked along the motion; 2025: one shift-and-stack position per night. Errors are random 1-sigma terms in arcsec.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | astCat |
|---|---|---|---|---|---|
| 2021-10-06T00:42:58.849Z | 356.3735283 | -3.7451658 | 0.0950 | 0.0700 | UNK |
| 2021-10-06T02:03:25.832Z | 356.3726215 | -3.7455889 | 0.1020 | 0.1590 | UNK |
| 2021-10-06T03:22:44.627Z | 356.3717387 | -3.7458737 | 0.0730 | 0.0830 | UNK |
| 2022-08-24T06:00:25.428Z | 358.0970582 | -2.8975416 | 0.0770 | 0.0730 | UNK |
| 2022-08-24T07:36:03.947Z | 358.0960263 | -2.8979339 | 0.0790 | 0.0730 | UNK |
| 2025-08-29T07:21:16.407Z | 1.0466200 | -1.2734400 | 0.3000 | 0.3000 | UNK |
| 2025-10-12T02:52:35.764Z | 0.3230700 | -1.5740600 | 0.3000 | 0.3000 | UNK |
| 2025-10-14T03:09:17.185Z | 0.2909800 | -1.5868000 | 0.3000 | 0.3000 | UNK |
| 2025-10-26T03:07:24.060Z | 0.1122700 | -1.6569100 | 0.3000 | 0.3000 | UNK |

## Inferred
- Orbit (barycentric osculating): a = 45.72 AU, e = 0.020, i = 5.54 deg; perihelion 44.8 AU, aphelion 46.6 AU, period about 309 years. Fitted with our own n-body code; the MPC will refit it.
- Class: classical Kuiper belt object.
- Brightness: H_V ~ 8.8 from stacked VR fluxes with V - VR = 0.25 assumed. Size roughly 59-101 km for albedo 0.15 to 0.05.

## Confidence
Real: 99.99%, a judgment based on the multi-season orbit fit and the shifted-sky controls. First to find it: about 50%, a judgment; the DEEP team has reported unpublished finds in these fields (11 YOSO objects), and other teams' private lists cannot be checked.

## Left out
Nights where the object fell in a CCD gap, on a chip edge or below the detection limit are not reported. Magnitudes are diagnostic and are not in the MPC report.

## Open questions
- The MPC's own checks, including near-duplicates among reports that are not yet public.
- Recovery would need a large telescope and stacking: the object is far below single-exposure limits.

## Reproduce
`findings/code/decam-dtn0014/astrometry.psv` is the exact MPC report lines for this object; `orbit.json` holds the fitted state vector and covariance. The images are public in the NOIRLab Astro Data Archive under the programs listed above. Orbit fits, cutouts, check tables and code for all seven objects: Zenodo doi:10.5281/zenodo.25419280.

## Corrections
