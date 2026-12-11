---
id: decam-cosmos-kbo1
name: "DECam COSMOS KBO1"
short_description: "A candidate beyond Neptune seen again nearly seven years later"
claim: "One orbit links the DECam and Subaru observations of a candidate trans-Neptunian object in the COSMOS field."
claim_type: new discovery
kind: trans-neptunian object candidate
moving: true
discoverer: "Álvaro Menjón (@alvaromenjon)"
discovered_date: "2026-12-10"

viewer: solar-orbit
images:
  cutout: "findings/assets/decam-cosmos-kbo1/subaru_20200122_i_diff.webp"
  cutout_label: "Subaru HSC-i2 · 22 Jan 2020 · difference image · N up, E left"
  cutouts:
    - src: "findings/assets/decam-cosmos-kbo1/epoch1_20130210_z.webp"
      label: "10 Feb 2013 · DECam z · 3-frame stack"
      crosshair: [0.50, 0.50]
    - src: "findings/assets/decam-cosmos-kbo1/epoch2_20130211_i.webp"
      label: "11 Feb 2013 · DECam i · 4-frame stack"
      crosshair: [0.50, 0.50]
    - src: "findings/assets/decam-cosmos-kbo1/epoch3_20130212_r.webp"
      label: "12 Feb 2013 · DECam r · 11-frame stack"
      crosshair: [0.50, 0.50]
    - src: "findings/assets/decam-cosmos-kbo1/epoch4_20130213_i.webp"
      label: "13 Feb 2013 · DECam i · 4-frame stack"
      crosshair: [0.50, 0.50]
    - src: "findings/assets/decam-cosmos-kbo1/epoch5_null_blank.webp"
      label: "11 and 13 Feb 2013 · DECam blank-sky control"
      crosshair: [0.50, 0.50]
    - src: "findings/assets/decam-cosmos-kbo1/subaru_20200103_g_diff.webp"
      label: "3 Jan 2020 · Subaru HSC-g · off-date reference (grey = masked)"
      crosshair: [0.50, 0.50]
    - src: "findings/assets/decam-cosmos-kbo1/subaru_20200122_i_diff.webp"
      label: "22 Jan 2020 · Subaru HSC-i2 · coadd reference (grey = masked)"
      crosshair: [0.50, 0.50]
  fov_arcsec: 20
  scale_label: "5″"
  figure: "findings/assets/decam-cosmos-kbo1/subaru_8night_heldout_diff_qa.webp"
  figure_caption: "Each column shows one Subaru night centred on the prediction from the other nights. Rows show the exposure, reference and difference. Grey pixels are masked; numbers give local contrast."

coords:
  ra_deg: 149.99920
  dec_deg: 2.04576
  epoch_mjd: 56335.24435

identifiers:
  - "CKB1301 (internal)"

summary_rows:
  - label: "Time span"
    value: "6.97 years"
    dim: "10 Feb 2013 – 30 Jan 2020 · two oppositions"
  - label: "Positions"
    value: "29 single exposures"
    dim: "21 DECam · 8 Subaru HSC · 12 nights"
  - label: "Brightness"
    value: "r = 24.54 mag"
    dim: "Mean of 11 DECam exposures · scatter 0.16 mag"

viewer_data:
  export_pill: "CKB1301 · preliminary orbit"
  el:
    a: 47.0233854197
    e: 0.2499374864
    i: 29.4794960334
    node: 167.9633460842
    peri: 349.2100098172
    M0: 355.1317915581
    n: 0.0030565622
    epoch: 2456335.4512088262
  obs_jd:
    - 2456333.7152971
    - 2456333.7324457
    - 2456334.5909891
    - 2456334.5982587
    - 2456334.6154972
    - 2456334.8565533
    - 2456335.6198747
    - 2456335.6271487
    - 2456335.6344271
    - 2456335.6417216
    - 2456335.6489935
    - 2456335.6562713
    - 2456335.8324368
    - 2456335.8397096
    - 2456335.8469863
    - 2456335.8542739
    - 2456335.8615562
    - 2456336.5828286
    - 2456336.5973727
    - 2456336.8412192
    - 2456336.8484836
    - 2458822.0446039
    - 2458850.0076315
    - 2458851.0697674
    - 2458852.0023241
    - 2458868.9517682
    - 2458870.9601662
    - 2458874.8925204
    - 2458879.0134716
  nights:
    - [2456333.7152971, 0, "W84"]
    - [2456333.7324457, 0, "W84"]
    - [2456334.5909891, 1, "W84"]
    - [2456334.5982587, 1, "W84"]
    - [2456334.6154972, 1, "W84"]
    - [2456334.8565533, 1, "W84"]
    - [2456335.6198747, 2, "W84"]
    - [2456335.6271487, 2, "W84"]
    - [2456335.6344271, 2, "W84"]
    - [2456335.6417216, 2, "W84"]
    - [2456335.6489935, 2, "W84"]
    - [2456335.6562713, 2, "W84"]
    - [2456335.8324368, 2, "W84"]
    - [2456335.8397096, 2, "W84"]
    - [2456335.8469863, 2, "W84"]
    - [2456335.8542739, 2, "W84"]
    - [2456335.8615562, 2, "W84"]
    - [2456336.5828286, 3, "W84"]
    - [2456336.5973727, 3, "W84"]
    - [2456336.8412192, 3, "W84"]
    - [2456336.8484836, 3, "W84"]
    - [2458822.0446039, 4, "T09"]
    - [2458850.0076315, 5, "T09"]
    - [2458851.0697674, 6, "T09"]
    - [2458852.0023241, 7, "T09"]
    - [2458868.9517682, 8, "T09"]
    - [2458870.9601662, 9, "T09"]
    - [2458874.8925204, 10, "T09"]
    - [2458879.0134716, 11, "T09"]

