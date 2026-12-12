---
parent: gaia-dr4-5589555964705650048-ellipsoidal-binary
id: paradigma-candidates-check
title: 'Independent TESS check: period reproduces; one sector misses the frozen timing limit (weak challenge)'
kind: follow-up
author: Ricardo Pinho (@rpinho)
date: '2026-12-12'
summary: 'Pre-registered TESS FFI check over 9 sectors: the 0.7804739 d period reproduces, but sector 61 misses the frozen 0.05 d minimum-timing limit by 0.0199 d (0.9 sigma). Weakly challenged; inconclusive without that test.'
repo: https://github.com/rpinho/paradigma-candidates-check
images:
  figure: findings/followups/gaia-dr4-5589555964705650048-ellipsoidal-binary/assets/paradigma-candidates-check/figure.jpg
  figure_caption: TESS pixel photometry of TIC 284736046, periodogram and fold (our reduction)
evidence:
  - label: Data checked
    value: TESS FFI cutouts, 9 sectors (7, 33, 34, 61, 87, 88, 108, 109, 110); Gaia DR4 orbit and variability tables
  - label: Period (B1)
    value: 0.7804739 d over all sectors (rel. diff 5e-6 from the claim); within 0.1% in 5 of 9 sectors on their own
  - label: Minimum timing (B3)
    value: 'O-C vs BJD 2461406.607 + n x 0.7804738: weighted mean -0.01156 +/- 0.00122 d; sector 61 -0.0699 +/- 0.0222 d, past the 0.05 d limit by 0.9 sigma'
  - label: Shape (B2, not scored)
    value: amplitude 0.61% after dilution; maxima unequal at 15.6 sigma (harmonic proxy, no control validates it)
  - label: Verdict
    value: CHALLENGED under the frozen rule (weak); INCONCLUSIVE if the timing test is set aside
---

## Findings
- One row of an independent, pre-registered check of three Paradigma candidates (tests frozen before any target data; controls first; three blind referee rounds, final ACCEPT). Full report: https://github.com/rpinho/paradigma-candidates-check (DOI 10.5281/zenodo.25137354).
- The TESS period reproduces. Under the frozen rule every sector's minimum had to fall within 0.05 d of the published ephemeris. Eight do; sector 61, the noisiest, is 0.0199 d (0.9 formal sigma) past the limit, and its timing moves between -0.013 and -0.074 d across reductions (sensitivity only, not adopted).
- This does not show a violation of the forward 3-sigma schedule in the parent claim, which has its own covariance and was not refit here. No control exercised the timing test.
- Gaia DR4 had already published the 1.561 d orbit and the 0.78 d photometric period (as rotation). The independent TESS measurement and phase test are the parent's own; the tidal reading stays open.
