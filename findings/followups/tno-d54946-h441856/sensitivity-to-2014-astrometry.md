---
parent: tno-d54946-h441856
id: sensitivity-to-2014-astrometry
title: D54946’s disputed 2014 position changes the later prediction error from 3.25″ to 141″
kind: follow-up
author: James Mifflin (@JM12344321)
date: '2026-12-21'
summary: Fitting the early D54946 and H441856 tracks with and without the 22 October 2014 row gives nearly equal fit residuals. The later three
  positions distinguish the solutions by a factor of 43 in radial RMS.
evidence:
- label: Early fit RMS
  value: 0.113″ without the disputed row, 0.117″ with it
- label: Later RMS
  value: 3.250″ without the row, 141.193″ with it
- label: 2014 position
  value: 1.282″ from the fit to all 15 accepted positions
plot:
  mode: timeseries
  x_label: Observation time (MJD UTC)
  y_label: Prediction error (arcsec)
  series:
  - label: Without 2014
    color: '#006D78'
    style: points
    points:
    - - 58018.0068604
      - 0.47039
    - - 60548.2177844
      - 3.77386
    - - 60948.1770649
      - 4.15019
  - label: Including 2014
    color: '#BA4B19'
    style: points
    points:
    - - 58018.0068604
      - 14.85471
    - - 60548.2177844
      - 160.41136
    - - 60948.1770649
      - 183.99387
reproduce:
  command: python3 findings/followups/decam-etno-psdn01/code/rubin-rl00jyk-orbit-test/replay.py de440s.bsp findings/followups/tno-d54946-h441856/code/sensitivity-to-2014-astrometry
  files:
  - path: findings/followups/tno-d54946-h441856/code/sensitivity-to-2014-astrometry/design.json
    label: Starting states, observatory constants and fit selections
  - path: findings/followups/tno-d54946-h441856/code/sensitivity-to-2014-astrometry/positions.csv
    label: Input positions, UTC dates, station codes and sources
  - path: findings/followups/tno-d54946-h441856/code/sensitivity-to-2014-astrometry/residuals.csv
    label: Calculated minus observed offsets for each experiment, in arcseconds
  data_inputs: Nikhil Vinay Sharma’s D54946_H441856_ades.psv and the additional 2014 W84 observation in the MPC ITF. JPL DE440s and MPC observatory
    constants.
---

## One observation changes the extrapolation

Nikhil Vinay Sharma identified a possible galaxy blend in the 22 October 2014 D54946 observation. I tested the effect of that decision on the ability to recover later seasons from the early arc.

I fitted the eight 2013 DECam and four 2015 Subaru positions, then repeated the fit with the disputed point included. Both fits used the same starting state. The 2017, 2024 and 2025 DECam measurements were excluded from both.

| Radial residual | Without 2014 | Including 2014 |
| --- | ---: | ---: |
| Early observations, in-fit RMS | 0.113″ | 0.117″ |
| 22 September 2017 | 0.470″ | 14.855″ |
| 26 August 2024 | 3.774″ | 160.411″ |
| 30 September 2025 | 4.150″ | 183.994″ |
| Three later measurements, RMS | **3.250″** | **141.193″** |

A fit to the 15 accepted positions misses the 2014 observation by 1.282″. Including it in a 16-position fit raises the overall RMS from 0.109″ to 0.324″.

## Interpretation

The low early residuals hide the influence of this row on the extrapolation. The later observations support Sharma's exclusion. Even the better short-arc solution misses by several arcseconds in 2024 and 2025. The comparison tests the proposed orbit using available positions and cannot independently establish the image-level cause of the outlier.

## Reproduce the orbit test

The [shared replay script](https://github.com/macrogrants/skydex/blob/main/findings/followups/decam-etno-psdn01/code/rubin-rl00jyk-orbit-test/replay.py) uses the [gravity integrator](https://github.com/macrogrants/skydex/blob/main/findings/code/mifflin-decam-subaru-links/gravity.c) from my earlier SkyDex entry. From a Linux checkout, place [DE440s](https://ssd.jpl.nasa.gov/ftp/eph/planets/bsp/de440s.bsp) at the repository root. Use a C compiler and Python with NumPy, SciPy, Astropy, astropy-iers-data, pyerfa and jplephem. Run the command in Reproduce.

The script fits six barycentric state components with equal weights per coordinate, allowing for light time and observatory motion. It compares each prediction with the measured position in the local tangent plane. RMS here means the square root of the mean squared two-dimensional separation. The script checks the integration step and reproduces the signed offsets in the attached table. The test uses existing astrometry and does not repeat the image reductions.

I used OpenAI Codex for calculations, checks and drafting.
