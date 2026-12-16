---
id: roman-lmc-wfi01-shallow-dips
name: 22 shallow dimming candidates in the Roman LMC field
batch_count: 22
short_description: Seventeen stars dimmed once and five dimmed twice in 21 hours
claim: A search of 101,313 Roman WFI01 light curves toward the LMC selected 22 candidate transit-like dimmings with fitted depths of 0.71–2.90%, including likely
  blends and stellar eclipses.
claim_type: candidate catalog
kind: transit-like dimming candidates
moving: false
discoverer: David Rubin (@rubind)
discovered_date: '2026-12-15'
viewer: data-plot
images:
  cutout: findings/assets/roman-lmc-wfi01-shallow-dips/cutout.png
  cutout_label: L4 21931 · Roman WFI01 F146 · 2026-11-29 · N up, E left
  fov_arcsec: 0.95
  scale_label: 0.95″ field
  crosshair: true
coords:
  ra_deg: 80.39042822
  dec_deg: -69.46673817
  epoch_mjd: 61373.97453178819
identifiers:
- Roman 1018 WFI01 L4 21931
- Gaia DR3 4657988415980857984
- TIC 729359933
viewer_data:
  export_pill: L4 21931 · 0.71% dip over 4.30 hours
  plot:
    mode: timeseries
    x_label: Hours since MJD 61373.97453 UTC
    y_label: F146 rate (DN/s)
    highlight_x: 12.316
    series:
    - label: L4 21931 · 30 min
      color: '#197d86'
      points:
      - - 0.25573
        - 285.90891
        - 0.78501
      - - 0.73415
        - 285.77864
        - 0.59738
      - - 1.25106
        - 285.97084
        - 0.60384
      - - 1.74609
        - 285.65097
        - 0.57565
      - - 2.22248
        - 285.27716
        - 0.62177
      - - 2.75817
        - 286.43563
        - 0.62177
      - - 3.26685
        - 285.61157
        - 0.68657
      - - 3.73946
        - 286.19036
        - 0.62177
      - - 4.26684
        - 285.80758
        - 0.55613
      - - 4.78329
        - 285.82592
        - 0.55613
      - - 5.2972
        - 286.30368
        - 0.53847
      - - 5.77444
        - 286.25181
        - 0.59738
      - - 6.28607
        - 285.27417
        - 0.84978
      - - 6.80903
        - 285.47979
        - 0.55613
      - - 7.30344
        - 284.84508
        - 0.59738
      - - 7.80035
        - 286.45139
        - 0.64942
      - - 8.33154
        - 284.3964
        - 0.55613
      - - 8.81458
        - 285.34406
        - 0.59738
      - - 9.31756
        - 286.08648
        - 0.57565
      - - 9.83802
        - 285.45498
        - 0.56306
      - - 10.38396
        - 284.88036
        - 0.76734
      - - 10.85479
        - 284.1005
        - 0.55613
      - - 11.34136
        - 283.80464
        - 0.71226
      - - 11.87526
        - 284.22631
        - 0.59738
      - - 12.3795
        - 283.96799
        - 0.62177
      - - 12.8894
        - 283.87215
        - 0.57565
      - - 13.4038
        - 282.99239
        - 0.57565
      - - 13.89441
        - 283.97628
        - 0.57565
      - - 14.43296
        - 285.40131
        - 0.7531
      - - 14.90471
        - 285.57213
        - 0.59738
      - - 15.41004
        - 286.25563
        - 0.59738
      - - 15.9071
        - 286.08217
        - 0.63199
      - - 16.42906
        - 286.19189
        - 0.57565
      - - 16.9384
        - 286.02839
        - 0.57565
      - - 17.44108
        - 286.10583
        - 0.62177
      - - 17.96057
        - 286.21576
        - 0.59738
      - - 18.44285
        - 285.73485
        - 0.68033
      - - 18.94316
        - 286.05687
        - 0.55613
      - - 19.48706
        - 285.37493
        - 0.9
      - - 19.95093
        - 285.00379
        - 0.62177
      - - 20.46673
        - 286.48972
        - 0.57565
      - - 20.9636
        - 286.53623
        - 0.53847
