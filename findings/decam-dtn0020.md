---
id: decam-dtn0020
name: DTN0020
short_description: "57-99 km cold classical Kuiper belt object, 4 seasons in archival DECam images"
subtitle: "TNO candidate · a = 43.8 AU · e = 0.072 · i = 1.7 deg · DECam 2020-2025"
claim: "Candidate cold classical Kuiper belt object (DTN0020) found by an AI-run shift-and-stack search of public CTIO DECam (W84) images and seen on 6 nights from 2020 to 2025. One orbit fits all 10 reported positions: a = 43.8 AU, e = 0.072, i = 1.7 deg (barycentric), H_V ~ 8.9 (roughly 57-99 km for albedo 0.15 to 0.05)."
claim_type: discovery
status: reported
kind: trans-neptunian-object
moving: true
discoverer: "Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-20"
viewer: solar-orbit
coords:
  ra_deg: 354.6115963
  dec_deg: -3.8121154
  epoch_mjd: 59140.03840
identifiers:
  - DTN0020
  - "MPC submission 2026-12-21T10:34:11.253_0000CRMa"
  - "Zenodo doi:10.5281/zenodo.25465616"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-dtn0020/stack_20201017.webp
      label: "DECam VR · 2020-10-17 · frames stacked along the orbit · object in the circle"
    - src: findings/assets/decam-dtn0020/empty_20201017_20210904.webp
      label: "same sky · 2021-09-04 · stacked with the same motion · empty"
    - src: findings/assets/decam-dtn0020/stack_20211003.webp
      label: "DECam VR · 2021-10-03 · frames stacked along the orbit · object in the circle"
    - src: findings/assets/decam-dtn0020/empty_20211003_20210907.webp
      label: "same sky · 2021-09-07 · stacked with the same motion · empty"
    - src: findings/assets/decam-dtn0020/stack_20220823.webp
      label: "DECam VR · 2022-08-23 · frames stacked along the orbit · object in the circle"
  cutout_label: "CTIO DECam (W84) archival images · all frames of one night median-stacked along the orbit · 24\" stamps (N up, E left) · red circle marks the predicted place"
  fov_arcsec: 24
summary_rows:
  - label: orbit
    value: "a 43.8 AU · e 0.072 · i 1.7 deg"
    dim: "q 40.6 AU · Q 46.9 AU · P ~ 290 yr · cold classical Kuiper belt object"
  - label: data
    value: "6 nights, 2020, 2021, 2022, 2025"
    dim: "10 positions reported to the MPC · residuals rms 0.13\", max 0.21\""
  - label: brightness
    value: "H_V ~ 8.9"
    dim: "roughly 57-99 km for albedo 0.15 to 0.05"
  - label: known check
    value: "no match in MPCORB, ITF or public DECam candidate lists"
    dim: "2026-12-20"
  - label: reported
    value: "MPC, 2026-12-21"
    dim: "submission 2026-12-21T10:34:11.253_0000CRMa"
