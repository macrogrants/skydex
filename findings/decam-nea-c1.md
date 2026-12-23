---
id: decam-nea-c1
name: NEA-C1
short_description: "6-16 m near-Earth asteroid candidate (Aten type), 2 nights in archival DECam images from October 2021"
subtitle: "NEA candidate · a = 0.93 AU · e = 0.48 · q = 0.49 AU · i = 11.2 deg · DECam 2021"
claim: "Candidate near-Earth asteroid (NEA-C1, trkSub DNEA012) found by an AI-run shift-and-stack search of public CTIO DECam (W84) images from the DEEP survey and seen on two consecutive nights (UTC 2021-10-06 and 2021-10-07). One orbit fits both nights: a = 0.932 AU, e = 0.476, q = 0.488 AU, i = 11.2 deg (heliocentric), an Aten-type orbit. It passed 0.034 AU from Earth (13 lunar distances) on 2021-09-26. H_V ~ 28.0 (roughly 6-16 m for albedo 0.25 to 0.05)."
claim_type: discovery
status: reported
kind: near-earth-asteroid
moving: true
uat:
  - Near-Earth objects
  - Aten group
  - Astrometry
discoverer: "Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-22"
viewer: solar-orbit
coords:
  ra_deg: 355.9128314
  dec_deg: -4.7543358
  epoch_mjd: 59493.00920
identifiers:
  - NEA-C1
  - DNEA012
  - "MPC submission 2026-12-22T06:18:54.799_0000CRTS"
  - "Zenodo doi:10.5281/zenodo.25561346"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-nea-c1/stack_20211006.webp
      label: "DECam VR · 2021-10-06 UTC · 10 blocks of 8-9 frames, each stacked along the motion · object at the centre of every stamp"
    - src: findings/assets/decam-nea-c1/stack_20211007.webp
      label: "DECam VR · 2021-10-07 UTC · 10 blocks of 8-9 frames, each stacked along the motion · object at the centre of every stamp"
  cutout_label: "CTIO DECam (W84) archival images · difference frames, 4x4 binned (1.05\"/px), averaged along the motion within each block"
summary_rows:
  - label: orbit
    value: "a 0.932 AU · e 0.476 · i 11.2 deg"
    dim: "q 0.488 AU · Q 1.375 AU · P ~ 0.90 yr · Aten type · Earth MOID ~ 0.031 AU"
  - label: data
    value: "2 nights, 2021-10-06 and 2021-10-07 UTC (Chilean nights of 5 and 6 Oct)"
    dim: "169 single exposures · 10 positions"
  - label: brightness
    value: "H_V ~ 28.0 +- 0.2"
    dim: "roughly 6-16 m for albedo 0.25 to 0.05 · 0.089 and 0.097 AU from Earth on the two nights"
  - label: known check
    value: "no match in MPCORB or the ITF"
    dim: "2026-12-23"
  - label: reported
    value: "MPC, 2026-12-22, as a new NEO candidate"
    dim: "submission 2026-12-22T06:18:54.799_0000CRTS"
