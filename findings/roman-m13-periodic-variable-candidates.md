---
id: roman-m13-periodic-variable-candidates
name: 'M13 field: 27 variable-star candidates from two Roman time series'
batch_count: 27
short_description: 27 uncatalogued variable-star candidates near M13 in Roman 82-second photometry; 17 have periods of 31 min to 8.5 h
claim: 'Two Roman F146 time series of the globular cluster M13 (17.5 h on 2026-10-02 and 16.7 h on 2026-11-04/05) contain 27 variable-star candidates that are in none of the variable-star catalogues that
  could be queried and are not rows of earlier Skydex tables: 11 seen on both dates and confirmed on the star in the pixels, 6 seen on one date and confirmed on the star in the pixels, and 10 seen on both
  dates in the catalogue photometry but not localised. 17 have a measured period (31 min to 8.5 h); the other 10 vary on both dates without a period that a 17-hour series can fix. The clearest is a 5.60-hour
  binary with minima of 19 and 16 percent, 5.2 arcsec from the star Clement lists as the non-variable V3. All are candidates: one filter, two dates, no spectra.'
claim_type: new discovery
status: candidate
kind: variable-star-candidates
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-11'
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/roman-m13-periodic-variable-candidates/r037922_mean.webp
    label: M13-R037922 (F146 18.5, 5.60 h binary) · F146 mean of 24 + 24 exposures
  - src: findings/assets/roman-m13-periodic-variable-candidates/r037922_diff.webp
    label: M13-R037922 (F146 18.5, 5.60 h binary) · brightest-phase minus faintest-phase mean (24 + 24 exposures) · white = light that varies
  - src: findings/assets/roman-m13-periodic-variable-candidates/r164440_mean.webp
    label: M13-R164440 (F146 17.9, 57.85 min) · F146 mean of 24 + 24 exposures
  - src: findings/assets/roman-m13-periodic-variable-candidates/r164440_diff.webp
    label: M13-R164440 (F146 17.9, 57.85 min) · brightest-phase minus faintest-phase mean (24 + 24 exposures) · white = light that varies
  - src: findings/assets/roman-m13-periodic-variable-candidates/r370521_mean.webp
    label: M13-R370521 (F146 20.9, 5.56 h binary, one date) · F146 mean of 24 + 24 exposures
  - src: findings/assets/roman-m13-periodic-variable-candidates/r370521_diff.webp
    label: M13-R370521 (F146 20.9, 5.56 h binary, one date) · brightest-phase minus faintest-phase mean (24 + 24 exposures) · white = light that varies
  - src: findings/assets/roman-m13-periodic-variable-candidates/r344388_mean.webp
    label: M13-R344388 (F146 22.8, 64.9 min, one date) · F146 mean of 24 + 24 exposures
  - src: findings/assets/roman-m13-periodic-variable-candidates/r344388_diff.webp
    label: M13-R344388 (F146 22.8, 64.9 min, one date) · brightest-phase minus faintest-phase mean (24 + 24 exposures) · white = light that varies
  cutout_label: Roman WFI F146 · staring visit of 2026-11-04/05 · N up, E left, 6 arcsec across · each star at the centre · black specks are pixels flagged by the pipeline
  crosshair: true
  fov_arcsec: 6.0
  scale_label: 1" (9.4 Roman pixels)
  figure: findings/assets/roman-m13-periodic-variable-candidates/fold_tiers_AB.webp
  figure_caption: 'Binned F146 light curves of the 17 candidates confirmed on the star in the pixels (first 11: both dates; last 6: one date). Blue: 2026-10-02; orange: 2026-11-04/05. Stars with a measured
    period are folded on it (phase on the x axis); the others are shown against time, the two dates side by side. Each panel has its own vertical scale, in percent.'
coords:
  ra_deg: 250.372364
  dec_deg: 36.468013
  epoch_mjd: 61348.8
identifiers:
- M13 (NGC 6205) field, Roman program 1055
- M13-R037922 (lead object; ICRS 250.372364 +36.468013; Gaia DR3 1328058111890176768 lies 0.11 arcsec away, G 19.21)
- M13-R164440, M13-R344388, M13-R370521 (the other three stars shown)
- Names M13-Rnnnnnn are the project's own running numbers, not catalogue designations
summary_rows:
- label: candidates
  value: 27 (tiers 11 / 6 / 10)
  dim: both dates and on the star in the pixels / one date and on the star / both dates, not localised
- label: with a period
  value: 17 of 27
  dim: 31 min to 8.5 h; longer than 10.7 h cannot be recovered from 17-hour series
- label: searched
  value: 193,151 and 172,512 stars
  dim: F146 about 17.5 to 25; 116,493 on both dates; one exposure of 66 s every 82 s
- label: lead object
  value: 5.602 h, minima 19 and 16 %
  dim: M13-R037922, F146 18.5; pixel S/N 77; the one star whose two-date period is unique
- label: chance pairs expected
  value: 0.15 of 33
  dim: two-date list, from pairing each star with a different star of the other date
- label: known variables recovered
  value: 6 of 6 SX Phe stars
  dim: V37, V46, V47, V50, V55, V56; also both real Gaia eclipsing binaries, one only through a list added after unblinding; RR Lyrae and Cepheids are saturated
- label: already in Skydex tables
  value: 5 recovered, not counted
  dim: two gain an orbital period here; listed separately
- label: colour test of the variability
  value: none
  dim: single filter; other filters have 12 to 16 exposures and give colours only
