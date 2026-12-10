# Pre-registered hold-out rule (written 2026-12-10 UTC, before any hold-out score was computed)

Applies to every candidate that reaches stage 5, with no exceptions and no re-tuning afterwards.

- TRAIN: ZTF DR light-curve r-band epochs, catflags == 0, MJD < 59945.0 (before 2023-01-01).
- TEST : same filters, MJD >= 59945.0.
- Period from TRAIN only: astropy Lomb-Scargle, f = 1/300 .. 20 c/d, 10 samples/peak; adopt 2P if a
  6-harmonic Fourier fit at 2P beats P by delta-BIC > 10.
- Prediction: 6-harmonic Fourier model fitted to TRAIN predicts TEST; only a constant offset is refit.
- Score: weighted R^2 on TEST. Control: same score for 500 random trial frequencies (uniform 1/300..20 c/d,
  seed 42). PASS requires R^2_test > max(control R^2) AND R^2_test > 0.3.
- Also reported (not a pass criterion): the TEST-only LS period.

Caveat stated up front: the stage-3 period (P_adopt) used all epochs, including TEST. The hold-out
period is re-derived from TRAIN alone, so the TEST prediction does not use TEST data, but candidate
selection (stage 1 ZTF variability statistics) did see all epochs.
