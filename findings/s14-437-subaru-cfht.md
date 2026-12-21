---
id: s14-437-subaru-cfht
name: S14_437
short_description: A second sighting three years later traces a likely object beyond Neptune across 11 nights.
claim: Fourteen Subaru and CFHT positions on 11 nights link this trans-Neptunian candidate across two oppositions, with a radial RMS
  of 0.056″ over 1,219.61 days.
claim_type: candidate linkage
kind: Trans-Neptunian object candidate
status: candidate
uat:
- 1705
moving: true
discoverer: James Mifflin (@JM12344321)
discovered_date: '2026-12-19'
viewer: solar-orbit
coords:
  ra_deg: 15.348368995261
  dec_deg: 6.434726464827
  epoch_mjd: 56862.588578113726
identifiers:
- S14_437
images:
  cutout: findings/assets/s14-437-subaru-cfht/2017.png
  crosshair: false
viewer_data:
  el:
    a: 44.16335362972067
    e: 0.09157141997095541
    i: 1.3805314711580152
    node: 190.9638446404275
    peri: 202.75192875808105
    n: 0.0033582344034741632
    epoch: 2456865.291900065
    M0: 344.6331033226865
  obs_jd:
  - 2456863.088578114
  - 2456865.055467743
  - 2456865.0578937326
  - 2456866.038315625
  - 2456866.0407408797
  - 2456892.048362556
  - 2456897.9099372425
  - 2456957.910492308
  - 2456980.702282787
  - 2456980.769592368
  - 2456986.718874452
  - 2457039.774271406
  - 2458080.8439490683
  - 2458082.6986850137
summary_rows:
- label: Observed span
  value: 1,219.61 days
  dim: 24 July 2014 to 25 November 2017
- label: Measured positions
  value: 14 on 11 nights
  dim: 10 CFHT and 4 Subaru
- label: Missing night test
  value: 0.135″ worst miss
  dim: Omit each night and fit the rest
reproduce:
  command: python3 findings/followups/decam-etno-psdn01/code/rubin-rl00jyk-orbit-test/replay.py de440s.bsp findings/code/s14-437-subaru-cfht/extension
  files:
  - path: findings/code/s14-437-subaru-cfht/astrometry.psv
    label: 14 positions in ADES table form for orbit fitting
  - path: findings/code/s14-437-subaru-cfht/extension/positions.csv
    label: 14 positions in the updated fit with UTC midpoints and frame IDs
  - path: findings/code/s14-437-subaru-cfht/extension/exposures.csv
    label: Image sources, filters, star calibration and detector coordinates
  - path: findings/code/s14-437-subaru-cfht/extension/controls.csv
    label: Comparison with other images at the same sky positions
  - path: findings/code/s14-437-subaru-cfht/extension/forecast.csv
    label: Original forecasts for the November 2017 CFHT exposures
  - path: findings/code/s14-437-subaru-cfht/extension/design.json
    label: Saved first-season state, fitting choices and updated orbit
  - path: findings/code/s14-437-subaru-cfht/extension/residuals.csv
    label: Fit and prediction errors by position for every test
  - path: findings/code/s14-437-subaru-cfht/extension/sensitivity.csv
    label: Orbit changes when individual nights or all Subaru data are omitted
  - path: findings/code/s14-437-subaru-cfht/extension/notes.txt
    label: Measurement details, column definitions and limitations
  - path: findings/code/s14-437-subaru-cfht/positions.csv
    label: Original 2014 analysis. Six measured positions with UTC midpoints and archive frame IDs
  - path: findings/code/s14-437-subaru-cfht/selection.csv
    label: Original 2014 analysis. Twelve predictions tested in the second CFHT image
  - path: findings/code/s14-437-subaru-cfht/image-checks.csv
    label: Original 2014 analysis. CFHT source and same-sky comparisons on the other date
  - path: findings/code/s14-437-subaru-cfht/design.json
    label: Original 2014 analysis. Example orbit, saved forecast, station data and fit weights
  - path: findings/code/s14-437-subaru-cfht/verify.py
    label: Original 2014 analysis. Recalculate residuals and repeat the velocity tests
  data_inputs: Run in a full SkyDex checkout with the JPL DE440s ephemeris, Python 3.11+, NumPy, SciPy, astropy, astropy-iers-data,
    jplephem, pyerfa and a C compiler. The replay starts at the measured positions.
