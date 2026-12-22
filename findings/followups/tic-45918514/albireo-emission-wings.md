---
parent: tic-45918514
id: albireo-emission-wings
kind: follow-up
author: Tharindu Jayasinghe (@tjayasinghe)
date: '2026-12-22'
title: Emission moves in antiphase in TIC 45918514, but the hot star’s velocity remains unresolved
summary: Albireo finds a 26 km/s opposing signal in 64 Gaia RVS spectra. The 854 and 866 nm wings give about 14.5 km/s after donor subtraction. Masking emission removes the strong signal. Injections show why a rotating hot star could escape detection.
evidence:
- label: Full-band Albireo fit
  value: 26 km/s across 64 spectra, 26 and 36 km/s in the two time halves
- label: Wing sine coefficients at one subtraction scale
  value: 14.6 [12.7, 16.6] and 14.5 [12.5, 16.5] km/s, visit bootstrap only
- label: Differential test with a 16,000 K star rotating at v sin i = 150 km/s
  value: 5.8% and 7.7% detect motion at injected K = 10 and 26 km/s, for a 5% false-alarm threshold
- label: Conditional donor-to-companion mass ratio
  value: q ≈ 0.074 at v sin i = 15.1 km/s if the donor fills its Roche lobe and rotates synchronously
images:
  figures:
  - src: findings/followups/tic-45918514/assets/albireo-emission-wings/phase.webp
    caption: Cool-star velocities, wing balance points and phase-binned emission after donor subtraction. The dashed curve shows the full-band two-spectrum fit. The dotted lines mark the wing filters.
  - src: findings/followups/tic-45918514/assets/albireo-emission-wings/scan.webp
    caption: Albireo scans with and without the triplet blends. Lower panels show continuum-relative contributions with conditional one-sigma bands. The dashed hot model is illustrative.
  - src: findings/followups/tic-45918514/assets/albireo-emission-wings/tests.webp
    caption: Changing the cool-star subtraction shifts both strong wings together. Injection tests measure sensitivity to motion. The lower panels show a hypothetical velocity curve and the rotation expected for synchronous Roche filling.
reproduce:
  command: python3 findings/followups/tic-45918514/code/albireo-emission-wings/run.py
  data_inputs: Gaia DR4 EPOCH_SPECTRUM_RVS for 5418810982964885632, the previous cool-star orbit and 64 weak-line velocities, STScI BOSZ 2024 R = 20000 solar-metallicity spectra. All inputs included.
  files:
  - path: findings/followups/tic-45918514/code/albireo-emission-wings/run.py
    label: Run the offline analysis and rebuild all tables and figures
  - path: findings/followups/tic-45918514/code/albireo-emission-wings/phase.csv
    label: Per-transit cool-star RVs and relative wing velocities for 854 and 866 nm
  - path: findings/followups/tic-45918514/code/albireo-emission-wings/components.csv
    label: Separated flux contributions and conditional errors on a vacuum wavelength grid
  - path: findings/followups/tic-45918514/code/albireo-emission-wings/injections.csv
    label: Injected amplitudes, recovery quantiles and detection fractions
  - path: findings/followups/tic-45918514/code/albireo-emission-wings/profiles.csv
    label: Twice the log marginal likelihood relative to each scan maximum
  - path: findings/followups/tic-45918514/code/albireo-emission-wings/wings.csv
    label: Wing fits versus filter separation and donor subtraction
  - path: findings/followups/tic-45918514/code/albireo-emission-wings/width.csv
    label: Projected rotation and synchronous mass ratio across broadening assumptions
  - path: findings/followups/tic-45918514/code/albireo-emission-wings/corr.py
    label: Correlated-noise Albireo orbit scans and spectral reconstruction
  - path: findings/followups/tic-45918514/code/albireo-emission-wings/solver.py
    label: Independent-noise Albireo scans
  - path: findings/followups/tic-45918514/code/albireo-emission-wings/direct.py
    label: Replacement tests for emission and synthetic photospheres
  - path: findings/followups/tic-45918514/code/albireo-emission-wings/diff.py
    label: Differential Doppler search and visit-level sign flips
  - path: findings/followups/tic-45918514/code/albireo-emission-wings/wings.py
    label: Joint double-Gaussian wing measurements
  - path: findings/followups/tic-45918514/code/albireo-emission-wings/phase.py
    label: Per-epoch wing roots, paired bootstrap and phase plot
  - path: findings/followups/tic-45918514/code/albireo-emission-wings/width.py
    label: Donor broadening and Roche geometry
  - path: findings/followups/tic-45918514/code/albireo-emission-wings/plot.py
    label: Scan and sensitivity figures
  - path: findings/followups/tic-45918514/code/albireo-emission-wings/templates.py
    label: Rotation kernels and spectral resolution matching
  - path: findings/followups/tic-45918514/code/albireo-emission-wings/common.py
    label: Input arrays, ephemeris, masks and continuum handling
  - path: findings/followups/tic-45918514/code/albireo-emission-wings/check_inputs.py
    label: Optional comparison with Gaia DataLink and STScI BOSZ
  - path: findings/followups/tic-45918514/code/albireo-emission-wings/rvs.csv
    label: 64 epochs with BTJD, donor RV, median flux error and 961 flux residuals
  - path: findings/followups/tic-45918514/code/albireo-emission-wings/4000.csv
    label: BOSZ 4000 K, log g 2
  - path: findings/followups/tic-45918514/code/albireo-emission-wings/4500.csv
    label: BOSZ 4500 K, log g 2
  - path: findings/followups/tic-45918514/code/albireo-emission-wings/5000.csv
    label: BOSZ 5000 K, log g 2
  - path: findings/followups/tic-45918514/code/albireo-emission-wings/10000.csv
    label: BOSZ 10000 K, log g 4
  - path: findings/followups/tic-45918514/code/albireo-emission-wings/16000.csv
    label: BOSZ 16000 K, log g 4