reproduce:
  command: python3 findings/code/roman-lmc-wfi01-shallow-dips/check.py
  files:
  - path: findings/code/roman-lmc-wfi01-shallow-dips/README.md
    label: Column definitions, input hashes and full run instructions
  - path: findings/code/roman-lmc-wfi01-shallow-dips/catalog.csv
    label: All 22 targets, fits, flags and associations
  - path: findings/code/roman-lmc-wfi01-shallow-dips/check.py
    label: Reproduce the plot and split-exposure tests from the CSVs
  - path: findings/code/roman-lmc-wfi01-shallow-dips/curves1.csv
    label: curves1.csv
  - path: findings/code/roman-lmc-wfi01-shallow-dips/curves2.csv
    label: curves2.csv
  - path: findings/code/roman-lmc-wfi01-shallow-dips/curves3.csv
    label: curves3.csv
  - path: findings/code/roman-lmc-wfi01-shallow-dips/curves4.csv
    label: curves4.csv
  - path: findings/code/roman-lmc-wfi01-shallow-dips/epochs.csv
    label: 579 public exposure filenames and midpoints
  - path: findings/code/roman-lmc-wfi01-shallow-dips/ogle_triggers.csv
    label: Eclipsing binary control matches
  - path: findings/code/roman-lmc-wfi01-shallow-dips/sensitivity.csv
    label: Box recovery in 10,800 injection trials
  - path: findings/code/roman-lmc-wfi01-shallow-dips/binning.py
    label: binning.py
  - path: findings/code/roman-lmc-wfi01-shallow-dips/cutout.py
    label: cutout.py
  - path: findings/code/roman-lmc-wfi01-shallow-dips/display.py
    label: display.py
  - path: findings/code/roman-lmc-wfi01-shallow-dips/get_pixels.py
    label: get_pixels.py
  - path: findings/code/roman-lmc-wfi01-shallow-dips/get_remaining.py
    label: get_remaining.py
  - path: findings/code/roman-lmc-wfi01-shallow-dips/inject.py
    label: inject.py
  - path: findings/code/roman-lmc-wfi01-shallow-dips/merge.py
    label: merge.py
  - path: findings/code/roman-lmc-wfi01-shallow-dips/package.py
    label: package.py
  - path: findings/code/roman-lmc-wfi01-shallow-dips/phot.py
    label: phot.py
  - path: findings/code/roman-lmc-wfi01-shallow-dips/pixels.py
    label: pixels.py
  - path: findings/code/roman-lmc-wfi01-shallow-dips/prepare.py
    label: prepare.py
  - path: findings/code/roman-lmc-wfi01-shallow-dips/refine.py
    label: refine.py
  - path: findings/code/roman-lmc-wfi01-shallow-dips/refit.py
    label: refit.py
  - path: findings/code/roman-lmc-wfi01-shallow-dips/scan.py
    label: scan.py
  - path: findings/code/roman-lmc-wfi01-shallow-dips/search.py
    label: search.py
  - path: findings/code/roman-lmc-wfi01-shallow-dips/shuffled.py
    label: shuffled.py
  - path: findings/code/roman-lmc-wfi01-shallow-dips/stripe.py
    label: stripe.py
  - path: findings/code/roman-lmc-wfi01-shallow-dips/verify.py
    label: verify.py
  - path: findings/code/roman-lmc-wfi01-shallow-dips/vet.py
    label: vet.py
  data_inputs: MAST Roman program 1018 WFI01 F146, 579 cal.asdf names in epochs.csv, first L4 catalog and Anderson F146 WFI01 ePSF. README.md gives retrieval links
    and checksums.
credit:
  observed_by: NASA Nancy Grace Roman Space Telescope, WFI program 1018, Crowded Field Time Series (PI Thomas Barclay). Data processed by STScI and served by MAST.
  measured_by: David Rubin (@rubind) with OpenAI Codex, using Jay Anderson’s Roman ePSF library
  found_by: David Rubin (@rubind) with OpenAI Codex. Prior variable-star classifications credited below.
