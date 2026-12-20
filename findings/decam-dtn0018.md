---
id: decam-dtn0018
name: DTN0018
short_description: "59-102 km cold classical Kuiper belt object, 3 seasons in archival DECam images"
subtitle: "TNO candidate · a = 44.8 AU · e = 0.103 · i = 1.7 deg · DECam 2020-2025"
claim: "Candidate cold classical Kuiper belt object (DTN0018) found by an AI-run shift-and-stack search of public CTIO DECam (W84) images and seen on 6 nights from 2020 to 2025. One orbit fits all 10 reported positions: a = 44.8 AU, e = 0.103, i = 1.7 deg (barycentric), H_V ~ 8.8 (roughly 59-102 km for albedo 0.15 to 0.05)."
claim_type: discovery
status: reported
kind: trans-neptunian-object
moving: true
discoverer: "Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-19"
viewer: solar-orbit
coords:
  ra_deg: 354.6274138
  dec_deg: -3.7669170
  epoch_mjd: 59140.03840
identifiers:
  - DTN0018
  - "MPC submission 2026-12-20T05:53:33.791_0000CR8O"
  - "Zenodo doi:10.5281/zenodo.25440571"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-dtn0018/stack_20201017.webp
      label: "DECam VR · 2020-10-17 · frames stacked along the orbit · object in the circle"
    - src: findings/assets/decam-dtn0018/empty_20201017_20210904.webp
      label: "same sky · 2021-09-04 · stacked with the same motion · empty"
    - src: findings/assets/decam-dtn0018/stack_20220823.webp
      label: "DECam VR · 2022-08-23 · frames stacked along the orbit · object in the circle"
  cutout_label: "CTIO DECam (W84) archival images · all frames of one night median-stacked along the orbit · 24\" stamps (N up, E left) · red circle marks the predicted place"
  fov_arcsec: 24
summary_rows:
  - label: orbit
    value: "a 44.8 AU · e 0.103 · i 1.7 deg"
    dim: "q 40.1 AU · Q 49.4 AU · P ~ 300 yr · cold classical Kuiper belt object"
  - label: data
    value: "6 nights, 2020, 2022, 2025"
    dim: "10 positions reported to the MPC · residuals rms 0.16\", max 0.37\""
  - label: brightness
    value: "H_V ~ 8.8"
    dim: "roughly 59-102 km for albedo 0.15 to 0.05"
  - label: known check
    value: "no match in MPCORB, ITF or public DECam candidate lists"
    dim: "2026-12-20"
  - label: reported
    value: "MPC, 2026-12-20"
    dim: "submission 2026-12-20T05:53:33.791_0000CR8O"
