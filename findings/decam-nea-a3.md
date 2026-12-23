---
id: decam-nea-a3
name: NEA-A3
short_description: "15-35 m near-Earth asteroid candidate (Apollo type), 2 nights in archival DECam images from October 2020"
subtitle: "NEA candidate · a = 1.22 AU · e = 0.35 · q = 0.79 AU · i = 24.3 deg · DECam 2020"
claim: "Candidate near-Earth asteroid (NEA-A3, trkSub DNEA003) found by an AI-run shift-and-stack search of public CTIO DECam (W84) images from the DEEP survey and seen on two consecutive nights (UTC 2020-10-20 and 2020-10-21). One orbit fits both nights: a = 1.22 AU, e = 0.35, q = 0.79 AU, i = 24.3 deg (heliocentric), an Apollo-type orbit with Earth MOID below about 0.01 AU. H_V ~ 26.1 (roughly 15-35 m for albedo 0.25 to 0.05)."
claim_type: discovery
status: reported
kind: near-earth-asteroid
moving: true
uat:
  - Near-Earth objects
  - Apollo group
  - Astrometry
discoverer: "Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-19"
viewer: solar-orbit
coords:
  ra_deg: 354.0805458
  dec_deg: -5.5879659
  epoch_mjd: 59142.01071
identifiers:
  - NEA-A3
  - DNEA003
  - "MPC submission 2026-12-20T14:04:39.070_0000CRDG"
  - "Zenodo doi:10.5281/zenodo.25453924"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-nea-a3/stack_20201020.webp
      label: "DECam VR · 2020-10-20 UTC · 85 frames stacked along the orbit · object (a short trail) in the circle"
    - src: findings/assets/decam-nea-a3/stack_20201021.webp
      label: "DECam VR · 2020-10-21 UTC · 69 frames stacked along the orbit · object (a short trail) in the circle"
  cutout_label: "CTIO DECam (W84) archival images · difference frames of one night, 4x4 binned, averaged along the fitted orbit · 33\" stamps (1.05\"/px) · red circle marks the predicted place"
  fov_arcsec: 33
summary_rows:
  - label: orbit
    value: "a 1.22 AU · e 0.35 · i 24.3 deg"
    dim: "q 0.79 AU · Q 1.64 AU · P ~ 1.34 yr · Apollo type · Earth MOID < ~0.01 AU"
  - label: data
    value: "2 nights, 2020-10-20 and 2020-10-21 UTC (Chilean nights of 19 and 20 Oct)"
    dim: "10 positions reported to the MPC · rms about the orbit 0.51\" (RA), 1.29\" (Dec)"
  - label: brightness
    value: "H_V ~ 26.1"
    dim: "roughly 15-35 m for albedo 0.25 to 0.05 · VR ~ 24 at 0.18 AU from Earth"
  - label: known check
    value: "no match in MPCORB or the ITF"
    dim: "2026-12-23"
  - label: reported
    value: "MPC, 2026-12-20, as a new NEO candidate"
    dim: "submission 2026-12-20T14:04:39.070_0000CRDG"
