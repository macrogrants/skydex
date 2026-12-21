---
id: decam-dtn0017
name: DTN0017
short_description: "43-74 km cold classical Kuiper belt object, 5 seasons in archival DECam images"
subtitle: "TNO candidate · a = 44.5 AU · e = 0.082 · i = 2.1 deg · DECam 2019-2025"
claim: "Candidate cold classical Kuiper belt object (DTN0017) found by an AI-run shift-and-stack search of public CTIO DECam (W84) images and seen on 8 nights from 2019 to 2025. One orbit fits all 18 reported positions: a = 44.5 AU, e = 0.082, i = 2.1 deg (barycentric), H_V ~ 9.5 (roughly 43-74 km for albedo 0.15 to 0.05)."
claim_type: discovery
status: reported
kind: trans-neptunian-object
moving: true
discoverer: "Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-19"
viewer: solar-orbit
coords:
  ra_deg: 353.1869896
  dec_deg: -5.1109966
  epoch_mjd: 58725.23960
identifiers:
  - DTN0017
  - "MPC submission 2026-12-20T05:53:33.791_0000CR8O"
  - "Zenodo doi:10.5281/zenodo.25440571"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-dtn0017/stack_20190829.webp
      label: "DECam VR · 2019-08-29 · frames stacked along the orbit · object in the circle"
    - src: findings/assets/decam-dtn0017/empty_20190829_20190927.webp
      label: "same sky · 2019-09-27 · stacked with the same motion · empty"
    - src: findings/assets/decam-dtn0017/stack_20201017.webp
      label: "DECam VR · 2020-10-17 · frames stacked along the orbit · object in the circle"
    - src: findings/assets/decam-dtn0017/empty_20201017_20190829.webp
      label: "same sky · 2019-08-29 · stacked with the same motion · empty"
    - src: findings/assets/decam-dtn0017/stack_20210908.webp
      label: "DECam VR · 2021-09-08 · frames stacked along the orbit · object in the circle"
    - src: findings/assets/decam-dtn0017/empty_20210908_20211005.webp
      label: "same sky · 2021-10-05 · stacked with the same motion · empty"
    - src: findings/assets/decam-dtn0017/stack_20211005.webp
      label: "DECam VR · 2021-10-05 · frames stacked along the orbit · object in the circle"
    - src: findings/assets/decam-dtn0017/empty_20211005_20210904.webp
      label: "same sky · 2021-09-04 · stacked with the same motion · empty"
    - src: findings/assets/decam-dtn0017/stack_20220823.webp
      label: "DECam VR · 2022-08-23 · frames stacked along the orbit · object in the circle"
  cutout_label: "CTIO DECam (W84) archival images · all frames of one night median-stacked along the orbit · 24\" stamps (N up, E left) · red circle marks the predicted place"
  fov_arcsec: 24
summary_rows:
  - label: orbit
    value: "a 44.5 AU · e 0.082 · i 2.1 deg"
    dim: "q 40.8 AU · Q 48.1 AU · P ~ 297 yr · cold classical Kuiper belt object"
  - label: data
    value: "8 nights, 2019, 2020, 2021, 2022, 2025"
    dim: "18 positions reported to the MPC · residuals rms 0.15\", max 0.51\""
  - label: brightness
    value: "H_V ~ 9.5"
    dim: "roughly 43-74 km for albedo 0.15 to 0.05"
  - label: known check
    value: "no match in MPCORB, ITF or public DECam candidate lists"
    dim: "2026-12-20"
  - label: reported
    value: "MPC, 2026-12-20"
    dim: "submission 2026-12-20T05:53:33.791_0000CR8O"
