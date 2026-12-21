---
parent: tno-d47208-h229555
id: rl025rs-rubin-2025
title: Six Rubin positions in July 2025 agree with D47208 and H229555
kind: follow-up
author: James Mifflin (@JM12344321)
date: '2026-12-21'
summary: The published 16-position orbit refitted without Rubin predicts six public RL025RS positions over five nights to 0.342″ radial RMS. The
  largest miss is 0.601″. A 22-position joint fit gives 0.195″ RMS.
evidence:
- label: Rubin report
  value: RL025RS, 4–20 July 2025
- label: Test outside the fit
  value: 6 positions, 0.342″ RMS
- label: Latest date
  value: 20 July 2025, about 328 days beyond the parent arc
plot:
  mode: timeseries
  x_label: Observation time (MJD UTC)
  y_label: Prediction error (arcsec)
  series:
  - label: Rubin positions outside fit
    color: '#006D78'
    style: points
    points:
    - - 60860.332464
      - 0.09629
    - - 60860.333357
      - 0.21057
    - - 60866.320216
      - 0.60137
    - - 60867.323085
      - 0.37334
    - - 60875.282993
      - 0.20148
    - - 60876.280808
      - 0.32701
reproduce:
  command: python3 findings/followups/decam-etno-psdn01/code/rubin-rl00jyk-orbit-test/replay.py de440s.bsp findings/followups/tno-d47208-h229555/code/rl025rs-rubin-2025
  files:
  - path: findings/followups/tno-d47208-h229555/code/rl025rs-rubin-2025/design.json
    label: Starting states, observatory constants and fit selections
  - path: findings/followups/tno-d47208-h229555/code/rl025rs-rubin-2025/positions.csv
    label: Input positions, UTC dates, station codes and sources
  - path: findings/followups/tno-d47208-h229555/code/rl025rs-rubin-2025/public-observations.mpc
    label: Existing MPC observations used for comparison, verbatim
  - path: findings/followups/tno-d47208-h229555/code/rl025rs-rubin-2025/residuals.csv
    label: Calculated minus observed offsets for each experiment, in arcseconds
  data_inputs: Nikhil Vinay Sharma’s D47208_H229555_ades.psv and public MPC observations under RL025RS at X05. JPL DE440s and MPC observatory
    constants.
---

## Candidate extension to July 2025

I fitted the 16 DECam and Subaru positions published by Nikhil Vinay Sharma through 26 August 2024. The fit has a radial RMS of 0.151″. Propagating it to the six public rows under **RL025RS** gives the following offsets.

| July 2025 UTC | Positions | Radial separation |
| --- | ---: | --- |
| 4 | 2 | 0.096″ and 0.211″ |
| 10 | 1 | 0.601″ |
| 11 | 1 | 0.373″ |
| 19 | 1 | 0.201″ |
| 20 | 1 | 0.327″ |

The offsets support one orbit across the three facilities. The night of 10 July has the largest prediction error. Keeping every visible row in a joint fit gives 0.195″ radial RMS and a maximum of 0.421″.

## Scope

The MPC status snapshot on 20 December 2026 exposed two I rows and four U rows under this Rubin label. One further record had no public astrometry and was excluded. The attachment preserves the six original X05 observations and identifiers. All measurements belong to the original observers. This is a retrospective association test following an earlier search, with no claim of a formal MPC identification.

## Reproduce the orbit test

The [shared replay script](https://github.com/macrogrants/skydex/blob/main/findings/followups/decam-etno-psdn01/code/rubin-rl00jyk-orbit-test/replay.py) uses the [gravity integrator](https://github.com/macrogrants/skydex/blob/main/findings/code/mifflin-decam-subaru-links/gravity.c) from my earlier SkyDex entry. From a Linux checkout, place [DE440s](https://ssd.jpl.nasa.gov/ftp/eph/planets/bsp/de440s.bsp) at the repository root. Use a C compiler and Python with NumPy, SciPy, Astropy, astropy-iers-data, pyerfa and jplephem. Run the command in Reproduce.

The script fits six barycentric state components with equal weights per coordinate, allowing for light time and observatory motion. It compares each prediction with the measured position in the local tangent plane. RMS here means the square root of the mean squared two-dimensional separation. The script checks the integration step and reproduces the signed offsets in the attached table. The test uses existing astrometry and does not repeat the image reductions.

I used OpenAI Codex for calculations, checks and drafting.
