---
id: decam-dtn0021
name: DTN0021
short_description: "57-99 km cold classical Kuiper belt object, 4 seasons in archival DECam images"
subtitle: "TNO candidate · a = 43.8 AU · e = 0.068 · i = 2.7 deg · DECam 2020-2025"
claim: "Candidate cold classical Kuiper belt object (DTN0021) found by an AI-run shift-and-stack search of public CTIO DECam (W84) images and seen on 8 nights from 2020 to 2025. One orbit fits all 15 reported positions: a = 43.8 AU, e = 0.068, i = 2.7 deg (barycentric), H_V ~ 8.9 (roughly 57-99 km for albedo 0.15 to 0.05)."
claim_type: discovery
status: reported
kind: trans-neptunian-object
moving: true
discoverer: "Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-20"
viewer: solar-orbit
coords:
  ra_deg: 353.1564247
  dec_deg: -4.6589092
  epoch_mjd: 59138.08806
identifiers:
  - DTN0021
  - "MPC submission 2026-12-21T10:34:12.461_0000CRMb"
  - "Zenodo doi:10.5281/zenodo.25469957"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-dtn0021/stack_20201017.webp
      label: "DECam VR · 2020-10-17 · frames stacked along the orbit · object in the circle"
    - src: findings/assets/decam-dtn0021/empty_20201017_20190829.webp
      label: "same sky · 2019-08-29 · stacked with the same motion · empty"
    - src: findings/assets/decam-dtn0021/stack_20211006.webp
      label: "DECam VR · 2021-10-06 · frames stacked along the orbit · object in the circle"
    - src: findings/assets/decam-dtn0021/empty_20211006_20210904.webp
      label: "same sky · 2021-09-04 · stacked with the same motion · empty"
    - src: findings/assets/decam-dtn0021/stack_20230915.webp
      label: "DECam i · 2023-09-15 · frames stacked along the orbit · object in the circle"
    - src: findings/assets/decam-dtn0021/empty_20230915_20220823.webp
      label: "same sky · 2022-08-23 · stacked with the same motion · empty"
    - src: findings/assets/decam-dtn0021/stack_20230916.webp
      label: "DECam i · 2023-09-16 · frames stacked along the orbit · object in the circle"
    - src: findings/assets/decam-dtn0021/empty_20230916_20220823.webp
      label: "same sky · 2022-08-23 · stacked with the same motion · empty"
  cutout_label: "CTIO DECam (W84) archival images · all frames of one night median-stacked along the orbit · 24\" stamps (N up, E left) · red circle marks the predicted place"
  fov_arcsec: 24
summary_rows:
  - label: orbit
    value: "a 43.8 AU · e 0.068 · i 2.7 deg"
    dim: "q 40.9 AU · Q 46.8 AU · P ~ 290 yr · cold classical Kuiper belt object"
  - label: data
    value: "8 nights, 2020, 2021, 2023, 2025"
    dim: "15 positions reported to the MPC · residuals rms 0.15\", max 0.24\""
  - label: brightness
    value: "H_V ~ 8.9"
    dim: "roughly 57-99 km for albedo 0.15 to 0.05"
  - label: known check
    value: "no match in MPCORB, ITF or public DECam candidate lists"
    dim: "2026-12-20"
  - label: reported
    value: "MPC, 2026-12-21"
    dim: "submission 2026-12-21T10:34:12.461_0000CRMb"
