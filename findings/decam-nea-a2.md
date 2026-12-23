---
id: decam-nea-a2
name: NEA-A2
short_description: "41-92 m near-Earth asteroid candidate (Apollo type), 3 nights in archival DECam images from October 2020"
subtitle: "NEA candidate · a = 1.46 AU · e = 0.36 · q = 0.93 AU · i = 19.0 deg · DECam 2020"
claim: "Candidate near-Earth asteroid (NEA-A2, trkSub DNEA002) found by an AI-run shift-and-stack search of public CTIO DECam (W84) images from the DEEP survey on UTC 2020-10-20 and seen again on the next two nights, UTC 2020-10-21 and 2020-10-21/22, in neighbouring fields of the same survey. One orbit fits all three nights: a = 1.458 AU, e = 0.364, q = 0.927 AU, i = 19.0 deg (heliocentric), an Apollo-type orbit. It passed 0.241 AU from Earth (94 lunar distances) on 2020-10-31. H_V ~ 24.1 (roughly 41-92 m for albedo 0.25 to 0.05)."
claim_type: discovery
status: reported
kind: near-earth-asteroid
moving: true
uat:
  - Near-Earth objects
  - Apollo group
  - Astrometry
discoverer: "Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-20"
viewer: solar-orbit
coords:
  ra_deg: 355.3302716
  dec_deg: -5.3535425
  epoch_mjd: 59142.00985
identifiers:
  - NEA-A2
  - DNEA002
  - "MPC submission 2026-12-20T15:07:39.389_0000CRDO"
  - "Zenodo doi:10.5281/zenodo.25570907"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-nea-a2/night_20201020.webp
      label: "DECam VR · 2020-10-20 UTC · 99 single exposures averaged along the orbit · red circle: the place that the orbit gives"
    - src: findings/assets/decam-nea-a2/night_20201021.webp
      label: "DECam VR · 2020-10-21 UTC · five single exposures averaged along the same orbit, a faint trail · red circle: the place that the orbit gives"
    - src: findings/assets/decam-nea-a2/night_20201022.webp
      label: "DECam VR · 2020-10-21/22 UTC · four single exposures averaged along the same orbit, a faint trail · red circle: the place that the orbit gives"
  cutout_label: "CTIO DECam (W84) archival images · calibrated single exposures, less the same sky without the object, averaged along the orbit and smoothed by 1 arcsec · north up, east left"
  fov_arcsec: 33
summary_rows:
  - label: orbit
    value: "a 1.458 AU · e 0.364 · i 19.0 deg"
    dim: "q 0.927 AU · Q 1.989 AU · P ~ 1.76 yr · Apollo type · Earth MOID ~ 0.14 AU"
  - label: data
    value: "3 nights, UTC 2020-10-20, 2020-10-21 and 2020-10-21/22 (Chilean nights of 19, 20 and 21 Oct)"
    dim: "108 single exposures (99, 5 and 4) · 8 positions"
  - label: brightness
    value: "H_V ~ 24.1 +- 0.3"
    dim: "roughly 41-92 m for albedo 0.25 to 0.05 · 0.253, 0.251 and 0.249 AU from Earth on the three nights"
  - label: known check
    value: "no match in MPCORB or the ITF"
    dim: "2026-12-23"
  - label: reported
    value: "MPC, 2026-12-20, first night only, as an NEO candidate"
    dim: "submission 2026-12-20T15:07:39.389_0000CRDO"
