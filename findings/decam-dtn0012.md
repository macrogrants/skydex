---
id: decam-dtn0012
name: DTN0012
short_description: "47-81 km cold classical Kuiper belt object, 5 seasons in archival DECam images"
subtitle: "TNO candidate · a = 45.8 AU · e = 0.130 · i = 1.6 deg · DECam 2019-2025"
claim: "Candidate cold classical Kuiper belt object (DTN0012) found by an AI-run shift-and-stack search of public CTIO DECam (W84) images and seen on 10 nights from 2019 to 2025. One orbit fits all 18 reported positions: a = 45.8 AU, e = 0.130, i = 1.6 deg (barycentric), H_V ~ 9.3 (roughly 47-81 km for albedo 0.15 to 0.05)."
claim_type: discovery
status: reported
kind: trans-neptunian-object
moving: true
discoverer: "Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-19"
viewer: solar-orbit
coords:
  ra_deg: 353.8093479
  dec_deg: -4.4475427
  epoch_mjd: 58725.23960
identifiers:
  - DTN0012
  - "MPC submission 2026-12-19T13:19:53.576_0000CQxV"
  - "Zenodo doi:10.5281/zenodo.25419280"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-dtn0012/stack_20190829.webp
      label: "DECam VR · 2019-08-29 · frames stacked along the orbit · object in the circle"
    - src: findings/assets/decam-dtn0012/empty_20190829_20201017.webp
      label: "same sky · 2020-10-17 · stacked with the same motion · empty"
    - src: findings/assets/decam-dtn0012/stack_20201017.webp
      label: "DECam VR · 2020-10-17 · frames stacked along the orbit · object in the circle"
    - src: findings/assets/decam-dtn0012/empty_20201017_20210904.webp
      label: "same sky · 2021-09-04 · stacked with the same motion · empty"
    - src: findings/assets/decam-dtn0012/stack_20210908.webp
      label: "DECam VR · 2021-09-08 · frames stacked along the orbit · object in the circle"
    - src: findings/assets/decam-dtn0012/stack_20211005.webp
      label: "DECam VR · 2021-10-05 · frames stacked along the orbit · object in the circle"
    - src: findings/assets/decam-dtn0012/stack_20220823.webp
      label: "DECam VR · 2022-08-23 · frames stacked along the orbit · object in the circle"
  cutout_label: "CTIO DECam (W84) archival images · all frames of one night median-stacked along the orbit · 24\" stamps (N up, E left) · red circle marks the predicted place"
  fov_arcsec: 24
summary_rows:
  - label: orbit
    value: "a 45.8 AU · e 0.130 · i 1.6 deg"
    dim: "q 39.8 AU · Q 51.7 AU · P ~ 310 yr · cold classical Kuiper belt object"
  - label: data
    value: "10 nights, 2019, 2020, 2021, 2022, 2025"
    dim: "18 positions reported to the MPC · residuals rms 0.19\", max 0.26\""
  - label: brightness
    value: "H_V ~ 9.3"
    dim: "roughly 47-81 km for albedo 0.15 to 0.05"
  - label: known check
    value: "no match in MPCORB, ITF or public DECam candidate lists"
    dim: "2026-12-19"
  - label: reported
    value: "MPC, 2026-12-19, held until the MPC verifies the submitter of archival data"
    dim: "submission 2026-12-19T13:19:53.576_0000CQxV"