viewer_data:
  export_pill: "a = 1.22 AU · e = 0.35 · i = 24.3 deg · H_V ~ 26.1"
  el:
    a: 1.21613
    e: 0.34815
    i: 24.2656
    node: 22.8249
    peri: 258.3247
    M0: 60.7243
    n: 0.734910
    epoch: 2459143.08231
  obs_jd:
    - 2459142.510711
    - 2459142.546805
    - 2459142.588199
    - 2459142.638206
    - 2459142.665676
    - 2459143.510821
    - 2459143.539112
    - 2459143.566622
    - 2459143.609595
    - 2459143.639313
  nights:
    - [2459142.510711, 0, W84]
    - [2459142.546805, 0, W84]
    - [2459142.588199, 0, W84]
    - [2459142.638206, 0, W84]
    - [2459142.665676, 0, W84]
    - [2459143.510821, 0, W84]
    - [2459143.539112, 0, W84]
    - [2459143.566622, 0, W84]
    - [2459143.609595, 0, W84]
    - [2459143.639313, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-nea-a3/astrometry.psv
      label: "ADES PSV astrometry as reported to the MPC (10 DECam positions, 2 nights)"
    - path: findings/code/decam-nea-a3/orbit.json
      label: "Fitted heliocentric state vector and covariance (orbit of 23 Dec 2026)"
    - path: findings/code/decam-nea-a3/recheck_20261223.json
      label: "Re-check of 23 Dec 2026: signal in every single exposure, empty tracks, planted trails and the one-orbit fit"
  repo: "https://doi.org/10.5281/zenodo.25453924"
  data_inputs: "DECam InstCal images from the NOIRLab Astro Data Archive: program 2019A-0337 (DEEP); program 2020B-0040 frames for the third-night search"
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
    - "MPC Isolated Tracklet File (ITF) of 23 Dec 2026, all stations, 2020-08-06 to 2021-01-03"
  result: "No known object within 60 arcsec of any reported position (nearest 64-257 arcsec, a different slow object each time); closest MPCORB orbits D_SH 0.09-0.13 with those objects 80-170 deg away; no ITF tracklet matches position and motion. The DEEP survey images contain it, so unpublished detections by other teams cannot be ruled out."
reported_to: "IAU Minor Planet Center, 2026-12-20, submission 2026-12-20T14:04:39.070_0000CRDG (new NEO candidate)"
---

## Evidence
- An AI-run shift-and-stack search (Claude, Anthropic, working under my direction) of one DEEP night (59 DECam chips, rates up to 4 deg/day) found it at 28.6 sigma in 85 exposures; on the next night it was recovered by stacking along every orbit allowed by the first night (83,307 orbits): score 13.5. A stricter control on 2026-12-23 repeated that search, with the weight of any single exposure capped, on 40 copies of the track set shifted on the sky (the object itself masked): at most 7.0 there, against 15.8 for the object.
- Each night split in halves still shows it at the predicted place (16.9 and 20.6 sigma; 17.6 and 15.0 sigma), with the same brightness to 0.1 mag.
- Brightness and distance agree between nights: H_V 26.09 and 26.15 at phase angle ~30 deg (26.0 and 26.1 from the single exposures alone, without stacking); the within-night parallax distance (0.10-0.18 AU on the first night and 0.10-0.22 AU on the second, each alone, 2 sigma) agrees with the orbit (0.17-0.18 AU).
- The stacked source is a short trail along the predicted motion (within 11 deg; 10-11" per 120 s exposure). Rates 2.26 and 2.07 deg/day.
- Image by image, in the calibrated single exposures (no difference images, no stacking), the object's place is brighter at the right moment than at other times in 86 of 89 exposures on the first night and in 70 of 71 on the second. On 198 and 143 empty tracks of the same shape the share is typically 49%, at most 63% and 66%.
- One orbit fitted directly to the exposures of both nights does as well as two separate free paths (loss 10.8 in squared S/N, about 10 expected from noise alone). The 10 reported positions scatter about it with rms 0.51" (RA) and 1.29" (Dec).

## Measured
Positions reported to the MPC (ADES PSV in `findings/code/decam-nea-a3/astrometry.psv`). Five positions per night, each the centroid of a block of 8-9 exposures stacked along the motion. Errors are random 1-sigma terms in arcsec.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | astCat |
|---|---|---|---|---|---|
| 2020-10-20T00:15:25.448Z | 354.0805458 | -5.5879659 | 0.7000 | 0.7000 | UNK |
| 2020-10-20T01:07:23.981Z | 354.0580829 | -5.5094797 | 0.7000 | 0.7000 | UNK |
| 2020-10-20T02:07:00.364Z | 354.0322261 | -5.4192891 | 0.7000 | 0.7000 | UNK |
| 2020-10-20T03:19:00.995Z | 354.0009859 | -5.3104916 | 0.7000 | 0.7000 | UNK |
| 2020-10-20T03:58:34.400Z | 353.9838687 | -5.2505598 | 0.7000 | 0.7000 | UNK |
| 2020-10-21T00:15:34.972Z | 353.5580321 | -3.4820709 | 0.9500 | 0.9500 | UNK |
| 2020-10-21T00:56:19.258Z | 353.5422279 | -3.4255813 | 0.9500 | 0.9500 | UNK |
| 2020-10-21T01:35:56.150Z | 353.5271494 | -3.3708222 | 0.9500 | 0.9500 | UNK |
| 2020-10-21T02:37:48.976Z | 353.5032402 | -3.2846350 | 0.9500 | 0.9500 | UNK |
| 2020-10-21T03:20:36.638Z | 353.4863433 | -3.2246858 | 0.9500 | 0.9500 | UNK |

## Inferred
- Orbit (heliocentric osculating, epoch 2020-10-20.58 TT): a = 1.216 +- 0.004 AU, e = 0.348 +- 0.004, i = 24.27 +- 0.1 deg; perihelion 0.79 AU, aphelion 1.64 AU, period about 1.34 years. Apollo type; Earth MOID below about 0.01 AU (the arc is too short for a better value). Fitted with our own n-body code straight to the single exposures of both nights (1.1-day arc).
- Brightness: H_V ~ 26.1 from stacked VR fluxes; size roughly 15-35 m for albedo 0.25 to 0.05. It passed 0.116 +- 0.001 AU from Earth (45 lunar distances) on 2020-10-07.

## Confidence
Real: 99%, a judgment based on the count of single exposures on both nights, the two-night orbit fit, split halves, shifted-sky controls and the agreement of brightness and distance between nights. First to find it: about 90%, a judgment; it is not in MPCORB or the ITF, but other teams' private lists cannot be checked.

## Left out
Magnitudes are diagnostic and are not in the MPC report. A third night was searched for and not found: 13 DECam i/Y frames on 2020-10-11 cover about 40% of the possible positions, but at 4.2 deg/day the object would have been a 31" trail at S/N ~3 per frame (a planted fake of the same brightness was not recovered either); ESO, Gemini, Las Cumbres, SOAR and CFHT frames from late September to mid-November 2020 miss its path; 49 public ZTF exposures cover it but it was 3-6 mag below their limits.

## Open questions
- Whether the MPC will designate an object with a 1.1-day arc.
- Later returns (2021-2026) are too faint for surveys (at most ~5% of possible orbits brighter than V 24 at elongation above 60 deg, October 2024 only), so recovery is unlikely.

## Reproduce
`findings/code/decam-nea-a3/astrometry.psv` is the exact MPC report for this object; `orbit.json` holds the fitted state vector and covariance. The images are public in the NOIRLab Astro Data Archive under program 2019A-0337. Stacks, check tables and code are in the Zenodo package (doi:10.5281/zenodo.25453924).

## Corrections
- 2026-12-23: The second night (2020-10-21 UTC) was tested again with two methods that share no detection code: the orbit-guided stack against 40 shifted copies of the sky, and a count of the object in every calibrated single exposure. Both confirm it. The first form of the stack control, without a mask on the object, did not pass, because 13 of the 40 copies found the object itself.
- 2026-12-23: The orbit was fitted again, straight to the single exposures of both nights: a 1.220 to 1.216 AU, e 0.356 to 0.348, i 24.7 to 24.27 deg, all within 1.5 of the earlier errors. The MOID is now given as an upper limit.
- 2026-12-23: The reported positions are unchanged. They scatter about the new orbit by 0.51" (RA) and 1.29" (Dec); the first position of each night is the worst (2.2" and 2.7" off in Dec, about 3 times its stated error), because a centroid in a small window follows a 10" trail poorly along its length.
