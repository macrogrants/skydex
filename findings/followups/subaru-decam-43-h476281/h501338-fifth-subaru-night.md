---
parent: subaru-decam-43-h476281
id: h501338-fifth-subaru-night
title: H501338 adds a candidate fifth Subaru night to H476281
kind: follow-up
author: James Mifflin (@JM12344321)
date: '2026-12-21'
summary: Five positions from 1 October 2014 agree with the published four-track Subaru solution to 0.234″ RMS. A second fit using only DECam and
  CFHT data predicts the same five positions to 0.222″ RMS.
evidence:
- label: Test track
  value: H501338, 5 Subaru HSC positions
- label: Subaru prediction
  value: 0.234″ RMS, 0.312″ maximum
- label: DECam and CFHT prediction
  value: 0.222″ RMS, 0.294″ maximum
plot:
  mode: timeseries
  x_label: Observation time (MJD UTC)
  y_label: Prediction error (arcsec)
  series:
  - label: Subaru fit
    color: '#006D78'
    style: points
    points:
    - - 56931.43543
      - 0.31218
    - - 56931.46071
      - 0.18807
    - - 56931.46345
      - 0.15115
    - - 56931.46614
      - 0.24349
    - - 56931.46888
      - 0.24395
  - label: DECam and CFHT fit
    color: '#BA4B19'
    style: points
    points:
    - - 56931.43543
      - 0.24665
    - - 56931.46071
      - 0.23655
    - - 56931.46345
      - 0.14664
    - - 56931.46614
      - 0.29428
    - - 56931.46888
      - 0.14365
reproduce:
  command: python3 findings/followups/decam-etno-psdn01/code/rubin-rl00jyk-orbit-test/replay.py de440s.bsp findings/followups/subaru-decam-43-h476281/code/h501338-fifth-subaru-night
  files:
  - path: findings/followups/subaru-decam-43-h476281/code/h501338-fifth-subaru-night/design.json
    label: Starting states, observatory constants and fit selections
  - path: findings/followups/subaru-decam-43-h476281/code/h501338-fifth-subaru-night/positions.csv
    label: Input positions, UTC dates, station codes and sources
  - path: findings/followups/subaru-decam-43-h476281/code/h501338-fifth-subaru-night/public-observations.mpc
    label: Existing MPC observations used for comparison, verbatim
  - path: findings/followups/subaru-decam-43-h476281/code/h501338-fifth-subaru-night/residuals.csv
    label: Calculated minus observed offsets for each experiment, in arcseconds
  data_inputs: Jackie Luo’s F.mpc, Luke Heitman’s follow-up positions.csv and MPC ITF H501338 (T09). JPL DE440s and MPC observatory constants.
---

## Two predictions for the same track

**H501338** falls between the first two nights of Jackie Luo's association, on 1 October 2014. All five positions are public Subaru HSC observations at the MPC. I left them out of both prediction fits.

| Positions used in fit | Test positions | Radial RMS | Maximum |
| --- | ---: | ---: | ---: |
| Luo's 18 Subaru positions | 5 | 0.234″ | 0.312″ |
| Luke Heitman's 17 DECam and CFHT positions | 5 | 0.222″ | 0.294″ |

The second fit excludes every Subaru position. It uses the astrometry in [Heitman's follow-up](https://skydex.org/subaru-decam-43-h476281#followup-decam-cfht-without-subaru) with equal coordinate weights. As a reference, it predicts the original 18 Subaru positions to 0.288″ radial RMS. The 2013 endpoints and Gioele Cerati's 2015 catalogue addition are outside these fits.

## Interpretation

Fitting the 23 Subaru measurements together gives 0.203″ radial RMS. The fifth night fills a gap in 2014. It leaves the arc endpoints unchanged and cannot establish resonant motion. The track was selected for its agreement with the orbit, and the DECam and CFHT image search also used prior orbit information. The tests therefore measure consistency after selection. H501338 retains its original MPC observation IDs.

## Reproduce the orbit test

The [shared replay script](https://github.com/macrogrants/skydex/blob/main/findings/followups/decam-etno-psdn01/code/rubin-rl00jyk-orbit-test/replay.py) uses the [gravity integrator](https://github.com/macrogrants/skydex/blob/main/findings/code/mifflin-decam-subaru-links/gravity.c) from my earlier SkyDex entry. From a Linux checkout, place [DE440s](https://ssd.jpl.nasa.gov/ftp/eph/planets/bsp/de440s.bsp) at the repository root. Use a C compiler and Python with NumPy, SciPy, Astropy, astropy-iers-data, pyerfa and jplephem. Run the command in Reproduce.

The script fits six barycentric state components with equal weights per coordinate, allowing for light time and observatory motion. It compares each prediction with the measured position in the local tangent plane. RMS here means the square root of the mean squared two-dimensional separation. The script checks the integration step and reproduces the signed offsets in the attached table. The test uses existing astrometry and does not repeat the image reductions.

I used OpenAI Codex for calculations, checks and drafting.
