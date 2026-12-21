---
parent: rl00js0
id: predicting-both-cfht-seasons
title: RL00js0 predicts both CFHT seasons from DECam and Rubin alone
kind: follow-up
author: James Mifflin (@JM12344321)
date: '2026-12-21'
summary: A saved orbit using 2019 DECam and 2025–2026 Rubin astrometry predicts seven CFHT measurements on two nights in 2016 and 2023 with 0.253″
  radial RMS. The largest error is 0.420″.
evidence:
- label: Before comparison
  value: 16 positions on 10 nights without CFHT
- label: 2016 June 7
  value: 4 CFHT positions, 0.233″ RMS
- label: 2023 June 22
  value: 3 CFHT positions, 0.277″ RMS
plot:
  mode: timeseries
  x_label: Observation time (MJD UTC)
  y_label: Prediction error (arcsec)
  series:
  - label: CFHT outside the saved solution
    color: '#006D78'
    style: points
    points:
    - - 57546.3850601
      - 0.26049
    - - 57546.3863253
      - 0.28091
    - - 57546.3875932
      - 0.18679
    - - 57546.3974008
      - 0.18968
    - - 60117.2693592
      - 0.41991
    - - 60117.271336
      - 0.17097
    - - 60117.2723295
      - 0.15548
reproduce:
  command: python3 findings/followups/decam-etno-psdn01/code/rubin-rl00jyk-orbit-test/replay.py de440s.bsp findings/followups/rl00js0/code/predicting-both-cfht-seasons
  files:
  - path: findings/followups/rl00js0/code/predicting-both-cfht-seasons/design.json
    label: Starting states, observatory constants and fit selections
  - path: findings/followups/rl00js0/code/predicting-both-cfht-seasons/positions.csv
    label: Input positions, UTC dates, station codes and sources
  - path: findings/followups/rl00js0/code/predicting-both-cfht-seasons/residuals.csv
    label: Calculated minus observed offsets for each experiment, in arcseconds
  data_inputs: Three DECam measurements, 11 MPC ITF RL00js0 positions, two Rubin alerts via Fink and CFHT positions from the AppleLamps follow-up.
    JPL DE440s and MPC observatory constants.
---

## Removing both CFHT seasons at once

Anton Wilhelm Doos tested one opposition at a time. The earlier [AppleLamps follow-up](https://skydex.org/rl00js0#followup-independent-remeasurement-and-orbit) tested the Rubin alerts against archival data. I asked whether a single solution without either CFHT season would recover both.

I used a state saved on 7 December 2026, before this comparison. The inputs were three DECam positions from the DELVE programme (2019A-0305, exposures 857769, 863505 and 863510), 11 public 2025 Rubin observations under RL00js0, and the 8 and 12 June 2026 Rubin alerts distributed by Fink. The DECam positions came from PSF measurements with a local Pan-STARRS1 plate.

I propagated the saved state without adjustment to the seven CFHT positions in the AppleLamps table `obs_v2.csv`.

| Test night | Frames | Radial RMS | Maximum |
| --- | ---: | ---: | ---: |
| 7 June 2016 | 4 | 0.233″ | 0.281″ |
| 22 June 2023 | 3 | 0.277″ | 0.420″ |

Refitting only the original 16 positions gives 0.253″ RMS on the same seven checks, unchanged to three decimals. The comparison supports the association across facilities, including the backward extrapolation to 2016. The CFHT measurements are the previous contributor's work. This adds a prediction test and makes no claim about priority.

## Reproduce the orbit test

The [shared replay script](https://github.com/macrogrants/skydex/blob/main/findings/followups/decam-etno-psdn01/code/rubin-rl00jyk-orbit-test/replay.py) uses the [gravity integrator](https://github.com/macrogrants/skydex/blob/main/findings/code/mifflin-decam-subaru-links/gravity.c) from my earlier SkyDex entry. From a Linux checkout, place [DE440s](https://ssd.jpl.nasa.gov/ftp/eph/planets/bsp/de440s.bsp) at the repository root. Use a C compiler and Python with NumPy, SciPy, Astropy, astropy-iers-data, pyerfa and jplephem. Run the command in Reproduce.

The script fits six barycentric state components with equal weights per coordinate, allowing for light time and observatory motion. It compares each prediction with the measured position in the local tangent plane. RMS here means the square root of the mean squared two-dimensional separation. The script checks the integration step and reproduces the signed offsets in the attached table. The test uses existing astrometry and does not repeat the image reductions.

I used OpenAI Codex for calculations, checks and drafting.
