---
id: decam-dtn0013
name: DTN0013
short_description: "68-118 km cold classical Kuiper belt object, 4 seasons in archival DECam images"
subtitle: "TNO candidate · a = 46.5 AU · e = 0.091 · i = 2.8 deg · DECam 2020-2025"
claim: "Candidate cold classical Kuiper belt object (DTN0013) found by an AI-run shift-and-stack search of public CTIO DECam (W84) images and seen on 7 nights from 2020 to 2025. One orbit fits all 15 reported positions: a = 46.5 AU, e = 0.091, i = 2.8 deg (barycentric), H_V ~ 8.5 (roughly 68-118 km for albedo 0.15 to 0.05)."
claim_type: discovery
status: reported
kind: trans-neptunian-object
moving: true
discoverer: "Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-19"
viewer: solar-orbit
coords:
  ra_deg: 354.5112376
  dec_deg: -4.1702506
  epoch_mjd: 59140.03840
identifiers:
  - DTN0013
  - "MPC submission 2026-12-19T13:19:53.576_0000CQxV"
  - "Zenodo doi:10.5281/zenodo.25419280"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-dtn0013/stack_20201017.webp
      label: "DECam VR · 2020-10-17 · frames stacked along the orbit · object in the circle"
    - src: findings/assets/decam-dtn0013/empty_20201017_20210904.webp
      label: "same sky · 2021-09-04 · stacked with the same motion · empty"
    - src: findings/assets/decam-dtn0013/stack_20210908.webp
      label: "DECam VR · 2021-09-08 · frames stacked along the orbit · object in the circle"
    - src: findings/assets/decam-dtn0013/empty_20210908_20211005.webp
      label: "same sky · 2021-10-05 · stacked with the same motion · empty"
    - src: findings/assets/decam-dtn0013/stack_20211005.webp
      label: "DECam VR · 2021-10-05 · frames stacked along the orbit · object in the circle"
    - src: findings/assets/decam-dtn0013/empty_20211005_20210908.webp
      label: "same sky · 2021-09-08 · stacked with the same motion · empty"
    - src: findings/assets/decam-dtn0013/stack_20220823.webp
      label: "DECam VR · 2022-08-23 · frames stacked along the orbit · object in the circle"
  cutout_label: "CTIO DECam (W84) archival images · all frames of one night median-stacked along the orbit · 24\" stamps (N up, E left) · red circle marks the predicted place"
  fov_arcsec: 24
summary_rows:
  - label: orbit
    value: "a 46.5 AU · e 0.091 · i 2.8 deg"
    dim: "q 42.2 AU · Q 50.7 AU · P ~ 317 yr · cold classical Kuiper belt object"
  - label: data
    value: "7 nights, 2020, 2021, 2022, 2025"
    dim: "15 positions reported to the MPC · residuals rms 0.20\", max 0.28\""
  - label: brightness
    value: "H_V ~ 8.5"
    dim: "roughly 68-118 km for albedo 0.15 to 0.05"
  - label: known check
    value: "no match in MPCORB, ITF or public DECam candidate lists"
    dim: "2026-12-19"
  - label: reported
    value: "MPC, 2026-12-19, held until the MPC verifies the submitter of archival data"
    dim: "submission 2026-12-19T13:19:53.576_0000CQxV"
