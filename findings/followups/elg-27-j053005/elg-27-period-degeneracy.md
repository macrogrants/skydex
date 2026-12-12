---
parent: elg-27-j053005
id: elg-27-period-degeneracy
title: Two viable periods for ELG-27 and a spectroscopic test
kind: follow-up
author: Rohan Bhatt (@risingmoonscholar)
date: '2026-12-12'
summary: Both periods fit 70 Gaia transits. Clipping outlying CCD measurements strengthens the preference for the short orbit. Spectra can distinguish them.
coords:
  ra_deg: 82.5195935876079
  dec_deg: -63.63009438902329
  epoch_mjd: 57936.375
evidence:
- label: Gaia DR4
  value: 4757064961993784576 · 618 CCDs in 70 transits
- label: Along-scan agreement
  value: 63/70 within 1σ · median difference 0.041 mas
- label: If companion light is negligible
  value: ≈2.6 or ≈0.19 M☉ · K₁ ≈33 or ≈2 km/s
images:
  figure: findings/followups/elg-27-j053005/assets/elg-27-period-degeneracy/hero.webp
  figure_caption: Unclipped models and nominal velocities. The band spans ±1 transit error. Within-transit clipping raises Δχ² (long minus short) from +0.4 to +5.4–7.7.
  cutout: findings/followups/elg-27-j053005/assets/elg-27-period-degeneracy/cutout.webp
  cutout_label: 2MASS Kₛ (UMass and IPAC/Caltech, NASA/NSF) via CDS HiPS2FITS · north up, east left · cyan ring at the Gaia position
  fov_arcsec: 90
  scale_label: 10″
  crosshair: false
reproduce:
  command: python3 -I findings/followups/elg-27-j053005/code/elg-27-period-degeneracy/verify_orbit.py
  files:
  - path: findings/followups/elg-27-j053005/code/elg-27-period-degeneracy/verify_orbit.py
    label: Standard-library orbit verifier
  - path: findings/followups/elg-27-j053005/code/elg-27-period-degeneracy/results.json
    label: CCD measurements, transit fits, clipping and deletion tests
  data_inputs: ESA Gaia DR4 EpochAstrometryGoldenSample, source 4757064961993784576
