---
id: decam-nea-onenight-2020
name: DNEA one-night batch
batch_count: 14
short_description: "8 near-Earth asteroid candidates and 6 unidentified minor planets, each found in one night of archival DECam DEEP images"
subtitle: "8 NEA candidates (VR 22.7-24.4, 0.6-1.75 deg/day) · 6 unidentified asteroids (V 22.3-23.0) · DECam 2020-2021 · each found in one night"
claim: "An AI-run search of public CTIO DECam (W84) images from the DEEP survey found 14 moving objects that are in neither MPCORB nor the MPC Isolated Tracklet File (20 Dec 2026). Eight are near-Earth asteroid candidates found by shift-and-stack in images of one night (UTC 2020-10-20 and 2020-10-22; VR 22.7-24.4, 0.59-1.75 deg/day, 26-81 sigma, and seen again image by image in the calibrated single exposures; 94-100% (A1: 73%) of the closed orbits that fit the night have q < 1.3 au). Six are unidentified minor planets in single exposures (UTC 2020-10-16, 2020-10-20, 2021-09-05, 2021-09-09; mag 22.3-23.0). One of the eight, NEA-A2, has since been found on the next two nights as well and has its own page (decam-nea-a2). The others have one night each, so their orbits cannot be fixed."
claim_type: new discovery (candidates)
status: reported
kind: near-earth-asteroid
moving: true
uat:
  - Near-Earth objects
  - Asteroids
  - Astrometry
discoverer: "Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-20"
viewer: figure
identifiers:
  - "DNEA001, DNEA002, DNEA004, DNEA006, DNEA007, DNEA008, DNEA009, DNEA010 (NEA candidates A1, A2, A4, A6-A10)"
  - "DMBA003, DMBA004, DMBA005, DMBA006, DMBA009, DMBA010 (unidentified minor planets)"
  - "MPC submission 2026-12-20T15:07:39.389_0000CRDO"
  - "MPC submission 2026-12-20T15:07:40.820_0000CRDP"
  - "Zenodo doi:10.5281/zenodo.25455523"
images:
  figure: findings/assets/decam-nea-onenight-2020/figure.webp
  figure_caption: "Top row and first panel of the second row: the eight NEA candidates, each in the stack of its whole night along its own motion (difference images, 4x4 binned, 1.05\"/px, about 19\" across). The faster ones trail within each 120 s exposure. Rest of the second row: the six unidentified minor planets, each in one 120 s VR exposure (0.27\"/px, 10.8\" across; red circle marks the reported position)."
summary_rows:
  - label: NEA candidates
    value: "8 · VR 22.7-24.4 · 0.59-1.75 deg/day"
    dim: "26-81 sigma per night · 94-100% (A1: 73%) of the closed orbits that fit are NEAs · brighter at the right moment in 91-100% of single exposures (empty sky: about 50%) · real ~99%"
  - label: unidentified
    value: "6 · mag 22.3-23.0 · 0.09-0.25 deg/day"
    dim: "single 120 s exposures, 6-16 detections each · main-belt-like digest2 classes · real ~99%"
  - label: nights (UTC)
    value: "2020-10-16, 2020-10-20, 2020-10-22, 2021-09-05, 2021-09-09"
    dim: "DEEP program 2019A-0337, VR, 120 s"
  - label: known check
    value: "no match in MPCORB or the ITF"
    dim: "2026-12-20 · 4 further tracklets withheld (3 already in the ITF, 1 artefact)"
  - label: reported
    value: "MPC, 2026-12-20, 70 positions"
    dim: "2026-12-20T15:07:39.389_0000CRDO (NEA) · 2026-12-20T15:07:40.820_0000CRDP (other)"
reproduce:
  command: null
  files:
    - path: findings/code/decam-nea-onenight-2020/astrometry_nea.psv
      label: "ADES PSV as reported to the MPC: 8 NEA candidates, 40 positions"
    - path: findings/code/decam-nea-onenight-2020/astrometry_unidentified.psv
      label: "ADES PSV as reported to the MPC: 6 unidentified minor planets, 30 positions"
  repo: "https://doi.org/10.5281/zenodo.25455523"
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
  date: "2026-12-20"
  sources:
    - "MPC orbit file (MPCORB, full), 20 Dec 2026, propagated with n-body to each night"
    - "MPC Isolated Tracklet File (ITF), all stations, 20 Dec 2026"
  result: "No known object or ITF tracklet matches any reported object. Known objects 16-60 arcsec from four NEA candidates move at 0.12-0.16 deg/day, against 0.6-1.75 deg/day; the ITF tracklet crossing A1's path moves at 0.09 deg/day. Three further single-exposure tracklets matched W84 tracklets in the ITF to 0.0-0.4 arcsec and were not reported."
