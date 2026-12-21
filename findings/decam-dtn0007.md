---
id: decam-dtn0007
name: DTN0007
short_description: "82-143 km cold classical Kuiper belt object, 3 seasons in archival DECam images"
subtitle: "TNO candidate · a = 44.6 AU · e = 0.062 · i = 1.2 deg · DECam 2019-2022"
claim: "Candidate cold classical Kuiper belt object (DTN0007) found by an AI-run shift-and-stack search of public CTIO DECam (W84) images and seen on 5 nights from 2019 to 2022. One orbit fits all 14 reported positions: a = 44.6 AU, e = 0.062, i = 1.2 deg (barycentric), H_V ~ 8.1 (roughly 82-143 km for albedo 0.15 to 0.05)."
claim_type: discovery
status: reported
kind: trans-neptunian-object
moving: true
discoverer: "Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-16"
viewer: solar-orbit
coords:
  ra_deg: 349.0820171
  dec_deg: -5.7364337
  epoch_mjd: 58727.10750
identifiers:
  - DTN0007
  - "MPC submission 2026-12-16T19:02:56.577_0000CQ8a"
  - "Zenodo doi:10.5281/zenodo.25419876"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-dtn0007/stack_20190831.webp
      label: "DECam · night of 2019-08-31 · frames stacked along the orbit · object in the circle"
    - src: findings/assets/decam-dtn0007/empty_20190831_20190901.webp
      label: "same sky · night of 2019-09-01 · stacked with the same motion · empty"
    - src: findings/assets/decam-dtn0007/stack_20190901.webp
      label: "DECam · night of 2019-09-01 · frames stacked along the orbit · object in the circle"
    - src: findings/assets/decam-dtn0007/empty_20190901_20190831.webp
      label: "same sky · night of 2019-08-31 · stacked with the same motion · empty"
    - src: findings/assets/decam-dtn0007/stack_20220821.webp
      label: "DECam · night of 2022-08-21 · frames stacked along the orbit · object in the circle"
  cutout_label: "CTIO DECam (W84) archival images · all frames of one night median-stacked along the orbit · 24\" stamps (N up, E left) · red circle marks the predicted place"
  fov_arcsec: 24
summary_rows:
  - label: orbit
    value: "a 44.6 AU · e 0.062 · i 1.2 deg"
    dim: "q 41.8 AU · Q 47.4 AU · P ~ 298 yr · cold classical Kuiper belt object"
  - label: data
    value: "5 nights, 2019, 2021, 2022"
    dim: "14 positions reported to the MPC · residuals rms 0.08\", max 0.19\""
  - label: brightness
    value: "H_V ~ 8.1"
    dim: "roughly 82-143 km for albedo 0.15 to 0.05"
  - label: known check
    value: "no match in MPCORB, ITF or public candidate lists"
    dim: "2026-12-19"
  - label: reported
    value: "MPC, 2026-12-16, held until the MPC verifies the submitter of archival data"
    dim: "submission 2026-12-16T19:02:56.577_0000CQ8a"
viewer_data:
  export_pill: "a = 44.6 AU · e = 0.062 · i = 1.2 deg · H_V ~ 8.1"
  el:
    a: 44.5898
    e: 0.06192
    i: 1.1855
    node: 115.1454
    peri: 21.7947
    M0: 214.3489
    n: 0.003312397
    epoch: 2458727.60830
  obs_jd:
    - 2458727.607502
    - 2458727.715707
    - 2458728.616228
    - 2458728.724507
    - 2458728.830808
    - 2459467.600647
    - 2459467.638475
    - 2459467.675463
    - 2459468.569476
    - 2459468.612733
    - 2459468.653219
    - 2459813.730469
    - 2459813.768387
    - 2459813.805475
  nights:
    - [2458727.607502, 0, W84]
    - [2458727.715707, 0, W84]
    - [2458728.616228, 0, W84]
    - [2458728.724507, 0, W84]
    - [2458728.830808, 0, W84]
    - [2459467.600647, 0, W84]
    - [2459467.638475, 0, W84]
    - [2459467.675463, 0, W84]
    - [2459468.569476, 0, W84]
    - [2459468.612733, 0, W84]
    - [2459468.653219, 0, W84]
    - [2459813.730469, 0, W84]
    - [2459813.768387, 0, W84]
    - [2459813.805475, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-dtn0007/astrometry.psv
      label: "ADES PSV astrometry as reported to the MPC (14 DECam positions)"
    - path: findings/code/decam-dtn0007/orbit.json
      label: "Fitted barycentric state vector and covariance"
  repo: "https://doi.org/10.5281/zenodo.25419876"
  data_inputs: "DECam InstCal images from the NOIRLab Astro Data Archive: programs 2019B-1010 (2019) and 2019A-0337 (DEEP, 2021-2022)"
credit:
  observed_by: "CTIO 4-m Blanco DECam: program 2019B-1010 (2019) and DEEP program 2019A-0337 (PI D. Trilling; 2021-2022)"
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
    - "OpenRSI/Huang decam-tno-candidates (Hugging Face, revision 8a4843a7), Skydex moving entries (main, 19 Dec 2026), Giorgi 2026 Kuiper Belt catalogue tables (Zenodo 25157200): 4,299 IDs"
    - "X search for prior claims (Grok), 19 Dec 2026"
  result: "No known or listed object within 120 arcsec or 3 sigma of the orbit at any epoch (nearest 858 arcsec). The DEEP survey images contain it, so unpublished detections by other teams cannot be ruled out."
reported_to: "IAU Minor Planet Center, 2026-12-16, submission 2026-12-16T19:02:56.577_0000CQ8a, held until the MPC verifies the submitter of archival data"
---

## Evidence
- An AI-run shift-and-stack search (Claude, Anthropic, working under my direction) found it in public CTIO DECam (W84) images.
- It is seen on 5 nights in 3 seasons (2019, 2021, 2022), two or three positions per night from separate groups of exposures stacked along the motion.
- One n-body orbit fits all 14 reported positions with rms 0.08" (largest residual 0.19").
- It moves at about 2.5-3"/h, as a body beyond Neptune should; main-belt asteroids in these fields move 20-35"/h.
- The cutouts show the object in the circle on the stacked nights and the same sky empty on another night.

