---
id: decam-dtn0011
name: DTN0011
short_description: "52-90 km cold classical Kuiper belt object, 4 seasons in archival DECam images"
subtitle: "TNO candidate · a = 43.8 AU · e = 0.046 · i = 1.7 deg · DECam 2020-2025"
claim: "Candidate cold classical Kuiper belt object (DTN0011) found by an AI-run shift-and-stack search of public CTIO DECam (W84) images and seen on 6 nights from 2020 to 2025. One orbit fits all 12 reported positions: a = 43.8 AU, e = 0.046, i = 1.7 deg (barycentric), H_V ~ 9.1 (roughly 52-90 km for albedo 0.15 to 0.05)."
claim_type: discovery
status: reported
kind: trans-neptunian-object
moving: true
discoverer: "Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-19"
viewer: solar-orbit
coords:
  ra_deg: 354.5404976
  dec_deg: -3.9918329
  epoch_mjd: 59140.03840
identifiers:
  - DTN0011
  - "MPC submission 2026-12-19T13:19:53.576_0000CQxV"
  - "Zenodo doi:10.5281/zenodo.25419280"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-dtn0011/stack_20201017.webp
      label: "DECam VR · 2020-10-17 · frames stacked along the orbit · object in the circle"
    - src: findings/assets/decam-dtn0011/empty_20201017_20210904.webp
      label: "same sky · 2021-09-04 · stacked with the same motion · empty"
    - src: findings/assets/decam-dtn0011/stack_20211005.webp
      label: "DECam VR · 2021-10-05 · frames stacked along the orbit · object in the circle"
    - src: findings/assets/decam-dtn0011/empty_20211005_20210905.webp
      label: "same sky · 2021-09-05 · stacked with the same motion · empty"
    - src: findings/assets/decam-dtn0011/stack_20220823.webp
      label: "DECam VR · 2022-08-23 · frames stacked along the orbit · object in the circle"
  cutout_label: "CTIO DECam (W84) archival images · all frames of one night median-stacked along the orbit · 24\" stamps (N up, E left) · red circle marks the predicted place"
  fov_arcsec: 24
summary_rows:
  - label: orbit
    value: "a 43.8 AU · e 0.046 · i 1.7 deg"
    dim: "q 41.8 AU · Q 45.9 AU · P ~ 290 yr · cold classical Kuiper belt object"
  - label: data
    value: "6 nights, 2020, 2021, 2022, 2025"
    dim: "12 positions reported to the MPC · residuals rms 0.16\", max 0.27\""
  - label: brightness
    value: "H_V ~ 9.1"
    dim: "roughly 52-90 km for albedo 0.15 to 0.05"
  - label: known check
    value: "no match in MPCORB, ITF or public DECam candidate lists"
    dim: "2026-12-19"
  - label: reported
    value: "MPC, 2026-12-19, held until the MPC verifies the submitter of archival data"
    dim: "submission 2026-12-19T13:19:53.576_0000CQxV"
viewer_data:
  export_pill: "a = 43.8 AU · e = 0.046 · i = 1.7 deg · H_V ~ 9.1"
  el:
    a: 43.8193
    e: 0.04650
    i: 1.7305
    node: 115.9927
    peri: 57.7322
    M0: 186.5736
    n: 0.003400142
    epoch: 2460960.62066
  obs_jd:
    - 2459140.538397
    - 2459140.593673
    - 2459140.648967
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
    - path: findings/code/decam-dtn0011/astrometry.psv
      label: "ADES PSV astrometry as reported to the MPC (12 DECam positions)"
    - path: findings/code/decam-dtn0011/orbit.json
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
  result: "No known or listed object within 120 arcsec or 3 sigma of the orbit at any epoch (nearest 917 arcsec). The DEEP survey images contain it, so unpublished detections by other teams cannot be ruled out."
reported_to: "IAU Minor Planet Center, 2026-12-19, submission 2026-12-19T13:19:53.576_0000CQxV, held until the MPC verifies the submitter of archival data, together with DTN0010-DTN0016"
---