viewer_data:
  export_pill: '27 variable-star candidates near M13 · lead: a 5.60-hour binary seen on both dates'
  plot:
    mode: scatter
    x_label: Orbital phase of M13-R037922 (period 336.13 min; two cycles shown)
    y_label: Flux change (percent, F146)
    y_ref: 0
    legend_pos: bottom-right
    series:
    - label: M13-R037922, 2026-10-02 (dithered visit)
      color: '#257de0'
      style: points
      points:
      - - 0.0125
        - -12.364
        - 0.388
      - - 0.0375
        - -10.804
        - 0.464
      - - 0.0625
        - -7.596
        - 0.58
      - - 0.0875
        - -4.873
        - 0.706
      - - 0.1125
        - -1.42
        - 0.366
      - - 0.1375
        - 1.22
        - 0.571
      - - 0.1625
        - 3.219
        - 0.606
      - - 0.1875
        - 4.902
        - 0.836
      - - 0.2125
        - 7.367
        - 0.488
      - - 0.2375
        - 7.077
        - 0.669
      - - 0.2625
        - 6.061
        - 0.426
      - - 0.2875
        - 6.79
        - 0.492
      - - 0.3125
        - 5.735
        - 0.659
      - - 0.3375
        - 4.237
        - 0.446
      - - 0.3625
        - 1.611
        - 0.369
      - - 0.3875
        - -0.582
        - 0.417
      - - 0.4125
        - -2.084
        - 0.386
      - - 0.4375
        - -4.802
        - 0.585
      - - 0.4625
        - -7.281
        - 0.424
      - - 0.4875
        - -8.598
        - 0.577
      - - 0.5125
        - -9.593
        - 0.434
      - - 0.5375
        - -8.145
        - 0.553
      - - 0.5625
        - -6.584
        - 0.583
      - - 0.5875
        - -4.431
        - 0.529
      - - 0.6125
        - -1.87
        - 0.502
      - - 0.6375
        - 0.347
        - 0.424
      - - 0.6625
        - 2.868
        - 0.427
      - - 0.6875
        - 4.907
        - 0.686
      - - 0.7125
        - 7.215
        - 0.484
      - - 0.7375
        - 8.637
        - 0.573
      - - 0.7625
        - 8.458
        - 0.71
      - - 0.7875
        - 9.23
        - 0.459
      - - 0.8125
        - 7.02
        - 0.637
      - - 0.8375
        - 4.098
        - 0.776
      - - 0.8625
        - 1.884
        - 0.463
      - - 0.8875
        - -1.016
        - 0.658
      - - 0.9125
        - -4.872
        - 0.817
      - - 0.9375
        - -8.556
        - 0.737
      - - 0.9625
        - -11.317
        - 0.572
      - - 0.9875
        - -12.609
        - 0.57
      - - 1.0125
        - -12.364
        - 0.388
      - - 1.0375
        - -10.804
        - 0.464
      - - 1.0625
        - -7.596
        - 0.58
      - - 1.0875
        - -4.873
        - 0.706
      - - 1.1125
        - -1.42
        - 0.366
      - - 1.1375
        - 1.22
        - 0.571
      - - 1.1625
        - 3.219
        - 0.606
      - - 1.1875
        - 4.902
        - 0.836
      - - 1.2125
        - 7.367
        - 0.488
      - - 1.2375
        - 7.077
        - 0.669
      - - 1.2625
        - 6.061
        - 0.426
      - - 1.2875
        - 6.79
        - 0.492
      - - 1.3125
        - 5.735
        - 0.659
      - - 1.3375
        - 4.237
        - 0.446
      - - 1.3625
        - 1.611
        - 0.369
      - - 1.3875
        - -0.582
        - 0.417
      - - 1.4125
        - -2.084
        - 0.386
      - - 1.4375
        - -4.802
        - 0.585
      - - 1.4625
        - -7.281
        - 0.424
      - - 1.4875
        - -8.598
        - 0.577
      - - 1.5125
        - -9.593
        - 0.434
      - - 1.5375
        - -8.145
        - 0.553
      - - 1.5625
        - -6.584
        - 0.583
      - - 1.5875
        - -4.431
        - 0.529
      - - 1.6125
        - -1.87
        - 0.502
      - - 1.6375
        - 0.347
        - 0.424
      - - 1.6625
        - 2.868
        - 0.427
      - - 1.6875
        - 4.907
        - 0.686
      - - 1.7125
        - 7.215
        - 0.484
      - - 1.7375
        - 8.637
        - 0.573
      - - 1.7625
        - 8.458
        - 0.71
      - - 1.7875
        - 9.23
        - 0.459
      - - 1.8125
        - 7.02
        - 0.637
      - - 1.8375
        - 4.098
        - 0.776
      - - 1.8625
        - 1.884
        - 0.463
      - - 1.8875
        - -1.016
        - 0.658
      - - 1.9125
        - -4.872
        - 0.817
      - - 1.9375
        - -8.556
        - 0.737
      - - 1.9625
        - -11.317
        - 0.572
      - - 1.9875
        - -12.609
        - 0.57
    - label: M13-R037922, 2026-11-04/05 (staring visit)
      color: '#f47230'
      style: points
      points:
      - - 0.0125
        - -9.284
        - 0.185
      - - 0.0375
        - -8.286
        - 0.221
      - - 0.0625
        - -5.827
        - 0.184
      - - 0.0875
        - -3.703
        - 0.244
      - - 0.1125
        - -0.744
        - 0.223
      - - 0.1375
        - 1.443
        - 0.308
      - - 0.1625
        - 3.917
        - 0.393
      - - 0.1875
        - 6.179
        - 0.262
      - - 0.2125
        - 7.527
        - 0.172
      - - 0.2375
        - 7.815
        - 0.324
      - - 0.2625
        - 8.396
        - 0.269
      - - 0.2875
        - 7.171
        - 0.193
      - - 0.3125
        - 5.988
        - 0.259
      - - 0.3375
        - 3.73
        - 0.235
      - - 0.3625
        - 1.452
        - 0.28
      - - 0.3875
        - -1.533
        - 0.247
      - - 0.4125
        - -3.896
        - 0.265
      - - 0.4375
        - -6.664
        - 0.346
      - - 0.4625
        - -9.397
        - 0.227
      - - 0.4875
        - -11.427
        - 0.147
      - - 0.5125
        - -11.726
        - 0.135
      - - 0.5375
        - -10.572
        - 0.132
      - - 0.5625
        - -8.293
        - 0.28
      - - 0.5875
        - -5.395
        - 0.354
      - - 0.6125
        - -2.753
        - 0.325
      - - 0.6375
        - -0.117
        - 0.311
      - - 0.6625
        - 2.144
        - 0.263
      - - 0.6875
        - 4.276
        - 0.252
      - - 0.7125
        - 6.433
        - 0.254
      - - 0.7375
        - 7.017
        - 0.352
      - - 0.7625
        - 7.51
        - 0.196
      - - 0.7875
        - 7.382
        - 0.285
      - - 0.8125
        - 6.32
        - 0.282
      - - 0.8375
        - 4.101
        - 0.258
      - - 0.8625
        - 2.308
        - 0.304
      - - 0.8875
        - 0.099
        - 0.324
      - - 0.9125
        - -2.807
        - 0.205
      - - 0.9375
        - -5.557
        - 0.267
      - - 0.9625
        - -7.641
        - 0.143
      - - 0.9875
        - -8.976
        - 0.221
      - - 1.0125
        - -9.284
        - 0.185
      - - 1.0375
        - -8.286
        - 0.221
      - - 1.0625
        - -5.827
        - 0.184
      - - 1.0875
        - -3.703
        - 0.244
      - - 1.1125
        - -0.744
        - 0.223
      - - 1.1375
        - 1.443
        - 0.308
      - - 1.1625
        - 3.917
        - 0.393
      - - 1.1875
        - 6.179
        - 0.262
      - - 1.2125
        - 7.527
        - 0.172
      - - 1.2375
        - 7.815
        - 0.324
      - - 1.2625
        - 8.396
        - 0.269
      - - 1.2875
        - 7.171
        - 0.193
      - - 1.3125
        - 5.988
        - 0.259
      - - 1.3375
        - 3.73
        - 0.235
      - - 1.3625
        - 1.452
        - 0.28
      - - 1.3875
        - -1.533
        - 0.247
      - - 1.4125
        - -3.896
        - 0.265
      - - 1.4375
        - -6.664
        - 0.346
      - - 1.4625
        - -9.397
        - 0.227
      - - 1.4875
        - -11.427
        - 0.147
      - - 1.5125
        - -11.726
        - 0.135
      - - 1.5375
        - -10.572
        - 0.132
      - - 1.5625
        - -8.293
        - 0.28
      - - 1.5875
        - -5.395
        - 0.354
      - - 1.6125
        - -2.753
        - 0.325
      - - 1.6375
        - -0.117
        - 0.311
      - - 1.6625
        - 2.144
        - 0.263
      - - 1.6875
        - 4.276
        - 0.252
      - - 1.7125
        - 6.433
        - 0.254
      - - 1.7375
        - 7.017
        - 0.352
      - - 1.7625
        - 7.51
        - 0.196
      - - 1.7875
        - 7.382
        - 0.285
      - - 1.8125
        - 6.32
        - 0.282
      - - 1.8375
        - 4.101
        - 0.258
      - - 1.8625
        - 2.308
        - 0.304
      - - 1.8875
        - 0.099
        - 0.324
      - - 1.9125
        - -2.807
        - 0.205
      - - 1.9375
        - -5.557
        - 0.267
      - - 1.9625
        - -7.641
        - 0.143
      - - 1.9875
        - -8.976
        - 0.221
