---
id: decam-archival-kbo-east0001
name: "EAST0001 (~210–530 km hot classical KBO candidate)"
short_description: "Bright hot classical KBO candidate in public DECam images, with a 7.3-year observation arc"
claim: "EAST0001 is a candidate hot classical Kuiper belt object, found in no catalogue we searched, with barycentric a = 41.478 ± 0.001 au, e = 0.018, i = 22.7°, q = 40.7 au and H_V of 5.5 to 5.8. We measured it in 19 public DECam exposures on 13 nights in five oppositions, from 2015 to 2022, and they fit one orbit with 0.07″ RMS per axis."
claim_type: new discovery
status: candidate
kind: trans-neptunian-object
uat:
  - "Trans-Neptunian objects"
  - "Classical Kuiper belt objects"
  - "Orbit determination"
moving: true
discoverer: "Ba Cong Vu (@souhhcong)"
discovered_date: "2026-12-25"
viewer: solar-orbit
coords:
  ra_deg: 326.5163323
  dec_deg: -37.0441617
  epoch_mjd: 57936.223561
identifiers:
  - "EAST0001"
images:
  crosshair: false
  fov_arcsec: 16
  scale_label: '16″ × 16″, north up, east left'
  cutouts:
    - src: findings/assets/decam-archival-kbo-east0001/2022-09-15.webp
      label: "2022-09-15 · DECam i, 90 s · S/N 36"
      crosshair: [0.5, 0.5]
    - src: findings/assets/decam-archival-kbo-east0001/2022-09-15-empty.webp
      label: "Same place three nights later (2022-09-18, g) · empty"
      crosshair: [0.5, 0.5]
    - src: findings/assets/decam-archival-kbo-east0001/2017-07-02.webp
      label: "2017-07-02 · DECam i, 90 s · S/N 39"
      crosshair: [0.5, 0.5]
    - src: findings/assets/decam-archival-kbo-east0001/2017-07-02-empty.webp
      label: "Same place 15 nights later (2017-07-17, i) · empty"
      crosshair: [0.5, 0.5]
    - src: findings/assets/decam-archival-kbo-east0001/2021-11-19.webp
      label: "2021-11-19 · DECam z, 90 s · S/N 21"
      crosshair: [0.5, 0.5]
summary_rows:
  - label: "Class"
    value: "hot classical (candidate)"
    dim: "stable, with no lasting resonance, in all 11 test orbits over 10 Myr"
  - label: "Orbit"
    value: "a 41.478 ± 0.001 au · e 0.018 · i 22.71°"
    dim: "barycentric · formal 1σ error"
  - label: "Perihelion and aphelion"
    value: "q 40.72 au · Q 42.24 au"
    dim: "42.2 au from the Sun in September 2022"
  - label: "Orbital period"
    value: "267 years"
    dim: "barycentric"
  - label: "Observation arc"
    value: "7.3 years, June 2015 to September 2022"
    dim: "19 DECam positions on 13 nights in 5 oppositions"
  - label: "Brightness and size"
    value: "g 22.45, i 21.40, z 21.56 · H_V 5.5 to 5.8"
    dim: "estimated 210 to 530 km across, for albedos of 0.20 to 0.04"
viewer_data:
  export_pill: "Candidate · hot classical KBO · a 41.48 au · i 22.71° · DECam 2015–2022"
  el:
    a: 41.477630
    e: 0.018343
    i: 22.7112
    node: 62.6270
    peri: 71.8403
    M0: 189.0266
    n: 0.0036921
    epoch: 2459840.750355
  obs_jd:
    - 2457179.770634
    - 2457179.773385
    - 2457182.906684
    - 2457182.908974
    - 2457858.896838
    - 2457858.902335
    - 2457936.723561
    - 2457937.814001
    - 2457951.837338
    - 2457951.840086
    - 2457972.654936
    - 2459178.574933
    - 2459178.587331
    - 2459178.588711
    - 2459454.822871
    - 2459537.553140
    - 2459799.885671
    - 2459837.750014
    - 2459840.749554
