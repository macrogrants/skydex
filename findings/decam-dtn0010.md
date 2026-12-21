---
id: decam-dtn0010
name: DTN0010
short_description: "46-79 km cold classical Kuiper belt object, 5 seasons in archival DECam images"
subtitle: "TNO candidate · a = 45.1 AU · e = 0.092 · i = 2.3 deg · DECam 2019-2025"
claim: "Candidate cold classical Kuiper belt object (DTN0010) found by an AI-run shift-and-stack search of public CTIO DECam (W84) images and seen on 7 nights from 2019 to 2025. One orbit fits all 15 reported positions: a = 45.1 AU, e = 0.092, i = 2.3 deg (barycentric), H_V ~ 9.4 (roughly 46-79 km for albedo 0.15 to 0.05)."
claim_type: discovery
status: reported
kind: trans-neptunian-object
moving: true
discoverer: "Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-19"
viewer: solar-orbit
coords:
  ra_deg: 352.8487988
  dec_deg: -4.8738035
  epoch_mjd: 58754.03934
identifiers:
  - DTN0010
  - "MPC submission 2026-12-19T13:19:53.576_0000CQxV"
  - "Zenodo doi:10.5281/zenodo.25419280"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-dtn0010/stack_20190927.webp
      label: "DECam VR · 2019-09-27 · frames stacked along the orbit · object in the circle"
    - src: findings/assets/decam-dtn0010/empty_20190927_20190829.webp
      label: "same sky · 2019-08-29 · stacked with the same motion · empty"
    - src: findings/assets/decam-dtn0010/stack_20201017.webp
      label: "DECam VR · 2020-10-17 · frames stacked along the orbit · object in the circle"
    - src: findings/assets/decam-dtn0010/empty_20201017_20190829.webp
      label: "same sky · 2019-08-29 · stacked with the same motion · empty"
    - src: findings/assets/decam-dtn0010/stack_20211005.webp
      label: "DECam VR · 2021-10-05 · frames stacked along the orbit · object in the circle"
    - src: findings/assets/decam-dtn0010/stack_20220823.webp
      label: "DECam VR · 2022-08-23 · frames stacked along the orbit · object in the circle"
  cutout_label: "CTIO DECam (W84) archival images · all frames of one night median-stacked along the orbit · 24\" stamps (N up, E left) · red circle marks the predicted place"
  fov_arcsec: 24
summary_rows:
  - label: orbit
    value: "a 45.1 AU · e 0.092 · i 2.3 deg"
    dim: "q 41.0 AU · Q 49.2 AU · P ~ 303 yr · cold classical Kuiper belt object"
  - label: data
    value: "7 nights, 2019, 2020, 2021, 2022, 2025"
    dim: "15 positions reported to the MPC · residuals rms 0.14\", max 0.19\""
  - label: brightness
    value: "H_V ~ 9.4"
    dim: "roughly 46-79 km for albedo 0.15 to 0.05"
  - label: known check
    value: "no match in MPCORB, ITF or public DECam candidate lists"
    dim: "2026-12-19"
  - label: reported
    value: "MPC, 2026-12-19, held until the MPC verifies the submitter of archival data"
    dim: "submission 2026-12-19T13:19:53.576_0000CQxV"
