---
parent: rubin-dp2-four-large-tnos
id: rubin-c-decam-epoch-check
title: Rubin-C predicts DECam positions on 11 additional nights from 2014 to 2025
kind: follow-up
author: James Mifflin (@JM12344321)
date: '2026-12-21'
summary: A fit to the 13 published CFHT and DECam positions predicts 11 additional DECam measurements with 0.126″ radial RMS. The 24-position
  joint fit has 0.112″ RMS. No Rubin measurements enter either fit.
evidence:
- label: Test span
  value: 15 August 2014 to 30 September 2025
- label: Outside the fit
  value: 11 nights, 0.126″ RMS, 0.259″ maximum
- label: Combined
  value: 24 positions on 15 nights
plot:
  mode: timeseries
  x_label: Observation time (MJD UTC)
  y_label: Prediction error (arcsec)
  series:
  - label: Extra DECam nights
    color: '#006D78'
    style: points
    points:
    - - 56884.3287676
      - 0.09966
    - - 57961.3195225
      - 0.15172
    - - 58012.1897824
      - 0.06628
    - - 58018.1971756
      - 0.10999
    - - 58068.049439
      - 0.25931
    - - 58340.2232337
      - 0.11166
    - - 58342.2325734
      - 0.13652
    - - 58364.1824941
      - 0.00972
    - - 58377.1537707
      - 0.07315
    - - 60548.2375842
      - 0.13121
    - - 60948.188051
      - 0.07062
reproduce:
  command: python3 findings/followups/decam-etno-psdn01/code/rubin-rl00jyk-orbit-test/replay.py de440s.bsp findings/followups/rubin-dp2-four-large-tnos/code/rubin-c-decam-epoch-check
  files:
  - path: findings/followups/rubin-dp2-four-large-tnos/code/rubin-c-decam-epoch-check/design.json
    label: Starting states, observatory constants and fit selections
  - path: findings/followups/rubin-dp2-four-large-tnos/code/rubin-c-decam-epoch-check/exposures.csv
    label: DECam exposure numbers, detectors and measurement checks
  - path: findings/followups/rubin-dp2-four-large-tnos/code/rubin-c-decam-epoch-check/positions.csv
    label: Input positions, UTC dates, station codes and sources
  - path: findings/followups/rubin-dp2-four-large-tnos/code/rubin-c-decam-epoch-check/residuals.csv
    label: Calculated minus observed offsets for each experiment, in arcseconds
  data_inputs: Wolk, DePue and Farritor’s archival_astrometry.csv and 11 provisional Blanco/DECam measurements from NOIRLab images. JPL DE440s
    and MPC observatory constants.
---

## Testing Rubin-C between the published epochs

I fitted the 13 archival Rubin-C rows published by Joshua Wolk, Will DePue and Luke Farritor. Their four observing nights cover 2008, 2018 and 2025. The fit predicts the following DECam measurements on dates absent from that input table.

| Year | DECam exposure numbers | Radial RMS |
| --- | --- | ---: |
| 2014 | 348047 | 0.100″ |
| 2017 | 662713, 678018, 680154, 694910 | 0.163″ |
| 2018 | 763713, 764665, 768344, 774219 | 0.096″ |
| 2024 | 1321763 | 0.131″ |
| 2025 | 1421512 | 0.071″ |

I excluded my two measurements of 7 September 2018 because the parent already contains those exposures. I also set aside a marginal source on 29 October 2015 and an unstable centroid on 23 July 2017. The selected 11 positions agree with the parent-only fit to 0.126″ RMS. They fill gaps within the existing arc. The inputs were selected in a prior search and remain provisional, especially the single measurements on individual nights.

## Existing work

The parent identifies Rubin-C with RL00k8M and credits Advait Paliwal's earlier DECam work. Gioele Cerati's [GCT0069 comparison](https://skydex.org/rubin-dp2-four-large-tnos#followup-gct-catalogue-cross-identification) also supports that identification. Some of these exposures overlap earlier work. The count of 11 is relative to the parent's 13-row archive table only. The attached measurements are from my own archival reduction.

## Reproduce the orbit test

The [shared replay script](https://github.com/macrogrants/skydex/blob/main/findings/followups/decam-etno-psdn01/code/rubin-rl00jyk-orbit-test/replay.py) uses the [gravity integrator](https://github.com/macrogrants/skydex/blob/main/findings/code/mifflin-decam-subaru-links/gravity.c) from my earlier SkyDex entry. From a Linux checkout, place [DE440s](https://ssd.jpl.nasa.gov/ftp/eph/planets/bsp/de440s.bsp) at the repository root. Use a C compiler and Python with NumPy, SciPy, Astropy, astropy-iers-data, pyerfa and jplephem. Run the command in Reproduce.

The script fits six barycentric state components with equal weights per coordinate, allowing for light time and observatory motion. It compares each prediction with the measured position in the local tangent plane. RMS here means the square root of the mean squared two-dimensional separation. The script checks the integration step and reproduces the signed offsets in the attached table. The test uses existing astrometry and does not repeat the image reductions.

I used OpenAI Codex for calculations, checks and drafting.