reproduce:
  command: sh findings/code/roman-m13-periodic-variable-candidates/run_all.sh
  files:
  - path: findings/code/roman-m13-periodic-variable-candidates/objects.csv
    label: 'The 27 candidates: position, F146, period and error, per-date amplitude and minima, shape, membership, neighbours, pixel test, alias penalty, tier'
  - path: findings/code/roman-m13-periodic-variable-candidates/independent_recoveries.csv
    label: The 5 stars already in published Skydex tables, same columns
  - path: findings/code/roman-m13-periodic-variable-candidates/excluded.csv
    label: The 21 other stars of the periodic lists and why each is not counted
  - path: findings/code/roman-m13-periodic-variable-candidates/lightcurves_tierA.csv
    label: Light curves of the 11 tier A stars, both dates
  - path: findings/code/roman-m13-periodic-variable-candidates/lightcurves_tierB.csv
    label: Light curves of the 6 tier B stars
  - path: findings/code/roman-m13-periodic-variable-candidates/lightcurves_tierC.csv
    label: Light curves of the 10 tier C stars
  - path: findings/code/roman-m13-periodic-variable-candidates/lightcurves_recovered.csv
    label: Light curves of the 5 recovered stars and of M13-D231348
  - path: findings/code/roman-m13-periodic-variable-candidates/fold_tier_C.webp
    label: Binned folded light curves of the tier C stars
  - path: findings/code/roman-m13-periodic-variable-candidates/fold_recovered.webp
    label: Binned folded light curves of the recovered stars
  - path: findings/code/roman-m13-periodic-variable-candidates/candidates_final.csv
    label: All 53 stars of the periodic lists with every measured column, catalogue matches and vetting level
  - path: findings/code/roman-m13-periodic-variable-candidates/pixel_vetting_periodic.csv
    label: 'Pixel-level photometry of each star and date: amplitude, signal-to-noise, centroid of the varying flux, peak-pixel fraction'
  - path: findings/code/roman-m13-periodic-variable-candidates/bycatch_dips_final.csv
    label: Single dips (by-product), including M13-D231348 on both dates
  - path: findings/code/roman-m13-periodic-variable-candidates/gaia_dr3_shortperiod_check.csv
    label: Gaia DR3 short-period variables of the field against the Roman series (by-product)
  - path: findings/code/roman-m13-periodic-variable-candidates/v55_roman_only.txt
    label: 'Roman-only period of V55: per-date fits, alias comb and chi-square differences (by-product)'
  - path: findings/code/roman-m13-periodic-variable-candidates/known_recovery.csv
    label: 'Every catalogued variable of the field: on a detector, searched, flagged, in which list'
  - path: findings/code/roman-m13-periodic-variable-candidates/xmatch_periodic.csv
    label: Catalogue matches of the 53 stars, one column per catalogue
  - path: findings/code/roman-m13-periodic-variable-candidates/efficiency.txt
    label: Injection-recovery tables for sinusoids and eclipses (and for the other selections of the same search)
  - path: findings/code/roman-m13-periodic-variable-candidates/datamap.txt
    label: What the release contains for program 1055
  - path: findings/code/roman-m13-periodic-variable-candidates/cuts_frozen_20261211T224959Z.json
    label: Cuts as frozen before the lists were read, with the tuning history and the dated amendments
  - path: findings/code/roman-m13-periodic-variable-candidates/minor_tables.txt
    label: Counts, thresholds, vetoed frequency bins, recovery summary, precision, astrometry, V55 alias table, query logs with controls, VSX live matches, Transient Name Server mirror check, Skydex match,
      positions read from Deras et al. 2019
  - path: findings/code/roman-m13-periodic-variable-candidates/assets.json
    label: Metadata of the cutouts
  - path: findings/code/roman-m13-periodic-variable-candidates/plot_series.json
    label: The plotted points
  - path: findings/code/roman-m13-periodic-variable-candidates/make_entry.py
    label: Assembles this entry
  - path: findings/code/roman-m13-periodic-variable-candidates/run_all.sh
    label: Command sequence
  - path: findings/code/roman-m13-periodic-variable-candidates/cuts.json
    label: Cuts file read by the scripts
  - path: findings/code/roman-m13-periodic-variable-candidates/common.py
    label: Bucket access and shared constants
  - path: findings/code/roman-m13-periodic-variable-candidates/calcut.py
    label: Range-request reader for calibrated images
  - path: findings/code/roman-m13-periodic-variable-candidates/vizier.py
    label: Catalogue query helpers
  - path: findings/code/roman-m13-periodic-variable-candidates/pixlib.py
    label: Cutouts, aperture and difference photometry
  - path: findings/code/roman-m13-periodic-variable-candidates/perlib.py
    label: Light-curve access, sinusoid fits, two-date coherent fit, shape measures
  - path: findings/code/roman-m13-periodic-variable-candidates/lcsearch.py
    label: Detrending and search statistics
  - path: findings/code/roman-m13-periodic-variable-candidates/01_build_lc.py
    label: Light-curve matrices from the per-exposure catalogues
  - path: findings/code/roman-m13-periodic-variable-candidates/01b_quicklook.py
    label: First look at precision
  - path: findings/code/roman-m13-periodic-variable-candidates/02_known_variables.py
    label: Positive-control list of known variables
  - path: findings/code/roman-m13-periodic-variable-candidates/02b_coadd_colors.py
    label: Colours from the other filters
  - path: findings/code/roman-m13-periodic-variable-candidates/02c_extra_catalogues.py
    label: Additional catalogue tables
  - path: findings/code/roman-m13-periodic-variable-candidates/02d_retry_catalogues.py
    label: Second attempt at the tables not served, through every mirror
  - path: findings/code/roman-m13-periodic-variable-candidates/03_search.py
    label: 'Per-set search: events, flares, periodograms, controls, injections'
  - path: findings/code/roman-m13-periodic-variable-candidates/03_run_all.py
    label: Runs the 36 sets
  - path: findings/code/roman-m13-periodic-variable-candidates/04_select.py
    label: Applies the frozen cuts
  - path: findings/code/roman-m13-periodic-variable-candidates/04b_tune.py
    label: Tuning on controls and injections only
  - path: findings/code/roman-m13-periodic-variable-candidates/05_startable.py
    label: Star table and two-date matching
  - path: findings/code/roman-m13-periodic-variable-candidates/05b_efficiency.py
    label: Injection efficiency
  - path: findings/code/roman-m13-periodic-variable-candidates/06_variables.py
    label: 'Periodic lists: two-date replication, displaced-pair control, single-date lists'
  - path: findings/code/roman-m13-periodic-variable-candidates/08_datamap.py
    label: Data map
  - path: findings/code/roman-m13-periodic-variable-candidates/09_vet_periodic.py
    label: Pixel-level test of periodic candidates
  - path: findings/code/roman-m13-periodic-variable-candidates/10_candidates.py
    label: Periods, amplitudes, shapes, colours, membership
  - path: findings/code/roman-m13-periodic-variable-candidates/11_crossmatch.py
    label: Catalogue cross-match with a control for each path
  - path: findings/code/roman-m13-periodic-variable-candidates/11b_vsx_live.py
    label: AAVSO VSX live cones with control
  - path: findings/code/roman-m13-periodic-variable-candidates/12_final_tables.py
    label: Status, grouping and vetting level
  - path: findings/code/roman-m13-periodic-variable-candidates/13_figures.py
    label: Figures
  - path: findings/code/roman-m13-periodic-variable-candidates/14_known_limits.py
    label: Roman limits for catalogued short-period variables
  - path: findings/code/roman-m13-periodic-variable-candidates/15_entry_tables.py
    label: Counting rules, tiers, per-date depths, neighbours for this entry
  - path: findings/code/roman-m13-periodic-variable-candidates/16_entry_assets.py
    label: Light-curve tables, fold figures, plot series and cutouts of this entry
  - path: findings/code/roman-m13-periodic-variable-candidates/17_v55.py
    label: Roman-only period of V55
  - path: findings/code/roman-m13-periodic-variable-candidates/12b_inline_tables.py
    label: 'Table steps first typed inline, collected so they can be re-run: dip by-catch, Gaia short-period check, Skydex columns, leftover lists'
  - path: findings/code/roman-m13-periodic-variable-candidates/19_entry_bundle.py
    label: Collects the attached files
  repo: null
  data_inputs: 'Roman WFI commissioning program 1055 (M13), 720 F146 exposures of 2026-10-02 and 728 of 2026-11-04/05, plus 12 to 16 exposures in each of seven other filters: L4 per-exposure catalogues
    and L2 calibrated images in the public bucket s3://stpubdata/roman/public/1055/ (anonymous HTTPS, range requests). The light-curve matrices (14 GB) are rebuilt by steps 1 to 3 and are not attached.'
