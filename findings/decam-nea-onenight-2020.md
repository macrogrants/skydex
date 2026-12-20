---
id: decam-nea-onenight-2020
name: DNEA one-night batch
batch_count: 14
short_description: "8 near-Earth asteroid candidates and 6 unidentified minor planets, each seen on one night in archival DECam DEEP images"
subtitle: "8 NEA candidates (V 23.2-24.6, 0.6-1.75 deg/day) · 6 unidentified asteroids (V 22.3-23.0) · DECam 2020-2021 · one night each"
claim: "An AI-run search of public CTIO DECam (W84) images from the DEEP survey found 14 moving objects that are in neither MPCORB nor the MPC Isolated Tracklet File (20 Dec 2026). Eight are near-Earth asteroid candidates seen only in shift-and-stack images of one night (UTC 2020-10-20 and 2020-10-22; mag 23.2-24.6, 0.59-1.75 deg/day, 26-81 sigma; 93-100% of bound one-night orbits have q < 1.3 au). Six are unidentified minor planets in single exposures (UTC 2020-10-16, 2020-10-20, 2021-09-05, 2021-09-09; mag 22.3-23.0). None has a second night, so no orbits can be fixed."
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
    value: "8 · mag 23.2-24.6 · 0.59-1.75 deg/day"
    dim: "26-81 sigma per night · 93-100% of bound one-night orbits are NEAs · real 65-90% (estimate)"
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

| trkSub | name | night (UTC) | mag | rate (deg/day) | PA (deg) | S/N | NEA share of orbits | real (estimate) |
|---|---|---|---|---|---|---|---|---|
| DNEA001 | A1 | 2020-10-20 | 24.5 | 0.73 | 322 | 29 | 94% | 85% |
| DNEA002 | A2 | 2020-10-20 | 23.2 | 1.42 | 303 | 81 | 97% | 65% |
| DNEA004 | A4 | 2020-10-20 | 23.9 | 1.04 | 325 | 44 | 95% | 90% |
| DNEA006 | A6 | 2020-10-20 | 23.7 | 1.16 | 306 | 47 | 96% | 90% |
| DNEA007 | A7 | 2020-10-20 | 24.3 | 1.16 | 58 | 29 | 100% | 88% |
| DNEA008 | A8 | 2020-10-22 | 24.0 | 0.59 | 325 | 46 | 93% | 90% |
| DNEA009 | A9 | 2020-10-22 | 24.6 | 1.75 | 152 | 27 | 99% | 85% |
| DNEA010 | A10 | 2020-10-22 | 23.8 | 1.75 | 14 | 52 | 100% | 90% |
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
"NEA share of orbits" is the fraction of bound orbits with perihelion below 1.3 au on a one-night grid of distance and radial velocity. A single night cannot fix the orbit. H ranges from 23 to 34 across those orbits, so the sizes are unknown (about 1 m to 150 m).

## Confidence
Real:
- NEA candidates 85-90% each, except A2 at 65%. This is a judgment from the controls, a planted-fake test in side fields and the expected number of real objects.
- A2 was lowered from 92% on 20 Dec 2026. It should fall inside DEEP side-field frames on the next two nights for 84-96% of its allowed orbits, at S/N 5 or more, and planted copies of it there were found 2 of 2 times. The real A2 is not there.
- Unidentified minor planets about 99%.

First to find: about 90%, a judgment. These objects are not in MPCORB or the ITF, but the DEEP team's private lists cannot be checked.

## Left out
Four further tracklets were not reported:
- three already in the ITF as W84 tracklets;
- one extended source, probably an artefact.

Magnitudes are diagnostic and not in the MPC reports.

## Open questions
- **Second night.** No other DECam exposure from 8-31 Oct 2020 covers more than 3% of any NEA candidate's possible orbits on a chip, except faint side fields. Unless another survey imaged these objects, they cannot be recovered. A further check: the companion two-night object NEA-A3 falls on a chip for 68% of its orbits on the adjacent DEEP night.

## Reproduce
The PSV files are the exact MPC reports. The images are public in the NOIRLab Astro Data Archive under program 2019A-0337. The stamps, checks (ranging, controls, frame screens, known-object checks) and code are in the Zenodo package (doi:10.5281/zenodo.25455523).

## Corrections