## Evidence
- An AI-run shift-and-stack search (Claude, Anthropic, working under my direction) found it in public CTIO DECam (W84) images from the DEEP survey and from 2025 DECam fields near Neptune.
- It is seen on 6 nights in 4 seasons (2020, 2021, 2022, 2025). Each later season was linked with a fixed rule (orbit chi2 and bound-orbit limits); the same linking run on 24 shifted copies of the sky gave no false links in the checks made for this set.
- One n-body orbit fits all 12 reported positions: chi2 3.1 for 16 degrees of freedom, rms 0.16", largest residual 0.27".
- It moves at about 2.5-3"/h, as a body beyond Neptune should; main-belt asteroids in these fields move 20-35"/h.
- The cutouts show the object in the circle on each stacked night and the same sky empty on another night.

## Measured
Positions reported to the MPC (ADES PSV in `findings/code/decam-dtn0011/astrometry.psv`). 2019-2022: two or three positions per night, each from its own group of exposures stacked along the motion; 2025: one shift-and-stack position per night. Errors are random 1-sigma terms in arcsec.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | astCat |
|---|---|---|---|---|---|
| 2020-10-18T00:55:17.459Z | 354.5404976 | -3.9918329 | 0.2540 | 0.3180 | UNK |
| 2020-10-18T02:14:53.365Z | 354.5396864 | -3.9921361 | 0.0780 | 0.0940 | UNK |
| 2020-10-18T03:34:30.764Z | 354.5388654 | -3.9925471 | 0.2250 | 0.4110 | UNK |
| 2021-10-06T00:42:58.849Z | 355.8019338 | -3.4709411 | 0.1550 | 0.2040 | UNK |
| 2021-10-06T02:03:25.832Z | 355.8009461 | -3.4712854 | 0.1420 | 0.2210 | UNK |
| 2021-10-06T03:22:44.627Z | 355.8001321 | -3.4717292 | 0.1790 | 0.2400 | UNK |
| 2022-08-24T06:00:25.428Z | 357.5901917 | -2.7135073 | 0.0790 | 0.0860 | UNK |
| 2022-08-24T07:36:03.947Z | 357.5892250 | -2.7139974 | 0.1070 | 0.1020 | UNK |
| 2022-08-24T09:10:16.150Z | 357.5881118 | -2.7144423 | 0.5220 | 0.4720 | UNK |
| 2025-10-12T02:52:35.764Z | 359.9914700 | -1.7305300 | 0.3000 | 0.3000 | UNK |
| 2025-10-14T03:09:17.185Z | 359.9592200 | -1.7440200 | 0.3000 | 0.3000 | UNK |
| 2025-10-26T03:07:24.060Z | 359.7800400 | -1.8185200 | 0.3000 | 0.3000 | UNK |

## Inferred
- Orbit (barycentric osculating): a = 43.82 AU, e = 0.046, i = 1.73 deg; perihelion 41.8 AU, aphelion 45.9 AU, period about 290 years. Fitted with our own n-body code; the MPC will refit it.
- Class: cold classical Kuiper belt object.
- Brightness: H_V ~ 9.1 from stacked VR fluxes with V - VR = 0.25 assumed. Size roughly 52-90 km for albedo 0.15 to 0.05.

## Confidence
Real: 99.99%, a judgment based on the multi-season orbit fit and the shifted-sky controls. First to find it: about 50%, a judgment; the DEEP team has reported unpublished finds in these fields (11 YOSO objects), and other teams' private lists cannot be checked.

## Left out
Nights where the object fell in a CCD gap, on a chip edge or below the detection limit are not reported. Magnitudes are diagnostic and are not in the MPC report.

## Open questions
- The MPC's own checks, including near-duplicates among reports that are not yet public.
- Recovery would need a large telescope and stacking: the object is far below single-exposure limits.

## Reproduce
`findings/code/decam-dtn0011/astrometry.psv` is the exact MPC report lines for this object; `orbit.json` holds the fitted state vector and covariance. The images are public in the NOIRLab Astro Data Archive under the programs listed above. Orbit fits, cutouts, check tables and code for all seven objects: Zenodo doi:10.5281/zenodo.25419280.

## Corrections