## Measured
Positions reported to the MPC (ADES PSV in `findings/code/decam-dtn0007/astrometry.psv`). Each is the mean of one group of exposures, measured in a stack along the motion. Errors are random 1-sigma terms in arcsec.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | astCat |
|---|---|---|---|---|---|
| 2019-09-01T02:34:48.183Z | 349.08201712 | -5.73643374 | 0.056 | 0.055 | UNK |
| 2019-09-01T05:10:37.055Z | 349.08019826 | -5.73718769 | 0.055 | 0.056 | UNK |
| 2019-09-02T02:47:22.082Z | 349.06524688 | -5.74360919 | 0.052 | 0.051 | UNK |
| 2019-09-02T05:23:17.366Z | 349.06341584 | -5.74437795 | 0.053 | 0.054 | UNK |
| 2019-09-02T07:56:21.835Z | 349.06161297 | -5.74513410 | 0.056 | 0.056 | UNK |
| 2021-09-10T02:24:55.899Z | 351.00105665 | -4.95333642 | 0.053 | 0.053 | UNK |
| 2021-09-10T03:19:24.246Z | 351.00040240 | -4.95360084 | 0.054 | 0.054 | UNK |
| 2021-09-10T04:12:39.991Z | 350.99973815 | -4.95387791 | 0.059 | 0.058 | UNK |
| 2021-09-11T01:40:02.692Z | 350.98477537 | -4.96036548 | 0.141 | 0.109 | UNK |
| 2021-09-11T02:42:20.133Z | 350.98396591 | -4.96061494 | 0.079 | 0.088 | UNK |
| 2021-09-11T03:40:38.159Z | 350.98331064 | -4.96095371 | 0.154 | 0.113 | UNK |
| 2022-08-22T05:31:52.497Z | 352.35157573 | -4.38903467 | 0.056 | 0.051 | UNK |
| 2022-08-22T06:26:28.660Z | 352.35097743 | -4.38929072 | 0.053 | 0.055 | UNK |
| 2022-08-22T07:19:53.033Z | 352.35039612 | -4.38953564 | 0.056 | 0.053 | UNK |

## Inferred
- Orbit (barycentric osculating): a = 44.59 +/- 0.42 AU, e = 0.062, i = 1.19 deg; perihelion 41.8 AU, aphelion 47.4 AU, period about 298 years. Fitted with our own n-body code; the MPC will refit it.
- Class: cold classical Kuiper belt object.
- Brightness: H_V ~ 8.1 from stacked VR fluxes with V - VR = 0.25 assumed, no phase correction. Size roughly 82-143 km for albedo 0.15 to 0.05.

## Confidence
Real: 99.9%, a judgment based on the multi-season orbit fit and the control tests. First to find it: about 70%, a judgment; the DEEP team has reported unpublished finds in these fields (11 YOSO objects), and other teams' private lists cannot be checked.

## Left out
Nights where the object fell in a CCD gap, on a chip edge or below the detection limit are not reported. Magnitudes are diagnostic and are not in the MPC report.

## Open questions
- The MPC's own checks, including near-duplicates among reports that are not yet public.
- Recovery would need a large telescope and stacking: the object is far below single-exposure limits.

## Reproduce
`findings/code/decam-dtn0007/astrometry.psv` holds the exact MPC report lines for this object; `orbit.json` holds the fitted state vector and covariance. The images are public in the NOIRLab Astro Data Archive under the programs listed above. Orbit fits, cutouts, check tables and code for all four objects: Zenodo doi:10.5281/zenodo.25419876.

## Corrections