reported_to: "IAU Minor Planet Center, 2026-12-20: submissions 2026-12-20T15:07:39.389_0000CRDO (NEA candidates) and 2026-12-20T15:07:40.820_0000CRDP (unidentified minor planets)"
---

## Evidence
- **NEA candidates.** A shift-and-stack search of whole DEEP nights found them: difference images, 4x4 binned, rates up to 4 deg/day. Each was then refined along its own motion. Every one is seen in each of its 9-12 blocks of 7-9 exposures over 3.3-4.0 hours.
- **Control tests.** Forced photometry along the true path gives 26-81 sigma. The controls give much less:
  - 30 time-shuffled paths: at most 4.1 sigma;
  - the reversed path: at most 1.8 sigma;
  - fixed sky points: at most 2.0 sigma;
  - detector-fixed points: at most 2.6 sigma.
- **Unidentified minor planets.** Clean point sources in every reported exposure (stamps in the Zenodo package), linked within one night with residuals below 0.1".
- **Image by image (added 2026-12-23).** In the calibrated single exposures (no difference images, no stacking), the place where a candidate should be is compared with the same place at other moments of the night. All eight are brighter at the right moment in 91-100% of the exposures. On 51 or more empty tracks of the same shape per candidate the share is typically 50%, at most 69%.

| trkSub | name | night (UTC) | mag | rate (deg/day) | PA (deg) | S/N | NEA share of orbits | real (estimate) |
|---|---|---|---|---|---|---|---|---|
| DNEA001 | A1 | 2020-10-20 | 24.4 | 0.73 | 322 | 29 | 73% | 99% |
| DNEA002 | A2 | 2020-10-20 | 22.7 | 1.42 | 303 | 81 | 100% | 99% |
| DNEA004 | A4 | 2020-10-20 | 23.6 | 1.04 | 325 | 44 | 94% | 99% |
| DNEA006 | A6 | 2020-10-20 | 23.2 | 1.16 | 306 | 47 | 100% | 99% |
| DNEA007 | A7 | 2020-10-20 | 24.1 | 1.16 | 58 | 29 | 100% | 99% |
| DNEA008 | A8 | 2020-10-22 | 23.8 | 0.59 | 325 | 46 | 100% | 99% |
| DNEA009 | A9 | 2020-10-22 | 23.9 | 1.75 | 152 | 27 | 100% | 99% |
| DNEA010 | A10 | 2020-10-22 | 23.1 | 1.75 | 14 | 52 | 100% | 99% |
| DMBA003 | | 2020-10-16 | 23.0 | 0.14 | 263 | 35 | | 99% |
| DMBA004 | | 2020-10-16 | 23.0 | 0.17 | 213 | 37 | | 99% |
| DMBA005 | | 2020-10-16 | 23.0 | 0.14 | 256 | 37 | | 99% |
| DMBA006 | | 2020-10-20 | 22.8 | 0.09 | 251 | 34 | | 99% |
| DMBA009 | | 2021-09-05 | 22.3 | 0.25 | 223 | 52 | | 99% |
| DMBA010 | | 2021-09-09 | 22.3 | 0.25 | 246 | 48 | | 99% |

## Measured
Reported positions:
- NEA candidates: 5 block centroids each, notes K, rms 0.50-0.77".
- Unidentified minor planets: 5 single-exposure positions each, rms 0.25".

All times are mid-exposure UTC. The positions are in the two PSV files.

## Inferred
"NEA share of orbits" is the fraction with perihelion below 1.3 au among 1,400 or more closed orbits per candidate, drawn at random from those that fit the five reported positions and the distance measured below. A single night cannot fix the orbit, but the Earth's rotation carries the telescope along and bends a near object's path, which gives its distance. Fitted on 2026-12-23 straight to the single exposures, with sizes for albedo 0.25 to 0.05:

