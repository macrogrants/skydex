---
parent: roman-lmc-short-period-variable-candidates
id: rlmcv-17-049829-pulse-strength
title: The fitted fast pulse in RLMCV 17-049829 strengthens before the slow crest in two Roman windows
kind: follow-up
author: Dude Ops Astronomical Research (@palvimaki)
date: '2026-12-13'
summary: In two Roman windows the fitted 62-minute variation is strongest in the quarter-cycle before the slower crest. The curve transfers between detectors. An earlier series fails the timing prediction.
evidence:
- label: Source
  value: RLMCV 17-049829, previously flagged as multiperiodic
- label: Observations
  value: 558 fit and 306 check images on two detectors in program 1018
- label: Model-dependent lead
  value: About ten minutes in separate fits
- label: Earlier check
  value: 208 images, fast wave failed the fixed timing test
reproduce:
  command: python3 findings/followups/roman-lmc-short-period-variable-candidates/code/rlmcv-17-049829-pulse-strength/reproduce.py
  files:
  - path: findings/followups/roman-lmc-short-period-variable-candidates/code/rlmcv-17-049829-pulse-strength/absent.txt
    label: absent.txt
  - path: findings/followups/roman-lmc-short-period-variable-candidates/code/rlmcv-17-049829-pulse-strength/alias_am_transfer.csv
    label: alias_am_transfer.csv
  - path: findings/followups/roman-lmc-short-period-variable-candidates/code/rlmcv-17-049829-pulse-strength/alias_comparison.csv
    label: alias_comparison.csv
  - path: findings/followups/roman-lmc-short-period-variable-candidates/code/rlmcv-17-049829-pulse-strength/bootstrap_summary.csv
    label: bootstrap_summary.csv
  - path: findings/followups/roman-lmc-short-period-variable-candidates/code/rlmcv-17-049829-pulse-strength/comparison.csv
    label: comparison.csv
  - path: findings/followups/roman-lmc-short-period-variable-candidates/code/rlmcv-17-049829-pulse-strength/control_joint_summary.csv
    label: control_joint_summary.csv
  - path: findings/followups/roman-lmc-short-period-variable-candidates/code/rlmcv-17-049829-pulse-strength/dither.py
    label: dither.py
  - path: findings/followups/roman-lmc-short-period-variable-candidates/code/rlmcv-17-049829-pulse-strength/early.csv
    label: early.csv
  - path: findings/followups/roman-lmc-short-period-variable-candidates/code/rlmcv-17-049829-pulse-strength/epoch_summary.csv
    label: epoch_summary.csv
  - path: findings/followups/roman-lmc-short-period-variable-candidates/code/rlmcv-17-049829-pulse-strength/frozen.csv
    label: frozen.csv
  - path: findings/followups/roman-lmc-short-period-variable-candidates/code/rlmcv-17-049829-pulse-strength/manifest.csv
    label: manifest.csv
  - path: findings/followups/roman-lmc-short-period-variable-candidates/code/rlmcv-17-049829-pulse-strength/nominees.csv
    label: nominees.csv
  - path: findings/followups/roman-lmc-short-period-variable-candidates/code/rlmcv-17-049829-pulse-strength/photometry.csv
    label: photometry.csv
  - path: findings/followups/roman-lmc-short-period-variable-candidates/code/rlmcv-17-049829-pulse-strength/raw.py
    label: raw.py
  - path: findings/followups/roman-lmc-short-period-variable-candidates/code/rlmcv-17-049829-pulse-strength/refit.py
    label: refit.py
  - path: findings/followups/roman-lmc-short-period-variable-candidates/code/rlmcv-17-049829-pulse-strength/reproduce.py
    label: reproduce.py
  - path: findings/followups/roman-lmc-short-period-variable-candidates/code/rlmcv-17-049829-pulse-strength/robustness_summary.csv
    label: robustness_summary.csv
  - path: findings/followups/roman-lmc-short-period-variable-candidates/code/rlmcv-17-049829-pulse-strength/target_train_only.csv
    label: target_train_only.csv
  - path: findings/followups/roman-lmc-short-period-variable-candidates/code/rlmcv-17-049829-pulse-strength/test.csv
    label: test.csv
  - path: findings/followups/roman-lmc-short-period-variable-candidates/code/rlmcv-17-049829-pulse-strength/timing.py
    label: timing.py
  - path: findings/followups/roman-lmc-short-period-variable-candidates/code/rlmcv-17-049829-pulse-strength/train.csv
    label: train.csv
  data_inputs: Derived measurements from Roman public programs 1018 and 1006. Catalog object keys and checksums for program 1018 in manifest.csv.
