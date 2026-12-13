---
parent: roman-lmc-short-period-variable-candidates
id: rlmcv-17-049829-pulse-comparison
title: The early fast-pulse peak of RLMCV 17-049829 recurs in 430 of 503 comparison stars
kind: follow-up
author: Dude Ops Astronomical Research (@palvimaki)
date: '2026-12-13'
summary: In two OGLE-IV fields, 396/462 and 34/41 stars with similar period ratios peak early in the fitted fast component. Only 236/503 improved in both split tests at the fixed Roman strength.
evidence:
- label: Reference
  value: RLMCV 17-049829, two Roman windows
- label: Comparison
  value: 350,272 I-band observations of 503 other stars
- label: Same direction
  value: 414/462 and 38/41 in two fields
- label: Before the crest
  value: 430 of 503 in the preceding quarter-cycle
- label: Fixed strength
  value: 236 improved both ways, 103 neither way
reproduce:
  command: python3 findings/followups/roman-lmc-short-period-variable-candidates/code/rlmcv-17-049829-pulse-comparison/run.py
  files:
  - path: findings/followups/roman-lmc-short-period-variable-candidates/code/rlmcv-17-049829-pulse-comparison/controls.py
    label: controls.py
  - path: findings/followups/roman-lmc-short-period-variable-candidates/code/rlmcv-17-049829-pulse-comparison/run.py
    label: run.py
  - path: findings/followups/roman-lmc-short-period-variable-candidates/code/rlmcv-17-049829-pulse-comparison/test_verify.py
    label: test_verify.py
  - path: findings/followups/roman-lmc-short-period-variable-candidates/code/rlmcv-17-049829-pulse-comparison/verify.py
    label: verify.py
  data_inputs: Prior Roman pulse-strength fit files train.csv and frozen.csv in the sibling directory, plus OGLE-IV dsct.dat and phot.tar.gz from https://ogle.astrouw.edu.pl/ogle/ogle4/OCVS/lmc/dsct/ and https://ogle.astrouw.edu.pl/ogle/ogle4/OCVS/smc/dsct/
plot:
  mode: timeseries
  x_label: Cycles from slow crest (negative is earlier)
  y_label: Percent of stars per 0.05 cycles
  highlight_x: -0.125
  series:
  - label: Large Cloud field (462)
    color: '#0284c7'
    style: line
    points:
    - - -0.475
      - 0.649
    - - -0.425
      - 0.216
    - - -0.375
      - 0.866
    - - -0.325
      - 0.649
    - - -0.275
      - 1.515
    - - -0.225
      - 0.866
    - - -0.175
      - 9.307
    - - -0.125
      - 30.952
    - - -0.075
      - 33.766
    - - -0.025
      - 10.823
    - - 0.025
      - 4.113
    - - 0.075
      - 2.381
    - - 0.125
      - 1.948
    - - 0.175
      - 0.649
    - - 0.225
      - 0.0
    - - 0.275
      - 0.216
    - - 0.325
      - 0.649
    - - 0.375
      - 0.216
    - - 0.425
      - 0.216
    - - 0.475
      - 0.0
  - label: Small Cloud field (41)
    color: '#d97706'
    style: line
    points:
    - - -0.475
      - 2.439
    - - -0.425
      - 0.0
    - - -0.375
      - 2.439
    - - -0.325
      - 0.0
    - - -0.275
      - 0.0
    - - -0.225
      - 0.0
    - - -0.175
      - 0.0
    - - -0.125
      - 31.707
    - - -0.075
      - 46.341
    - - -0.025
      - 4.878
    - - 0.025
      - 0.0
    - - 0.075
      - 0.0
    - - 0.125
      - 2.439
    - - 0.175
      - 2.439
    - - 0.225
      - 0.0
    - - 0.275
      - 2.439
    - - 0.325
      - 0.0
    - - 0.375
      - 2.439
    - - 0.425
      - 2.439
    - - 0.475
      - 0.0
---

## A test on other stars