| name | single exposures | distance (AU, 2 sigma) | H (from VR) | size (m) |
|---|---|---|---|---|
| A1 | 88 of 89 | 0.24-1.07 | 21.8-25.8 | 18-254 |
| A2 | 99 of 99 | 0.18-0.32 | 23.5-24.9 | 28-118 |
| A4 | 87 of 88 | 0.21-0.57 | 22.9-25.4 | 22-158 |
| A6 | 75 of 75 | 0.066-0.097 | 26.8-27.6 | 8-26 |
| A7 | 96 of 97 | 0.12-0.21 | 25.9-27.2 | 10-39 |
| A8 | 98 of 98 | 0.13-0.21 | 25.5-26.6 | 13-47 |
| A9 | 79 of 87 | 0.051-0.069 | 28.2-28.8 | 5-14 |
| A10 | 86 of 87 | 0.14-0.20 | 25.0-25.9 | 17-60 |

Two ranges made in this way have since been tested. The orbit of A2 from three nights puts it at 0.253 AU on its first night. NEA-B1 (decam-nea-b1) had a range of 0.108-0.131 AU from its first night, and its orbit from two nights gives 0.114 AU.

## Confidence
Real:
- NEA candidates about 99% each. This is a judgment from the controls and from the count of single exposures, two methods that share no detection code.
- A2 is no longer a one-night object. On 2026-12-23 it was found on the next two nights as well, in neighbouring fields of the same survey, and it has a page of its own (decam-nea-a2).
- Unidentified minor planets about 99%.

First to find: about 90%, a judgment. These objects are not in MPCORB or the ITF, but the DEEP team's private lists cannot be checked.

## Left out
Four further tracklets were not reported:
- three already in the ITF as W84 tracklets;
- one extended source, probably an artefact.

Magnitudes are not in the MPC reports.

## Open questions
- **Second night.** A2 is settled (see its own page). For A6 a trace on UTC 2020-10-19 fits (8.5 sigma in three exposures), and there is one more at the place it predicts on 2020-10-22. But the fields are too shallow to judge (only 11 and 9 of 40 planted copies passed the same test on 2020-10-21 and 22), so neither is claimed. For A4 nothing stands out in a neighbouring field of UTC 2020-10-21, which does not exclude it. For A1 neighbouring fields of UTC 2020-10-19 and 2020-10-21 cover the possible places, but they are too shallow: none of 42 planted copies was found on the first of these nights, and in two of the six exposures of the second something bright spoils the place, so it could not be judged. For A7, A8 and A10 no other archived DECam exposure within ten nights covers more than 2% of their possible places. A9 falls on up to six exposures of 2020-10-21, at about 2 sigma each, too faint to search. A further check: the companion two-night object NEA-A3 falls on a chip for 68% of its orbits on the adjacent DEEP night.

## Reproduce
The PSV files are the exact MPC reports. The images are public in the NOIRLab Astro Data Archive under program 2019A-0337. The stamps, checks (ranging, controls, frame screens, known-object checks) and code are in the Zenodo package (doi:10.5281/zenodo.25455523).

## Corrections
- 2026-12-23: Real raised from 65-90% to about 99% for the eight NEA candidates, after a second method found each of them image by image in the calibrated single exposures.
- 2026-12-23: A2 had been lowered to 65% because it was missing in neighbouring fields of the next two nights. That search had followed orbits at about 0.4 AU from Earth. With the distance measured again (0.18-0.32 AU) the object appears on both nights, and one orbit fits all three.
- 2026-12-23: The magnitudes of the NEA candidates were measured again with a trail-shaped fit in the single exposures. They were 23.2-24.6 and are now 22.7-24.4. All eight came out brighter, by up to 0.7 mag, because the first values missed part of the light of trailed objects.
- 2026-12-23: Distances and sizes of the NEA candidates were added. The page said that the sizes were unknown.
- 2026-12-23: The share of near-Earth orbits was worked out again with the measured distances. It was 93-100% and is now 94-100% (A1: 73%).
- 2026-12-23: The 40 reported positions of the NEA candidates were measured again and agree within their stated errors. For A2 a file with a second night was sent to the MPC the same day; the reports of the others are unchanged.