credit:
  observed_by: Subaru Telescope, NAOJ, Suprime-Cam (T09). CFHT MegaPrime/MegaCam (568), QSO Team, PI B. Gladman. Supplementary checks
    with Blanco DECam (W84).
  measured_by: James Mifflin with AI assistance. CFHT reductions use Gaia DR3. The Subaru data record a Gaia calibration with the release
    unspecified. The panel shows CFHT data from CADC.
  found_by: James Mifflin with AI assistance, including OpenAI Codex for independent fitting, pixel checks, comparisons and writing.
data:
  survey: Subaru Suprime-Cam and CFHT MegaCam
  release: 2014–2017 archival images. CFHT programs 14BP05 and 17BC09. The exposures table identifies each frame and detector.
  usage_rules: Credit to the observing teams, the Subaru and CFHT staff, NAOJ, CADC, and the CEA/DAPNIA and CFHT MegaPrime partnership.
    We acknowledge the cultural significance of Maunakea to Native Hawaiians. Reference data from ESA Gaia and DPAC. Supplementary checks
    used the Legacy Surveys DR10 and DECam program 2014B-0404 through NSF NOIRLab.
known_check:
  date: '2026-12-20'
  sources:
  - MPC Distant, MPCORB and Isolated Tracklet File
  - JPL Small-Body Database
  - IMCCE SkyBoT at four earlier epochs
  - SkyDex public positions and GCT catalog
  result: No convincing match in the screened data. Nearest nominal distant objects at the endpoints were 2013 UB17 at 471″ and 2013
    SM106 at 511″. These tests do not exclude uncertain or unpublished orbits.
reported_to: not yet
---

## Plain-language summary

A faint object seen near Uranus in 2014 turned up again in two telescope images from November 2017. Its motion fits a body orbiting the Sun about 40 times farther out than Earth.

## Introduction

The first six measurements spanned only 33 days. Several very different orbits fit that short stretch, so the key test was whether the object would reappear years later with the predicted motion.

## Methods

I extended the first season from July 2014 through January 2015 using Canada-France-Hawaii Telescope (CFHT) images and saved a forecast before examining the two 2017 images. The spots I found were 1.43″ and 1.38″ from the forecast, with nearly the same offset, and moved 95″ between exposures. I calibrated the CFHT images against Gaia DR3, remeasured the original August positions and left two lower-contrast first-season detections out of the final fit.

## Results

**Fourteen positions on 11 nights fit one orbit over 1,219.61 days.** The root mean square sky error is 0.056″, with a largest error of 0.123″. Omitting each November 2017 night and predicting it from the other 13 positions gave the following results.

| Night omitted | CFHT image | Prediction error |
| --- | --- | ---: |
| 23 November 2017 | 2229388p | 0.051″ |
| 25 November 2017 | 2229790p | 0.040″ |

The nominal heliocentric orbit has a semimajor axis of 44.16 AU, eccentricity 0.092 and inclination 1.38°. Omitting any one night kept the fitted semimajor axis between 44.162 and 44.167 AU. This measures sensitivity to individual nights, and other errors may be larger.

## Discussion

Both 2017 positions fall outside the area enclosed by the local calibration stars. Expanding the calibration field changed them by 0.007″ and 0.047″, and the 23 November source was absent at its former position on 25 November. Two fainter DECam detections in 2017 remain supplementary, and a weak September 2018 signal falls short of establishing a third opposition.

## Reproduction details

The image panels are centered separately on the measured positions, with native pixels and 2″ scale bars. The [orbit replay](https://github.com/macrogrants/skydex/blob/main/findings/followups/decam-etno-psdn01/code/rubin-rl00jyk-orbit-test/replay.py) repeats the fitted and omitted-night tests. These are retrospective tests of the selected association. The original six-position analysis remains available separately.
