---
id: decam-dtn0009
name: DTN0009
short_description: "45-78 km cold classical Kuiper belt object, 3 seasons in archival DECam images"
subtitle: "TNO candidate · a = 43.7 AU · e = 0.067 · i = 4.4 deg · DECam 2019-2022"
claim: "Candidate cold classical Kuiper belt object (DTN0009) found by an AI-run shift-and-stack search of public CTIO DECam (W84) images and seen on 4 nights from 2019 to 2022. One orbit fits all 11 reported positions: a = 43.7 AU, e = 0.067, i = 4.4 deg (barycentric), H_V ~ 9.4 (roughly 45-78 km for albedo 0.15 to 0.05)."
claim_type: discovery
status: reported
kind: trans-neptunian-object
moving: true
discoverer: "Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-16"
viewer: solar-orbit
coords:
  ra_deg: 349.7125989
  dec_deg: -6.0306590
  epoch_mjd: 58727.10750
identifiers:
  - DTN0009
  - "MPC submission 2026-12-16T19:02:56.577_0000CQ8a"
  - "Zenodo doi:10.5281/zenodo.25419876"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-dtn0009/stack_20190831.webp
      label: "DECam · night of 2019-08-31 · frames stacked along the orbit · object in the circle"
    - src: findings/assets/decam-dtn0009/empty_20190831_20190901.webp
      label: "same sky · night of 2019-09-01 · stacked with the same motion · empty"
    - src: findings/assets/decam-dtn0009/stack_20190901.webp
      label: "DECam · night of 2019-09-01 · frames stacked along the orbit · object in the circle"
    - src: findings/assets/decam-dtn0009/empty_20190901_20190831.webp
      label: "same sky · night of 2019-08-31 · stacked with the same motion · empty"
    - src: findings/assets/decam-dtn0009/stack_20220827.webp
      label: "DECam · night of 2022-08-27 · frames stacked along the orbit · object in the circle"
  cutout_label: "CTIO DECam (W84) archival images · all frames of one night median-stacked along the orbit · 24\" stamps (N up, E left) · red circle marks the predicted place"
  fov_arcsec: 24
summary_rows:
  - label: orbit
    value: "a 43.7 AU · e 0.067 · i 4.4 deg"
    dim: "q 40.8 AU · Q 46.6 AU · P ~ 289 yr · cold classical Kuiper belt object"
  - label: data
    value: "4 nights, 2019, 2021, 2022"
    dim: "11 positions reported to the MPC · residuals rms 0.08\", max 0.12\""
  - label: brightness
    value: "H_V ~ 9.4"
    dim: "roughly 45-78 km for albedo 0.15 to 0.05"
  - label: known check
    value: "no match in MPCORB, ITF or public candidate lists"
    dim: "2026-12-19"
  - label: reported
    value: "MPC, 2026-12-16, held until the MPC verifies the submitter of archival data"
    dim: "submission 2026-12-16T19:02:56.577_0000CQ8a"
viewer_data:
  export_pill: "a = 43.7 AU · e = 0.067 · i = 4.4 deg · H_V ~ 9.4"
  el:
    a: 43.7056
    e: 0.06653
    i: 4.3805
    node: 148.7850
    peri: 140.2112
    M0: 52.6402
    n: 0.003413414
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
    - 2459819.715550
    - 2459819.749998
    - 2459819.784479
  nights:
    - [2458727.607502, 0, W84]
    - [2458727.715707, 0, W84]
    - [2458728.616228, 0, W84]
    - [2458728.724507, 0, W84]
    - [2458728.830808, 0, W84]
    - [2459467.600647, 0, W84]
    - [2459467.638475, 0, W84]
    - [2459467.675463, 0, W84]
    - [2459819.715550, 0, W84]
    - [2459819.749998, 0, W84]
    - [2459819.784479, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-dtn0009/astrometry.psv
      label: "ADES PSV astrometry as reported to the MPC (11 DECam positions)"
    - path: findings/code/decam-dtn0009/orbit.json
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
  result: "No known or listed object within 120 arcsec or 3 sigma of the orbit at any epoch (nearest 1268 arcsec). The DEEP survey images contain it, so unpublished detections by other teams cannot be ruled out."
reported_to: "IAU Minor Planet Center, 2026-12-16, submission 2026-12-16T19:02:56.577_0000CQ8a, held until the MPC verifies the submitter of archival data"
---

## Evidence
- An AI-run shift-and-stack search (Claude, Anthropic, working under my direction) found it in public CTIO DECam (W84) images.
- It is seen on 4 nights in 3 seasons (2019, 2021, 2022), two or three positions per night from separate groups of exposures stacked along the motion.
- One n-body orbit fits all 11 reported positions with rms 0.08" (largest residual 0.12").
- It moves at about 2.5-3"/h, as a body beyond Neptune should; main-belt asteroids in these fields move 20-35"/h.
- The cutouts show the object in the circle on the stacked nights and the same sky empty on another night.