credit:
  observed_by: NASA Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1055 'CAR-912 Time series of a second crowded field' (PI Thomas Barclay); data processed and served by
    the Roman Science Operations Center at STScI (MAST).
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1055 (M13)
  release: First public commissioning release; bucket contents as of 2026-12-11
  usage_rules: Public, non-proprietary data served from the STScI public bucket. Cutouts are derived from the public L2 images.
known_check:
  date: '2026-12-12'
  sources:
  - Every path below was first run on a known object (the SX Phe star V55 = V1580 Her unless stated) and returned it. Match radius 3 arcsec for catalogued variables; "catalogued" means within 0.6 arcsec
  - 'Clement catalogue of variable stars in globular clusters, M13 file (updates to October 2025; it incorporates Kopacki et al. 2003 and 2005, Osborn et al. 2017 and 2019, Deras et al. 2019 and Violat-Bordonau
    2022 to 2024): no candidate within 3 arcsec. M13-R037922 is 5.2 arcsec from V3 (Ludendorff 135), which the catalogue lists as CST, that is, not variable, and a member'
  - 'AAVSO VSX: VizieR copy B/vsx on 2026-12-11 and the live interface on 2026-12-12 (5 arcsec cones around all 53 stars of the lists; control V1580 Her returned): the 14 stars it returns had all been set
    aside already (catalogued variables, their close neighbours, and the catalogued Gaia binary among the recoveries); none of the 27'
  - 'Deras et al. 2019 (MNRAS 486, 2791): the VizieR table J/MNRAS/486/2791 was not served by any of eight mirrors on 2026-12-12, so the arXiv preprint 1903.01572v1 was read instead. Its variable table
    has no row for V3; none of the 27 candidates or 5 recoveries is within 6 arcsec of any of the 73 positions printed in the paper (variables, the 15 candidates C1 to C15, and 18 Gaia DR2 RR Lyrae); the
    same match returns V55, V56 and V57 at 0.1 to 0.2 arcsec'
  - 'GCVS; Gaia DR3 variability tables (classifier results and variability summary; control: own row); ZTF periodic variables (Chen et al. 2020); ATLAS variables (Heinze et al. 2018); Catalina (Drake et
    al. 2014); Pan-STARRS RR Lyrae (Sesar et al. 2017); Kopacki et al. 2003; Chandra CSC2; 4XMM-DR13; ATNF pulsars: none within 3 arcsec of the 27'
  - 'SIMBAD: a 0.75-degree dump taken through the TAP service on 2026-12-11 and a live cone on the control: no object of a variable type within 3 arcsec of the 27'
  - 'Transient Name Server, checked through the public copy held by the Fink broker (current to 2026-12-10; control AT 2026amvp returned): nothing within 5 arcsec. The Transient Name Server itself refuses
    scripted requests and was not queried directly'
  - 'Skydex position index (commit e307c097 of 2026-12-12 03:22 UTC, 500 findings; control V55 returned): none of the 27 within 10 arcsec of any entry or table row. Five other stars of the lists are rows
    of roman-j164117-363601-transit-like-eclipses and roman-m13-hot-jupiter-occurrence-limit and are listed as recoveries; V55 is the subject of roman-m13-v55-period-correction'
  - 'NOT CHECKED: Ofek et al. 2020 (J/MNRAS/499/5782; not served by any of eight mirrors on 2026-12-11 and 12); ASAS-SN variables (II/366; the query returned no rows and no control object was returned,
    so it counts as not checked); SIMBAD and VizieR at CDS Strasbourg directly (HTTP 404 and no answer on both days; mirrors were used); published Hubble time-series studies of the M13 core, which were
    not searched by position; the AAVSO VSX live interface refused scripted requests on 2026-12-11 and answered on 2026-12-12'
  result: 'None of the 27 is a catalogued variable, transient or Skydex entry in the services that could be reached. That is "not in the catalogues that could be queried", not a proof that no one has seen
    them: ground-based studies of M13 reach the brighter ones in the core, and their unpublished or unreachable tables were not seen.'