viewer_data:
  export_pill: "a = 1.458 AU · e = 0.364 · i = 19.0 deg · H_V ~ 24.1"
  el:
    a: 1.4580576
    e: 0.3638988
    i: 18.970018
    node: 22.103492
    peri: 81.585123
    M0: 315.811967
    n: 0.55981178
    epoch: 2459142.587809
  obs_jd:
    - 2459142.509848
    - 2459142.551120
    - 2459142.592507
    - 2459142.620188
    - 2459142.661379
    - 2459143.680733
    - 2459144.494830
    - 2459144.680938
  nights:
    - [2459142.509848, 0, W84]
    - [2459142.551120, 0, W84]
    - [2459142.592507, 0, W84]
    - [2459142.620188, 0, W84]
    - [2459142.661379, 0, W84]
    - [2459143.680733, 0, W84]
    - [2459144.494830, 0, W84]
    - [2459144.680938, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-nea-a2/astrometry_20261223.psv
      label: "ADES PSV: the 8 positions of three nights, measured on 23 Dec 2026"
    - path: findings/code/decam-nea-a2/astrometry_two_nights_for_mpc_20261223.psv
      label: "ADES PSV for the MPC: two nights with at least three positions each (8 positions)"
    - path: findings/code/decam-nea-onenight-2020/astrometry_nea.psv
      label: "ADES PSV as reported to the MPC on 20 Dec 2026 (first night, five positions under DNEA002)"
    - path: findings/code/decam-nea-a2/orbit.json
      label: "Fitted heliocentric state vector and covariance (23 Dec 2026)"
    - path: findings/code/decam-nea-a2/recheck_20261223.json
      label: "Signal in the single exposures of all three nights, empty tracks, planted copies and the one-orbit fit"
    - path: findings/code/decam-nea-a2/trackcheck.py
      label: "The count of the object in the single exposures of the first night"
    - path: findings/code/decam-nea-a2/patchsearch5.py
      label: "Search of the second night along the orbits that the first night allows"
    - path: findings/code/decam-nea-a2/sidefield.py
      label: "Second look with other code, and positions, in fields with few exposures"
    - path: findings/code/decam-nea-a2/jointplace.py
      label: "Is the object at the place where the orbit of two nights puts it on the third?"
    - path: findings/code/decam-nea-a2/manynights.py
      label: "One orbit fitted to the positions of all nights"
    - path: findings/code/decam-nea-a2/twonights.py
      label: "Orbit and light-time code used by the others"
    - path: findings/code/decam-nea-a2/nextnight.py
      label: "Carries a family of orbits to other nights"
  repo: "https://doi.org/10.5281/zenodo.25570907"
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
    - "MPC orbit file (MPCORB, full, 1.6 million orbits), 23 Dec 2026, propagated with n-body to every time on the three nights"
    - "MPCORB orbit similarity (D_SH)"
    - "MPC Isolated Tracklet File (ITF) of 23 Dec 2026, all stations"
  result: "No known object lies within 60 arcsec of any position. The nearest is a distant object, 2021 RN238, 62 arcsec away on the evening of 21 October 2020: it moves at 2 arcsec/h against 213. All others are 89 arcsec or more away and move at 24 arcsec/h or less. The catalogued orbits most like it are those of 2022 UP1 and 2017 UA1 (D_SH 0.041 and 0.048). They are other objects: carried back with n-body to 20 October 2020 both are more than 40 deg away on the sky, and more than 35 deg when their orbits are changed within their uncertainty. No ITF tracklet matches in position and motion (0 of 58,175 tested within 60 days, 0 of 45,583 from February to May 2021, and 0 in the shifted copies)."
reported_to: "IAU Minor Planet Center, 2026-12-20, submission 2026-12-20T15:07:39.389_0000CRDO (first night, as a one-night NEO candidate); a file with two nights followed on 2026-12-23 in ticket MPCHLP-7646"
---

## Evidence
- **First night, UTC 2020-10-20.** An AI-run shift-and-stack search (Claude, Anthropic, working under my direction) of a whole DEEP night found it at 81 sigma, in each of 12 blocks over 4.0 hours. In the calibrated single exposures (no difference images, no stacking) its place is brighter at the right moment than at other times in 99 of 99 exposures. On 65 empty tracks of the same shape the share is typically 51%, at most 64%. The source is a trail along its motion, as a moving object must leave in 120 s: 7.2 +- 0.1" long, against 7.1" expected.
- **Second night, UTC 2020-10-21.** The survey also took a few exposures of neighbouring fields. Six of them cover 95% of the places that the first night allows. Searched only along those orbits, they give one track at 12.4 sigma, 1.2 sigma from the middle of the allowed patch. A second look with code that shares nothing with the search, without the first exposure, where a bright star lies on its place, gives 9.2 sigma and is positive in all five; none of 266 empty tracks beside it reaches more than 5.6.
- **Third night, UTC 2020-10-21/22** (from 23:52 on 21 October to 04:20 on 22 October)**.** The second night alone was not proof, because the best other place in its patch reached 8.8 sigma. So before looking further I wrote down what had to follow: the orbit through both nights points at one small place on the third night (3.9" by 2.1", 1 sigma), and the object had to be there. Five exposures of a neighbouring field cover that place, and one of them is spoiled there. In the other four it is there: 12.0 sigma, 0.8 sigma from the predicted middle and stronger than all 428 other places of the same size (at most 11.0). Of 40 copies planted on such orbits with two thirds of its brightness, 35 pass the same test. The second look is weaker evidence by itself: 8.5 sigma and positive in all four exposures, but one of 138 empty tracks beside it reaches as much. The place and the orbit decide here, not that number.
- **One orbit.** The positions of all three nights fit one orbit with chi-square 4.0 for 10 degrees of freedom (probability 0.95).
- **Brightness.** Measured along its path, the object has VR 22.70 +- 0.02 on average on the first night (zero points of the DECam Community Pipeline, set with Pan-STARRS1 stars); H and size come from this night. Its light is not steady: it grows by a factor of 1.7 (0.55 mag) within the first two and a half hours and then stays level. The stars on the same chip change by 4% in that time, in the other direction, and two other asteroids in the same exposures (NEA-A4 and NEA-A6) show no such rise (+7 +- 14% and -14 +- 10%, against +56 +- 6%). So the change is the object's own, as of a long body that turns slowly. On the two other nights it was compared with copies of its mean brightness, planted beside it in the same exposures. It has 0.74 +- 0.09 and 0.97 +- 0.10 of the light that they have, with the change of distance and phase angle taken out. (Star light in the last exposures of the second night is a few percent lower than their zero points say; with that included the first number is about 0.8.) On its own first night, means of three exposures in a row run from 0.57 to 1.3 of its mean, so both values are within what it does itself. Only a part of its rotation was seen, so H carries an error of about 0.3. The VR magnitude is taken as V; asteroids are typically about 0.2 mag fainter in V than in r, which is close to VR.

## Measured
Eight positions, measured on 2026-12-23 with a trail-shaped template: five on the first night, each from the single exposures closest to its time, one from the last three exposures of the second night and two from four exposures of the third (`findings/code/decam-nea-a2/astrometry_20261223.psv`). Errors are 1 sigma, with 0.10" for the star positions included.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | exposures |
|---|---|---|---|---|---|
| 2020-10-20T00:14:10.856Z | 355.3302716 | -5.3535425 | 0.23 | 0.17 | 16 |
| 2020-10-20T01:13:36.756Z | 355.2808284 | -5.3219421 | 0.15 | 0.12 | 24 |
| 2020-10-20T02:13:12.629Z | 355.2310323 | -5.2901624 | 0.15 | 0.12 | 20 |
| 2020-10-20T02:53:04.268Z | 355.1976956 | -5.2688287 | 0.14 | 0.12 | 20 |
| 2020-10-20T03:52:23.176Z | 355.1481158 | -5.2370315 | 0.14 | 0.12 | 19 |
| 2020-10-21T04:20:15.290Z | 353.9725410 | -4.4390974 | 0.25 | 0.19 | 3 |
| 2020-10-21T23:52:33.344Z | 353.0441069 | -3.7854518 | 0.48 | 0.36 | 1 |
| 2020-10-22T04:20:33.024Z | 352.8203008 | -3.6340424 | 0.24 | 0.19 | 3 |

The report sent to the MPC on 2026-12-20 (`astrometry_nea.psv` in the folder of the one-night page) holds the first five times of this table. Its positions agree with the new ones within 1.2 of their stated errors. On 2026-12-23 the MPC was asked in helpdesk ticket MPCHLP-7646 to use `astrometry_two_nights_for_mpc_20261223.psv` in place of the first report: the same five times and three single-exposure positions of the second night. The third night has fewer than the three good positions that the MPC wants, so it is only mentioned there.

## Inferred
- Orbit (heliocentric osculating, epoch 2020-10-20 TT): a = 1.4581 +- 0.0036 AU, e = 0.3639 +- 0.0016, i = 18.97 +- 0.10 deg; perihelion 0.927 AU, aphelion 1.989 AU, period about 1.76 years. Apollo type: an orbit larger than Earth's that crosses it. Earth MOID about 0.14 AU (55 lunar distances). Fitted with our own n-body code to positions of three nights (2.2-day arc).
- Closest approach: 0.2410 +- 0.0012 AU (94 lunar distances) on 2020-10-31, about nine days after the last of these images.
- Size: H_V ~ 24.1 +- 0.3, roughly 41-92 m for albedo 0.25 to 0.05.

## Confidence
Real: 99%, a judgment based on the count of single exposures on the first night, the place on the third night that the first two predicted, and the one-orbit fit. First to find it: about 90%, a judgment; it is not in MPCORB or the ITF, but other teams' private lists cannot be checked.

## Left out
- Magnitudes are not in the MPC report.
- Two exposures are left out because something else lies on the object's place. In the first exposure of the second night it is a bright star, which also disturbs the next two, so the position of that night rests on the last three. In one exposure of the third night it is a source of 38 sigma that no other exposure shows there, probably a cosmic ray or a satellite.
- On 2026-12-20 these neighbouring fields had already been searched along orbits at about 0.4 AU from Earth, and nothing was found; this was the reason why A2 was given only 65% then. Measured again on 2026-12-23 from the first night alone, the distance is 0.18-0.32 AU, and along those orbits the object appears on both nights.
- **A fourth night.** There is none in the public DECam archive. Of all exposures between 1 August 2020 and 31 May 2021, only those of these three nights cover the object's place deep enough. One i-band exposure of 1 May 2021 would show it at about 3 sigma, which proves nothing.

## Open questions
- Whether the MPC will designate an object with a 2.2-day arc. It has positions of two nights (see Measured).
- **Later recovery.** By this orbit the object was at its brightest for a second time in late March and early April 2021 (V about 22.1, 0.23 AU from Earth). Images of other telescopes from those weeks could give a fourth night. The next chance is March 2028: about seven of ten allowed orbits come back within 0.35 AU then, at V 23.4 for the best one.

## Reproduce
`astrometry_20261223.psv` holds the positions of all three nights, `orbit.json` the fitted state vector and covariance, and `recheck_20261223.json` the checks. The scripts made those checks and positions; `twonights.py` holds the orbit code that the others use. The images are public in the NOIRLab Astro Data Archive under program 2019A-0337.

## Corrections
- 2026-12-23: First version of this page. Until then A2 stood on the page of one-night candidates (decam-nea-onenight-2020), rated 65%, because the first search of the neighbouring fields had missed it.