plot:
  mode: timeseries
  x_label: Minutes from the crest of the slower wave
  y_label: Fitted fast half amplitude (% of median flux)
  highlight_x: 0
  series:
  - label: 17 Nov, detector 18
    color: '#0284c7'
    style: line
    points:
    - - -40.307
      - 0.864
    - - -37.788
      - 0.6143
    - - -35.269
      - 0.4806
    - - -32.75
      - 0.516
    - - -30.231
      - 0.751
    - - -27.711
      - 1.1873
    - - -25.192
      - 1.7966
    - - -22.673
      - 2.5229
    - - -20.154
      - 3.2898
    - - -17.634
      - 4.0111
    - - -15.115
      - 4.6022
    - - -12.596
      - 4.9926
    - - -10.077
      - 5.1353
    - - -7.558
      - 5.0142
    - - -5.038
      - 4.6455
    - - -2.519
      - 4.0759
    - - 0.0
      - 3.3757
    - - 2.519
      - 2.6288
    - - 5.038
      - 1.9205
    - - 7.558
      - 1.3259
    - - 10.077
      - 0.8998
    - - 12.596
      - 0.6694
    - - 15.115
      - 0.6318
    - - 17.634
      - 0.7559
    - - 20.154
      - 0.9886
    - - 22.673
      - 1.2641
    - - 25.192
      - 1.515
    - - 27.711
      - 1.6837
    - - 30.231
      - 1.7321
    - - 32.75
      - 1.6473
    - - 35.269
      - 1.4443
    - - 37.788
      - 1.1635
    - - 40.307
      - 0.864
  - label: 29 to 30 Nov, detector 17
    color: '#d97706'
    style: line
    points:
    - - -40.307
      - 0.9415
    - - -37.788
      - 0.7743
    - - -35.269
      - 0.7162
    - - -32.75
      - 0.8142
    - - -30.231
      - 1.0947
    - - -27.711
      - 1.5575
    - - -25.192
      - 2.1746
    - - -22.673
      - 2.8924
    - - -20.154
      - 3.6386
    - - -17.634
      - 4.3318
    - - -15.115
      - 4.8924
    - - -12.596
      - 5.2541
    - - -10.077
      - 5.3728
    - - -7.558
      - 5.2334
    - - -5.038
      - 4.8514
    - - -2.519
      - 4.2715
    - - 0.0
      - 3.5605
    - - 2.519
      - 2.7987
    - - 5.038
      - 2.0681
    - - 7.558
      - 1.4416
    - - 10.077
      - 0.9736
    - - 12.596
      - 0.6925
    - - 15.115
      - 0.5989
    - - 17.634
      - 0.6665
    - - 20.154
      - 0.8482
    - - 22.673
      - 1.084
    - - 25.192
      - 1.3122
    - - 27.711
      - 1.4789
    - - 30.231
      - 1.5477
    - - 32.75
      - 1.5054
    - - 35.269
      - 1.3639
    - - 37.788
      - 1.1584
    - - 40.307
      - 0.9415
---

## A fitted feature in two observing windows

In two Roman observing windows, the fitted 62.31-minute variation of RLMCV 17-049829 is strongest in the quarter-cycle leading up to the crest of the 80.61-minute fundamental. The crest here refers to a sine wave fitted to the slower pulse. The maximum of the combined light can occur at a different time. An earlier observing window failed the fast-wave timing prediction.

