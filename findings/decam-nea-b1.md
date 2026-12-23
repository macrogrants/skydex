---
id: decam-nea-b1
name: NEA-B1
short_description: "8-17 m near-Earth asteroid candidate (Apollo type), 2 nights in archival DECam images from September 2021"
subtitle: "NEA candidate · a = 2.06 AU · e = 0.66 · q = 0.70 AU · i = 4.4 deg · DECam 2021"
claim: "Candidate near-Earth asteroid (NEA-B1, trkSub DNEA011) found by an AI-run deep shift-and-stack search of public CTIO DECam (W84) images from the DEEP survey on UTC 2021-09-10 (56 sigma, VR 23.5, 0.56 deg/day) and seen again on the next, cloudy night, UTC 2021-09-11. One orbit fits both nights: a = 2.064 AU, e = 0.662, q = 0.697 AU, i = 4.4 deg (heliocentric), an Apollo-type orbit. By this orbit it passed 0.011 AU from Earth (4.4 lunar distances) on 2021-09-21. H_V ~ 27.7 (roughly 8-17 m for albedo 0.25 to 0.05)."
claim_type: discovery
status: reported
kind: near-earth-asteroid
moving: true
uat:
  - Near-Earth objects
  - Apollo group
  - Astrometry
discoverer: "Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-21"
viewer: solar-orbit
coords:
  ra_deg: 352.4396011
  dec_deg: -4.9142285
  epoch_mjd: 59467.08947
identifiers:
  - NEA-B1
  - DNEA011
  - "MPC submission 2026-12-21T18:08:46.700_0000CRP0"
  - "Zenodo doi:10.5281/zenodo.25515581"
images:
  figure: findings/assets/decam-nea-b1/stack_20210910.webp
  figure_caption: "First night, UTC 2021-09-10: eight blocks of 7-9 DECam VR 120 s difference frames, each stacked along the object's motion (4x4 binned, 1.05\"/px). The object is the source at the centre of every stamp."
  crosshair: false
  cutouts:
    - src: findings/assets/decam-nea-b1/night_20210910.webp
      label: "DECam VR · 2021-09-10 UTC · 65 single exposures averaged along the orbit · red circle: the place that the orbit gives"
    - src: findings/assets/decam-nea-b1/night_20210911.webp
      label: "DECam VR · 2021-09-11 UTC, cloudy · the 21 clearest exposures averaged along the same orbit · red circle: the place that the orbit gives · the faint ring beside it is left over from a star"
  cutout_label: "CTIO DECam (W84) archival images · calibrated single exposures, less the same sky without the object, averaged along the orbit and smoothed by 1 arcsec · north up, east left"
  fov_arcsec: 33
summary_rows:
  - label: orbit
    value: "a 2.064 AU · e 0.662 · i 4.4 deg"
    dim: "q 0.697 AU · Q 3.432 AU · P ~ 2.97 yr · Apollo type · Earth MOID ~ 0.011 AU"
  - label: data
    value: "2 nights, 2021-09-10 and 2021-09-11 UTC (Chilean nights of 9 and 10 Sep), the second one cloudy"
    dim: "65 single exposures, and the 21 clearest of 74 · 9 positions"
  - label: brightness
    value: "H_V ~ 27.7 +- 0.2"
    dim: "roughly 8-17 m for albedo 0.25 to 0.05 · 0.114 and 0.104 AU from Earth on the two nights"
  - label: known check
    value: "no match in MPCORB or the ITF"
    dim: "2026-12-23"
  - label: reported
    value: "MPC, 2026-12-21, first night only, as a one-night NEO candidate"
    dim: "submission 2026-12-21T18:08:46.700_0000CRP0 · 5 positions"
