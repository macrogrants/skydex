---
id: decam-archival-kbo-east0001
name: "EAST0001 (~210–530 km)"
short_description: "Uncatalogued Kuiper Belt object on a tilted, near-circular path, followed for seven years"
claim: "A candidate hot classical Kuiper Belt object, not matched to any known body, is measured in 19 public DECam exposures on 13 nights from 2015 to 2022. Its barycentric orbit has a = 41.478 ± 0.001 au, e = 0.018 and i = 22.71°."
claim_type: new discovery
status: candidate
kind: trans-neptunian-object-candidate
uat:
  - Trans-Neptunian objects
  - Classical Kuiper belt objects
  - Astrometry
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
  - label: arc
    value: "7.3 years, 5 oppositions"
    dim: "19 DECam positions on 13 nights, 2015 to 2022"
  - label: orbit
    value: "a 41.478 au · e 0.018 · i 22.71°"
    dim: "barycentric · q 40.72 au · period 267 years"
  - label: fit
    value: "RMS 0.073″ per axis"
    dim: "χ² = 38.1 for 32 degrees of freedom"
  - label: prediction test
    value: "found on 6 of 8 predicted nights"
    dim: "at most 5 at any of 2,000 random places"
  - label: size
    value: "about 210 to 530 km"
    dim: "H_V 5.5 to 5.8, albedo 0.20 to 0.04 assumed"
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
We found a distant icy world candidate, probably a few hundred kilometres across, in public images taken over seven years. It circles the Sun every 267 years beyond Neptune, on a nearly round path tilted by 23 degrees.

## Introduction
We looked for bright Kuiper Belt objects in the far south, outside the Dark Energy Survey. The search linked catalogued DECam detections over 305 square degrees.

## Methods
The search gave one unknown link, of five nights in 2015 and 2017. That alone proves little: the same search on scrambled data gave 0.85 five-night links on average. So we wrote down the predicted places for eight other nights and the pass rule, then fetched those images. Positions were measured again against the NOIRLab Source Catalog DR2, which is tied to Gaia DR2 (without proper motions of single stars), and fitted with the Sun and four giant planets.

## Results
A source of the right brightness was there on six of the eight nights. None of 2,000 shifted searches matched more than five. The other two nights are explained: cloud on 14 April 2017, and a saturated star 5.4″ away on 6 June 2015. With the star's glow removed, the object stands out there at 9 and 11 times the scatter, and the place is empty three nights later.

| Season | Nights | Positions | Largest miss when left out of the fit |
|---|---:|---:|---:|
| 2015 | 2 | 4 | 0.27″ |
| 2017 | 5 | 7 | 0.29″ |
| 2020 | 1 | 3 | 0.09″ |
| 2021 | 2 | 2 | 0.07″ |
| 2022 | 3 | 3 | 0.19″ |

Median magnitudes are g 22.45, i 21.40 and z 21.56. For g − r between 0.5 and 1.0, H_V is 5.5 to 5.8. That is about 210 to 530 km across for assumed albedos of 0.20 to 0.04. The size itself is not measured.

## Discussion
Eight of the 13 nights have a single exposure, including every night of 2021 and 2022. The glow test was added after our first repeat of the 2015 check missed the object, and the star may pull those two positions north by 0.1″ to 0.2″. Their r magnitudes are unreliable, so we did not use them for the size. On both 2015 nights the second exposure shares the calibration of the first. Two i exposures of 17 July 2017 differ by 0.38 mag, which we cannot explain. We left out the two cloudy exposures. New images near opposition in August 2027, at RA 341.10°, Dec −33.17°, would give independent confirmation.