viewer_data:
  export_pill: "a = 43.8 AU · e = 0.072 · i = 1.7 deg · H_V ~ 8.9"
  el:
    a: 43.7650
    e: 0.07168
    i: 1.6653
    node: 47.4595
    peri: 113.7649
    M0: 194.8907
    n: 0.003406474
    epoch: 2459140.53920
  obs_jd:
    - 2459140.538397
    - 2459140.593673
    - 2459140.648967
    - 2459491.530920
    - 2459491.589268
    - 2459815.750294
    - 2459815.882131
    - 2460960.619858
    - 2460962.631449
    - 2460974.630140
  nights:
    - [2459140.538397, 0, W84]
    - [2459140.593673, 0, W84]
    - [2459140.648967, 0, W84]
    - [2459491.530920, 0, W84]
    - [2459491.589268, 0, W84]
    - [2459815.750294, 0, W84]
    - [2459815.882131, 0, W84]
    - [2460960.619858, 0, W84]
    - [2460962.631449, 0, W84]
    - [2460974.630140, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-dtn0020/astrometry.psv
      label: "ADES PSV astrometry reported to the MPC (10 DECam positions)"
    - path: findings/code/decam-dtn0020/orbit.json
      label: "Fitted barycentric state vector and covariance"
  repo: "https://doi.org/10.5281/zenodo.25465616"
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
  date: "2026-12-20"
  sources:
    - "MPC orbit file (MPCORB, full, 1.6 million orbits) and Distant.txt, 19 Dec 2026, propagated to every reported epoch"
    - "MPC Isolated Tracklet File (ITF), all stations since 2019, 19 Dec 2026"
    - "OpenRSI/Huang decam-tno-candidates (Hugging Face, revision 8a4843a7), Skydex findings (main, 19 Dec 2026), Giorgi 2026 Kuiper Belt catalogue tables (Zenodo 25157200)"
    - "X search for prior claims (Grok, orbit sizes only), 20 Dec 2026"
    - "Catalogue objects with similar orbits (Huang C009, C010, C011, C035, C082; Giorgi FMG1081, FMG1108; MPC 2021 RP270): 35-178 deg away at their own detection times, except C082 (0.39 deg) and 2021 RP270 (72-858 arcsec at its own DEEP observation times)"
  result: "No known or listed object within 120 arcsec or 3 sigma of the orbit at any epoch (nearest 930 arcsec). The DEEP survey images contain it and the DEEP team reported a brighter cold classical (2021 RP270) from the same nights, so unpublished detections by other teams cannot be ruled out."
reported_to: "IAU Minor Planet Center, 2026-12-21, submission 2026-12-21T10:34:11.253_0000CRMa"
---

## Evidence
- An AI-run shift-and-stack search (Claude, Anthropic, working under my direction) found it in public CTIO DECam (W84) images from the DEEP survey (2020, 2021 and 2022) and 2025 DECam fields near Neptune.
- It is seen on 6 nights in 4 seasons (2020, 2021, 2022, 2025). A one-night tie on 2020-10-17 gave an orbit with the 2025 arc; a cloud of 200 orbits from that fit, carried to every searched night, landed on detections on 2021-10-03 and 2022-08-23, and the joint fit of all of them is consistent. An independent start from the 2021-10-03 tie finds the same orbit. Moving the cloud to 300 random places gave 0 chance links in 119 on-chip trials on 2021-10-03 and 1 in 175 on 2022-08-23, and no shifted cloud linked on both nights. Each DEEP night was measured on separate groups of exposures (S/N 7.1-10.9 per group); forced photometry along the final orbit gives S/N 14.7-17.5 per night.
- One n-body orbit fits all 10 reported positions: chi2 1.8 for 14 degrees of freedom, rms 0.13", largest residual 0.21".
- It moves at about 3-4"/h, as a body beyond Neptune should; main-belt asteroids in these fields move 20-35"/h.
- The cutouts show the object in the circle on each stacked night and the same sky empty on another night.

## Measured
Reported to the IAU Minor Planet Center on 2026-12-21 (submission 2026-12-21T10:34:11.253_0000CRMa; ADES PSV in `findings/code/decam-dtn0020/astrometry.psv`). 2020-2022: two or three positions per night, each from its own group of exposures stacked along the motion; 2025: one shift-and-stack position per night. Errors are random 1-sigma terms in arcsec.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | astCat |
|---|---|---|---|---|---|
| 2020-10-18T00:55:17.459Z | 354.6115963 | -3.8121154 | 0.1060 | 0.1040 | UNK |
| 2020-10-18T02:14:53.365Z | 354.6108055 | -3.8124496 | 0.0720 | 0.0860 | UNK |
| 2020-10-18T03:34:30.764Z | 354.6099990 | -3.8127820 | 0.1530 | 0.5420 | UNK |
| 2021-10-04T00:44:31.518Z | 355.8421279 | -3.2648332 | 0.0790 | 0.1000 | UNK |
| 2021-10-04T02:08:32.766Z | 355.8412025 | -3.2652333 | 0.0730 | 0.0770 | UNK |
| 2022-08-24T06:00:25.428Z | 357.5283744 | -2.5151596 | 0.0620 | 0.0720 | UNK |
| 2022-08-24T09:10:16.150Z | 357.5264058 | -2.5160044 | 0.0910 | 0.1190 | UNK |
| 2025-10-12T02:52:35.764Z | 359.7661400 | -1.4752100 | 0.3000 | 0.3000 | UNK |
| 2025-10-14T03:09:17.185Z | 359.7346000 | -1.4884200 | 0.3000 | 0.3000 | UNK |
| 2025-10-26T03:07:24.060Z | 359.5579600 | -1.5611800 | 0.3000 | 0.3000 | UNK |

## Inferred
- Orbit (barycentric osculating): a = 43.76 AU, e = 0.072, i = 1.67 deg; perihelion 40.6 AU, aphelion 46.9 AU, period about 290 years. Fitted with our own n-body code; the MPC will refit it.
- Class: cold classical Kuiper belt object.
- Brightness: H_V ~ 8.9 from stacked VR fluxes with V - VR = 0.25 assumed. Size roughly 57-99 km for albedo 0.15 to 0.05.

## Confidence
Real: 92%, a judgment based on the multi-season orbit fit and the shifted-sky controls. First to find it: about 50%, a judgment; it is not in MPCORB, the ITF or the public candidate lists, but the DEEP team searched these same nights (and has reported unpublished YOSO finds in these fields) and reported 2021 RP270, a cold classical 0.9 mag brighter, from them; they may hold this fainter object unreported, and other teams' private lists cannot be checked.

## Left out
Nights where the object fell in a CCD gap, on a chip edge or below the detection limit are not reported. Magnitudes are diagnostic and are not in the MPC report.

## Open questions
- The MPC's own checks, including near-duplicates among reports that are not yet public.
- On 2021-09-05 (a poorer night, seeing 1.4") forced photometry at the predicted place gives S/N 1.4; injected objects of the same brightness give S/N 4.8 on median that night, and 4% fall below 1.5.
- Recovery would need a large telescope and stacking: the object is far below single-exposure limits.

## Reproduce
`findings/code/decam-dtn0020/astrometry.psv` holds the exact MPC report lines for this object; `orbit.json` holds the fitted state vector and covariance. The images are public in the NOIRLab Astro Data Archive under the programs listed above. Orbit fits, cutouts, check tables and code: Zenodo doi:10.5281/zenodo.25465616.

## Corrections