viewer_data:
  export_pill: "a = 44.8 AU · e = 0.103 · i = 1.7 deg · H_V ~ 8.8"
  el:
    a: 44.7688
    e: 0.10330
    i: 1.6601
    node: 122.8624
    peri: 297.1952
    M0: 304.6813
    n: 0.003292544
    epoch: 2459140.53920
  obs_jd:
    - 2459140.538397
    - 2459140.593673
    - 2459140.648967
    - 2459815.750294
    - 2459815.816712
    - 2459815.882131
    - 2460916.806440
    - 2460960.619858
    - 2460962.631449
    - 2460974.630140
  nights:
    - [2459140.538397, 0, W84]
    - [2459140.593673, 0, W84]
    - [2459140.648967, 0, W84]
    - [2459815.750294, 0, W84]
    - [2459815.816712, 0, W84]
    - [2459815.882131, 0, W84]
    - [2460916.806440, 0, W84]
    - [2460960.619858, 0, W84]
    - [2460962.631449, 0, W84]
    - [2460974.630140, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-dtn0018/astrometry.psv
      label: "ADES PSV astrometry as reported to the MPC (10 DECam positions)"
    - path: findings/code/decam-dtn0018/orbit.json
      label: "Fitted barycentric state vector and covariance"
  repo: "https://doi.org/10.5281/zenodo.25440571"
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
    - "X search for prior claims (Grok), 20 Dec 2026"
  result: "No known or listed object within 120 arcsec or 3 sigma of the orbit at any epoch (nearest 1093 arcsec). The DEEP survey images contain it, so unpublished detections by other teams cannot be ruled out."
reported_to: "IAU Minor Planet Center, 2026-12-20, submission 2026-12-20T05:53:33.791_0000CR8O, together with DTN0017"
---

## Evidence
- An AI-run shift-and-stack search (Claude, Anthropic, working under my direction) found it in public CTIO DECam (W84) images from the DEEP survey and from 2025 DECam fields near Neptune.
- It is seen on 6 nights in 3 seasons. The 2020 night was found with the same 200-orbit cloud search; the 2022 + 2025 orbit alone had predicted it about 200 arcsec away. Moving the search to 300 random places on the same night gave a chance link in 3 of 119 trials; the 2020 detection has S/N 14-15 on each of three exposure groups.
- One n-body orbit fits all 10 reported positions: chi2 2.9 for 14 degrees of freedom, rms 0.16", largest residual 0.37".
- It moves at about 2.5-3"/h, as a body beyond Neptune should; main-belt asteroids in these fields move 20-35"/h.
- The cutouts show the object in the circle on each stacked night and the same sky empty on another night.

## Measured
Positions reported to the MPC (ADES PSV in `findings/code/decam-dtn0018/astrometry.psv`). 2019-2022: two or three positions per night, each from its own group of exposures stacked along the motion; 2025: one shift-and-stack position per night. Errors are random 1-sigma terms in arcsec.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | astCat |
|---|---|---|---|---|---|
| 2020-10-18T00:55:17.459Z | 354.6274138 | -3.7669170 | 0.0690 | 0.0690 | UNK |
| 2020-10-18T02:14:53.365Z | 354.6265796 | -3.7672600 | 0.0680 | 0.0670 | UNK |
| 2020-10-18T03:34:30.764Z | 354.6256971 | -3.7676549 | 0.0670 | 0.0770 | UNK |
| 2022-08-24T06:00:25.428Z | 358.1201795 | -2.3083905 | 0.0670 | 0.0870 | UNK |
| 2022-08-24T07:36:03.947Z | 358.1191382 | -2.3088990 | 0.0620 | 0.0640 | UNK |
| 2022-08-24T09:10:16.150Z | 358.1180627 | -2.3093637 | 0.0650 | 0.0650 | UNK |
| 2025-08-29T07:21:16.407Z | 1.8616700 | -0.7606900 | 0.3000 | 0.3000 | UNK |
| 2025-10-12T02:52:35.764Z | 1.0799500 | -1.1035500 | 0.3000 | 0.3000 | UNK |
| 2025-10-14T03:09:17.185Z | 1.0453400 | -1.1183200 | 0.3000 | 0.3000 | UNK |
| 2025-10-26T03:07:24.060Z | 0.8507900 | -1.1997900 | 0.3000 | 0.3000 | UNK |

## Inferred
- Orbit (barycentric osculating): a = 44.77 AU, e = 0.103, i = 1.66 deg; perihelion 40.1 AU, aphelion 49.4 AU, period about 300 years. Fitted with our own n-body code; the MPC will refit it.
- Class: cold classical Kuiper belt object.
- Brightness: H_V ~ 8.8 from stacked VR fluxes with V - VR = 0.25 assumed. Size roughly 59-102 km for albedo 0.15 to 0.05.

## Confidence
Real: 98%, a judgment based on the multi-season orbit fit and the shifted-sky controls. First to find it: about 55%, a judgment; it is not in MPCORB, the ITF or the public candidate lists, but the DEEP team has reported unpublished finds in these fields (11 YOSO objects), and other teams' private lists cannot be checked.

## Left out
Nights where the object fell in a CCD gap, on a chip edge or below the detection limit are not reported. Magnitudes are diagnostic and are not in the MPC report.

## Open questions
- The MPC's own checks, including near-duplicates among reports that are not yet public.
- Recovery would need a large telescope and stacking: the object is far below single-exposure limits.

## Reproduce
`findings/code/decam-dtn0018/astrometry.psv` is the exact MPC report lines for this object; `orbit.json` holds the fitted state vector and covariance. The images are public in the NOIRLab Astro Data Archive under the programs listed above. Orbit fits, cutouts, check tables and code for both objects: Zenodo doi:10.5281/zenodo.25440571.

## Corrections