data:
  survey: Roman WFI F146, LMC field, WFI01
  release: Public commissioning data, 2026 November 29–30
  usage_rules: Public MAST data. Derived photometry and a resampled Level 2 cutout are included.
known_check:
  date: '2026-12-16'
  sources:
  - Skydex Roman LMC dip, periodic, slow and rejected candidate tables
  - OGLE-III and OGLE-IV LMC eclipsing catalogs, Gaia DR3, TIC 8.2, VSX, EROS-2, AllWISE, SIMBAD and NED
  - NASA Exoplanet Archive confirmed planets and TOIs
  - arXiv, OpenAlex and Zenodo searches by field, coordinates and selected IDs. ExoFOP and TNS unavailable.
  result: No match within 2 arcsec to the earlier 2,307-source Skydex dip list. 55668 recovers a previously reported eclipsing candidate. Four targets appear in the
    slow-variable table. A known binary lies near 20836. No claim of first discovery or confirmed planets.
reported_to: not yet
---

## Evidence

**L4 21931** faded by 0.71% over 4.30 hours. Even and odd exposures give 0.67% and 0.75% when fit separately with the same event shape. Its uncorrected ePSF light curve gives 0.68%. The deficit in the detector pixels lies 0.07 pixel from the catalog position. The plot shows measured half-hour rates with internal errors. The image shows this same source in the first exposure, before the dip.

**L4 20404** has the strongest single dip by the fitted score. Its two exposure subsets give 1.68% and 1.71%, with the lost light 0.04 pixel from the target. Both checks reuse the images that selected these sources. An unresolved binary could pass both.

We searched 101,313 eligible sources over 21.21 hours. A robust box search triggered 574 single and 187 paired fits across 613 distinct sources. Fitting the original exposures and applying the shape, noise and quality cuts retained 17 singles and five pairs.

