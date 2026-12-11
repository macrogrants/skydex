---
id: clarke-exobelt-opacity-limits-kepler-tess
name: Clarke exobelt opacity limits for 27 transiting planets
batch_count: 27
short_description: No satellite-belt shoulders around 29 Kepler and TESS planets; belt opacity limits from 3e-5 to 4e-2
claim: 'A search of Kepler and TESS transit light curves of 29 planets for the pre-ingress and post-egress absorption of a
  geosynchronous satellite belt (Socas-Navarro 2018) finds none above 3 sigma (316 planet-radius tests against 24 shifted-phase
  controls each) and sets 95 % upper limits on the face-on belt opacity for 27 of them: 1.3e-04 to 1.2e-03 at 6.6 planet radii
  for the giant planets, about 1e-2 to 4e-2 there for small planets near the habitable zone, and down to 3.0e-05 for the largest
  belts.'
claim_type: null-result
status: candidate
kind: technosignature-null-result
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-11'
viewer: data-plot
identifiers:
- Gliese 12 b
- HAT-P-20 b
- KELT-24 b
- KOI-12 b
- KOI-94 d
- Kepler-1389 b
- Kepler-14 b
- Kepler-1652 b
- Kepler-1816 b
- Kepler-289 c
- Kepler-296 f
- Kepler-30 c
- Kepler-422 b
- Kepler-438 b
- Kepler-489 b
- Kepler-725 b
- Kepler-9 b
- Kepler-9 c
- LHS 1140 b
- TOI-1670 c
- TOI-199 b
- TOI-201 b
- TOI-2094 b
- TOI-216.01
- TOI-481 b
- TOI-6002 b
- TOI-700 d
summary_rows:
- label: planets searched
  value: 29 (limits for 27)
  dim: 10 Kepler short cadence, 7 TESS 2-minute, 12 small planets near the habitable zone; 3 more dropped
- label: belt detections
  value: none
  dim: 'largest |z| = 2.8 in 316 tests; threshold 4; controls: 5 of 7566 at z >= 4'
- label: limit at 6.6 planet radii, giants
  value: 1.3e-04 to 1.2e-03
  dim: 95 %, belt half-angle 15 deg; 17 planets
- label: limit at 6.6 planet radii, small
  value: 1.1e-02 to 4.1e-02
  dim: 9 of 12 planets; no constraint for the rest
- label: limit at half the Hill radius
  value: 1.0e-04 to 9.3e-03
  dim: largest prograde-stable belt; 22 planets
- label: comparison
  value: Earth today 3e-13
  dim: Socas-Navarro threshold 1e-4; Sallmen et al. about 1e-2