reproduce:
  command: "python3 findings/code/decam-archival-kbo-east0001/verify.py"
  files:
    - path: findings/code/decam-archival-kbo-east0001/verify.py
      label: "Checks that the tables, residuals and night counts agree"
    - path: findings/code/decam-archival-kbo-east0001/east0001_w84.psv
      label: "ADES positions, all 19. The MPC was sent the 16 without 2020-11-25"
    - path: findings/code/decam-archival-kbo-east0001/exposures_and_astrometry.csv
      label: "All 21 exposures, with calibration, residuals and the two left out"
    - path: findings/code/decam-archival-kbo-east0001/orbit_and_checks.json
      label: "Orbits, prediction and random-place tests, brightness, places for 2027"
    - path: findings/code/decam-archival-kbo-east0001/acknowledgements.md
      label: "Acknowledgements"
    - path: findings/code/decam-archival-kbo-east0001/notes.md
      label: "Detailed checks, failed tests and left-out data"
    - path: findings/code/decam-archival-kbo-east0001/dynamics.csv
      label: "10 Myr integrations of the test orbits"
  repo: null
  data_inputs: "Public DECam InstCal images from the NOIRLab Astro Data Archive, named in exposures_and_astrometry.csv. NOIRLab Source Catalog DR2."
credit:
  observed_by: "Blanco 4-m / DECam. Programme 2015A-0616 (PI H. Jerjen; H. Jerjen, T. Roderick, D. Kim), 2017A-0260 (PI M. Soares-Santos; A. Palmese, T. Li, S. Allam, D. Tucker, M. Soares-Santos, C. Burgad) and 2019A-0305 (DELVE, PI A. Drlica-Wagner; D. James, G. Stringfellow, C. Martinez-Vazquez, S. Mau, P. Ferguson; the header of 2020-11-25 gives only 'Amy, Guy, Joanna')."
  measured_by: "Ba Cong Vu, with AI assistance"
  found_by: "Ba Cong Vu, with AI assistance"
data:
  survey: "DECam public archive (W84), NOIRLab Source Catalog DR2"
  release: "Public images of 2015 to 2022"
  usage_rules: "Public data. See acknowledgements.md."
known_check:
  date: "2026-12-25"
  sources:
    - "IMCCE SkyBoT within 5′ and JPL small-body identification within 6′, each at five dates, 2015 to 2022"
    - "MPC distant-object and daily lists of 25 December 2026, full orbit catalogue of 23 December 2026"
    - "MPC file of unlinked observations, 25 December 2026"
    - "SkyDex main, 25 December 2026"
  result: "No match. SkyBoT and JPL returned only asteroids moving far too fast, the nearest 3′ away. The nearest unlinked observation is 4′ from the orbit, the nearest dated SkyDex position 67′. GCT0112 here has a similar orbital plane but was over 100° away. MPChecker returned an error and was not used."
reported_to: "MPC submission 2026-12-25T21:52:59.503_0000CS6g, 16 of the 19 positions (received, not reviewed)"
---

## Plain-language summary
EAST0001 is a candidate Kuiper belt object (KBO), an icy body probably 210 to 530 km across, about 42 times farther from the Sun than Earth. Its orbit is almost circular but tilted by 23°, which puts it in the hot classical population.

## Introduction
We searched for bright KBOs in the far south, outside the Dark Energy Survey, by linking catalogued DECam detections over 305 square degrees.

## Methods
The search gave one unknown link, of five nights in 2015 and 2017. That alone proves little, because the same search on scrambled data gave 0.85 five-night links on average. We therefore wrote down the predicted places for eight other nights and the pass rule, and only then fetched those images. To find the dynamical class, we integrated the fitted orbit and 10 others with slightly different speeds for 10 Myr with the giant planets.

## Results
A source of the right brightness was there on six of the eight nights, and none of 2,000 searches at shifted positions matched more than five. The two misses are explained: cloud on 14 April 2017, and a saturated star 5.4″ away on 6 June 2015. With any one season left out of the fit, the others predict its positions to within 0.3″.

No test orbit stays in a resonance with Neptune, and i stays between 19° and 23°.

The size is not measured. It follows from H_V for assumed albedos of 0.20 to 0.04 and g − r between 0.5 and 1.0.

## Discussion
EAST0001 stays a candidate until someone independent confirms it. Eight of the 13 nights have a single exposure, including every night of 2021 and 2022. On 6 June 2015 the object shows only after the star's glow is removed, a step we added after our first repeat of that check missed it. The star may shift those two positions by 0.1″ to 0.2″. On both 2015 nights the second exposure shares the calibration of the first. The brightness is uneven, which we cannot explain: two i exposures of 17 July 2017 differ by 0.38 mag, and one z exposure of August 2017 is about 0.6 to 0.8 mag brighter than the other three.

We left out the two cloudy exposures. New images near opposition would give independent confirmation: on 15 August 2027 at 04:00 UTC it should be at RA 341.10°, Dec −33.17°.

## Corrections
- 2026-12-26: rewrote the page to be shorter and clearer and moved the detailed checks to notes.md. Added the dynamical class test. No position or orbit has changed.