---

## Which component moves opposite the cool star?

**The 31.11-day signal in the emission blends is clear. A second stellar velocity curve remains unconfirmed.** I used the same 64 Gaia DR4 spectra as the [earlier single-lined orbit](https://skydex.org/tic-45918514#followup-cool-star-orbit-and-emission-blending) to test whether a second spectrum follows the opposite motion. Throughout, q = M_cool/M_hot. Equating q to K_hot/K_cool requires velocities that follow the two stellar mass centres.

I fixed the circular orbit at P = 31.1088806 d and phase φ = (BTJD − 2306.25068)/P modulo one. The cool star follows −12.18 − 74.49 sin(2πφ) km/s. [Albireo](https://github.com/tjayasinghe/albireo/tree/cec6ca670fea46203ff29f25a41710c1c318c677) integrated over two unknown, time-independent spectra while the second followed −12.18 + K sin(2πφ). I tested K from effectively stationary (0.01) to 64 km/s in 2 km/s steps. The baseline uses a 10 km/s log-wavelength grid, instrumental Gaussian σ = 11.6 km/s, adjacent-pixel AR(1) coefficient 0.24 and an assumed 40/60 continuum split. The spectra do not determine that split.

| Wavelengths or epochs used | Preferred opposing K (km/s) |
|---|---:|
| Full band, all epochs | 26 |
| First and last 32 epochs separately | 26, 36 |
| 850.04, 854.44 and 866.45 nm blends separately | 20, 28, 30 |
| Mask ±1.15 nm around all three blends | 4 |
| Same mask, each time half separately | ≈0, ≈0 |
| Wider ±1.45 nm mask or additional Paschen masks | 4, 2 |

The full-band gain in twice the log marginal likelihood over the stationary case is 284.0. It drops to 0.66 with the blends masked. The recovered second component shows double-peaked Ca II/Paschen emission. A fixed spectrum can absorb phase-dependent line-shape changes as an apparent Doppler shift. Changing the secondary smoothness prior moves the masked peak between 0 and 6 km/s. The independent-noise scans give 6–14 km/s for the masked variants. These model comparisons do not supply calibrated velocity errors.

## The line wings agree at a given subtraction scale

Moving absorption can produce apparent antiphase emission velocities, as [El-Badry & Quataert showed for LB-1](https://arxiv.org/abs/1912.04185). I subtracted a 4,500 K donor template with projected rotation 16 km/s and K_cool = 76 km/s. I then balanced Gaussian filters of σ = 32 km/s at ±185 km/s relative to a trial line centre. The weak lines motivate a template scale of 0.335. Applying it to Ca II is an extrapolation.

At that scale, 64 and 61 transits yield usable wing velocities for the 854 and 866 nm blends. Fitting a constant, sine and cosine gives respective **sine coefficients of 14.6 and 14.5 km/s**. The 16th–84th percentiles from 5,000 paired resamples of 43 visit groups are 12.7–16.6 and 12.5–16.5 km/s. The cosine terms are −1.8 and −1.2 km/s. Visits split at gaps over 1.5 days.

Fitting the wing balance jointly across epochs avoids requiring a root at every transit and illustrates the systematic uncertainty.

| Donor template scale | 850 nm sine | 854 nm sine | 866 nm sine |
|---|---:|---:|---:|
| 0.25 | 10.3 | 20.2 | 19.3 |
| 0.335 | 7.9 | 15.3 | 14.8 |
| 0.50 | 3.4 | 7.8 | 7.8 |

All entries after the scale are in km/s. Both strong lines shift together as the assumed absorption depth changes. The bootstrap misses this shared uncertainty. Assigning the wings or the full-band peak directly to the star would give q ≈ 0.20 or 0.35 respectively. Neither interpretation is secure.

## Could a hot photosphere escape detection?

I projected out an arbitrary stationary spectrum, a shifted empirical cool spectrum and per-epoch continuum slopes and offsets. Outside the triplet I searched for differential shifts of a 16,000 K [BOSZ](https://archive.stsci.edu/hlsp/bosz) spectrum supplying 60% of the light. I used 5,000 visit-level residual sign flips and the maximum gain over K = 0–80 km/s to set a 5% false-alarm threshold separately for each template. This assumes independent groups and approximately symmetric residuals.

| Assumed hot v sin i (km/s) | Observed p | Detect motion at K = 10 | At K = 26 |
|---|---:|---:|---:|
| 30 | 0.077 | 9.9% | 28.1% |
| 100 | 0.309 | 6.0% | 8.5% |
| 150 | 0.371 | 5.8% | 7.7% |
| 250 | 1.000 | 5.6% | 6.7% |

These fractions count detection of **any** opposing motion in the differential test. Accurate recovery is harder. The smallest baseline p occurs at the 80 km/s grid edge before accounting for template trials. A 10,000 K template, measured donor velocities and extra hydrogen masks also give no compelling detection. A separate Albireo replacement test retained real residuals and often returned the 64 km/s grid edge even for a stationary synthetic photosphere. Replacing the strong emission at 0, 10 and 26 km/s returned 4, 12 and 28 km/s. These tests preclude a useful upper limit from the masked peak alone.

## What the donor rotation allows

For aligned axes and a circular orbit, (v sin i)_cool/K_cool = F (Ω_spin/Ω_orb) (1+q) r_L(q), where F is the Roche filling factor and r_L is the Eggleton volume radius in units of separation. Removing stationary light and fitting the weak absorption lines at fixed K_cool gives v sin i = 15.1 km/s, hence **q ≈ 0.074 if synchronous and Roche filling**. The earlier 19 km/s estimate would give q ≈ 0.13.

Changing instrumental σ from 10.5 to 13 km/s changes the inferred rotation from 17.9 to 10.6 km/s and the synchronous q from 0.116 to 0.026. Fitting K_cool simultaneously at the nominal resolution gives 77.6 km/s, rotation 13.2 km/s and q ≈ 0.045. These are sensitivity tests. Atmospheric broadening, distortion and irradiation add uncertainty. The full-band q ≈ 0.35 predicts 29.4 km/s for a synchronous Roche-filling donor. Underfilling or slower rotation could reconcile the discrepancy.

A useful target for blue spectroscopy is q ≈ 0.1, corresponding to just 15 km/s peak to peak. Repeated high-resolution spectra at opposite quadratures and conjunctions could test for consistent motion across photospheric lines such as He I 4471 and Mg II 4481 Å while fitting the gas separately.

## Reproduction

Use Python 3.13 with NumPy 2, SciPy, pandas, Matplotlib, Pillow and the pinned public Albireo revision. Install in a fresh environment with `python -m pip install "git+https://github.com/tjayasinghe/albireo.git@cec6ca670fea46203ff29f25a41710c1c318c677" "numpy>=2" scipy pandas matplotlib pillow`. The command above then runs offline and writes tables, figures and logs under `tic45918514-disentangling`. The optional `check_inputs.py` requires Astropy and checks the compact inputs against Gaia DataLink and BOSZ.

The input grid runs from 846 to 870 nm in vacuum. Each epoch uses its median flux error. The separated spectra are continuum-relative contributions with uncertainties conditional on the fit. In `phase.csv` cool velocities are barycentric and wing velocities are relative to systemic. Missing wing roots are blank. The injection table includes the fraction both detected and recovered within 6 km/s. The wing bootstrap table is regenerated by the script.