viewer_data:
  export_pill: No Clarke exobelts; opacity limits for 27 planets
  plot:
    mode: scatter
    x_label: Belt radius (planet radii)
    y_label: log10 of the 95 % upper limit on face-on belt opacity
    x_log: true
    y_ref: -4
    legend_pos: top-right
    series:
    - label: Kepler short cadence, giant planets
      color: '#257de0'
      style: points
      points:
      - - 1.723
        - -2.002
      - - 1.81
        - -1.903
      - - 2.002
        - -1.653
      - - 2.072
        - -1.556
      - - 2.119
        - -2.382
      - - 2.203
        - -2.18
      - - 2.606
        - -2.67
      - - 2.625
        - -1.644
      - - 2.786
        - -2.493
      - - 2.804
        - -1.853
      - - 2.98
        - -2.248
      - - 3.02
        - -2.394
      - - 3.048
        - -2.072
      - - 3.175
        - -2.581
      - - 3.206
        - -2.892
      - - 3.487
        - -2.442
      - - 3.596
        - -3.041
      - - 3.919
        - -2.696
      - - 3.943
        - -3.178
      - - 4.163
        - -2.317
      - - 4.288
        - -3.002
      - - 4.302
        - -2.503
      - - 4.314
        - -2.677
      - - 4.435
        - -2.86
      - - 4.485
        - -2.549
      - - 4.578
        - -2.971
      - - 4.696
        - -3.036
      - - 4.85
        - -3.527
      - - 5.086
        - -2.991
      - - 5.216
        - -3.108
      - - 5.261
        - -3.191
      - - 5.336
        - -2.924
      - - 5.892
        - -3.355
      - - 5.966
        - -3.776
      - - 6.498
        - -2.932
      - - 6.6
        - -3.531
      - - 6.6
        - -2.946
      - - 6.6
        - -3.167
      - - 6.6
        - -3.28
      - - 6.6
        - -3.35
      - - 6.6
        - -3.425
      - - 6.6
        - -2.975
      - - 6.6
        - -2.918
      - - 6.6
        - -3.328
      - - 6.6
        - -3.873
      - - 7.147
        - -3.32
      - - 7.339
        - -3.981
      - - 7.414
        - -3.047
      - - 7.49
        - -3.557
      - - 7.564
        - -3.426
      - - 7.694
        - -3.502
      - - 7.74
        - -3.402
      - - 7.869
        - -2.991
      - - 8.12
        - -3.555
      - - 8.328
        - -3.2
      - - 8.382
        - -3.484
      - - 8.5
        - -3.719
      - - 8.641
        - -3.285
      - - 8.669
        - -3.548
      - - 8.97
        - -3.656
      - - 9.077
        - -3.564
      - - 9.216
        - -3.166
      - - 9.287
        - -3.151
      - - 9.355
        - -3.359
      - - 9.381
        - -3.16
      - - 9.646
        - -3.871
      - - 9.83
        - -3.642
      - - 9.936
        - -3.683
      - - 10.458
        - -3.814
      - - 10.509
        - -3.514
      - - 10.645
        - -3.719
      - - 10.947
        - -4.003
      - - 11.184
        - -3.312
      - - 11.312
        - -3.576
      - - 11.387
        - -3.825
      - - 11.805
        - -3.669
      - - 12.192
        - -3.966
      - - 12.424
        - -4.125
      - - 12.87
        - -3.469
      - - 13.051
        - -3.964
      - - 13.261
        - -3.818
      - - 13.334
        - -3.48
      - - 14.099
        - -4.249
      - - 14.214
        - -4.112
      - - 14.81
        - -3.832
      - - 14.958
        - -4.106
      - - 15.897
        - -3.648
      - - 16.284
        - -3.919
      - - 16.571
        - -4.26
      - - 17.971
        - -3.675
      - - 18.953
        - -3.804
      - - 19.389
        - -4.038
      - - 23.978
        - -3.807
      - - 25.095
        - -3.823
      - - 25.384
        - -4.19
      - - 33.232
        - -4.324
      - - 35.043
        - -3.911
      - - 48.935
        - -3.979
    - label: TESS 2-minute, giant planets
      color: '#f47230'
      style: points
      points:
      - - 1.795
        - -1.526
      - - 2.07
        - -1.597
      - - 2.28
        - -1.625
      - - 2.401
        - -1.786
      - - 2.77
        - -2.162
      - - 3.046
        - -2.264
      - - 3.055
        - -2.316
      - - 3.249
        - -2.208
      - - 3.363
        - -2.318
      - - 3.846
        - -3.054
      - - 3.949
        - -2.666
      - - 4.276
        - -2.721
      - - 4.484
        - -2.793
      - - 4.605
        - -3.259
      - - 4.631
        - -2.647
      - - 4.711
        - -2.742
      - - 5.105
        - -3.066
      - - 5.513
        - -3.46
      - - 5.858
        - -3.086
      - - 6.095
        - -3.126
      - - 6.098
        - -3.126
      - - 6.102
        - -3.564
      - - 6.343
        - -3.165
      - - 6.408
        - -3.384
      - - 6.6
        - -3.225
      - - 6.6
        - -3.641
      - - 6.6
        - -3.215
      - - 6.6
        - -3.413
      - - 6.6
        - -3.03
      - - 6.6
        - -3.169
      - - 6.6
        - -3.205
      - - 7.336
        - -3.285
      - - 7.337
        - -3.657
      - - 7.397
        - -3.485
      - - 8.101
        - -3.311
      - - 8.154
        - -3.386
      - - 8.155
        - -3.758
      - - 8.29
        - -3.628
      - - 8.315
        - -3.204
      - - 8.464
        - -3.487
      - - 8.861
        - -3.004
      - - 9.063
        - -3.484
      - - 9.066
        - -3.863
      - - 9.29
        - -3.758
      - - 9.942
        - -3.508
      - - 10.074
        - -3.581
      - - 10.078
        - -3.967
      - - 10.412
        - -3.873
      - - 10.475
        - -3.446
      - - 10.855
        - -3.731
      - - 11.055
        - -3.605
      - - 11.197
        - -3.677
      - - 11.202
        - -4.073
      - - 11.669
        - -3.993
      - - 11.898
        - -3.286
      - - 12.203
        - -3.694
      - - 12.446
        - -3.762
      - - 12.453
        - -4.173
      - - 12.928
        - -3.651
      - - 13.077
        - -4.123
      - - 13.196
        - -3.669
      - - 13.921
        - -3.966
      - - 14.388
        - -3.997
      - - 14.977
        - -3.869
      - - 15.975
        - -3.548
      - - 16.624
        - -3.877
      - - 17.853
        - -4.191
      - - 18.382
        - -4.014
      - - 18.946
        - -3.673
      - - 20.943
        - -4.067
      - - 21.448
        - -3.734
      - - 22.561
        - -4.136
      - - 22.896
        - -4.385
      - - 26.384
        - -4.231
      - - 28.797
        - -3.83
      - - 29.363
        - -4.518
      - - 38.664
        - -3.926
    - label: Small planets in or near the habitable zone
      color: '#00b894'
      style: points
      points:
      - - 3.681
        - -1.357
      - - 3.913
        - -1.098
      - - 4.385
        - -1.178
      - - 4.472
        - -1.584
      - - 4.557
        - -1.036
      - - 4.658
        - -1.282
      - - 5.011
        - -1.195
      - - 5.025
        - -1.4
      - - 5.155
        - -1.191
      - - 5.405
        - -1.08
      - - 5.433
        - -1.788
      - - 5.474
        - -1.14
      - - 5.488
        - -1.005
      - - 5.545
        - -1.448
      - - 5.751
        - -1.441
      - - 5.759
        - -1.616
      - - 5.777
        - -1.497
      - - 5.833
        - -1.343
      - - 6.6
        - -1.394
      - - 6.6
        - -1.96
      - - 6.6
        - -1.722
      - - 6.6
        - -1.736
      - - 6.6
        - -1.39
      - - 6.6
        - -1.559
      - - 6.6
        - -1.491
      - - 6.6
        - -1.462
      - - 6.6
        - -1.773
      - - 7.759
        - -1.951
      - - 7.934
        - -1.775
      - - 8.539
        - -2.082
      - - 8.766
        - -2.181
      - - 9.061
        - -2.028
      - - 9.122
        - -2.155
      - - 9.151
        - -1.887
      - - 9.257
        - -2.007
      - - 9.537
        - -2.0
      - - 9.759
        - -2.029
      - - 9.922
        - -2.071
      - - 10.724
        - -2.328
      - - 11.465
        - -2.215
      - - 11.644
        - -2.388
      - - 12.44
        - -2.315
      - - 12.608
        - -2.49
      - - 12.687
        - -2.146
      - - 12.984
        - -2.378
      - - 13.782
        - -2.426
      - - 14.822
        - -2.64
      - - 14.917
        - -2.609
      - - 15.466
        - -2.606
      - - 15.901
        - -2.808
      - - 16.568
        - -2.631
      - - 17.078
        - -2.545
      - - 17.426
        - -2.796
      - - 17.59
        - -2.409
      - - 17.758
        - -2.721
      - - 18.212
        - -2.78
      - - 18.771
        - -3.05
      - - 19.916
        - -2.836
      - - 20.542
        - -2.894
      - - 21.317
        - -3.163
      - - 21.653
        - -2.706
      - - 22.426
        - -3.079
      - - 23.445
        - -2.768
      - - 23.648
        - -2.309
      - - 24.625
        - -3.115
      - - 25.545
        - -3.156
      - - 27.285
        - -3.188
      - - 28.576
        - -3.447
      - - 32.188
        - -3.035
      - - 33.715
        - -3.444
      - - 35.829
        - -3.421
      - - 36.187
        - -2.68
      - - 36.241
        - -3.465
      - - 37.34
        - -3.549
      - - 38.309
        - -3.684
      - - 41.519
        - -2.84
      - - 44.189
        - -3.348
      - - 48.301
        - -3.587
      - - 50.255
        - -3.676
      - - 50.688
        - -3.909
      - - 55.373
        - -3.156
      - - 76.203
        - -4.326
      - - 84.733
        - -3.603