plot:
  mode: scatter
  x_label: Days since J2010.0 TCB
  y_label: Along-scan residual (mas)
  y_ref: 0
  series:
  - label: 89.54 d
    style: points
    color: '#0284c7'
    points:
    - - 1770.592205
      - 0.134827
      - 0.080738
    - - 1799.75635
      - -0.124438
      - 0.085544
    - - 1799.83038
      - -0.085018
      - 0.077853
    - - 1832.984029
      - 0.061549
      - 0.088588
    - - 1894.946539
      - -0.074658
      - 0.091048
    - - 1957.659227
      - -0.034163
      - 0.092088
    - - 2021.375261
      - 0.005292
      - 0.080443
    - - 2021.449279
      - 0.051317
      - 0.086025
    - - 2050.190171
      - 0.008068
      - 0.085541
    - - 2085.34417
      - -0.027429
      - 0.082172
    - - 2115.082967
      - -0.024428
      - 0.07625
    - - 2115.156965
      - -0.064967
      - 0.079521
    - - 2148.386525
      - 0.018374
      - 0.07779
    - - 2177.300798
      - 0.080822
      - 0.07599
    - - 2210.527482
      - -0.093517
      - 0.078388
    - - 2237.767419
      - -0.049696
      - 0.076922
    - - 2272.563676
      - -0.108767
      - 0.076476
    - - 2299.055782
      - -0.116454
      - 0.087601
    - - 2335.526928
      - 0.156942
      - 0.081317
    - - 2363.019319
      - 0.005281
      - 0.086947
    - - 2399.419739
      - 0.051595
      - 0.087901
    - - 2399.49377
      - -0.048708
      - 0.090209
    - - 2463.212805
      - -0.045807
      - 0.076768
    - - 2492.951312
      - -0.029573
      - 0.089071
    - - 2554.595081
      - -0.011388
      - 0.081734
    - - 2554.669082
      - -0.086191
      - 0.083862
    - - 2588.144851
      - -0.028505
      - 0.079427
    - - 2615.118607
      - 0.05957
      - 0.077866
    - - 2615.192611
      - 0.062751
      - 0.079838
    - - 2650.34034
      - 0.058011
      - 0.081434
    - - 2650.414352
      - 0.01466
      - 0.084832
    - - 2676.832646
      - 0.067349
      - 0.084019
    - - 2676.90661
      - -0.04151
      - 0.09235
    - - 2741.296303
      - 0.036181
      - 0.083969
    - - 2741.370296
      - -0.014928
      - 0.08654
    - - 2777.521653
      - -0.023005
      - 0.079738
    - - 2841.240861
      - 0.072325
      - 0.080508
    - - 2870.729065
      - 0.015801
      - 0.07838
    - - 2870.803042
      - 0.119466
      - 0.08605
    - - 2903.781928
      - -0.086384
      - 0.080032
    - - 2903.958107
      - -0.068965
      - 0.086349
    - - 2931.946649
      - -0.03419
      - 0.083397
    - - 2932.020646
      - -0.031345
      - 0.083658
    - - 2965.745441
      - -0.022964
      - 0.081531
    - - 2965.921631
      - -0.066636
      - 0.08432
    - - 2992.486367
      - 0.062342
      - 0.090074
    - - 3028.207729
      - 0.068418
      - 0.084261
    - - 3054.876234
      - 0.144047
      - 0.079317
    - - 3054.950231
      - -0.07368
      - 0.079825
    - - 3155.566326
      - -0.09538
      - 0.081801
    - - 3155.640358
      - 0.091847
      - 0.089049
    - - 3185.129855
      - -0.107753
      - 0.088443
    - - 3219.035376
      - -0.068851
      - 0.078073
    - - 3219.109409
      - 0.163698
      - 0.086167
    - - 3248.523569
      - 0.059674
      - 0.080136
    - - 3281.501836
      - -0.01891
      - 0.078921
    - - 3281.575865
      - 0.087787
      - 0.081971
    - - 3309.314819
      - -0.040505
      - 0.085984
    - - 3370.030106
      - 0.053729
      - 0.085732
    - - 3432.919731
      - 0.048699
      - 0.080725
    - - 3432.993769
      - 0.098638
      - 0.077077
    - - 3494.221952
      - -0.013931
      - 0.082431
    - - 3530.118196
      - 0.053516
      - 0.087473
    - - 3557.338245
      - 0.111025
      - 0.083397
    - - 3557.412279
      - 0.110047
      - 0.085791
    - - 3592.91435
      - -0.006422
      - 0.086291
    - - 3592.988351
      - 0.040651
      - 0.084615
    - - 3618.780421
      - 0.092997
      - 0.101415
    - - 3653.28061
      - 0.090396
      - 0.081038
    - - 3653.354614
      - 0.054822
      - 0.081464
  - label: 1,363.37 d
    style: points
    color: '#e77929'
    points:
    - - 1770.592205
      - 0.098283
      - 0.080738
    - - 1799.75635
      - -0.076028
      - 0.085544
    - - 1799.83038
      - -0.038206
      - 0.077853
    - - 1832.984029
      - 0.043846
      - 0.088588
    - - 1894.946539
      - -0.104327
      - 0.091048
    - - 1957.659227
      - 0.033915
      - 0.092088
    - - 2021.375261
      - -0.014039
      - 0.080443
    - - 2021.449279
      - 0.033406
      - 0.086025
    - - 2050.190171
      - 0.013233
      - 0.085541
    - - 2085.34417
      - -0.006528
      - 0.082172
    - - 2115.082967
      - -0.077857
      - 0.07625
    - - 2115.156965
      - -0.11617
      - 0.079521
    - - 2148.386525
      - -0.014508
      - 0.07779
    - - 2177.300798
      - 0.07108
      - 0.07599
    - - 2210.527482
      - -0.108183
      - 0.078388
    - - 2237.767419
      - -0.039431
      - 0.076922
    - - 2272.563676
      - -0.103887
      - 0.076476
    - - 2299.055782
      - 0.004275
      - 0.087601
    - - 2335.526928
      - 0.104237
      - 0.081317
    - - 2363.019319
      - 0.104006
      - 0.086947
    - - 2399.419739
      - 0.114731
      - 0.087901
    - - 2399.49377
      - 0.015564
      - 0.090209
    - - 2463.212805
      - -0.049421
      - 0.076768
    - - 2492.951312
      - 0.022066
      - 0.089071
    - - 2554.595081
      - -0.051308
      - 0.081734
    - - 2554.669082
      - -0.124241
      - 0.083862
    - - 2588.144851
      - -0.045718
      - 0.079427
    - - 2615.118607
      - 0.102221
      - 0.077866
    - - 2615.192611
      - 0.106797
      - 0.079838
    - - 2650.34034
      - 0.034212
      - 0.081434
    - - 2650.414352
      - -0.010311
      - 0.084832
    - - 2676.832646
      - 0.0042
      - 0.084019
    - - 2676.90661
      - -0.10388
      - 0.09235
    - - 2741.296303
      - 0.049283
      - 0.083969
    - - 2741.370296
      - -0.002956
      - 0.08654
    - - 2777.521653
      - -0.082284
      - 0.079738
    - - 2841.240861
      - 0.105694
      - 0.080508
    - - 2870.729065
      - -0.016773
      - 0.07838
    - - 2870.803042
      - 0.08488
      - 0.08605
    - - 2903.781928
      - -0.035199
      - 0.080032
    - - 2903.958107
      - -0.015615
      - 0.086349
    - - 2931.946649
      - 0.00869
      - 0.083397
    - - 2932.020646
      - 0.010553
      - 0.083658
    - - 2965.745441
      - 0.026402
      - 0.081531
    - - 2965.921631
      - -0.013735
      - 0.08432
    - - 2992.486367
      - 0.038628
      - 0.090074
    - - 3028.207729
      - 0.107559
      - 0.084261
    - - 3054.876234
      - 0.06489
      - 0.079317
    - - 3054.950231
      - -0.151485
      - 0.079825
    - - 3155.566326
      - -0.078649
      - 0.081801
    - - 3155.640358
      - 0.107805
      - 0.089049
    - - 3185.129855
      - -0.082942
      - 0.088443
    - - 3219.035376
      - -0.167986
      - 0.078073
    - - 3219.109409
      - 0.062666
      - 0.086167
    - - 3248.523569
      - 0.105704
      - 0.080136
    - - 3281.501836
      - -0.105808
      - 0.078921
    - - 3281.575865
      - -0.001178
      - 0.081971
    - - 3309.314819
      - -0.064142
      - 0.085984
    - - 3370.030106
      - 0.087468
      - 0.085732
    - - 3432.919731
      - 0.040845
      - 0.080725
    - - 3432.993769
      - 0.090543
      - 0.077077
    - - 3494.221952
      - -0.063339
      - 0.082431
    - - 3530.118196
      - 0.037587
      - 0.087473
    - - 3557.338245
      - 0.039211
      - 0.083397
    - - 3557.412279
      - 0.040413
      - 0.085791
    - - 3592.91435
      - 0.044285
      - 0.086291
    - - 3592.988351
      - 0.09171
      - 0.084615
    - - 3618.780421
      - -0.035838
      - 0.101415
    - - 3653.28061
      - 0.059581
      - 0.081038
    - - 3653.354614
      - 0.022344
      - 0.081464