viewer_data:
  export_pill: "a = 0.932 AU · e = 0.476 · i = 11.2 deg · H_V ~ 28.0"
  el:
    a: 0.93189
    e: 0.47588
    i: 11.2120
    node: 12.3398
    peri: 224.1427
    M0: 85.0160
    n: 1.095610
    epoch: 2459494.08290
  obs_jd:
    - 2459493.509202
    - 2459493.536706
    - 2459493.581409
    - 2459493.622651
    - 2459493.650310
    - 2459494.511278
    - 2459494.554236
    - 2459494.581744
    - 2459494.622923
    - 2459494.650528
  nights:
    - [2459493.509202, 0, W84]
    - [2459493.536706, 0, W84]
    - [2459493.581409, 0, W84]
    - [2459493.622651, 0, W84]
    - [2459493.650310, 0, W84]
    - [2459494.511278, 0, W84]
    - [2459494.554236, 0, W84]
    - [2459494.581744, 0, W84]
    - [2459494.622923, 0, W84]
    - [2459494.650528, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-nea-c1/astrometry_20261223.psv
      label: "ADES PSV: the ten positions measured again on 23 Dec 2026 with a trail template"
    - path: findings/code/decam-nea-c1/astrometry.psv
      label: "ADES PSV as reported to the MPC on 22 Dec 2026 (10 DECam positions, 2 nights)"
    - path: findings/code/decam-nea-c1/orbit.json
      label: "Fitted heliocentric state vector and covariance (23 Dec 2026)"
    - path: findings/code/decam-nea-c1/recheck_20261223.json
      label: "Signal in every single exposure, empty tracks, planted trails and the one-orbit fit"
    - path: findings/code/decam-nea-c1/trackcheck.py
      label: "The count of the object in the calibrated single exposures"
    - path: findings/code/decam-nea-c1/twonights.py
      label: "One orbit fitted straight to the single exposures of both nights"
    - path: findings/code/decam-nea-c1/positions.py
      label: "Positions measured with a trail template"
  repo: "https://doi.org/10.5281/zenodo.25561346"
  data_inputs: "DECam InstCal images from the NOIRLab Astro Data Archive, program 2019A-0337 (DEEP)"
credit:
  observed_by: "CTIO 4-m Blanco DECam: DEEP program 2019A-0337 (PI D. Trilling)"
  measured_by: "Danielius Stasiulis with Claude (Anthropic)"
  found_by: "Danielius Stasiulis with Claude (Anthropic)"
data:
  survey: "CTIO 4-m Blanco DECam (W84)"
  release: "DECam InstCal via the NOIRLab Astro Data Archive"
  usage_rules: "Public archival data"
known_check:
  date: "2026-12-23"
  sources:
    - "MPC orbit file (MPCORB, full, 1.6 million orbits), 23 Dec 2026, propagated with n-body to every reported time"
    - "MPCORB orbit similarity (D_SH)"
    - "MPC Isolated Tracklet File (ITF) of 23 Dec 2026, all stations"
  result: "No known object lies within 80 arcsec of any position. The nearest, 81-319 arcsec away, move at 3-31 arcsec/h in directions 45-80 deg off, while NEA-C1 moves at 342 and 287 arcsec/h. The six catalogued orbits most like it (D_SH 0.094-0.12) were 77-173 deg away on the sky. No ITF tracklet matches (0 of 95,735 tested, and 0 in 12 shifted copies)."
reported_to: "IAU Minor Planet Center, 2026-12-22, submission 2026-12-22T06:18:54.799_0000CRTS (new NEO candidate); corrected positions followed on 2026-12-23 in ticket MPCHLP-7646"
---

## Evidence
- An AI-run shift-and-stack search (Claude, Anthropic, working under my direction) of a whole DEEP night found it at 26.7 sigma. Forced photometry along its path gives 30.2 sigma, against at most 3.4 on 30 time-shuffled paths, 0.4 on the reversed path and 2.9 on fixed sky or detector points. On the next night it stands at 22.0 sigma (time-shuffled paths at most 2.2).
- A stricter control on 2026-12-23: the second night was stacked along every orbit allowed by the first, with the weight of any single exposure capped. The object gives 17.7; 40 copies of the track set shifted on the sky, with the object itself masked, give at most 6.7.
- Image by image, in the calibrated single exposures (no difference images, no stacking), the object's place is brighter at the right moment than at other times in 79 of 83 exposures on the first night and in 85 of 86 on the second. On 153 and 191 empty tracks of the same shape the share is typically 49% and 50%, at most 64% and 68%.
- The source is a trail along its motion, as a moving object must leave in 120 s: 12.3 +- 0.4" and 9.2 +- 0.4" long, against 11.4" and 9.6" expected, and within 1 deg of the direction of motion. Rates 2.28 and 1.91 deg/day.
- The link was tested once more without the second night's positions: every third calibrated exposure of that night was searched only along the orbits that the first night allows by itself. The object stands out at 11.5 sigma (13.3 expected); wrong speeds and other places in the searched patch give at most 6.1.
- One orbit fitted directly to the exposures of both nights does as well as two separate free paths (loss 9.9 in squared S/N, about 10 expected from noise alone). Each night split in halves still shows the object.
- Brightness agrees between the nights: H_V 28.2 and 28.0.

## Measured
Ten positions, five per night, measured again on 2026-12-23: the single exposures nearest to each time are lined up along the fitted orbit and compared with a trail-shaped template (`findings/code/decam-nea-c1/astrometry_20261223.psv`). Errors are 1 sigma, with 0.10" for the star positions included. The last column says how far the position moved from the report of 2026-12-22.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | exposures | moved (") |
|---|---|---|---|---|---|---|
| 2021-10-06T00:13:15.016Z | 355.9128314 | -4.7543358 | 0.29 | 0.23 | 12 | 3.1 |
| 2021-10-06T00:52:51.356Z | 355.8620092 | -4.7168269 | 0.45 | 0.34 | 11 | 2.0 |
| 2021-10-06T01:57:13.767Z | 355.7791291 | -4.6562252 | 0.26 | 0.20 | 25 | 1.4 |
| 2021-10-06T02:56:37.038Z | 355.7027353 | -4.6006721 | 0.21 | 0.17 | 21 | 0.3 |
| 2021-10-06T03:36:26.823Z | 355.6516522 | -4.5635478 | 0.33 | 0.26 | 13 | 0.1 |
| 2021-10-07T00:16:14.415Z | 354.3272518 | -3.4925636 | 0.43 | 0.33 | 17 | 1.0 |
| 2021-10-07T01:18:05.949Z | 354.2609437 | -3.4432573 | 0.35 | 0.28 | 13 | 0.1 |
| 2021-10-07T01:57:42.719Z | 354.2185627 | -3.4119613 | 0.26 | 0.21 | 20 | 0.3 |
| 2021-10-07T02:57:00.511Z | 354.1549165 | -3.3652017 | 0.41 | 0.32 | 19 | 0.1 |
| 2021-10-07T03:36:45.626Z | 354.1125753 | -3.3340250 | 0.47 | 0.36 | 14 | 0.5 |