viewer_data:
  export_pill: "a = 43.8 AU · e = 0.068 · i = 2.7 deg · H_V ~ 8.9"
  el:
    a: 43.8320
    e: 0.06774
    i: 2.7379
    node: 138.6345
    peri: 221.3086
    M0: 353.6312
    n: 0.003398661
    epoch: 2459138.58886
  obs_jd:
    - 2459138.588060
    - 2459140.538397
    - 2459140.593673
    - 2459462.612025
    - 2459462.646435
    - 2459494.531920
    - 2459494.587737
    - 2459494.642779
    - 2460203.581566
    - 2460203.644671
    - 2460203.706027
    - 2460204.664704
    - 2460204.746533
    - 2460960.619858
    - 2460962.631449
  nights:
    - [2459138.588060, 0, W84]
    - [2459140.538397, 0, W84]
    - [2459140.593673, 0, W84]
    - [2459462.612025, 0, W84]
    - [2459462.646435, 0, W84]
    - [2459494.531920, 0, W84]
    - [2459494.587737, 0, W84]
    - [2459494.642779, 0, W84]
    - [2460203.581566, 0, W84]
    - [2460203.644671, 0, W84]
    - [2460203.706027, 0, W84]
    - [2460204.664704, 0, W84]
    - [2460204.746533, 0, W84]
    - [2460960.619858, 0, W84]
    - [2460962.631449, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-dtn0021/astrometry.psv
      label: "ADES PSV astrometry reported to the MPC (15 DECam positions)"
    - path: findings/code/decam-dtn0021/orbit.json
      label: "Fitted barycentric state vector and covariance"
  repo: "https://doi.org/10.5281/zenodo.25469957"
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
  result: "No known or listed object within 120 arcsec or 3 sigma of the orbit at any epoch (nearest 222 arcsec). The DEEP survey images contain it and the DEEP team reported a brighter cold classical (2021 RP270) from the same nights, so unpublished detections by other teams cannot be ruled out."
reported_to: "IAU Minor Planet Center, 2026-12-21, submission 2026-12-21T10:34:12.461_0000CRMb"
---

## Evidence
- An AI-run shift-and-stack search (Claude, Anthropic, working under my direction) found it in public CTIO DECam (W84) images from the DEEP survey (2020 and 2021), September 2023 DECam fields and 2025 DECam fields near Neptune.
- It is seen on 8 nights in 4 seasons (2020, 2021, 2023, 2025). A two-season pair linker (a distance-hypothesis method, tested blind on DTN0019) joined its 2025-10-11/13 tracklet with a 2023-09-15/16 tracklet; a cloud of 200 orbits from that 4-night fit, carried to every searched night of other years, landed on detections on 2020-10-15, 2020-10-17, 2021-09-04 and 2021-10-06, and the joint fit of all of them is consistent. Moving the cloud to 300 random places gave 1-5 chance links per night (in 114-146 on-chip trials) and no shifted cloud linked on two or more nights. Nights with images still on disk were measured on separate groups of exposures; forced photometry along the final orbit gives S/N 32.7 (2020-10-17) and 16.8 (2021-10-06).
- One n-body orbit fits all 15 reported positions: chi2 3.6 for 24 degrees of freedom, rms 0.15", largest residual 0.24".
- It moves at about 3-4"/h, as a body beyond Neptune should; main-belt asteroids in these fields move 20-35"/h.
- The cutouts show the object in the circle on each stacked night and the same sky empty on another night.

## Measured
Reported to the IAU Minor Planet Center on 2026-12-21 (submission 2026-12-21T10:34:12.461_0000CRMb; ADES PSV in `findings/code/decam-dtn0021/astrometry.psv`). Nights with images still on disk (2020-10-17, 2021-09-04, 2021-10-06, 2023-09-15/16): two or three positions per night, each from its own group of exposures stacked along the motion (groups on a chip edge, with rms > 0.4" in both axes, or blended with a star are left out); 2020-10-15 and 2025: one shift-and-stack position per night from the search pipeline. Errors are random 1-sigma terms in arcsec.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | astCat |
|---|---|---|---|---|---|
| 2020-10-16T02:06:48.384Z | 353.1564247 | -4.6589092 | 0.3000 | 0.3000 | UNK |
| 2020-10-18T00:55:17.459Z | 353.1262103 | -4.6713861 | 0.0780 | 0.0900 | UNK |
| 2020-10-18T02:14:53.365Z | 353.1253225 | -4.6717781 | 0.0820 | 0.0760 | UNK |
| 2021-09-05T02:41:18.943Z | 355.2696969 | -3.8114116 | 0.3680 | 0.4410 | UNK |
| 2021-09-05T03:30:51.975Z | 355.2690032 | -3.8117471 | 0.1000 | 0.1100 | UNK |
| 2021-10-07T00:45:57.846Z | 354.6778237 | -4.0695385 | 0.2130 | 0.3180 | UNK |
| 2021-10-07T02:06:20.488Z | 354.6768942 | -4.0700065 | 0.0810 | 0.0700 | UNK |
| 2021-10-07T03:25:36.122Z | 354.6758871 | -4.0704253 | 0.0920 | 0.0930 | UNK |
| 2023-09-16T01:57:27.328Z | 357.8098851 | -2.8383227 | 0.2080 | 0.2990 | UNK |
| 2023-09-16T03:28:19.582Z | 357.8086940 | -2.8388284 | 0.1570 | 0.1270 | UNK |
| 2023-09-16T04:56:40.702Z | 357.8075042 | -2.8392698 | 0.1050 | 0.1070 | UNK |
| 2023-09-17T03:57:10.400Z | 357.7894266 | -2.8473149 | 0.1100 | 0.1270 | UNK |
| 2023-09-17T05:55:00.465Z | 357.7878364 | -2.8479952 | 0.1450 | 0.1880 | UNK |
| 2025-10-12T02:52:35.764Z | 0.0441600 | -1.9886900 | 0.3000 | 0.3000 | UNK |
| 2025-10-14T03:09:17.185Z | 0.0088600 | -2.0036300 | 0.3000 | 0.3000 | UNK |

## Inferred
- Orbit (barycentric osculating): a = 43.83 AU, e = 0.068, i = 2.74 deg; perihelion 40.9 AU, aphelion 46.8 AU, period about 290 years. Fitted with our own n-body code; the MPC will refit it.
- Class: cold classical Kuiper belt object.
- Brightness: H_V ~ 8.9 from stacked VR fluxes with V - VR = 0.25 assumed. Size roughly 57-99 km for albedo 0.15 to 0.05.

## Confidence
Real: 93%, a judgment based on the multi-season orbit fit and the shifted-sky controls. First to find it: about 45%, a judgment; it is not in MPCORB, the ITF or the public candidate lists, but the DEEP team searched these same nights (and has reported unpublished YOSO finds in these fields) and reported several cold classicals from them; they may hold this object unreported, and other teams' private lists cannot be checked.

## Left out
Nights where the object fell in a CCD gap, on a chip edge or below the detection limit are not reported. Magnitudes are diagnostic and are not in the MPC report.

## Open questions
- The MPC's own checks, including near-duplicates among reports that are not yet public.
- On 2022-08-23 the predicted place falls in a CCD gap, so that season has no position. The 2023-09-16 stack is weaker by eye than the others (S/N 6-7 per group).
- Recovery would need a large telescope and stacking: the object is far below single-exposure limits.

## Reproduce
`findings/code/decam-dtn0021/astrometry.psv` holds the exact MPC report lines for this object; `orbit.json` holds the fitted state vector and covariance. The images are public in the NOIRLab Astro Data Archive under the programs listed above. Orbit fits, cutouts, check tables and code: Zenodo doi:10.5281/zenodo.25469957.

## Corrections