reproduce:
  command: sh findings/code/clarke-exobelt-opacity-limits-kepler-tess/run_all.sh
  files:
  - path: findings/code/clarke-exobelt-opacity-limits-kepler-tess/METHOD_2026-12-11.md
    label: Model equations, cuts and pass/fail rules, with dated amendments
  - path: findings/code/clarke-exobelt-opacity-limits-kepler-tess/beltmodel.py
    label: Planet and belt transit models
  - path: findings/code/clarke-exobelt-opacity-limits-kepler-tess/pipeline.py
    label: Windows, masked detrending, planet fit, belt statistic
  - path: findings/code/clarke-exobelt-opacity-limits-kepler-tess/01_targets.py
    label: Target ranking and dynamical radius range
  - path: findings/code/clarke-exobelt-opacity-limits-kepler-tess/02_fetch.py
    label: Light-curve download from the public STScI bucket
  - path: findings/code/clarke-exobelt-opacity-limits-kepler-tess/03_run.py
    label: Real transits, shifted-phase controls, injections
  - path: findings/code/clarke-exobelt-opacity-limits-kepler-tess/04_summary.py
    label: z-scores, limits, figures
  - path: findings/code/clarke-exobelt-opacity-limits-kepler-tess/05_followup.py
    label: Geometry sensitivity, independent reductions, ring comparison
  - path: findings/code/clarke-exobelt-opacity-limits-kepler-tess/run_all.sh
    label: Commands in order
  - path: findings/code/clarke-exobelt-opacity-limits-kepler-tess/limits.csv
    label: 'Every planet, tier and radius: statistic, controls, injection response, limit'
  - path: findings/code/clarke-exobelt-opacity-limits-kepler-tess/limits_key_radii.csv
    label: Per-planet limits at 6.6 planet radii, half the Hill radius and the largest radius
  - path: findings/code/clarke-exobelt-opacity-limits-kepler-tess/planets.csv
    label: Per-planet data and fit summary
  - path: findings/code/clarke-exobelt-opacity-limits-kepler-tess/injections.csv
    label: Injection and recovery
  - path: findings/code/clarke-exobelt-opacity-limits-kepler-tess/targets.csv
    label: Target list with Hill and Roche radii
  repo: null
  data_inputs: 'Kepler short- and long-cadence and TESS 2-minute PDCSAP light curves from the public STScI bucket (stpubdata:
    kepler/public/lightcurves, tess/public/tid); NASA Exoplanet Archive pscomppars and keplernames via TAP, queried 2026-12-11'