reported_to: not yet
---

## Evidence

These are candidates. Everything rests on one filter (F146) and two dates 33 days apart; there are no spectra and no second-filter light curves.

**Data.** Roman program 1055 observed the globular cluster M13 in F146 on 2026-10-02 (720 exposures of 66 s over 17.5 h, a 72-step sub-pixel dither repeated ten times; cluster centre on detector 2) and on 2026-11-04/05 (728 exposures over 16.7 h, staring to 0.15 pixel; cluster centre on detector 14). One exposure every 82 s. The light curves come from the per-exposure catalogues of the release (PSF and aperture fluxes); 193,151 stars on the first date and 172,512 on the second were searched for periodic signals, 116,493 of them on both dates. Scatter per exposure is 0.6 to 0.9 percent at F146 18 to 21, 1.3 percent at 22, 2.3 percent at 23 and 4.5 percent at 24.

**Selection, fixed before the lists were read.** The cuts were frozen at 2026-12-11 22:49:59 UTC, tuned only on controls and injected signals. A star enters the two-date list when its strongest periodogram peak is found on both dates at the same frequency within 0.6 cycles per day and above a power threshold (9 below 6 cycles per day, 11 above). The thresholds were set with a control in which each star of one date is paired with a different, displaced star of the other date: that control gives 0.15 chance pairs for a list of 33. A single-date list (power at least 30 above 6 cycles per day, 60 below, with the frequency bins where many stars peak together vetoed) gave 33 entries (20 and 13 on the two dates, several of them also in the two-date list) and none in time-scrambled data. One list was added after unblinding (amendment A1, 2026-12-11 22:53 UTC): single-date peaks of power at least 100 inside the vetoed bins, because the known contact binary V57 had been lost to the veto. That list has no control-based false-alarm estimate; the two stars it contributes here both passed the pixel test.

**Pixel test.** For every star of the lists, cutouts of the calibrated images were fetched and a difference photometry made in a 3-pixel aperture. "Confirmed in the pixels" means the same frequency is found there with a signal-to-noise ratio of at least 6. "On the star" means the centroid of the varying flux lies within 0.7 pixel of the star (staring date preferred; the dithered date shows registration residuals). The rule for "on the star" was changed after the pixel results had been seen (amendment A2, 2026-12-12 01:55 UTC): the first version failed known isolated variables. Sources whose light sits in one pixel (peak-pixel fraction above 0.6) are detector artefacts of the staring date and are not counted.

**Counting.** Of the 53 stars in the lists, 11 are catalogued variables or lie within 3 arcsec of one, 3 repeat the signal of a brighter neighbour (for two of them a catalogued variable), 6 are single-pixel sources, 1 was seen on one date only and not confirmed in the pixels, and 5 are already rows of published Skydex tables (one of those is also a catalogued Gaia binary). That leaves 27:

- **Tier A, 11 stars:** on both dates in the catalogue photometry, confirmed in the pixels on at least one date, varying flux on the star.
- **Tier B, 6 stars:** on one date only, confirmed in the pixels and on the star. All six fall outside the other date's detector footprint (beyond an edge or in a gap between detectors), so the other date neither confirms nor contradicts them. Two come from the list added after unblinding.
- **Tier C, 10 stars:** on both dates in the catalogue photometry, but the pixel test is below a signal-to-noise ratio of 6 (seven stars), finds a different frequency 1.6 pixels off the star (M13-R038848), is blocked by saturated pixels (M13-R097146), or puts the varying flux 1.8 pixels away (M13-R001622).

Seventeen have a measured period. The other ten are not periodic variables in any demonstrated sense: seven vary smoothly on a time scale comparable to the 17-hour series on both dates, two show deep eclipses on one date, and one shows a single eclipse on each date.

**Tier A**