The report sent to the MPC on 2026-12-22 (`astrometry.psv`) has the same ten times. Its first three positions lie 3.1", 2.0" and 1.4" ahead of these along the motion, far more than their stated errors, because the window that measured them was shorter than the 11" trail. The other seven moved by 0.1" to 1.0". For orbit work use the ten positions above. On 2026-12-23 the MPC was asked in helpdesk ticket MPCHLP-7646 to use them (`astrometry_20261223.psv`) in place of the first report.

## Inferred
- Orbit (heliocentric osculating, epoch 2021-10-06.58 TT): a = 0.9319 +- 0.0008 AU, e = 0.476 +- 0.002, i = 11.21 +- 0.05 deg; perihelion 0.488 AU, aphelion 1.375 AU, period about 0.90 years. Aten type: an orbit a little smaller than Earth's that crosses it. Earth MOID about 0.031 AU (12 lunar distances). Fitted with our own n-body code straight to the single exposures of both nights (1.1-day arc).
- Closest approach: 0.0339 +- 0.0001 AU (13.2 lunar distances) on 2021-09-26, nine days before the first of these images.
- Size: H_V ~ 28.0 +- 0.2, roughly 6-16 m for albedo 0.25 to 0.05.

## Confidence
Real: 99%, a judgment based on the count of single exposures on both nights, the one-orbit fit, split halves and the shifted-sky control. First to find it: about 95%, a judgment; it is not in MPCORB or the ITF, but other teams' private lists cannot be checked.

## Left out
- Magnitudes are diagnostic and are not in the MPC report.
- On 2026-12-22 two tests of the link between the nights gave no clear answer: the second night's motion was not predicted closely enough by the first, and planted pairs were not linked often enough. Both used positions and stacks measured with a window shorter than the trail. The tests above, made on 2026-12-23, use neither.
- The search is not complete at this brightness: of 20 planted copies, 15 were found on the first night and 8 on the second.
- No third night exists in the archive: of about 11,800 public DECam exposures taken between 2021-08-25 and 2021-10-25, only 12 narrow-band exposures of 2021-10-09 and 2021-10-10 cover its place, and they are too shallow (expected S/N 2.4 and 3.0 together).

## Open questions
- Whether the MPC will designate an object with a 1.1-day arc.
- When it can be seen again. The fitted orbit brings it back near Earth around 26-29 Sep 2030: the best orbit passes at 0.046 AU, and the 2 sigma range runs from 0.03 to more than 0.12 AU. It would be V 22.4 or fainter. A sighting then would fix the orbit.

## Reproduce
`astrometry_20261223.psv` holds the best positions, `astrometry.psv` is the exact MPC report of 2026-12-22, `orbit.json` holds the fitted state vector and covariance, and `recheck_20261223.json` the checks on single exposures. The three scripts made those checks and positions. The images are public in the NOIRLab Astro Data Archive under program 2019A-0337. Stacks, check tables and code are in the Zenodo package (doi:10.5281/zenodo.25561346).

## Corrections