viewer_data:
  export_pill: "a = 46.5 AU · e = 0.091 · i = 2.8 deg · H_V ~ 8.5"
  el:
    a: 46.4673
    e: 0.09113
    i: 2.8072
    node: 138.7855
    peri: 302.0178
    M0: 289.2378
    n: 0.003113679
    epoch: 2460960.62066
  obs_jd:
    - 2459140.538397
    - 2459140.593673
    - 2459140.648967
    - 2459466.592884
    - 2459466.633344
    - 2459466.673073
    - 2459493.529848
    - 2459493.585716
    - 2459493.640794
    - 2459815.750294
    - 2459815.816712
    - 2459815.882131
    - 2460960.619858
    - 2460962.631449
    - 2460974.630140
  nights:
    - [2459140.538397, 0, W84]
    - [2459140.593673, 0, W84]
    - [2459140.648967, 0, W84]
    - [2459466.592884, 0, W84]
    - [2459466.633344, 0, W84]
    - [2459466.673073, 0, W84]
    - [2459493.529848, 0, W84]
    - [2459493.585716, 0, W84]
    - [2459493.640794, 0, W84]
    - [2459815.750294, 0, W84]
    - [2459815.816712, 0, W84]
    - [2459815.882131, 0, W84]
    - [2460960.619858, 0, W84]
    - [2460962.631449, 0, W84]
    - [2460974.630140, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-dtn0013/astrometry.psv
      label: "ADES PSV astrometry as reported to the MPC (15 DECam positions)"
    - path: findings/code/decam-dtn0013/orbit.json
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
  result: "No known or listed object within 120 arcsec or 3 sigma of the orbit at any epoch (nearest 479 arcsec). The DEEP survey images contain it, so unpublished detections by other teams cannot be ruled out."
reported_to: "IAU Minor Planet Center, 2026-12-19, submission 2026-12-19T13:19:53.576_0000CQxV, held until the MPC verifies the submitter of archival data, together with DTN0010-DTN0016"
---

## Evidence
- An AI-run shift-and-stack search (Claude, Anthropic, working under my direction) found it in public CTIO DECam (W84) images from the DEEP survey and from 2025 DECam fields near Neptune.
- It is seen on 7 nights in 4 seasons (2020, 2021, 2022, 2025). Each later season was linked with a fixed rule (orbit chi2 and bound-orbit limits); the same linking run on 24 shifted copies of the sky gave no false links in the checks made for this set.
- One n-body orbit fits all 15 reported positions: chi2 6.6 for 20 degrees of freedom, rms 0.20", largest residual 0.28".
- It moves at about 2.5-3"/h, as a body beyond Neptune should; main-belt asteroids in these fields move 20-35"/h.
- The cutouts show the object in the circle on each stacked night and the same sky empty on another night.

## Measured
Positions reported to the MPC (ADES PSV in `findings/code/decam-dtn0013/astrometry.psv`). 2019-2022: two or three positions per night, each from its own group of exposures stacked along the motion; 2025: one shift-and-stack position per night. Errors are random 1-sigma terms in arcsec.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | astCat |
|---|---|---|---|---|---|
| 2020-10-18T00:55:17.459Z | 354.5112376 | -4.1702506 | 0.0660 | 0.0700 | UNK |
| 2020-10-18T02:14:53.365Z | 354.5104371 | -4.1705700 | 0.0680 | 0.0700 | UNK |
| 2020-10-18T03:34:30.764Z | 354.5096295 | -4.1708761 | 0.0690 | 0.0930 | UNK |
| 2021-09-09T02:13:45.183Z | 356.2662247 | -3.4655840 | 0.1090 | 0.0870 | UNK |
| 2021-09-09T03:12:00.889Z | 356.2655058 | -3.4658270 | 0.0890 | 0.1230 | UNK |
| 2021-09-09T04:09:13.533Z | 356.2648340 | -3.4661852 | 0.1650 | 0.1430 | UNK |
| 2021-10-06T00:42:58.849Z | 355.8123354 | -3.6634568 | 0.0660 | 0.0840 | UNK |
| 2021-10-06T02:03:25.832Z | 355.8114094 | -3.6638507 | 0.0600 | 0.0780 | UNK |
| 2021-10-06T03:22:44.627Z | 355.8104832 | -3.6642426 | 0.0720 | 0.0710 | UNK |
| 2022-08-24T06:00:25.428Z | 357.6432719 | -2.9155489 | 0.0630 | 0.0660 | UNK |
| 2022-08-24T07:36:03.947Z | 357.6422796 | -2.9159918 | 0.0590 | 0.0690 | UNK |
| 2022-08-24T09:10:16.150Z | 357.6412699 | -2.9164923 | 0.0720 | 0.0700 | UNK |
| 2025-10-12T02:52:35.764Z | 0.2060700 | -1.9628300 | 0.3000 | 0.3000 | UNK |
| 2025-10-14T03:09:17.185Z | 0.1738400 | -1.9764700 | 0.3000 | 0.3000 | UNK |
| 2025-10-26T03:07:24.060Z | 359.9940300 | -2.0514500 | 0.3000 | 0.3000 | UNK |

## Inferred
- Orbit (barycentric osculating): a = 46.47 AU, e = 0.091, i = 2.81 deg; perihelion 42.2 AU, aphelion 50.7 AU, period about 317 years. Fitted with our own n-body code; the MPC will refit it.
- Class: cold classical Kuiper belt object.
- Brightness: H_V ~ 8.5 from stacked VR fluxes with V - VR = 0.25 assumed. Size roughly 68-118 km for albedo 0.15 to 0.05.

## Confidence
Real: 99.99%, a judgment based on the multi-season orbit fit and the shifted-sky controls. First to find it: about 50%, a judgment; the DEEP team has reported unpublished finds in these fields (11 YOSO objects), and other teams' private lists cannot be checked.

## Left out
Nights where the object fell in a CCD gap, on a chip edge or below the detection limit are not reported. Magnitudes are diagnostic and are not in the MPC report.

## Open questions
- The MPC's own checks, including near-duplicates among reports that are not yet public.
- Recovery would need a large telescope and stacking: the object is far below single-exposure limits.

## Reproduce
`findings/code/decam-dtn0013/astrometry.psv` is the exact MPC report lines for this object; `orbit.json` holds the fitted state vector and covariance. The images are public in the NOIRLab Astro Data Archive under the programs listed above. Orbit fits, cutouts, check tables and code for all seven objects: Zenodo doi:10.5281/zenodo.25419280.

## Corrections