credit:
  observed_by: NASA Kepler mission (Kepler Science Operations Center light curves) and NASA TESS mission (SPOC 2-minute light
    curves, MIT/NASA Ames); archived at the Mikulski Archive for Space Telescopes (MAST) at STScI; planet parameters from
    the NASA Exoplanet Archive (Caltech/IPAC)
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)'
data:
  survey: Kepler (prime mission, short and long cadence); TESS (2-minute cadence, sectors available on 2026-12-11)
  release: Kepler DR25 light curves; TESS SPOC light curves as served by MAST on 2026-12-11
  usage_rules: Public NASA mission data, no proprietary period; cite the missions, MAST and the NASA Exoplanet Archive
known_check:
  date: '2026-12-11'
  sources:
  - Papers citing Socas-Navarro (2018, ApJ 855, 110) and Sallmen et al. (2019, AJ 158, 258), listed through OpenAlex (33 and
    14 papers)
  - arXiv listing search for 'exobelt' and 'Clarke belt'
  - Web search for Clarke exobelt searches or limits in Kepler, K2, TESS, CHEOPS, HST or JWST data
  - 'Ring searches read for overlap: Heising et al. 2015, Aizawa et al. 2018, Umetani et al. 2025'
  - 'Skydex index (commit 50672b5, 390 findings): position match of all targets and keyword search'
  result: No published search or limit for Clarke exobelts in any transit data set was found; the two theory papers contain
    simulations only. Flat-ring searches have covered 8 of the Kepler targets (Aizawa et al. 2018) and 4 of the TESS targets
    (Umetani et al. 2025), with no ring found. Skydex has infrared and radio technosignature nulls for six of the host stars,
    none about transit shoulders. ADS full-text search was not run (needs a token); VizieR was unreachable.