reproduce:
  command: "python3 findings/code/decam-cosmos-kbo1/verify_7yr_recovery.py"
  files:
    - path: findings/code/decam-cosmos-kbo1/README.md
      label: "Verification guide"
    - path: findings/code/decam-cosmos-kbo1/astrometry.psv
      label: "DECam astrometry"
    - path: findings/code/decam-cosmos-kbo1/astrometry_T09_subaru_2019_2020.psv
      label: "Subaru astrometry"
    - path: findings/code/decam-cosmos-kbo1/verify_7yr_recovery.py
      label: "Orbit fit and omitted nights"
    - path: findings/code/decam-cosmos-kbo1/results_7yr_recovery.json
      label: "Orbit, residuals and predictions"
    - path: findings/code/decam-cosmos-kbo1/hsc_observations.csv
      label: "Subaru sources and image checks"
    - path: findings/code/decam-cosmos-kbo1/verify_hsc_images.py
      label: "Subaru image verification"
    - path: findings/code/decam-cosmos-kbo1/measurements.csv
      label: "DECam measurements"
    - path: findings/code/decam-cosmos-kbo1/exposure_manifest.csv
      label: "DECam selection"
    - path: findings/code/decam-cosmos-kbo1/catalogue_checks.md
      label: "Identification checks"
    - path: findings/code/decam-cosmos-kbo1/orbit_de440_8planet.py
      label: "DE440s integration"
    - path: findings/code/decam-cosmos-kbo1/requirements.txt
      label: "Python dependencies"
    - path: findings/code/decam-cosmos-kbo1/extract_candidate.py
      label: "DECam extraction and controls"
    - path: findings/code/decam-cosmos-kbo1/results.json
      label: "Original DECam results"
    - path: findings/code/decam-cosmos-kbo1/verify_orbit.py
      label: "Four-night analysis"
    - path: findings/code/decam-cosmos-kbo1/astrometry_mpc80.txt
      label: "Original 80-column export"
    - path: findings/code/decam-cosmos-kbo1/astrometric_residuals.csv
      label: "Four-night residuals"
    - path: findings/code/decam-cosmos-kbo1/orbit_clones.csv
      label: "Four-night orbit samples"
  repo: null
  data_inputs: "DECam exposure IDs and Subaru visit, detector and source IDs accompany the measurements. The fit uses JPL DE440s."

credit:
  observed_by: "CTIO Blanco/DECam (2013A-0351, PI A. Dey) and Subaru/HSC (o19426, PI S. Miyazaki)"
  measured_by: "Álvaro Menjón (@alvaromenjon)"
  found_by: "Álvaro Menjón (@alvaromenjon)"

data:
  survey: "COSMOS"
  release: "NOIRLab DECam InstCal, HSC-SSP PDR3 Wide and Gaia DR3"
  usage_rules: "Public archival observations. Program credits and data-use links are in the verification guide."

known_check:
  date: "2026-12-11"
  sources:
    - "MPC catalogues, MPChecker and Isolated Tracklet File"
    - "JPL and SkyBoT"
    - "Gaia and SkyDex"
  result: "No compatible object found in these searches. Identity and discovery credit remain open. See catalogue_checks.md for coverage and limits."

reported_to: "not yet"
---

## Evidence

The source appears in both halves of the DECam discovery sequence. An orbit fitted to the four DECam nights and just three pointlike Subaru detections predicts the other five Subaru positions to within **0.102″**.

## Measured

DECam recorded 4.52′ of motion on 10–13 February 2013. The Subaru positions on 4 December 2019 and 30 January 2020 are 27.03′ apart. With Gaia DR3 as the reference, estimated errors per coordinate are 0.111–0.270″ for DECam and 0.035–0.144″ for Subaru. In the HSC-SSP PDR3 source catalogues, the Subaru detections measure g = 25.77, r2 = 24.80–24.81, i2 = 24.49–24.85 and z = 24.12 mag.

## Inferred

At closest approach, CKB1301 would still be about **35 times as far from the Sun as Earth**. The fitted barycentric orbit has semimajor axis **46.809 ± 0.008 AU** (formal 1σ), eccentricity **0.247** and inclination **29.5°**. The weighted orbit fit gives χ² = 54.87 for 52 degrees of freedom.

## Confidence

The link looks strong, though the five-night test was designed after the detections were known. Omitting each Subaru night from the fit in turn gives a positive image residual at all eight predicted positions. Six reference images share noise with the exposures. On 30 January the image and catalogue centroids differ by 0.162″.

## Left out

Five UltraVISTA stacks guided the search but were too uncertain for the orbit fit. No third opposition is secure: the nominal 29-observation predictions on 15 February and 7 April 2019 show little signal. A nearby February feature has a possible April excess in a bright star’s halo, but neither enters the orbit.

## Open questions

Can observations at a third opposition independently confirm the proposed orbit?

## Reproduce

Run `verify_7yr_recovery.py` on the two astrometry files. The attached guide gives the full orbit, image checks and a 2027 prediction.

## Acknowledgments

Álvaro Menjón directed the search and used AI tools for code, image analysis, orbit fitting and drafting. Full observing credits appear in the guide.

## Corrections

- 2026-12-11 · [Original four-night DECam finding and revision history](https://github.com/macrogrants/skydex/blob/0e9c01cccb31d515916e52d12ef4ce767df9b4af/findings/decam-cosmos-kbo1.md#corrections).
- 2026-12-12 · Eight Subaru positions extend the arc to two oppositions. The combined orbit supersedes the four-night distance estimate.