---

I recover the ~89.6 d orbit [@pharaouk reported for ELG-27](https://skydex.org/elg-27-j053005) (ESA: 89.640 ± 0.174 d; `nss_masses`: 2.57 [2.20–3.02] M☉). My **89.54 d** refit and a **1,363.4 d** alias agree within 1σ along Gaia’s scan angles on 63/70 transits; their frequency offset (1/89.54 − 1/1363.4 ≈ 1/95.8 d⁻¹) sits next to Gaia’s 96.1 d scan-law beat.

## Fit sensitivity and prior listings

Both orbits remain viable (58 dof). Refitting inverse-variance transit means (0.030 mas floor in quadrature) after within-transit MAD clipping (σ = 1.4826 × MAD, recomputed per pass) strengthens the short-orbit preference (positive Δχ² favours 89.54 d):

| Clip | CCDs | χ² short | χ² long | Δχ² |
|---|---:|---:|---:|---:|
| All AGIS | 618 | 54.52 | 54.91 | +0.39 |
| 5σ | 609 | 53.45 | 60.10 | +6.65 |
| 3σ | 593 | 54.58 | 59.93 | +5.35 |
| 3σ twice | 585 | 53.71 | 61.38 | +7.67 |

ELG-27 has `astro_scanangle_ampl35_over_error = 11.54`, above [ESA’s recommended cut of 5](https://arxiv.org/abs/2612.04623) for P < 1 yr (§2.6), though real orbits can also project onto scan harmonics (adding 3rd/5th harmonics gives Δχ² = +4.2 and shifts the short fit to e = 0.63, 1.60 M☉). Prior listings already flagged these cautions: [Fowdar (4 Dec 2026)](https://doi.org/10.5281/zenodo.24819951) excluded it on the scan-angle cut, [ethanrjames3-afk](https://doi.org/10.5281/zenodo.24810179) dropped it for eccentricity error ≥0.1 (listing a bias-corrected 2.575 M☉), and [Russell (9 Dec 2026)](https://doi.org/10.5281/zenodo.25017586) flagged it in a short-period alias band and omitted it from his 61-star FGK list. None claims a confirmed black hole.

## Velocity test

Assuming negligible companion light, a 0.922 M☉ primary and ESA’s tentative parallax bias correction, the unclipped fits imply **≈2.6 vs ≈0.19 M☉** and **K₁ ≈33 vs ≈2 km/s** (short-orbit 68% ranges: M₂ ≈2.4–3.2 M☉, K₁ ≈27–46 km/s, 26–41 d between extrema). Gaia has no usable epoch velocities.

@pharaouk already proposed two-epoch spectroscopy, which also separates both periods. Because ~40 cycles by 2027 accumulate ±7 d of period uncertainty (±11 d, or 0.12 cycle 1σ, combined in quadrature with ±8.8 d epoch error), **three spectra ~4 weeks apart** guarantee ≥0.9 K₁ (~30 km/s) at any starting phase on the nominal short orbit versus ≤4 km/s over the entire long orbit (3-week gaps guarantee ≈18 km/s).

Run `python3 -I verify_orbit.py` beside `results.json` to reproduce all clipping and linear fits.