| Name | RA, Dec (deg) | F146 | Period (min) | Semi-amplitude, date 0 / date 1 (%) | Minima, date 0 / date 1 (%) | Shape | Member | Neighbour | Pixel S/N | Next alias |
|---|---|---|---|---|---|---|---|---|---|---|
| M13-R164440 | 250.62863, +36.39488 | 17.88 | 57.85 ± 0.13 | 0.82 / 0.83 | – | SX Phe-like | yes | 3.21", blend risk low | 9.6 / 16.9 | 0.7 |
| M13-R088249 | 250.42788, +36.46105 | 17.92 | not measured | 1.29 / 0.94 | – | other: slow, no period | no Gaia motion | 0.60", blend risk moderate | 9.0 / 18.6 | – |
| M13-R037922 | 250.37236, +36.46801 | 18.48 | 336.13 ± 0.21 (2 × the periodogram period) | 9.25 / 8.97 | 18.9 and 15.4 / 18.5 and 16.1 | contact or ellipsoidal binary | no Gaia motion | 0.78", blend risk moderate | 48.5 / 77.4 | 17.2 |
| M13-R232652 | 250.31090, +36.45361 | 20.55 | 512.06 ± 3.80 (2 × the periodogram period) | 0.64 / 0.63 | 1.6 and 0.9 / 1.6 and 1.1 | contact or ellipsoidal binary | no Gaia motion | 2.06", blend risk low | 8.8 / 9.3 | 0.3 |
| M13-R220542 | 250.22068, +36.36003 | 20.71 | not measured | 0.41 / 0.57 | – | other: slow, no period | no Gaia motion | 2.76", blend risk low | 3.8 / 6.8 | – |
| M13-R233491 | 250.29091, +36.41860 | 21.00 | not measured | 1.92 / 1.91 | – | other: slow, no period | no Gaia motion | 0.91", blend risk low | 21.6 / 26.7 | – |
| M13-R068995 | 250.39669, +36.50309 | 21.31 | 165.98 ± 0.51 | 1.19 / 1.24 | – | other: sinusoid of 2.5 h or more | no Gaia motion | 0.83", blend risk high | 9.9 / 12.2 | 0.1 |
| M13-R003283 | 250.48208, +36.28569 | 21.60 | 227.54 ± 2.12 | 0.62 / 0.59 | – | other: sinusoid of 2.5 h or more | no Gaia motion | 0.93", blend risk moderate | 5.3 / 6.1 | 0.1 |
| M13-R056546 | 250.37417, +36.42781 | 21.85 | 220.17 ± 2.37 | 0.85 / 0.67 | – | other: sinusoid of 2.5 h or more | no Gaia motion | 0.53", blend risk high | 6.5 / 5.6 | 0.2 |
| M13-R235681 | 250.22659, +36.40976 | 21.92 | not measured | 3.35 / 3.05 | one eclipse per date: 29.8 / 26.9 | detached eclipsing | no Gaia motion | 2.75", blend risk low | 13.0 / 13.1 | – |
| M13-R214600 | 250.76715, +36.53519 | 23.10 | not measured | 1.38 / 0.95 | – | other: slow, no period | no Gaia motion | 1.92", blend risk low | 6.6 / 2.9 | – |

**Tier B**

| Name | RA, Dec (deg) | F146 | Period (min) | Semi-amplitude, date 0 / date 1 (%) | Minima, date 0 / date 1 (%) | Shape | Member | Neighbour | Pixel S/N | Next alias |
|---|---|---|---|---|---|---|---|---|---|---|
| M13-R279888 | 250.15207, +36.54810 | 16.65 | not measured | 8.29 / – | – | eclipsing, deep | no | 4.00", blend risk low | 14.8 / – | – |
| M13-R206548 | 250.72209, +36.39620 | 18.61 | not measured | 11.40 / – | – | eclipsing, deep | no | 2.30", blend risk low | 14.9 / – | – |
| M13-R299428 | 249.95337, +36.50208 | 19.18 | 378.16 ± 1.73 (2 × the periodogram period) | 1.62 / – | 3.5 and 2.8 / – | contact or ellipsoidal binary | no Gaia motion | 3.95", blend risk low | 13.5 / – | – |
| M13-R370521 | 250.50467, +36.45110 | 20.94 | 333.47 ± 0.83 (2 × the periodogram period) | – / 2.91 | – / 7.6 and 5.3 | contact or ellipsoidal binary | no Gaia motion | 0.54", blend risk moderate | – / 27.7 | – |
| M13-R200756 | 250.79549, +36.24420 | 21.41 | 490.89 ± 4.86 (2 × the periodogram period) | 0.84 / – | 2.1 and 1.2 / – | contact or ellipsoidal binary | yes | 4.85", blend risk low | 6.6 / – | – |
| M13-R344388 | 250.93328, +36.85630 | 22.76 | 64.95 ± 0.05 | – / 5.60 | – | short sinusoid, nature open | no Gaia motion | 1.26", blend risk low | – / 31.5 | – |

**Tier C**

| Name | RA, Dec (deg) | F146 | Period (min) | Semi-amplitude, date 0 / date 1 (%) | Minima, date 0 / date 1 (%) | Shape | Member | Neighbour | Pixel S/N | Next alias |
|---|---|---|---|---|---|---|---|---|---|---|
| M13-R097146 | 250.40929, +36.46116 | 17.32 | not measured | 0.61 / 0.54 | – | other: slow, no period | no Gaia motion | 0.59", blend risk moderate | – / – | – |
| M13-R038848 | 250.45744, +36.44439 | 17.47 | 63.51 ± 0.36 | 0.17 / 0.15 | – | SX Phe-like | yes | 1.47", blend risk low | 3.4 / 7.8 | 0.1 |
| M13-R035393 | 250.46539, +36.44624 | 18.31 | 430.00 ± 9.68 | 0.35 / 0.30 | – | other: sinusoid of 2.5 h or more | no | 0.93", blend risk low | 3.8 / 4.1 | 0.0 |
| M13-R001622 | 250.37153, +36.35123 | 20.30 | not measured | 0.52 / – | – | other: slow, no period | no Gaia motion | 1.27", blend risk low | 7.1 / 11.4 | – |
| M13-R041338 | 250.36087, +36.44362 | 20.54 | not measured | 0.32 / 0.23 | – | other: slow, no period | no | 1.02", blend risk low | 3.9 / 5.0 | – |
| M13-R040294 | 250.50006, +36.44733 | 20.90 | 70.47 ± 0.37 | 0.67 / 0.28 | – | short sinusoid, nature open | yes | 1.01", blend risk low | 5.1 / 1.7 | 0.0 |
| M13-R190405 | 250.56046, +36.56918 | 21.63 | 402.65 ± 3.01 (2 × the periodogram period) | 0.57 / 0.67 | 1.7 and 1.0 / 1.6 and 1.3 | contact or ellipsoidal binary | no Gaia motion | 2.75", blend risk low | 5.1 / 5.4 | 0.1 |
| M13-R092415 | 250.36859, +36.47094 | 21.70 | 279.76 ± 6.50 | 0.39 / 0.36 | – | other: sinusoid of 2.5 h or more | no Gaia motion | 0.44", blend risk high | 3.3 / 2.3 | 0.1 |
| M13-R139708 | 250.39074, +36.55509 | 22.13 | 348.49 ± 15.48 | 0.42 / 0.56 | – | other: sinusoid of 2.5 h or more | no Gaia motion | 1.19", blend risk low | 1.0 / 4.5 | 0.1 |
| M13-R104128 | 250.36122, +36.45045 | 22.79 | 30.93 ± 0.07 | 0.50 / 0.65 | – | short sinusoid, nature open | no Gaia motion | 0.45", blend risk high | 1.3 / 2.1 | 0.1 |