viewer_data:
  export_pill: "a = 2.064 AU · e = 0.662 · i = 4.4 deg · H_V ~ 27.7"
  el:
    a: 2.0643827
    e: 0.6624390
    i: 4.386799
    node: 349.719657
    peri: 85.120141
    M0: 341.255693
    n: 0.33229113
    epoch: 2459468.121766
  obs_jd:
    - 2459467.589472
    - 2459467.616987
    - 2459467.644460
    - 2459467.658283
    - 2459467.685773
    - 2459468.573945
    - 2459468.615333
    - 2459468.630825
    - 2459468.642906
  nights:
    - [2459467.589472, 0, W84]
    - [2459467.616987, 0, W84]
    - [2459467.644460, 0, W84]
    - [2459467.658283, 0, W84]
    - [2459467.685773, 0, W84]
    - [2459468.573945, 0, W84]
    - [2459468.615333, 0, W84]
    - [2459468.630825, 0, W84]
    - [2459468.642906, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-nea-b1/astrometry_20261223.psv
      label: "ADES PSV: the 9 positions of both nights, measured on 23 Dec 2026 with a trail template"
    - path: findings/code/decam-nea-b1/astrometry.psv
      label: "ADES PSV as reported to the MPC on 21 Dec 2026: 5 block positions from UTC 2021-09-10"
    - path: findings/code/decam-nea-b1/orbit.json
      label: "Fitted heliocentric state vector and covariance (23 Dec 2026)"
    - path: findings/code/decam-nea-b1/recheck_20261223.json
      label: "Signal in the single exposures of both nights, empty tracks, planted copies and the one-orbit fits"
    - path: findings/code/decam-nea-b1/trackcheck.py
      label: "The count of the object in the calibrated single exposures"
    - path: findings/code/decam-nea-b1/patchsearch5.py
      label: "Search of the cloudy night along the orbits that the first night allows"
    - path: findings/code/decam-nea-b1/twonights.py
      label: "One orbit fitted straight to the single exposures of both nights"
    - path: findings/code/decam-nea-b1/sidefield.py
      label: "Second look with other code, and positions"
    - path: findings/code/decam-nea-b1/manynights.py
      label: "One orbit fitted to the positions of both nights"
  repo: "https://doi.org/10.5281/zenodo.25515581"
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
    - "MPC orbit file (MPCORB, full, 1.6 million orbits), 23 Dec 2026, propagated with n-body to every time on both nights"
    - "MPCORB orbit similarity (D_SH)"
    - "MPC Isolated Tracklet File (ITF) of 23 Dec 2026, all stations"
  result: "No known object lies within 100 arcsec of any position. The nearest, (196708) 2003 SC92, is 103-114 arcsec away on the first night, moves at 35 arcsec/h against 84, and in a direction 73 deg off. On the second night nothing known is within 150 arcsec. The catalogued orbits most like it are those of 2018 RN7 and 2022 SB (D_SH 0.040 and 0.044), tiny asteroids seen for about a day each. They are other objects: their inclinations are 5.2 and 6.4 deg against 4.39 +- 0.01, and both were more than 40 deg away on the sky. No ITF tracklet matches in position and motion (0 of 80,729 tested, and 0 in 12 shifted copies)."
reported_to: "IAU Minor Planet Center, 2026-12-21, submission 2026-12-21T18:08:46.700_0000CRP0 (first night, as a one-night NEO candidate); a file with both nights followed on 2026-12-23 in ticket MPCHLP-7646"
---

## Evidence
- **First night, UTC 2021-09-10.** An AI-run search (Claude, Anthropic, working under my direction) stacked a whole DEEP night: all 60 chips, 4x4-binned difference images, rates up to 4 deg/day. The object was then refined along its own motion: 56 sigma over 65 exposures in 8 blocks, rms 0.16" about a smooth path. Controls along the same night: 30 time-shuffled paths at most 4.3 sigma, the reversed path 1.7, fixed sky points 1.0, detector-fixed points 1.9. Each half of the night shows it, at 45 and 46 sigma.
- **Image by image on the first night.** In the calibrated single exposures (no difference images, no stacking) its place is brighter at the right moment than at other times in 65 of 65 exposures. On 73 empty tracks of the same shape the share is typically 49%, at most 65%.
- **Second night, UTC 2021-09-11, cloudy.** All 74 exposures were searched only along the orbits that the first night allows. They give one track at 18.9 sigma, 0.9 sigma from the middle of the allowed patch. The best other place gives 5.9, and wrong speeds at most 7.1. Copies with the brightness of the first night were planted in the same exposures on 42 other allowed paths, with the star light lost to cloud taken into account: all 42 were found, at 13.6 to 18.3 sigma.
- **Image by image on the second night.** In the 21 clearest exposures (noise up to three times the smallest, chosen by noise alone) its place is brighter at the right moment in 21 of 21. On 192 empty tracks the share is typically 48%, at most 81%. The trail is 3.0 +- 0.5" long, against 3.3" expected.
- **One orbit.** Fitted straight to the single exposures of both nights, one orbit does as well as two separate free paths: it loses 3.6 in squared S/N, where about 10 are expected from noise alone and planted trails lose 6.6 typically. Each night by itself already gives the same distance from Earth, near 0.11 AU. A second fit, to 11 positions measured with other code, gives chi-square 14.4 for 16 degrees of freedom (probability 0.57).
- **Brightness.** Measured along its bent path, the object has VR 23.54 +- 0.03 on the first night (zero points of the DECam Community Pipeline, set with Pan-STARRS1 stars); H and size come from this night. From it and the two distances, 23.26 is expected on the second night. Measured there: 23.31 +- 0.04 with the zero points of the image headers, or 23.19 once the star light is added that the 21 exposures still lose to cloud (10% in the median, against the first night). So the brightness agrees as well. The VR magnitude is taken as V. VR is close to r, and asteroids are typically about 0.2 mag fainter in V than in r, so H may be up to 0.2 too bright and the size up to 10% too large. That is less than the range that the unknown albedo leaves.

## Measured
Nine positions, measured on 2026-12-23: single exposures close in time are lined up along the motion and compared with a trail-shaped template (`findings/code/decam-nea-b1/astrometry_20261223.psv`). Errors are 1 sigma, with 0.10" for the star positions included. The four of the second night are less exact, because clouds left few clear exposures.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | exposures |
|---|---|---|---|---|---|
| 2021-09-10T02:08:50.360Z | 352.4396011 | -4.9142285 | 0.12 | 0.14 | 12 |
| 2021-09-10T02:48:27.678Z | 352.4314519 | -4.9015467 | 0.12 | 0.13 | 16 |
| 2021-09-10T03:28:01.351Z | 352.4230261 | -4.8888133 | 0.12 | 0.13 | 12 |
| 2021-09-10T03:47:55.646Z | 352.4186414 | -4.8823741 | 0.12 | 0.14 | 13 |
| 2021-09-10T04:27:30.782Z | 352.4098541 | -4.8694136 | 0.12 | 0.13 | 12 |
| 2021-09-11T01:46:28.883Z | 352.2217188 | -4.4112207 | 0.19 | 0.24 | 4 |
| 2021-09-11T02:46:04.764Z | 352.2074340 | -4.3881386 | 0.19 | 0.26 | 5 |
| 2021-09-11T03:08:23.258Z | 352.2018357 | -4.3793933 | 0.17 | 0.23 | 7 |
| 2021-09-11T03:25:47.053Z | 352.1974217 | -4.3726386 | 0.19 | 0.24 | 4 |

The report sent to the MPC on 2026-12-21 (`astrometry.psv`) holds the first five times of this table. Its positions agree with the new ones within 1.3 of their stated errors. On 2026-12-23 the MPC was asked in helpdesk ticket MPCHLP-7646 to use `astrometry_20261223.psv`, with both nights, in place of the first report.

## Inferred
- Orbit (heliocentric osculating, epoch 2021-09-10.62 TT): a = 2.064 +- 0.024 AU, e = 0.662 +- 0.005, i = 4.39 +- 0.01 deg; perihelion 0.697 AU, aphelion 3.43 AU, period about 3.0 years. Apollo type: an orbit larger than Earth's that crosses it. Earth MOID about 0.011 AU (4.4 lunar distances). Fitted with our own n-body code straight to the single exposures of both nights (1.1-day arc).
- Closest approach: 0.0113 +- 0.0001 AU (4.4 lunar distances) on 2021-09-21, about ten days after the last of these images.
- Size: H_V ~ 27.7 +- 0.2, roughly 8-17 m for albedo 0.25 to 0.05.

## Confidence
Real: 99%, a judgment based on the count of single exposures on both nights, the controls, the split halves and the one-orbit fits. First to find it: about 90%, a judgment; it is not in MPCORB or the ITF, but other teams' private lists cannot be checked.

## Left out
- The blind cross-night search of 2026-12-21 had linked a 10-sigma source on the second night. It was the same object, but followed at a speed 10% too high, so the track ran 14" ahead of it at the start of the night and 24" behind it at the end and caught only part of its light.
- Most exposures of the second night were taken through thick cloud. With all 74 in the one-orbit fit the test could not judge: planted trails lost 86 in squared S/N there (median), the object 62. The fits above use the 21 clearest exposures.
- Magnitudes are not in the MPC report.

## Open questions
- Whether the MPC will designate an object with a 1.1-day arc. It has the positions of both nights (see Measured).
- **Later recovery.** Images from 12 to 20 September 2021 are the best chance for a third night. By this orbit the object stood near opposition and brightened from V 22.8 to 20.2, while it sped up from 0.9 to 34 deg/day. No public DECam exposure covers it then, and no ITF tracklet fits. Three of four allowed orbits come back within 0.35 AU in September or October 2024, but the best one only reaches about V 27 then, and the orbit is too loose to say where. For later years up to 2062 the orbits do not agree on a return.

## Reproduce
`astrometry_20261223.psv` holds the positions of both nights, `astrometry.psv` is the exact MPC report, `orbit.json` holds the fitted state vector and covariance, and `recheck_20261223.json` the checks. The scripts made those checks and positions. The images are public in the NOIRLab Astro Data Archive under program 2019A-0337. The Zenodo package (doi:10.5281/zenodo.25515581, which always leads to the newest version) also holds the stamps and checks of the first night.

## Corrections
- 2026-12-23: The second night is now claimed. This page said that a possible detection on that night had failed a planted-fake test. Two things had misled that test. The linked track ran at a speed 10% too high and caught only part of the light, so the object looked about 1 magnitude too faint. And the blind search of that day lost most planted copies under the clouds (6 of 20 were found). Searched along the orbits that the first night allows, the object stands at 18.9 sigma, as bright as planted copies (13.6 to 18.3 sigma), and all 42 copies are found.
- 2026-12-23: The size was given as 5-10 m. That was too small for the H ~ 28 on this page, which means about 7-15 m. With distance and brightness measured again it is 8-17 m.
- 2026-12-23: The share of near-Earth orbits was given as 92%. The object was only about 1.13 AU from the Sun, so every allowed orbit is one, and the orbit is now known.
- 2026-12-23: The five reported positions were measured again and agree with the report within 1.3 of its stated errors. A file with both nights was sent to the MPC the same day.