viewer_data:
  export_pill: "a = 45.8 AU · e = 0.130 · i = 1.6 deg · H_V ~ 9.3"
  el:
    a: 45.7585
    e: 0.12969
    i: 1.6116
    node: 72.1683
    peri: 260.2020
    M0: 22.3079
    n: 0.003186303
    epoch: 2460960.62066
  obs_jd:
    - 2458725.739604
    - 2458725.796480
    - 2458725.854618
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
    - 2460916.806440
    - 2460960.619858
    - 2460962.631449
  nights:
    - [2458725.739604, 0, W84]
    - [2458725.796480, 0, W84]
    - [2458725.854618, 0, W84]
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
    - [2460916.806440, 0, W84]
    - [2460960.619858, 0, W84]
    - [2460962.631449, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-dtn0012/astrometry.psv
      label: "ADES PSV astrometry as reported to the MPC (18 DECam positions)"
    - path: findings/code/decam-dtn0012/orbit.json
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
  result: "No known or listed object within 120 arcsec or 3 sigma of the orbit at any epoch (nearest 142 arcsec). The DEEP survey images contain it, so unpublished detections by other teams cannot be ruled out."
reported_to: "IAU Minor Planet Center, 2026-12-19, submission 2026-12-19T13:19:53.576_0000CQxV, held until the MPC verifies the submitter of archival data, together with DTN0010-DTN0016"
---

## Evidence
- An AI-run shift-and-stack search (Claude, Anthropic, working under my direction) found it in public CTIO DECam (W84) images from the DEEP survey and from 2025 DECam fields near Neptune.
- It is seen on 10 nights in 5 seasons (2019, 2020, 2021, 2022, 2025). Each later season was linked with a fixed rule (orbit chi2 and bound-orbit limits); the same linking run on 24 shifted copies of the sky gave no false links in the checks made for this set.
- One n-body orbit fits all 18 reported positions: chi2 9.7 for 24 degrees of freedom, rms 0.19", largest residual 0.26".
- It moves at about 2.5-3"/h, as a body beyond Neptune should; main-belt asteroids in these fields move 20-35"/h.
- The cutouts show the object in the circle on each stacked night and the same sky empty on another night.

## Measured
Positions reported to the MPC (ADES PSV in `findings/code/decam-dtn0012/astrometry.psv`). 2019-2022: two or three positions per night, each from its own group of exposures stacked along the motion; 2025: one shift-and-stack position per night. Errors are random 1-sigma terms in arcsec.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | astCat |
|---|---|---|---|---|---|
| 2019-08-30T05:45:01.756Z | 353.8093479 | -4.4475427 | 0.3850 | 0.5190 | UNK |
| 2019-08-30T07:06:55.851Z | 353.8082787 | -4.4479870 | 0.0610 | 0.0590 | UNK |
| 2019-08-30T08:30:39.003Z | 353.8071948 | -4.4484414 | 0.0710 | 0.0760 | UNK |
| 2020-10-18T00:55:17.459Z | 354.3156348 | -4.2144049 | 0.0630 | 0.0700 | UNK |
| 2020-10-18T02:14:53.365Z | 354.3147654 | -4.2147684 | 0.0650 | 0.0610 | UNK |
| 2020-10-18T03:34:30.764Z | 354.3138472 | -4.2151416 | 0.0820 | 0.0750 | UNK |
| 2021-09-09T02:13:45.183Z | 356.4438076 | -3.2944807 | 0.3430 | 0.3810 | UNK |
| 2021-09-09T03:12:00.889Z | 356.4430836 | -3.2947358 | 0.0830 | 0.1170 | UNK |
| 2021-09-09T04:09:13.533Z | 356.4422913 | -3.2950602 | 0.1200 | 0.1290 | UNK |
| 2021-10-06T00:42:58.849Z | 355.9350325 | -3.5114739 | 0.0990 | 0.0910 | UNK |
| 2021-10-06T02:03:25.832Z | 355.9340377 | -3.5118626 | 0.0720 | 0.1060 | UNK |
| 2021-10-06T03:22:44.627Z | 355.9330134 | -3.5122364 | 0.0820 | 0.0910 | UNK |
| 2022-08-24T06:00:25.428Z | 358.1368870 | -2.5474644 | 0.0700 | 0.0640 | UNK |
| 2022-08-24T07:36:03.947Z | 358.1357392 | -2.5478979 | 0.0700 | 0.0730 | UNK |
| 2022-08-24T09:10:16.150Z | 358.1346673 | -2.5484186 | 0.0750 | 0.0730 | UNK |
| 2025-08-29T07:21:16.407Z | 2.2281100 | -0.7339500 | 0.3000 | 0.3000 | UNK |
| 2025-10-12T02:52:35.764Z | 1.4199700 | -1.0839500 | 0.3000 | 0.3000 | UNK |
| 2025-10-14T03:09:17.185Z | 1.3840300 | -1.0990000 | 0.3000 | 0.3000 | UNK |

## Inferred
- Orbit (barycentric osculating): a = 45.76 AU, e = 0.130, i = 1.61 deg; perihelion 39.8 AU, aphelion 51.7 AU, period about 310 years. Fitted with our own n-body code; the MPC will refit it.
- Class: cold classical Kuiper belt object.
- Brightness: H_V ~ 9.3 from stacked VR fluxes with V - VR = 0.25 assumed. Size roughly 47-81 km for albedo 0.15 to 0.05.

## Confidence
Real: 99.99%, a judgment based on the multi-season orbit fit and the shifted-sky controls. First to find it: about 50%, a judgment; the DEEP team has reported unpublished finds in these fields (11 YOSO objects), and other teams' private lists cannot be checked.

## Left out
Nights where the object fell in a CCD gap, on a chip edge or below the detection limit are not reported. Magnitudes are diagnostic and are not in the MPC report.

## Open questions
- The MPC's own checks, including near-duplicates among reports that are not yet public.
- Recovery would need a large telescope and stacking: the object is far below single-exposure limits.

## Reproduce
`findings/code/decam-dtn0012/astrometry.psv` is the exact MPC report lines for this object; `orbit.json` holds the fitted state vector and covariance. The images are public in the NOIRLab Astro Data Archive under the programs listed above. Orbit fits, cutouts, check tables and code for all seven objects: Zenodo doi:10.5281/zenodo.25419280.

## Corrections