## Measured
Positions reported to the MPC (ADES PSV in `findings/code/decam-dtn0009/astrometry.psv`). Each is the mean of one group of exposures, measured in a stack along the motion. Errors are random 1-sigma terms in arcsec.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | astCat |
|---|---|---|---|---|---|
| 2019-09-01T02:34:48.183Z | 349.71259893 | -6.03065901 | 0.081 | 0.087 | UNK |
| 2019-09-01T05:10:37.055Z | 349.71061093 | -6.03158376 | 0.069 | 0.076 | UNK |
| 2019-09-02T02:47:22.082Z | 349.69432011 | -6.03883514 | 0.063 | 0.060 | UNK |
| 2019-09-02T05:23:17.366Z | 349.69231157 | -6.03973225 | 0.069 | 0.069 | UNK |
| 2019-09-02T07:56:21.835Z | 349.69032083 | -6.04055124 | 0.093 | 0.093 | UNK |
| 2021-09-10T02:24:55.899Z | 352.14995982 | -5.21073510 | 0.070 | 0.062 | UNK |
| 2021-09-10T03:19:24.246Z | 352.14925577 | -5.21104225 | 0.063 | 0.064 | UNK |
| 2021-09-10T04:12:39.991Z | 352.14854553 | -5.21134830 | 0.079 | 0.071 | UNK |
| 2022-08-28T05:10:23.520Z | 353.68282889 | -4.65347338 | 0.078 | 0.103 | UNK |
| 2022-08-28T05:59:59.830Z | 353.68219108 | -4.65373000 | 0.066 | 0.084 | UNK |
| 2022-08-28T06:49:39.005Z | 353.68158367 | -4.65402977 | 0.067 | 0.079 | UNK |

## Inferred
- Orbit (barycentric osculating): a = 43.71 +/- 0.34 AU, e = 0.067, i = 4.38 deg; perihelion 40.8 AU, aphelion 46.6 AU, period about 289 years. Fitted with our own n-body code; the MPC will refit it.
- Class: cold classical Kuiper belt object.
- Brightness: H_V ~ 9.4 from stacked VR fluxes with V - VR = 0.25 assumed, no phase correction. Size roughly 45-78 km for albedo 0.15 to 0.05.

## Confidence
Real: 99.9%, a judgment based on the multi-season orbit fit and the control tests. First to find it: about 70%, a judgment; the DEEP team has reported unpublished finds in these fields (11 YOSO objects), and other teams' private lists cannot be checked.

## Left out
Nights where the object fell in a CCD gap, on a chip edge or below the detection limit are not reported. Magnitudes are diagnostic and are not in the MPC report.

## Open questions
- The MPC's own checks, including near-duplicates among reports that are not yet public.
- Recovery would need a large telescope and stacking: the object is far below single-exposure limits.
- Rubin's 2025 NF563 lies in a similar plane and moves at a similar speed. It is very likely a different object (a judgment, about 90%), but an orbit link has not been ruled out completely.

## Reproduce
`findings/code/decam-dtn0009/astrometry.psv` holds the exact MPC report lines for this object; `orbit.json` holds the fitted state vector and covariance. The images are public in the NOIRLab Astro Data Archive under the programs listed above. Orbit fits, cutouts, check tables and code for all four objects: Zenodo doi:10.5281/zenodo.25419876.

## Corrections