Columns: semi-amplitude is that of a sinusoid at the periodogram period, as a percentage of the star's own flux. "Minima" are the depths of the deeper and the shallower minimum when the light curve is folded on twice the periodogram period, for the stars whose alternate minima differ. "Pixel S/N" is the signal-to-noise ratio of the strongest signal within 3 cycles per day of that frequency in the difference photometry on each date; confirmation also requires the frequencies to agree. "Next alias" is the chi-square penalty of the next-best two-date alias, in units of the reduced chi-square of the best fit.

**Lead object.** M13-R037922 (F146 18.48; 2.4 arcmin from the centre) has a continuous double-wave light curve with minima of 18.9 and 15.4 percent on the first date and 18.5 and 16.1 percent on the second, period 336.13 ± 0.21 min from the two dates separately. The pixel test finds the same signal at a signal-to-noise ratio of 48 and 77, centred 0.01 pixel from the star on the staring date. It is the only star for which the two dates fix a single coherent period: half-period frequency 8.5682 ± 0.0001 cycles per day, next alias worse by 17 in chi-square. It lies 5.2 arcsec from Ludendorff 135, the star called V3, which the Clement catalogue lists as non-variable; a star 4 to 5 magnitudes fainter with a 20 percent variation cannot account for a historical report of variability in V3, and nothing here bears on V3 itself. A neighbour 1.8 magnitudes fainter lies 0.78 arcsec away.

## Measured

- Positions (Roman catalogue, ICRS; agreement with Gaia 13 mas or better, scatter 18 to 24 mas), F146 magnitudes, periods and errors, semi-amplitudes and minima per date, pixel-level amplitudes and centroids, nearest neighbours: in the tables above and in `objects.csv`.
- Period errors are from the two dates fitted separately and combined (delta chi-square of 1 after scaling to a reduced chi-square of 1). They assume one stable sinusoid and white noise.
- Proper-motion membership exists only for the nine stars with a Gaia DR3 motion: four members (M13-R164440, R200756, R038848, R040294) and four non-members (R279888, R206548, R035393, R041338); R037922 has a Gaia position but no motion. The other 18 are too faint or too crowded for Gaia.
- Blind recovery of known variables with the same lists: all six catalogued SX Phe stars on the detectors (V37, V46, V47, V50, V55 in the two-date list; V56 on one date); the Gaia DR3 eclipsing binary 1328105390891312896 (0.558 d); V57 (0.285 d contact binary) only through the list added after unblinding. RR Lyrae stars and Cepheids are saturated.
- Injected sinusoids are recovered at about 0.9 when the semi-amplitude exceeds 0.8 times the per-exposure scatter (about 0.5 between 0.4 and 0.8 times for periods under 2.7 h, less above) for periods of 5 min to 10.7 h, and at 0.15 or less for longer periods.

## Inferred

- **Shape classes are descriptions of the light curve, not classifications of the star.** "Contact or ellipsoidal binary" means a continuous double wave with unequal minima (M13-R037922, R232652, R299428, R370521, R200756, R190405). "SX Phe-like" is used only for the two short-period sinusoids that are proper-motion members in the blue-straggler magnitude range (M13-R164440, 57.85 min; M13-R038848, 63.5 min with a semi-amplitude of only 0.16 percent and no pixel confirmation). The three other short-period sinusoids are too faint or too far out to be SX Phe stars of M13: R344388 (F146 22.8, 34 arcmin out, 65 min, 5.6 percent), R104128 (F146 22.8, 31 min, the weakest signal of the list) and R040294.
- M13-R040294 (F146 20.9, Gaia G 19.02, BP−RP −0.60, a member) would be a hot star below the horizontal branch if the 70.5-min signal is its own. That is not shown: the pixel test does not confirm it (signal-to-noise 5.1 and 1.7), the amplitude differs between the dates (0.67 and 0.28 percent), and its phase relative to the nearby SX Phe star V37 changes between the dates.
- The single sinusoids of 2.8 to 7.2 h (six stars) may be ellipsoidal or contact binaries at twice the period, or rotation; the data do not say which.
- M13-R220542 is very red (F062−F158 = 5.4) and varies slowly on both dates; no class is offered.

## By-product 1: M13-D231348, two eclipses of different depth (not counted)

A proper-motion member at 250.26354 +36.47534 (F146 20.17) shows one eclipse on each date: 12.1 percent deep, 0.83 h wide, centred MJD 61315.746 on the first date; 26.3 percent deep, 1.0 h wide, centred MJD 61348.745 on the second. Both are confirmed in the pixels on the star (3983 ± 107 nJy at 0.34 pixel; 8186 ± 52 nJy at 0.01 pixel). The period is unknown; if the two are the primary and secondary eclipse of one detached pair, the separation of 32.999 d is a half-integer number of orbits for a circular orbit. The first event is already a row of the published tables of `roman-m13-hot-jupiter-occurrence-limit` (wfi11_d0_1370, depth 11.1 percent); what is added here is the second, deeper event.

## By-product 2: sixteen Gaia DR3 short-period variables that are constant in Roman (not counted)

The Gaia DR3 variability tables hold 20 sources in this field with a catalogue period under 1 d, a Gaia amplitude of at least 0.1 mag and an unsaturated Roman counterpart (F146 fainter than 17.6). All lie within 5.8 arcmin of the cluster centre, at G 16.8 to 20.7; they are classed as eclipsing binaries (12) or RR Lyrae stars (8), with periods of 0.21 to 0.89 d and Gaia amplitudes of 0.12 to 0.77 mag. Two are real and serve as controls: Gaia DR3 1328104669336332544 (= V57; G 18.42, ECL, 0.2854 d; Roman range 421 mmag) and Gaia DR3 1328105390891312896 (G 18.75, ECL, 0.5582 d; Roman range 372 mmag). Of the other 18, 16 (8 classed as eclipsing, 8 as RR Lyrae) have a Roman counterpart within 0.3 arcsec of matching brightness, and none of them varies: the 2nd-to-98th percentile range of 16-minute means is 11 to 19 mmag on each date, and a sinusoid at the catalogue period or half of it has a semi-amplitude of 1.7 mmag or less. The other two have Roman counterparts 1.9 mag fainter than Gaia's G, so the match is doubtful, and they are not counted. Each 17-hour series covers 1.05 to 3.4 cycles of each of the 16 catalogue periods, so no phase goes unobserved if those periods are right. Identifiers, G magnitudes, classes, periods and Roman limits are in `gaia_dr3_shortperiod_check.csv`.