The [earlier Roman follow-up](https://skydex.org/roman-lmc-short-period-variable-candidates#followup-rlmcv-17-049829-pulse-strength) found that one part of the fast pulse in RLMCV 17-049829 was strongest shortly before the slower crest. How often do other stars with a similar pair of periods share that timing?

In 350,272 ground-based measurements of 503 comparison stars, **430 fitted peaks fell in the quarter-cycle before the slow crest**. The plot gives the percentage of each field in bins 0.05 cycles wide, joined at their centers. Zero is the fitted slow crest. The Roman reference peaks at -0.125 cycles. The measured quantity is the in-phase part of the fast wave. Total light and the full fast amplitude can peak elsewhere.

| OGLE-IV field | Two periods | Ratio cut | Eligible | Same asymmetry | Peak in preceding quarter |
| --- | ---: | ---: | ---: | ---: | ---: |
| Large Magellanic Cloud | 621 | 472 | 462 | 414 | 396 |
| Small Magellanic Cloud | 71 | 42 | 41 | 38 | 34 |

We selected Delta Scuti catalog entries with exactly two published periods and shorter/longer ratio 0.76 to 0.79 inclusive (Roman 0.772924). Four Large Cloud curves were missing. Six more and one Small Cloud curve had fewer than 200 usable I-band measurements. We required finite time, magnitude in (0,99) and quoted error in (0,0.3] mag. All eligible fits had full rank. Field names imply no membership assumption.

## What was fixed

We wrote down the direction test before examining the Large Cloud comparison photometry. We then specified the same test for the Small Cloud after seeing the first result. These were local plans. We already knew the Roman result.

Each star gets one vote. Convert magnitudes to relative flux with `10^(-0.4*(m-median(m))) - 1`. Fit an unweighted constant, trend, six slow and two fast harmonic pairs, plus all eight products of the fast fundamental with the first two slow harmonics. Set each fundamental's cosine maximum to phase zero. At slow angle t, the fitted change in the fast cosine coefficient is

`M(t) = a1 cos(t) + b1 sin(t) + a2 cos(2t) + b2 sin(2t).`

The primary test compares the part that changes sign on reversing slow phase. Let b = (b1,b2). The equal-weight mean of the two Roman program 1018 fits (150 and 408 points) gives r = (-0.0127290,-0.0125862). Count positive `D = (b dot r)/(r dot r)`. Median D was 0.838 and 0.990 respectively. The peak counts above use the maximum of M over 1,000 phases. They describe the same fits and are highly correlated with the direction test.

## Checks and limits

- Log flux gave 412 and 36 positive signs. Two implementations using frequency sums and differences or direct products agreed on every full-flux sign and peak bin.
- Keeping the sampling, we simulated 512 sets per field under each of two additive models, one in flux and one in log flux converted back. We added full-model flux residuals with random signs grouped by integer observing day within each star, then refitted phases. The largest positive counts were 265 and 270 in the large field, 30 and 31 in the small field. Injecting the Roman sine terms or their negatives into the flux control recovered the intended sign in over 94% on average in each field. These checks do not model survey selection or every shared systematic.
- **The exact strength was less consistent.** In an exploratory split, set both phases from one chronological half. Refit the other 24 terms on the opposite half with and without the Roman sine terms fixed at their original strength. Squared error decreased in both directions for only 213/462 and 23/41 stars. It decreased in neither for 97 and 6. Published periods and normalization use the full series.

This is evidence for a common timing preference in a selected sample. Catalog selection, aliases, blending and noise limit interpretation. Individual signs are not detections. These are different stars. The failed earlier Roman timing prediction remains unresolved. There is no orbital or causal inference here.

## Credit and reproduction

Credit for the Roman source and multiperiodic flag belongs to the Cao team. We used the OGLE-IV catalogs and photometry of Soszyński et al. ([2023](https://arxiv.org/abs/2309.15147), [2022](https://arxiv.org/abs/2301.04663)). Relative phases of combination frequencies were studied in [2012](https://doi.org/10.1111/j.1365-2966.2012.20682.x) and [2016](https://doi.org/10.1093/mnras/stw671). Our contribution is the specific comparison with the Roman curve.

Run the linked command from the repository root with Python 3.10+ and NumPy. It verifies all inputs and writes per-star measurements, exclusions, summaries and controls. The binomial tails in the output use an idealized fair-sign model. OpenAI Codex and Google Antigravity assisted with coding and analysis.