* **Known eclipses.** After the blind search, 85 eligible sources matched the [OGLE-IV LMC eclipsing binary catalog](https://ogle.astrouw.edu.pl/ogle/ogle4/OCVS/lmc/ecl/) within 0.4 arcsec. Of these, 46 triggered and none passed the shallow-event cuts. For example, 28507 lies 0.045 arcsec from OGLE-LMC-ECL-48390. Its 42% dip at MJD 61374.52089 falls within a few minutes of the primary predicted from HJD 2460000.7003 and period 0.7835360 d, ignoring the small time-system difference. This checks eclipse detection and timing. The benchmark does not establish sensitivity to planets.
* **Controls.** Searching for brightenings gave 248 single and 27 paired triggers. Zero singles and one pair passed. A common random permutation of the 579 exposure indices yielded one trigger among 101,321 eligible curves and zero survivors even with permissive context checks. Shuffling destroys correlated noise. The one inverted survivor versus 22 dips is a count comparison, not a calibrated false-alarm probability.
* **Sensitivity.** Among 200 injected single 1% dips lasting two hours per brightness interval, the box search recovered 5 at 50–100 DN/s, 79 at 100–300 and 157 at 300–1,000. The 10,800 trials start from extracted fluxes before detrending with fixed masks and comparison modes. They omit image extraction and final cuts, so they measure only screening sensitivity on selected isolated stars.

## Measured

Times are hours after MJD 61373.97453178819 UTC. F146 AB comes from the first L4 PSF flux. Paired events share a fitted depth and duration. Parentheses give conditional 16th–84th percentiles from 120 circular residual resamples in blocks of 14 accepted exposures. The catalog includes sky positions, full timestamps, duration intervals and individual depth checks.

| L4 | F146 AB | Center(s), h | Depth, % | Duration, h | Offset, px | Flags |
|---|---:|---:|---:|---:|---:|---|
| 20404 | 20.64 | 17.03 | 1.70 (1.63–1.80) | 3.79 | 0.04 | none |
| 39839 | 21.55 | 16.28 | 2.56 (2.44–2.74) | 4.05 | 0.16 | none |
| 15066 | 20.25 | 14.37 | 2.20 (2.01–2.44) | 1.99 | 0.05 | weak_flat |
| 30331 | 21.21 | 7.36 | 1.68 (1.59–1.81) | 2.34 | 0.10 | extended |
| 43223 | 21.43 | 18.22 | 2.02 (1.85–2.25) | 2.27 | 0.08 | none |
| 23410 | 20.87 | 3.11 | 1.52 (1.44–1.65) | 2.60 | 0.17 | none |
| 61856 | 21.89 | 7.24 | 1.91 (1.78–2.09) | 3.88 | 0.19 | extended |
| 48264 | 21.56 | 7.70 | 2.80 (2.69–3.05) | 2.32 | 0.07 | none |
| 63553 | 21.91 | 5.85 | 2.30 (2.09–2.63) | 2.60 | 0.03 | extended |
| 70273 | 22.06 | 3.92, 17.34 | 2.81 (2.55–3.23) | 1.54 | 0.12 | extended, weak_flat |
| 50683 | 21.97 | 7.58 | 2.27 (2.10–2.52) | 2.96 | 0.04 | weak_flat |
| 28065 | 20.67 | 6.12 | 2.90 (2.73–3.35) | 2.34 | 0.12 | extended, weak_flat |
| 21931 | 20.72 | 12.32 | 0.71 (0.67–0.80) | 4.30 | 0.07 | none |
| 81158 | 22.09 | 6.72, 16.89 | 1.41 (1.29–1.56) | 3.66 | 0.10 | extended, long_duty |
| 23406 | 21.02 | 8.05, 16.30 | 2.03 (1.84–2.26) | 1.65 | 1.56 | offset, extended, weak_flat |
| 55668 | 21.97 | 1.40, 15.25 | 1.99 (1.73–2.35) | 1.02 | 0.84 | offset, extended, weak_flat |
| 20836 | 20.67 | 3.36, 12.39 | 0.93 (0.86–1.07) | 3.30 | 2.02 | offset, long_duty |
| 28684 | 20.81 | 6.93 | 1.29 (1.16–1.50) | 1.54 | 0.08 | extended |
| 81304 | 22.11 | 7.68 | 1.99 (1.83–2.29) | 1.95 | 0.22 | none |
| 55325 | 21.62 | 12.01 | 1.27 (1.15–1.44) | 1.97 | 0.19 | none |
| 33158 | 21.15 | 11.93 | 1.17 (1.05–1.32) | 2.19 | 0.18 | weak_flat |
| 32136 | 21.25 | 7.69 | 0.84 (0.73–0.97) | 4.56 | 0.45 | offset |

L4 21931 is at ICRS 80.39042822°, −69.46673817°, within 0.023 arcsec of Gaia DR3 4657988415980857984 and 0.24 arcsec of TIC 729359933. Its first-center interval is 12.21–12.39 h and its duration interval is 4.15–4.55 h. Baseline choice introduces additional uncertainty.

### Prior work and associations

We compared all targets on 2026-12-16 UTC to [the Roman LMC study by @pmcao, Anna Cao and Alex Cao](https://skydex.org/roman-lmc-short-period-variable-candidates) and reviewed the [dip period analysis](https://skydex.org/roman-lmc-dip-star-period-search-limits). Our targets are mutually separated by more than 17 arcsec. None lies within 2 arcsec of the 2,074 date-B dip positions or 233 date-A-only positions. Their other tables matter here.

* **55668** recovers eclipsing candidate RLMCV 01-051314 at 0.074 arcsec. Its reported 14.02 h period is close to our 13.84 h separation. The 0.84 pixel displacement complicates attribution.
* **15066, 23410, 61856 and 48264** appear in the slow-variable table. **23406** appears among rejected periodic candidates. **63553** is 1.38 arcsec from a pulsator, RLMCV 01-022184.
* **20836** lies 0.53 arcsec from OGLE-LMC-ECL-13622 (0.8160144 d), also near a Gaia/VSX variable. Its 9.03 h separation and displaced deficit warrant a blend warning. **23406** is 1.93 arcsec from OGLE-LMC-ECL-13866 and **28065** is 1.42 arcsec from OGLE LMC-LPV-47632. Proximity alone cannot identify the eclipsing source.

The wider Skydex check flagged RR Lyrae OGLE LMC-SC6 315874 at 3.4 arcsec from 21931. It has a separate Roman counterpart, 10826, about 31 pixels away. The two cleaned series have Pearson r = 0.13 across 497 simultaneous measurements. The RR Lyrae falls outside the 7 × 7 pixel fit.

For Gaia, SIMBAD, NED and confirmed planets the search box was RA 80.30–80.70° and Dec −69.57 to −69.42°. VizieR comparisons used 400 arcsec about 80.5°, −69.495°. We also checked the OGLE-III and IV eclipsing lists and NASA Exoplanet Archive TOIs. No confirmed planet or TOI matched within 2 arcsec. The confirmed-planet query recovered HD 209458 b in a control field. Literature searches included coordinate strings and selected Gaia, TIC, OGLE and WISE IDs. Text searches can miss table entries. Direct ExoFOP and TNS queries failed, so their coverage remains unknown. The targets are fixed catalog sources. A SkyBoT query failed and no moving-object exclusion is claimed.

## Inferred

For a dark disk crossing a uniform, undiluted star away from grazing incidence, the radius ratio is approximately the square root of depth. This gives 0.084 for 21931 and 0.130 for 20404. At [49.59 kpc](https://arxiv.org/abs/1903.08096), treating the blocked F146 flux as emission from a 10,000 K blackbody at 1.46 µm with zero extinction gives approximate occulting radii of 1.6 and 2.6 Jupiter radii. Foreground stars, a different surface brightness or a luminous companion would change this interpretation.

## Confidence

The evidence is strongest for a localized dip in 20404. The shallower 21931 merits a repeat observation. Planet confidence is low for all 22. Selection was exploratory and the thresholds were informed by this field. All could have stellar or instrumental explanations.

All five pairs have warnings. The deficit fits for 20836, 23406 and 55668 are displaced, with 20836 reaching the fit boundary. The catalog marks 70273 and 81158 as extended. A triangular eclipse fits 70273 nearly as well and the duration of 81158 occupies 36% of the separation. No pair gives a secure orbital period. Three single events center between 7.68 and 7.70 hours, raising concern about common systematics.

## Left out

This analysis uses the 579 WFI01 images in epochs.csv, a subset of the commissioning sequence. Six frames fail the ensemble screen. Of 104,057 L4 rows, 2,744 lack a positive baseline or noise estimate or at least 32 valid bins. Supplementary edge and guide-window measurements are excluded. The paired search requires at least five hours and three widths between centers, with no predicted third center in the window. Short, frequent, unequal or partially observed events can be missed.

## Open questions

Do the dips recur in independent observations? A second epoch could test the tentative separations. Color-dependent depths, higher resolution imaging of the displaced events and stellar parameters for 21931 and 20404 would help separate blends, stellar eclipses and planetary transits.

## Reproduce

Run `python3 findings/code/roman-lmc-wfi01-shallow-dips/check.py` with NumPy and pandas. The attached README lists the public MAST inputs, hashes and full extraction commands. The image is a 0.95 arcsec field resampled bilinearly from first-frame DATA + DUMO with an asinh stretch and a local astrometric transform.

The pipeline fits Jay Anderson’s WFI01 F146 ePSF to native DATA + DUMO with neighbor subtraction, retaining the Level 2 linearity and flat calibration. It corrects the ensemble response and six common modes, clips outliers in 42 bins of 30.34 minutes and repeats on a half-bin offset grid. Box scores of at least six trigger robust trapezoid fits on the original cadence with a linear baseline. The cuts in vet.py include depth at most 3%, duration below 5.5 h, a residual-noise-adjusted score above 7.5, comparison-star and instrument checks, and consistency with the raw flux. All 22 have lost-light fits on native pixels.

## Corrections

Initial submission.