The likely cause is crowding in Gaia's epoch photometry near the cluster core; that was not demonstrated here. Three of the 16 (Gaia DR3 1328056939364066176, 1328057424702341120 and 1328057733938742528) were already reported as showing no variability by Deras et al. 2019 (their Table 4, on the Gaia DR2 RR Lyrae list); for those this is a confirmation, not a new result.

## By-product 3: V55, a Roman-only period (not counted)

This is an independent, Roman-only measurement that confirms the alias diagnosis of the existing Skydex entry `roman-m13-v55-period-correction` by Valentin Horner (@ValXp); it makes no claim against their value. That entry found that the catalogue period of the SX Phe star V55 (V1580 Her), 58.3272 min, is a one-cycle-per-day alias and gave 56.0576 min from ZTF and Roman together. From the two Roman series alone: 25.776 ± 0.034 cycles per day on the first date and 25.737 ± 0.020 on the second, weighted mean 55.928 ± 0.038 min. The catalogue period is excluded by Roman alone (chi-square worse by about 1500 in units of the reduced chi-square). In a coherent fit across the 33.29-day gap the aliases are 0.03004 cycles per day apart (3.9 s in period); the best is 55.928 min, its neighbours at 55.863 and 55.994 min are worse by 0.02 and 3.5, and the alias nearest the existing entry's value, 56.059 min, two steps away, is worse by about 12 (19 at exactly 56.05759 min). Roman alone cannot settle between adjacent aliases, and the formal preference for the shorter value rests on white-noise errors and a single stable sinusoid, neither of which was tested; years of ZTF data constrain the period far better than two 17-hour windows.

## Independent recoveries of stars already in published Skydex tables (not counted)

| Name | F146 | Period here (min) | Minima, date 0 / date 1 (%) | Row in the published tables | What this search adds |
|---|---|---|---|---|---|
| M13-R035845 | 18.49 | 571.9 ± 2.5 | 5.0 and 3.2 / 4.3 and 2.9 | wfi02_d0_16718 (depth 4.2 %) | an orbital period (published row: one 4.2 % event, no period) |
| M13-R230405 | 18.75 | 803.3 ± 5.1 | 35.0 and 25.9 / 34.0 and 25.2 | wfi11_d0_427 (depth 33.1 %) | nothing new: this is the catalogued Gaia DR3 eclipsing binary 1328105390891312896 (0.5582 d = 803.9 min), used as a control |
| M13-R220662 | 20.79 | 600.4 ± 3.4 | 11.1 and 8.2 / 12.9 and 8.0 | wfi10_d0_848 (depth 13.5 %) | an orbital period (published row: one 13.5 % event, no period) |
| M13-R257646 | 22.03 | not measured (one eclipse per date) | 8.5 and 0.3 / 7.3 and 0.5 | wfi12_d0_1850 (depth 8.5 %) | nothing: cross-reference only; it is the subject of roman-j164117-363601-transit-like-eclipses |
| M13-R390552 | 23.46 | 198.7 ± 0.4 | – / 37.1 and 32.6 | wfi15_d1_14108 (depth 35.5 %, period 3.3046 h) | an independent period (published: 3.3046 h = 198.28 min) and the unequal alternate eclipses (35.5 and 30.0 %) |

## Confidence

The signals of tier A and tier B are measured twice by independent photometry (catalogue fluxes and pixel differences) and, for tier A, on two dates and two detectors; a detector artefact or a blend with a neighbouring variable is unlikely for them, but a blend with an unresolved variable inside the same PSF is not excluded. Tier C rests on the catalogue photometry alone: the two-date control says about 0.15 of 33 such pairs arise by chance, but that control does not test for a variable neighbour leaking into both dates, and three tier C stars have a neighbour within 0.6 arcsec. Periods are secure to the quoted errors only as single-date values; except for M13-R037922 the exact two-date period is one of several aliases. The classes are the least secure part.

## Left out

- **No colour test of the variability.** The series is in one filter. The other seven filters have 12 to 16 exposures each and give mean colours only.
- **Date-to-date offset.** Magnitudes on the second date are 0.08 to 0.21 mag fainter than on the first for the same stars, detector by detector; this was not corrected, so amplitudes are given relative to each date's own median and long-term changes between the dates are not interpreted.
- **Aliases and long periods.** With two series 33.29 d apart, coherent periods are ambiguous at steps of 0.03004 cycles per day; the next alias is worse by less than 1 in chi-square for every star except M13-R037922 (17). Periods above 10.7 h are essentially not recoverable (injected sinusoids: 0.15 or less).
- **Bright stars.** Stars brighter than about F146 17.5 are saturated; the RR Lyrae stars, Cepheids and red giants of M13 are not in the search.
- **The flare candidate of the same search** is not in this entry.
- **Not examined:** 420 stars whose flux differs between the two dates, 85 sources catalogued on one date only, and 9 single dips without a pixel check (listed in `bycatch_dips_final.csv`).
- **Catalogues not reached:** Ofek et al. 2020 and the VizieR table of Deras et al. 2019 (not served by any mirror on 2026-12-11 and 12; the Deras preprint was read instead), ASAS-SN (query returned nothing and no control passed), SIMBAD and VizieR at CDS Strasbourg directly (mirrors used). The AAVSO VSX live interface refused scripted requests on 2026-12-11 and answered on 2026-12-12; both it and the VizieR copy were used. Hubble time-series studies of the M13 core were not searched.
- **No query for minor planets** was made; a moving object would not repeat at one position on two dates, which covers tiers A and C but not tier B.

## Open questions

- Do the tier A binaries share the cluster's motion? None has a Gaia proper motion; the Roman astrometry of the two dates, 33 days apart, is too short a baseline.
- Is M13-R344388, a 5.6 percent sinusoid of 65 min on a star of F146 22.8 far from the cluster, a pulsator or a binary at 130 min? A second filter would tell.
- A third visit would remove the alias ambiguity for the short-period stars and give periods for the seven slow variables.
- Is the 70-min signal of M13-R040294 its own or leakage from V37?

## Reproduce

Code and tables are in `findings/code/roman-m13-periodic-variable-candidates/`; `run_all.sh` lists the steps in order. Steps 1 to 6 build the light curves, run the search with its controls and injections, apply the frozen cuts and make the lists; `09_vet_periodic.py` is the pixel test; `10_candidates.py` to `12_final_tables.py` measure periods and shapes and match catalogues; `15_entry_tables.py` applies the counting rules of this entry and `16_entry_assets.py` makes the light-curve tables, figures and cutouts. The light-curve matrices (14 GB) are rebuilt from the public bucket by steps 1 to 3 and are not attached; the light curves of the 27 candidates and of the recovered stars are attached as tables.

## Corrections

None.