reported_to: not yet
---

## Evidence
This is a null result with stated sensitivity. Nothing here is a detection of anything.

- **What was looked for.** Socas-Navarro (2018, ApJ 855, 110) showed that a dense belt of satellites in geosynchronous orbit (a "Clarke exobelt") is a thin cylinder round the planet whose line-of-sight opacity rises as chi0 sec(phi) csc(i) towards its two edges, so that it removes a little starlight before the planet's ingress and after its egress. Every surface element removes chi0 dA of light, so the full belt adds a depth 4 chi0 sin(gamma) (r/R*)^2 and its edge leads the planet by (r - R_p)/v. The model used here adds limb darkening and the fitted impact parameter, as Sallmen, Korpela and Crawford-Taylor (2019, AJ 158, 258) recommend, and compares against a re-fitted planet-only model.
- **Search.** 32 planets were chosen before any light curve was opened (10 Kepler short-cadence giants, 10 TESS giants, 12 small planets with insolation 0.2 to 2 times Earth's). 29 were searched; 3 were dropped (one with no usable windows, one with a single transit, one grazing transit whose radius ratio the fit cannot constrain). Each transit was detrended with a polynomial fitted only outside a mask covering the transit and the whole belt event; a planet-only model was fitted (per-transit times where the signal allows); the belt template was then added at 4 to 11 radii between the fluid Roche limit and the Hill radius.
- **Real versus controls.** 316 planet-radius statistics: none above |z| = 3 (largest +2.8, Kepler-1652 b at 6.6 planet radii; most negative -2.5, TOI-216.01). The z-scores are measured against 24 shifted-phase controls per planet and mask size, in which the real transits were cut out, the fitted planet was injected at another orbital phase and the whole pipeline rerun. Leave-one-out, the controls give 5 of 7566 at z >= 4 and none at z <= -4. Real z-scores have mean -0.14 and standard deviation 0.92.
- **Sign-inverted belts** (extra light) behave the same: none beyond -3.
- **Splits** (odd and even transits, first and second half) were computed for every planet; no radius passed the main threshold, so none was needed to veto anything.
- **Injections.** Planet-plus-belt signals injected into the transit-free light curves at 4 phases, 3 radii per mask size and two strengths, through the whole pipeline: where a limit is quoted, 514 of 556 injections at 6 sigma were recovered above z = 4 (92 %; 98 % expected for a perfectly linear response) and 81 of 556 at 3 sigma (15 %; 16 % expected). Median returned fraction of the injected opacity 0.99.
- **Independent reductions** of the four largest |z| (SAP instead of PDCSAP flux; polynomial order fixed at 2): no |z| grows beyond 2.7.

## Measured
- 95 % upper limits on the face-on belt opacity chi0 (belt half-angle gamma = 15 degrees, belt plane inclined 80 degrees, no sky tilt), for 258 planet-radius pairs in 27 planets; full table in `limits.csv`, per-planet summary in `limits_key_radii.csv`.
- At 6.6 planet radii (the ratio for Earth's belt): 1.3e-4 (Kepler-422 b) to 1.2e-3 (Kepler-9 c) for the 17 giant planets, median 5e-4 (Kepler) and 6e-4 (TESS); 1.1e-2 (TOI-2094 b) to 4.1e-2 (Kepler-296 f) for 9 of the 12 small planets.
- At 0.49 Hill radii (largest prograde-stable belt): 1.0e-4 (TOI-216.01) to 1.2e-3 for 14 giants; 2.8e-4 (Kepler-1816 b) to 9.4e-3 (Gliese 12 b) for 8 small planets (LHS 1140 b 8.9e-4, TOI-700 d 7.7e-4).
- At the largest radius searched (the Hill radius, or a 1-day lead): 3.0e-5 (TOI-216.01) to 1.9e-4 for the giants; 4.7e-5 (Kepler-1816 b) to 1.6e-3 for 9 small planets. These radii are outside the prograde-stable zone.
- No limit below 1e-4 was reached inside the prograde-stable zone for any planet.
- No constraint at any radius: Kepler-440 b and TOI-1452 b. Constraint only at the Hill radius: Kepler-1652 b. No constraint beyond 6.6 planet radii: Kepler-289 c (two transits; 2.4-day masks).
- Data: Kepler short cadence (58.85 s), 4 to 128 transits per planet, 280 to 2650 ppm per point; TESS 120 s, 2 to 72 transits, 370 to 8600 ppm per point; Kepler long cadence (29.4 min) for six small planets, 9 to 38 transits, 250 to 680 ppm per point. Control scatter exceeds the formal error by a median factor 1.5 (0.9 to 79).

## Inferred
- Dynamically allowed radii: fluid Roche limit for 1 g/cm3 satellites to the Hill radius, from archive masses (measured for the giants, mass-radius relation for 9 of the 12 small planets and for Kepler-489 b). A belt at the synchronous radius needs the planet to spin faster than its orbit; inside 0.49 Hill radii the rotation period must be below 0.2 orbital periods. A tidally locked planet has no synchronous orbit at all (the synchronous radius is 1.44 Hill radii), which rules out the configuration drawn for Proxima b and TRAPPIST-1 in the original paper, as Sallmen et al. noted.
- Comparison: Socas-Navarro's estimate for Earth's present belt is chi0 about 3e-13 and his "observable" threshold about 1e-4; Sallmen et al. find about 1e-2 to 2e-2 necessary for JWST. The limits here are 8 to 11 orders of magnitude above Earth's present belt.
- Other geometries (model only, `geometry_sensitivity.csv`): limits scale as sin(15 deg)/sin(gamma); a belt inclined 60 or 90 degrees changes them by less than 10 % for belts smaller than the star; a sky tilt of 23.5 degrees weakens them by 10 to 20 % (up to a factor 2 for belts as large as the star), 45 degrees by a factor 1.5 to 2.5 (5 to 10 at the largest radii).
- Kepler-14 b and Kepler-1652 b are diluted by companion stars; their limits were multiplied by 1.57 and 2.1 (ratio of published to fitted depth).

## Confidence
The absence of a signal above threshold is computed (controls and injections above). The limits are as good as the control scatter estimated from 24 phases (about 15 % uncertain) and the injection response measured at three radii per mask size. Limits for the small planets rest on a response that is not fully linear (belts that block as much light as the planet are partly absorbed by the planet fit); entries where less than half of an injected opacity was returned are given as "no constraint". The model's assumption chi0 << 1 fails above about 0.03, so limits weaker than that are indicative only.

## Left out
- TOI-1130 c (no usable windows after sibling masking), TOI-2134 c (one transit), TOI-2295 b (grazing; dropped after the run, see amendment A8 in the method file).
- Planets whose Roche limit lies outside 0.49 Hill radii (most hot Jupiters) were not eligible: no stable belt exists there.
- K2 (so no TRAPPIST-1, K2-18 b), HST, JWST, CHEOPS and Spitzer data; TESS 20-second data other than through the 2-minute product.
- Roman time series: no deep, well-covered transit was available from the parallel search when this was written.
- Published transit-time catalogues: VizieR was unreachable, so transits were tracked directly in the light curves. Siblings too shallow to track were masked at linear-ephemeris times.

## Open questions
- A stellar-density prior on the transit duration would break the belt-versus-longer-transit degeneracy that leaves the small planets nearly unconstrained at long cadence.
- JWST white-light curves of TRAPPIST-1, LHS 1140 b and K2-18 b would reach lower opacities for small planets; none was examined.
- Belts with a large sky tilt or a wide spread of inclinations are less constrained than the baseline geometry.
- At these opacities a flat ring and a belt cannot be told apart by these data (for the four largest |z| the two one-amplitude models differ by delta chi-square of about 1).

## Reproduce
Code and rules: `findings/code/clarke-exobelt-opacity-limits-kepler-tess/` (`run_all.sh` lists the commands in order; `METHOD_2026-12-11.md` holds the model equations, the rules as written before any residual was examined, and eight dated amendments). Inputs: NASA Exoplanet Archive `pscomppars` (TAP, 2026-12-11) and PDCSAP light curves from the public STScI bucket. Python 3.12 with numpy, scipy, pandas, astropy, batman-package 2.5.3.

## Corrections
None yet.
