---
parent: sky-hunt-itf-links-2026-12
id: archive-tests-s252-l012-d001
title: Longer arcs for S252, L012 and D001 tested against omitted observations
kind: follow-up
author: James Mifflin (@JM12344321)
date: '2026-12-21'
summary: Later DECam and CFHT positions predict S252’s Subaru track to 0.292″ RMS. L012 has a tentative 2015 extension. For D001, changing the
  early astrometry moves the March 2026 prediction by several arcseconds.
evidence:
- label: S252
  value: 13 later positions predict the original 11 to 0.292″ RMS
- label: L012
  value: Two tentative 2015 nights, each checked using the other
- label: D001
  value: March 2026 RMS of 0.275″ versus 10.471″ using older positions on the same nine exposures
plot:
  mode: timeseries
  x_label: Observation time (MJD UTC)
  y_label: Prediction error (arcsec)
  series:
  - label: S252 without Subaru
    color: '#006D78'
    style: points
    points:
    - - 57223.43187
      - 0.30008
    - - 57223.44487
      - 0.31224
    - - 57223.4639
      - 0.23996
    - - 57223.51334
      - 0.22402
    - - 57254.33325
      - 0.16812
    - - 57254.37319
      - 0.48245
    - - 57254.40827
      - 0.26924
    - - 57305.22096
      - 0.31322
    - - 57305.2288
      - 0.36352
    - - 57305.23728
      - 0.17988
    - - 57305.24363
      - 0.22174
  - label: L012 weaker rows
    color: '#BA4B19'
    style: points
    points:
    - - 57029.3655759
      - 0.22746
    - - 57029.3704668
      - 0.38983
    - - 57035.2926691
      - 0.25051
    - - 57035.3100254
      - 0.14414
    - - 57035.3788845
      - 0.2619
  - label: D001 March 2026
    color: '#6142A0'
    style: points
    points:
    - - 61111.1920057
      - 0.265
    - - 61122.1722948
      - 0.28459
reproduce:
  command: python3 findings/followups/decam-etno-psdn01/code/rubin-rl00jyk-orbit-test/replay.py de440s.bsp findings/followups/sky-hunt-itf-links-2026-12/code/archive-tests-s252-l012-d001
  files:
  - path: findings/followups/sky-hunt-itf-links-2026-12/code/archive-tests-s252-l012-d001/D001-exposures.csv
    label: D001 exposure identifiers and plate diagnostics
  - path: findings/followups/sky-hunt-itf-links-2026-12/code/archive-tests-s252-l012-d001/L012-image-review.csv
    label: L012 centroid and contrast diagnostics for all 11 images
  - path: findings/followups/sky-hunt-itf-links-2026-12/code/archive-tests-s252-l012-d001/design.json
    label: Starting states, observatory constants and fit selections
  - path: findings/followups/sky-hunt-itf-links-2026-12/code/archive-tests-s252-l012-d001/positions.csv
    label: Input positions, UTC dates, station codes and sources
  - path: findings/followups/sky-hunt-itf-links-2026-12/code/archive-tests-s252-l012-d001/residuals.csv
    label: Calculated minus observed offsets for each experiment, in arcseconds
  data_inputs: Brandon Schlichter’s Sky Hunt ITF rows, dkbk’s COIAS list, DECam images from the NOIRLab archive and CFHT MegaCam positions. JPL
    DE440s and MPC observatory constants.
---

## What the three comparisons establish

I tested three proposed extensions of Brandon Schlichter's catalogue. All archive positions were selected during earlier searches. The fits start near the proposed orbit and use only the rows specified in each test. The plot shows the three short-range checks documented below. The tables include the much larger errors from longer extrapolations.

## S252 — the multi-year association has support in both directions

I fitted four Blanco/DECam positions from 2016 and nine CFHT MegaCam positions from 2019 and 2021. With all Subaru data omitted, that orbit predicts the 11 measurements of H450183, H482860 and H428556 to **0.292″ radial RMS**. The largest separation is 0.482″. The 24-position fit spans 2,246 days and has 0.137″ RMS.

