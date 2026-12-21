---
parent: gct-archive-407-tnos
id: gct0352-subaru-march-2016
title: Three Subaru tracks may extend GCT0352 back to 16 March 2016
kind: follow-up
author: James Mifflin (@JM12344321)
date: '2026-12-20'
summary: An orbit fitted to seven DECam positions predicts 11 earlier Subaru measurements to 0.198″ RMS. The first Subaru night precedes the published
  GCT0352 arc by 83 calendar days.
evidence:
- label: Subaru observations
  value: 11 positions on 16 March, 15 April and 6 June 2016
- label: DECam fit
  value: 7 nights from June 2016 to January 2025, 0.074″ RMS
- label: Largest Subaru offset
  value: 0.292″ with every Subaru measurement excluded from the fit
plot:
  mode: timeseries
  x_label: Observation time (MJD UTC)
  y_label: Prediction error (arcsec)
  series:
  - label: Subaru positions excluded
    color: '#006D78'
    style: points
    points:
    - - 57463.52425
      - 0.06306
    - - 57463.54917
      - 0.2761
    - - 57463.59799
      - 0.22268
    - - 57463.6441
      - 0.24326
    - - 57493.47656
      - 0.16074
    - - 57493.50423
      - 0.29184
    - - 57493.51772
      - 0.17593
    - - 57545.34225
      - 0.21818
    - - 57545.35573
      - 0.04693
    - - 57545.35785
      - 0.1264
    - - 57545.37272
      - 0.18925
  - label: First and last DECam dates excluded
    color: '#BA4B19'
    style: points
    points:
    - - 57546.0401318
      - 0.04282
    - - 57546.0411516
      - 0.12461
    - - 61128.3194014
      - 0.20781
    - - 61128.3318051
      - 0.19307
reproduce:
  command: python3 findings/followups/gct-archive-407-tnos/code/gct0352-subaru-march-2016/orbitcheck.py de440s.bsp
  files:
  - path: findings/followups/gct-archive-407-tnos/code/gct0352-subaru-march-2016/design.json
    label: Starting states, observatory constants and fit selections
  - path: findings/followups/gct-archive-407-tnos/code/gct0352-subaru-march-2016/exposures.csv
    label: DECam exposure numbers, detectors and measurement checks
  - path: findings/followups/gct-archive-407-tnos/code/gct0352-subaru-march-2016/march-control.csv
    label: Two-night DECam comparison at the predicted positions with product names
  - path: findings/followups/gct-archive-407-tnos/code/gct0352-subaru-march-2016/orbitcheck.py
    label: Repeat the five orbit fits and calculate the elements for comparison
  - path: findings/followups/gct-archive-407-tnos/code/gct0352-subaru-march-2016/positions.csv
    label: Input positions, UTC dates, station codes and sources
  - path: findings/followups/gct-archive-407-tnos/code/gct0352-subaru-march-2016/public-observations.mpc
    label: Existing MPC observations used for comparison, verbatim
  - path: findings/followups/gct-archive-407-tnos/code/gct0352-subaru-march-2016/residuals.csv
    label: Calculated minus observed offsets for each experiment, in arcseconds
  data_inputs: Existing MPC observations from Subaru (T09) and public NOIRLab DECam images (W84) tied to Gaia. JPL DE440s and MPC observatory
    constants.
---

## What the Subaru observations add

I propose that three sets of earlier Subaru observations belong to **Gioele Cerati’s GCT0352**. I call this linkage 36a in the data files. Cerati’s [catalog](https://github.com/macrogrants/skydex/blob/main/findings/code/gct-archive-407-tnos/catalog.csv) lists 12 observations from 7 June 2016 to 29 March 2026. The earliest Subaru track would add 83 calendar days to the start of that span.

| Date in 2016 (UTC) | Public MPC label | Positions |
| --- | --- | ---: |
| 16 March | H466653 | 4 |
| 15 April | H466654 | 3 |
| 6 June | H356060 | 4 |

Credit for the Subaru astrometry belongs to the original T09 reporters. The contribution here is the proposed link. The MPC listed all 11 positions as isolated when checked.

## Does DECam alone predict the Subaru positions?

I fitted six DECam positions from 2017, 2021 and 2025 plus exposure 547193 on 7 June 2016. The orbit predicts the 11 Subaru positions with **0.198″ radial RMS**. Removing the June anchor raises that error to 0.698″. Including two faint March 2026 measurements with the seven gives 0.196″. The fits exclude all Subaru positions. The earlier search used them to locate the DECam sources, so this tests the consistency of a selected linkage.

At 00:00 UTC on 29 March 2026, the seven-position fit gives barycentric semimajor axis 39.407 AU, eccentricity 0.24328 and inclination 14.7953°. The catalog gives 39.409 AU, 0.2433 and 14.795°. The public entry omits the orbital phase and individual positions. **The identification remains provisional** until a direct comparison is possible.

## Checks on the first and last reported dates

I refitted the original 11 Subaru and six DECam positions, omitting all four measurements below. That fit has 0.128″ radial RMS. I then measured the source near each prediction on public DECam images.

| UTC date | DECam exposure | Band | Offset | Local contrast |
| --- | ---: | --- | ---: | ---: |
| 7 June 2016 | 547192 | g | 0.043″ | 3.09 |
| 7 June 2016 | 547193 | r | 0.125″ | 5.27 |
| 29 March 2026 | 1467573 | r | 0.208″ | 3.96 |
| 29 March 2026 | 1467583 | i | 0.193″ | 3.60 |

Contrast measures the signal at the predicted position against the scatter in nearby sky apertures. The March images are faint. As a check, I used a fixed Gaussian aperture in each red image on 28 and 29 March. At the predicted position for its own night each scored 2.93 and 3.96 respectively. At the other night’s position the scores were −0.08 and −0.10. The comparison table includes the other filters. These scores are descriptive and share the same search history.

Thanks to the Subaru and Blanco observing teams and to the NOIRLab Astro Data Archive. The attachments list exposure numbers, programs, measurements and residuals.

## Reproduce the orbit test

The [shared replay script](https://github.com/macrogrants/skydex/blob/main/findings/followups/decam-etno-psdn01/code/rubin-rl00jyk-orbit-test/replay.py) uses the [gravity integrator](https://github.com/macrogrants/skydex/blob/main/findings/code/mifflin-decam-subaru-links/gravity.c) from my earlier SkyDex entry. From a Linux checkout, place [DE440s](https://ssd.jpl.nasa.gov/ftp/eph/planets/bsp/de440s.bsp) at the repository root. Use a C compiler and Python with NumPy, SciPy, Astropy, astropy-iers-data, pyerfa and jplephem. Run the command in Reproduce.

The script fits six barycentric state components with equal weights per coordinate, allowing for light time and observatory motion. It compares each prediction with the measured position in the local tangent plane. RMS here means the square root of the mean squared two-dimensional separation. The script checks the integration step and reproduces the signed offsets in the attached table. The test uses existing astrometry and does not repeat the image reductions.

I used OpenAI Codex for calculations, checks and drafting.