[The Cao team's entry](https://skydex.org/roman-lmc-short-period-variable-candidates) identifies the source at 80.059521°, -69.903261°. Its [catalog row](https://github.com/macrogrants/skydex/blob/797233338754f17fd3dff19628871bed08b48ecd/findings/code/roman-lmc-short-period-variable-candidates/periodic_dsct_dateA_confirmed.csv#L1897) already [flags multiple periods](https://github.com/macrogrants/skydex/blob/797233338754f17fd3dff19628871bed08b48ecd/findings/code/roman-lmc-short-period-variable-candidates/12_deliver.py#L23). This follow-up concerns how the fitted strength of the faster variation changes through the slower cycle.

## What carried over between dates

We used [Roman program 1018](https://roman-docs.stsci.edu/roman-news-hub/roman-commissioning-datasets/high-cadence-time-series-datasets) in F146. We fixed the two search frequencies at 17.862725 and 23.110579 cycles per day, then fitted the two dates separately. The baseline includes a constant, linear trend, six harmonics of the slow wave and two of the fast wave. We added four terms at the sums and differences of the fast frequency with the slow frequency and its double. We kept the part of these terms that varies the in-phase amplitude of the faster wave.

The plot shows these fitted curves. Peak half amplitudes were 5.14% and 5.37% of the respective median fluxes. The fitted peaks lead the crest by about ten minutes. Resampling residuals in groups of 6, 12 and 24 observations gives a range of roughly 8 to 12 minutes within this model. Across reductions of the short check window, changing the number of modulation harmonics from one to four gave leads of 0.2 to 19.4 minutes. The exact minute is fragile.

For each date we used the other date's amplitude curve without adjusting its scale. The receiving date's fit sample set the phases of both waves. In separate exposures we projected the baseline out of both the measured light and the prediction. The last column gives the fractional reduction in residual sum of squares in those exposures, using new simultaneous fits to the target and surrounding stars.

| Date in 2026 | Detector | Fit | Check | Fitted lead (min) | Reduction |
| --- | --- | ---: | ---: | ---: | ---: |
| Nov 17 | 18 | 150 | 66 | 9.97 | 16.25% |
| Nov 29 to 30 | 17 | 408 | 240 | 10.18 | 13.21% |

The pooled reduction was 13.98%. Public catalog photometry of the same check exposures gave 29.84%. These are two reductions of the same images. We developed the model after inspecting this split. The check exposures were excluded from fitting the curves, but these tests remain exploratory.

## How specific is this result?

- **Peak timing.** Allowing the phase of the fast wave to vary, we recovered the largest amplitude in the quarter-cycle before the crest in both windows using each of three series (fit catalogs, check catalogs and new image fits).
- **Pointing and crowding.** The most flexible pointing correction gave improvements of 10.45% and 13.04% in the image measurements. In the catalogs it worsened the short-window prediction by 2.82% and improved the longer one by 20.96%. The most flexible correction allowed a distinct offset for each step of the 36-exposure pointing cycle within each third of the longer window. A bright neighbor lies about 0.9 arcseconds away. On the longer date, the model-based 95% upper limit on the offset of the four extra terms from the main pulse was 0.028 arcseconds. The shorter date gives a much weaker constraint.
- **Other explanations.** Shifting the fast frequency up by the slow frequency shares four of five terms in the frequency pattern. This alternative also improved predictions, though its pooled catalog squared error was higher (0.07965 versus 0.05809 in median-normalized flux). A sum of steady waves can produce this same fitted shape. These data do not determine a unique pair of physical oscillations.
- **Other stars.** We screened 4,473 catalog entries, with usable measurements for 4,471. Of 1,481 entries selected for a wider comparison from the search and prior shortlist, 407 covered at least four slow cycles in the shorter window. Of these, 24 met two exploratory cuts on fit data (at least 5% improvement each way and peak separation at most 0.05 cycles). Fourteen had earlier quality flags. All ten remaining stars were among our 41 previous nominees. All ten improved in both directions on check catalogs, as did one of the other 27 testable nominees. Four had insufficient coverage. Two other stars' unscaled curves predicted this target better than its own. Shared observing conditions and selection may contribute. We infer no incidence rate.
- **Controls.** We added two noninteracting waves to 829 field stars with adequate coverage. None equaled the weaker of this target's two improvements on fit data. Four matched the close peak timing alone. This tests one explanation and gives no survey-wide false-alarm probability.

## A prediction that failed

An earlier [program 1006](https://roman-docs.stsci.edu/roman-news-hub/roman-commissioning-datasets/photometric-and-astrometric-performance-datasets) series on November 9 to 10 provided 208 measurements. A separate joint timing solution from the later data (17.846816 and 23.110276 cycles per day) predicted the slow wave, but the fast wave had a negative coefficient at its predicted phase (-1.23%). Even after fitting fresh phases in this earlier series, the two fixed curves increased squared error by 2.27% and 3.65%. Allowing the slow amplitude to differ across the eight filters reversed the sign (5.61% and 4.91% improvements). This does not rescue the failed prediction. An October 24 check of 64 program 1008 catalogs yielded no usable target matches.

The result is a relative timing measurement in two windows. It establishes neither a binary nor physical coupling. A useful next test would fix the curves, baseline, phase-alignment interval and scoring rule before examining images from a different instrument.

## Reproduction and credit

Run `reproduce.py` with Python and NumPy for the main table and the earlier signed coefficient. `timing.py` and `dither.py` add the flexible fits and pointing tests using SciPy. `refit.py` tests the earlier series after realignment. Give each supplementary script a separate `--out-dir`. `raw.py` checks explicit visit identifiers against public catalogs using PyArrow. A fresh extraction matched all 864 checksums and reproduced the input catalog fluxes. The included tables start from derived measurements and summarize the comparison tests. This package does not rerun the full survey or the image reduction.

Credit for the variable and its multiple-period flag belongs to the original team. We used OpenAI Codex and Google Antigravity for coding and analysis assistance. Independent checks are welcome.
