---
parent: decam-etno-psdn01
id: rubin-rl00jyk-orbit-test
title: PSDN01 predicts 23 Rubin positions on nine nights in 2026
kind: follow-up
author: James Mifflin (@JM12344321)
date: '2026-12-21'
summary: An orbit fitted to the 12 DECam positions predicts Rubin tracklet RL00jyK from March 26 to April 22, 2026, with 0.108″ radial RMS. All
  23 positions lie within 0.281″. The test uses no Pan-STARRS1 positions.
evidence:
- label: Input
  value: 12 Blanco/DECam positions, 2019–2025
- label: Outside the fit
  value: 23 Rubin positions on 9 nights, March–April 2026
- label: Joint fit
  value: 35 positions on 18 nights, 0.118″ radial RMS
plot:
  mode: timeseries
  x_label: Observation time (MJD UTC)
  y_label: Prediction error (arcsec)
  series:
  - label: RL00jyK from DECam alone
    color: '#006D78'
    style: points
    points:
    - - 61125.072112
      - 0.07567
    - - 61125.075124
      - 0.09239
    - - 61125.077283
      - 0.28065
    - - 61125.077711
      - 0.15574
    - - 61125.078127
      - 0.12499
    - - 61126.072877
      - 0.05644
    - - 61126.074588
      - 0.0747
    - - 61130.124176
      - 0.01099
    - - 61133.050541
      - 0.1261
    - - 61133.050964
      - 0.02918
    - - 61133.051415
      - 0.08033
    - - 61133.052703
      - 0.04535
    - - 61133.054403
      - 0.09112
    - - 61133.055271
      - 0.01606
    - - 61135.067787
      - 0.04908
    - - 61136.055418
      - 0.06311
    - - 61144.014796
      - 0.08967
    - - 61145.017886
      - 0.11487
    - - 61145.018731
      - 0.08861
    - - 61145.020479
      - 0.15018
    - - 61145.021325
      - 0.05398
    - - 61145.022192
      - 0.16133
    - - 61152.092663
      - 0.08448
reproduce:
  command: python3 findings/followups/decam-etno-psdn01/code/rubin-rl00jyk-orbit-test/replay.py de440s.bsp findings/followups/decam-etno-psdn01/code/rubin-rl00jyk-orbit-test
  files:
  - path: findings/followups/decam-etno-psdn01/code/rubin-rl00jyk-orbit-test/design.json
    label: Starting states, observatory constants and fit selections
  - path: findings/followups/decam-etno-psdn01/code/rubin-rl00jyk-orbit-test/positions.csv
    label: Input positions, UTC dates, station codes and sources
  - path: findings/followups/decam-etno-psdn01/code/rubin-rl00jyk-orbit-test/public-observations.mpc
    label: Existing MPC observations used for comparison, verbatim
  - path: findings/followups/decam-etno-psdn01/code/rubin-rl00jyk-orbit-test/replay.py
    label: Common orbit fitter and numerical checks for the seven follow-ups
  - path: findings/followups/decam-etno-psdn01/code/rubin-rl00jyk-orbit-test/residuals.csv
    label: Calculated minus observed offsets for each experiment, in arcseconds
  data_inputs: Parker Tenney’s PSDN01_ades.psv and public MPC ITF observations of RL00jyK (X05). JPL DE440s and MPC observatory constants.
---

## A 2026 test of the DECam orbit

Parker Tenney's 12 DECam positions end on 16 February 2025. I fitted those positions alone and propagated the orbit to the times of 23 existing Rubin observations under **RL00jyK** (capital K). The two tracks agree on all nine Rubin nights.

| Sample | Positions | Radial RMS | Largest separation |
| --- | ---: | ---: | ---: |
| DECam in the fit | 12 | 0.135″ | 0.236″ |
| Rubin outside the fit | 23 | 0.108″ | 0.281″ |
| Joint refit | 35 | 0.118″ | 0.274″ |

This supports extending the DECam arc to 22 April 2026. The earlier follow-up by James Guillochon examined the proposed Pan-STARRS1 detections. The Rubin agreement stands without those detections and cannot establish whether the older stack contains the object.

The Rubin measurements come from the public MPC Isolated Tracklet File. I tested a previously selected association, so the residuals give no false-match rate. The original X05 records are attached for identification only. Credit for the observations stays with the Rubin survey.

## Reproduce the orbit test

The [shared replay script](https://github.com/macrogrants/skydex/blob/main/findings/followups/decam-etno-psdn01/code/rubin-rl00jyk-orbit-test/replay.py) uses the [gravity integrator](https://github.com/macrogrants/skydex/blob/main/findings/code/mifflin-decam-subaru-links/gravity.c) from my earlier SkyDex entry. From a Linux checkout, place [DE440s](https://ssd.jpl.nasa.gov/ftp/eph/planets/bsp/de440s.bsp) at the repository root. Use a C compiler and Python with NumPy, SciPy, Astropy, astropy-iers-data, pyerfa and jplephem. Run the command in Reproduce.

The script fits six barycentric state components with equal weights per coordinate, allowing for light time and observatory motion. It compares each prediction with the measured position in the local tangent plane. RMS here means the square root of the mean squared two-dimensional separation. The script checks the integration step and reproduces the signed offsets in the attached table. The test uses existing astrometry and does not repeat the image reductions.

I used OpenAI Codex for calculations, checks and drafting.