viewer_data:
  export_pill: "a = 44.5 AU · e = 0.082 · i = 2.1 deg · H_V ~ 9.5"
  el:
    a: 44.4826
    e: 0.08241
    i: 2.1104
    node: 104.2381
    peri: 300.6317
    M0: 313.8285
    n: 0.003324379
    epoch: 2458725.74040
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
    - 2460960.619858
    - 2460962.631449
    - 2460974.630140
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
    - [2460960.619858, 0, W84]
    - [2460962.631449, 0, W84]
    - [2460974.630140, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-dtn0017/astrometry.psv
      label: "ADES PSV astrometry as reported to the MPC (18 DECam positions)"
    - path: findings/code/decam-dtn0017/orbit.json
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
  result: "No known or listed object within 120 arcsec or 3 sigma of the orbit at any epoch (nearest 2833 arcsec). The DEEP survey images contain it, so unpublished detections by other teams cannot be ruled out."
reported_to: "IAU Minor Planet Center, 2026-12-20, submission 2026-12-20T05:53:33.791_0000CR8O, together with DTN0018"
---

## Evidence
- An AI-run shift-and-stack search (Claude, Anthropic, working under my direction) found it in public CTIO DECam (W84) images from the DEEP survey and from 2025 DECam fields near Neptune.
- It is seen on 8 nights in 5 seasons. The 2019, 2020 and 2021 nights were found by carrying a cloud of 200 orbits, fitted to the 2022 and 2025 positions, to every searched DEEP night and looking wherever any of them landed; each new night was then measured on three separate groups of exposures (S/N 4.5-11.8 per group), and the same sky on another night is empty.
- One n-body orbit fits all 18 reported positions: chi2 4.3 for 30 degrees of freedom, rms 0.15", largest residual 0.51".
- It moves at about 2.5-3"/h, as a body beyond Neptune should; main-belt asteroids in these fields move 20-35"/h.
- The cutouts show the object in the circle on each stacked night and the same sky empty on another night.

## Measured
Positions reported to the MPC (ADES PSV in `findings/code/decam-dtn0017/astrometry.psv`). 2019-2022: two or three positions per night, each from its own group of exposures stacked along the motion; 2025: one shift-and-stack position per night. Errors are random 1-sigma terms in arcsec.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | astCat |
|---|---|---|---|---|---|
| 2019-08-30T05:45:01.756Z | 353.1869896 | -5.1109966 | 0.0690 | 0.0830 | UNK |
| 2019-08-30T07:06:55.851Z | 353.1859374 | -5.1114236 | 0.0730 | 0.0760 | UNK |
| 2019-08-30T08:30:39.003Z | 353.1849023 | -5.1119049 | 0.0720 | 0.1010 | UNK |
| 2020-10-18T00:55:17.459Z | 353.5987183 | -4.9511257 | 0.0690 | 0.0760 | UNK |
| 2020-10-18T02:14:53.365Z | 353.5978707 | -4.9514780 | 0.0850 | 0.1010 | UNK |
| 2020-10-18T03:34:30.764Z | 353.5970348 | -4.9518079 | 0.0780 | 0.1200 | UNK |
| 2021-09-09T02:13:45.183Z | 355.5760838 | -4.1264838 | 0.1860 | 0.4080 | UNK |
| 2021-09-09T03:12:00.889Z | 355.5753178 | -4.1267843 | 0.2780 | 0.1860 | UNK |
| 2021-09-09T04:09:13.533Z | 355.5745116 | -4.1270093 | 0.2070 | 0.2240 | UNK |
| 2021-10-06T00:42:58.849Z | 355.0855923 | -4.3365018 | 0.0910 | 0.1010 | UNK |
| 2021-10-06T02:03:25.832Z | 355.0845916 | -4.3369372 | 0.1070 | 0.1790 | UNK |
| 2021-10-06T03:22:44.627Z | 355.0836461 | -4.3373263 | 0.1030 | 0.0920 | UNK |
| 2022-08-24T06:00:25.428Z | 357.1467304 | -3.4616753 | 0.0840 | 0.0790 | UNK |
| 2022-08-24T07:36:03.947Z | 357.1456195 | -3.4621838 | 0.1030 | 0.1090 | UNK |
| 2022-08-24T09:10:16.150Z | 357.1445560 | -3.4626567 | 0.0980 | 0.1160 | UNK |
| 2025-10-12T02:52:35.764Z | 0.1514500 | -2.2124300 | 0.3000 | 0.3000 | UNK |
| 2025-10-14T03:09:17.185Z | 0.1167500 | -2.2269200 | 0.3000 | 0.3000 | UNK |
| 2025-10-26T03:07:24.060Z | 359.9230100 | -2.3058400 | 0.3000 | 0.3000 | UNK |

## Inferred
- Orbit (barycentric osculating): a = 44.48 AU, e = 0.082, i = 2.11 deg; perihelion 40.8 AU, aphelion 48.1 AU, period about 297 years. Fitted with our own n-body code; the MPC will refit it.
- Class: cold classical Kuiper belt object.
- Brightness: H_V ~ 9.5 from stacked VR fluxes with V - VR = 0.25 assumed. Size roughly 43-74 km for albedo 0.15 to 0.05.

## Confidence
Real: 99.9%, a judgment based on the multi-season orbit fit and the shifted-sky controls. First to find it: about 60%, a judgment; it is not in MPCORB, the ITF or the public candidate lists, but the DEEP team has reported unpublished finds in these fields (11 YOSO objects), and other teams' private lists cannot be checked.

## Left out
Nights where the object fell in a CCD gap, on a chip edge or below the detection limit are not reported. Magnitudes are diagnostic and are not in the MPC report.

## Open questions
- The MPC's own checks, including near-duplicates among reports that are not yet public.
- Recovery would need a large telescope and stacking: the object is far below single-exposure limits.

## Reproduce
`findings/code/decam-dtn0017/astrometry.psv` is the exact MPC report lines for this object; `orbit.json` holds the fitted state vector and covariance. The images are public in the NOIRLab Astro Data Archive under the programs listed above. Orbit fits, cutouts, check tables and code for both objects: Zenodo doi:10.5281/zenodo.25440571.

## Corrections