viewer_data:
  export_pill: "a = 45.1 AU · e = 0.092 · i = 2.3 deg · H_V ~ 9.4"
  el:
    a: 45.1173
    e: 0.09159
    i: 2.2791
    node: 127.1841
    peri: 273.9807
    M0: 325.4695
    n: 0.003254477
    epoch: 2460960.62066
  obs_jd:
    - 2458754.539343
    - 2458754.595254
    - 2458754.650407
    - 2459140.538397
    - 2459140.593673
    - 2459140.648967
    - 2459493.529848
    - 2459493.585716
    - 2459493.640794
    - 2459815.750294
    - 2459815.816712
    - 2459815.882131
    - 2460916.806440
    - 2460960.619858
    - 2460962.631449
  nights:
    - [2458754.539343, 0, W84]
    - [2458754.595254, 0, W84]
    - [2458754.650407, 0, W84]
    - [2459140.538397, 0, W84]
    - [2459140.593673, 0, W84]
    - [2459140.648967, 0, W84]
    - [2459493.529848, 0, W84]
    - [2459493.585716, 0, W84]
    - [2459493.640794, 0, W84]
    - [2459815.750294, 0, W84]
    - [2459815.816712, 0, W84]
    - [2459815.882131, 0, W84]
    - [2460916.806440, 0, W84]
    - [2460960.619858, 0, W84]
    - [2460962.631449, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-dtn0010/astrometry.psv
      label: "ADES PSV astrometry as reported to the MPC (15 DECam positions)"
    - path: findings/code/decam-dtn0010/orbit.json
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
  result: "No known or listed object within 120 arcsec or 3 sigma of the orbit at any epoch (nearest 913 arcsec). The DEEP survey images contain it, so unpublished detections by other teams cannot be ruled out."
reported_to: "IAU Minor Planet Center, 2026-12-19, submission 2026-12-19T13:19:53.576_0000CQxV, held until the MPC verifies the submitter of archival data, together with DTN0010-DTN0016"
---

## Evidence
- An AI-run shift-and-stack search (Claude, Anthropic, working under my direction) found it in public CTIO DECam (W84) images from the DEEP survey and from 2025 DECam fields near Neptune.
- It is seen on 7 nights in 5 seasons (2019, 2020, 2021, 2022, 2025). Each later season was linked with a fixed rule (orbit chi2 and bound-orbit limits); the same linking run on 24 shifted copies of the sky gave no false links in the checks made for this set.
- One n-body orbit fits all 15 reported positions: chi2 3.2 for 20 degrees of freedom, rms 0.14", largest residual 0.19".
- It moves at about 2.5-3"/h, as a body beyond Neptune should; main-belt asteroids in these fields move 20-35"/h.
- The cutouts show the object in the circle on each stacked night and the same sky empty on another night.

## Measured
Positions reported to the MPC (ADES PSV in `findings/code/decam-dtn0010/astrometry.psv`). 2019-2022: two or three positions per night, each from its own group of exposures stacked along the motion; 2025: one shift-and-stack position per night. Errors are random 1-sigma terms in arcsec.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | astCat |
|---|---|---|---|---|---|
| 2019-09-28T00:56:39.207Z | 352.8487988 | -4.8738035 | 0.1070 | 0.1470 | UNK |
| 2019-09-28T02:17:09.906Z | 352.8476942 | -4.8742428 | 0.1140 | 0.1510 | UNK |
| 2019-09-28T03:36:35.191Z | 352.8467062 | -4.8747062 | 0.0900 | 0.1010 | UNK |
| 2020-10-18T00:55:17.459Z | 353.7945645 | -4.5070027 | 0.0870 | 0.0850 | UNK |
| 2020-10-18T02:14:53.365Z | 353.7936884 | -4.5073223 | 0.0630 | 0.0710 | UNK |
| 2020-10-18T03:34:30.764Z | 353.7928540 | -4.5076632 | 0.0680 | 0.0800 | UNK |
| 2021-10-06T00:42:58.849Z | 355.2891713 | -3.9084609 | 0.0860 | 0.0860 | UNK |
| 2021-10-06T02:03:25.832Z | 355.2881870 | -3.9088036 | 0.0930 | 0.1320 | UNK |
| 2021-10-06T03:22:44.627Z | 355.2872068 | -3.9092698 | 0.0810 | 0.0810 | UNK |
| 2022-08-24T06:00:25.428Z | 357.3549587 | -3.0503957 | 0.0630 | 0.0660 | UNK |
| 2022-08-24T07:36:03.947Z | 357.3538820 | -3.0508882 | 0.0770 | 0.0970 | UNK |
| 2022-08-24T09:10:16.150Z | 357.3528062 | -3.0513547 | 0.0750 | 0.0740 | UNK |
| 2025-08-29T07:21:16.407Z | 1.1768400 | -1.5109400 | 0.3000 | 0.3000 | UNK |
| 2025-10-12T02:52:35.764Z | 0.3924200 | -1.8566200 | 0.3000 | 0.3000 | UNK |
| 2025-10-14T03:09:17.185Z | 0.3577100 | -1.8712600 | 0.3000 | 0.3000 | UNK |

## Inferred
- Orbit (barycentric osculating): a = 45.12 AU, e = 0.092, i = 2.28 deg; perihelion 41.0 AU, aphelion 49.2 AU, period about 303 years. Fitted with our own n-body code; the MPC will refit it.
- Class: cold classical Kuiper belt object.
- Brightness: H_V ~ 9.4 from stacked VR fluxes with V - VR = 0.25 assumed. Size roughly 46-79 km for albedo 0.15 to 0.05.

## Confidence
Real: 99.99%, a judgment based on the multi-season orbit fit and the shifted-sky controls. First to find it: about 50%, a judgment; the DEEP team has reported unpublished finds in these fields (11 YOSO objects), and other teams' private lists cannot be checked.

## Left out
Nights where the object fell in a CCD gap, on a chip edge or below the detection limit are not reported. Magnitudes are diagnostic and are not in the MPC report.

## Open questions
- The MPC's own checks, including near-duplicates among reports that are not yet public.
- Recovery would need a large telescope and stacking: the object is far below single-exposure limits.

## Reproduce
`findings/code/decam-dtn0010/astrometry.psv` is the exact MPC report lines for this object; `orbit.json` holds the fitted state vector and covariance. The images are public in the NOIRLab Astro Data Archive under the programs listed above. Orbit fits, cutouts, check tables and code for all seven objects: Zenodo doi:10.5281/zenodo.25419280.

## Corrections