| Data left out | Count | Prediction RMS |
| --- | ---: | ---: |
| DECam, 2016 | 4 | 0.212″ |
| CFHT, September 2021 | 3 | 0.331″ |
| Additional Subaru measurements in [dkbk's COIAS list](https://github.com/dkbk/misc_coias/blob/master/TNO_observations_to_ITF.txt) | 10 | 0.195″ |

The last comparison uses ten positions on five further 2015 nights outside the 24-row fit. Credit for the eight-night Subaru association goes to dkbk. The short three-night S252 fit by itself misses the 13 later positions by 31.92″ RMS. The long-arc solution warrants further checks, especially against static sources in the short 2021 sequence.

## L012 — a conditional 2015 precovery

I compared the 19 Subaru positions with 11 DECam candidates on 7 and 13 January 2015. For a sensitivity check I retained six with local contrast at least 3.8 in the saved image diagnostics and no boundary flag. This retrospective threshold is an image-quality cut, without a calibrated false-positive probability.

| Fit | Test | Radial RMS |
| --- | --- | ---: |
| Subaru and 13 January | Two positions on 7 January | 0.397″ |
| Subaru and 7 January | Four positions on 13 January | 0.324″ |
| Subaru and six retained positions | Five weaker positions | 0.267″ |

**Keep this extension tentative.** The Subaru-only orbit misses the six by 77.38″ RMS. Each successful prediction above uses the other 2015 night. The five weaker positions remain separate and I excluded the disputed 2022 measurements. The parent cites Gioele Cerati's GCT0443. I have no positional comparison with that orbit here.

## D001 — the early reductions matter for March 2026

For S002102 and H407552 I used nine remeasured DECam exposures, six additional exposures in 2014–2019 and two candidate positions on 12 and 23 March 2026. The remeasurements use a local PS1 DR2 plate. I omitted the two records spanning exposure 193617 and counted no Cerro Tololo exposure twice under W84 and 807.

| Earlier data used for the forecast | Fit rows | RMS on the 2026 pair |
| --- | ---: | ---: |
| Primary extraction through 2019 | 15 | 0.275″ |
| Second extraction of the same images, including the test pair | 15 | 0.459″ |
| Original MPC positions on the same nine early exposures plus the six additions | 15 | 10.471″ |
| Twelve original MPC positions plus the six additions | 18 | 10.084″ |

The primary 17-position joint fit gives 0.076″ RMS. Exposure 1465473 helped select the search offset for 1462155. Both reductions use the same pixels. The result measures sensitivity to astrometry and selection, so I would keep the 2026 extension provisional. The parent also credits Cerati's GCT0247 for the earlier arc.

## Data boundaries

The observatory codes identify the facilities. The supporting tables distinguish MPC observations, comparison measurements and alternative reductions. Rows in different reductions of an exposure must never be combined as separate observations. The plot shows the S252 test without Subaru, L012's weaker rows and the primary D001 forecast.

## Reproduce the orbit test

The [shared replay script](https://github.com/macrogrants/skydex/blob/main/findings/followups/decam-etno-psdn01/code/rubin-rl00jyk-orbit-test/replay.py) uses the [gravity integrator](https://github.com/macrogrants/skydex/blob/main/findings/code/mifflin-decam-subaru-links/gravity.c) from my earlier SkyDex entry. From a Linux checkout, place [DE440s](https://ssd.jpl.nasa.gov/ftp/eph/planets/bsp/de440s.bsp) at the repository root. Use a C compiler and Python with NumPy, SciPy, Astropy, astropy-iers-data, pyerfa and jplephem. Run the command in Reproduce.

The script fits six barycentric state components with equal weights per coordinate, allowing for light time and observatory motion. It compares each prediction with the measured position in the local tangent plane. RMS here means the square root of the mean squared two-dimensional separation. The script checks the integration step and reproduces the signed offsets in the attached table. The test uses existing astrometry and does not repeat the image reductions.

I used OpenAI Codex for calculations, checks and drafting.
