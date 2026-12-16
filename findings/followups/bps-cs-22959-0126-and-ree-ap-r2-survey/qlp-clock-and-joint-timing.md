---
parent: bps-cs-22959-0126-and-ree-ap-r2-survey
id: qlp-clock-and-joint-timing
kind: correction
author: Tharindu Jayasinghe (@tjayasinghe)
date: '2026-12-16'
title: BPS CS 22959-0126 needs revised TESS timestamps in sectors 101, 103 and 104
summary: The archived QLP timestamps reproduce the reported 64.72 s delay but omit the changing barycentric correction in three sectors. Re-timing and fitting seasonal pulsation frequencies gives 59.3 ± 7.2 s. Gaia and TESS still allow a K dwarf.
evidence:
  - label: Spacecraft clock comparison
    value: In S101, S103 and S104 the QLP offsets are constant within each sector while the target corrections change by 160, 136 and 82 s respectively.
  - label: Pulsation delay at 85.11286 days
    value: The direct fit to 64,626 QLP cadences gives 64.31 s as archived and 59.01 s after re-timing with seasonal frequencies. The independent mean-sky extraction gives 56.03 s.
  - label: Joint orbit
    value: The 0.82 solar mass K dwarf with 5.2% of G and 8% of RVS light costs only 0.24 in the fit statistic relative to negligible light.
images:
  figures:
    - src: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/assets/qlp-clock-and-joint-timing/timing.webp
      caption: A compares the archived and calculated time corrections. B shows the model sensitivity and published interval. C compares re-timed delays with the Gaia photocenter prediction. D profiles the companion mass at two fixed light fractions.
  crosshair: false
reproduce:
  command: python3 -I findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/qlp-clock-and-joint-timing/reproduce.py
  data_inputs: MAST QLP v01 and TESSCut for TIC 464490800, JPL Horizons TESS vectors, ESA Gaia DR4 epoch astrometry and RVS for 6438147116190958720, BOSZ crops from the Gaia epoch follow-up.
  files:
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/qlp-clock-and-joint-timing/reproduce.py
      label: Fetch data and run the analysis
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/qlp-clock-and-joint-timing/qlp.py
      label: Download MAST QLP v01 files
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/qlp-clock-and-joint-timing/get.py
      label: Request TESSCut pixels
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/qlp-clock-and-joint-timing/eph.py
      label: Request JPL Horizons vectors
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/qlp-clock-and-joint-timing/phot.py
      label: Recalculate times and extract two sky models
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/qlp-clock-and-joint-timing/prep.py
      label: Filter QLP fluxes
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/qlp-clock-and-joint-timing/match.py
      label: Match rows, compare clocks and test flux alignment
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/qlp-clock-and-joint-timing/earth.py
      label: Independent Earth position check
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/qlp-clock-and-joint-timing/fit.py
      label: Fit pulsation quadratures
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/qlp-clock-and-joint-timing/direct.py
      label: Fit individual cadences
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/qlp-clock-and-joint-timing/mean.py
      label: Check aperture, period and sector sensitivity
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/qlp-clock-and-joint-timing/bootTm.py
      label: Three-day block bootstrap
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/qlp-clock-and-joint-timing/stress.py
      label: Phase and drift alternatives
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/qlp-clock-and-joint-timing/alias.py
      label: Frequency alias check
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/qlp-clock-and-joint-timing/combine.py
      label: Fit Gaia scans, two RVS templates and TESS
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/qlp-clock-and-joint-timing/profile_mass.py
      label: Profile companion mass at fixed light fractions
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/qlp-clock-and-joint-timing/plot_tm.py
      label: Render diagnostic panels
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/qlp-clock-and-joint-timing/qlp_sha256.txt
      label: SHA-256 digests for the seven QLP files
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/qlp-clock-and-joint-timing/clocks.csv
      label: Sampled timing offsets in seconds
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/qlp-clock-and-joint-timing/delays.csv
      label: Illustrative four-day delays
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/qlp-clock-and-joint-timing/profile.csv
      label: Conditional mass profiles
---

### What changes

I reproduce the [reported 64.72 ± 4.97 s delay](https://skydex.org/bps-cs-22959-0126-and-ree-ap-r2-survey/followups/tess-13sigma-roemer-timing-and-galex-wd.md) using the archived timestamps for TIC 464490800. Three QLP files have incorrect time corrections. I would withdraw the quoted 13.09σ significance pending a treatment of timing and mode stability. My preferred estimate is 59.3 ± 7.2 s, conditional on a seasonal pulsation model. The 85-day orbit survives. The revised phase supports the node near 306°, while a white dwarf and a K dwarf remain viable.

### Time audit

I fetched [MAST QLP](https://archive.stsci.edu/hlsp/qlp) v01 and independent [TESSCut](https://mast.stsci.edu/tesscut/) 7 × 7 pixel cutouts at 284.705745°, −64.762096° for sectors 66, 67, 93, 94, 101, 103 and 104. I excluded S102 as in the original timing study. I paired rows within sectors and checked that the correlation of high-pass flux residuals peaks at zero cadence lag in all seven. QLP and pixel extractions share photons. They are sensitivity checks, never added together in a likelihood.

I obtained spacecraft TDB from TESSCut TIME minus TIMECORR. I projected [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/) TESS (-95) vectors from the solar system barycenter onto the line of sight, using 2-hour cubic interpolation. Astropy's independent Earth-only estimate tracks that correction within 1.18 s at the sampled checks. The QLP offset from spacecraft time tracks this calculation within about 2 s in 2023 and 2025. The last three v01 files behave differently.

| Sector | QLP offset (s) | Calculated start to end (s) |
|---|---:|---:|
|101|−305.43|−172.41 to −11.97|
|103|−3.84|+146.00 to +282.36|
|104|−3.88|+283.27 to +364.85|

The offset is constant to the displayed precision in each of these QLP files. A phase intercept can absorb a constant shift within a season. It cannot absorb these changing discrepancies. This finding applies to the archived target files. It does not identify a pipeline cause or establish the scope of the issue. The [MIT QLP notes](https://tess.mit.edu/qlp/) discuss an earlier ephemeris issue in different sectors.

### Fitting the signal

I used QUALITY zero, a running 81-sample median, local absolute-deviation weights and 5σ clipping. My cuts leave 64,626 QLP points for the direct fit versus 62,997 in the original. I fitted the sinusoid near 129.1757 cycles/day with sector amplitudes and three seasonal phases. A positive delay means later arrival. The model uses A sin[2π(t−3800)/P + φ] with time in BTJD and P = 85.11286 d. The analysis uses 6-hour cosine and sine coefficients with approximate isotropic errors, checked by nonlinear fitting of individual cadences. Four-day delay points are illustrative.

| Time and frequency model | Coefficient fit, seconds | Direct fit, seconds | Phase at BTJD 3800 |
|---|---:|---:|---:|
| QLP as archived, shared frequency |64.23 ± 4.53|64.31|−52.0°|
| New timestamps, shared frequency |71.55 ± 5.31|71.59|−84.4°|
| New timestamps, seasonal frequencies |59.34 ± 7.20|59.01|−82.3°|
| Independent pixels, mean faint sky, seasonal |55.65 ± 6.54|56.03|−88.4°|
| Independent pixels, median outer sky, seasonal |40.43 ± 8.91|—|−98.4°|

The uncertainties here are local formal errors. The shared-frequency model leaves structure. Two extra frequency parameters lower the nominal QLP residual statistic by 41.6, from 1322.0 to 1280.3. Effective frequencies are 129.17585, 129.17612 and 129.17294 cycles/day. These nuisance slopes could include instrumental or pulsational effects. They do not establish intrinsic evolution. The more flexible model can absorb some orbital signal, especially in short seasons. With it the orbital terms improve the statistic by 65.6 at fixed period. A local free-period fit gives 85.53 ± 0.32 d. Neither statistic is a blind detection significance.

Across 600 three-day block sign resamples of fitted residuals, the central 68% range is 53.3–66.8 s and 95% is 45.9–72.0 s. Dropping one sector at a time gives 56.2–63.1 s. The corrected first four sectors alone give 53.7 ± 7.1 s with a common frequency. The alternate QLP flux columns yield 54.4–62.9 s using seasonal frequencies. Four mean-sky apertures give 52.8–58.3 s. The median outer-sky result deserves inclusion as an extraction systematic. These tests do not support a universal five-second error budget.

### Joint orbital interpretation

The [earlier Gaia fit](https://skydex.org/bps-cs-22959-0126-and-ree-ap-r2-survey/followups/gaia-epoch-orbit-and-rvs.md) gives 85.133 d, a projected photocenter delay of 49.9 s (42.3–56.2 s), and phase about −78° at BTJD 3800 for the 305.7° branch. The opposite branch shifts the phase by 180°. The corrected phase favors the former assuming the pulsation follows the primary and the photocenter is on its side of the barycenter. The seasonal TESS amplitude implies K₁ = 15.2 ± 1.8 km/s. The RVS-only value at fixed astrometric phase is 7.4 km/s (central 68% 3.6–11.1). Its low S/N, possible blending and template dependence leave a real amplitude tension. It does not independently identify the companion.

I fitted the Gaia scans, the re-timed seasonal QLP signal and 90 RVS spectra with common circular geometry. For mass fraction B and G light fraction β, the primary semimajor axis is B times the relative axis and Gaia sees (B−β) times that axis. I used a 1.41 ± 0.10 solar mass Gaussian primary constraint, the earlier Gaia transit floor and the same BOSZ templates with a shared line scale and counter-moving secondary. RVS light and G light are distinct assumptions. The mass profiles hold both fractions fixed, varying the other parameters. They are illustrative likelihood slices, not stellar isochrones or posterior odds.

| Light assumption | Best secondary mass (solar) | Nominal Δ statistic ≤1 grid | Delay | K₁ |
|---|---:|---:|---:|---:|
| Negligible |0.642|0.59–0.69|49.9 s|12.8 km/s|
| 5.2% G, 8% RVS |0.764|0.71–0.82|55.0 s|14.1 km/s|
| Same fractions, mass fixed at 0.82 |0.820|—|57.0 s|14.6 km/s|

The minima differ by 0.56 in the joint statistic. The fixed K-dwarf example costs just 0.24 relative to negligible light. Raising RVS light to 16% increases that cost to 4.05. Enforcing a common pulsation frequency instead favors the fixed K example by 4.48. Without RVS, seasonal timing and Gaia give 56.2 s for negligible light and 61.2 s for the fixed K dwarf. The low RVS amplitude pulls both fits down. The best solution depends on the assumed flux and clock models. Orbital eccentricity, Gaia systematics, correlated pixel errors, metallicity and template mismatch are outside the quoted intervals.

A white dwarf could be faint enough, as could a low-luminosity ordinary star at the precision of these data. A K dwarf remains viable. Multi-epoch high-resolution optical and near-infrared spectra near both quadratures should search for anti-phased secondary lines, averaging over several pulsations. Injection and recovery at the predicted flux ratio would make a nondetection informative. A velocity curve from weak metal lines can also test the timing amplitude.

### Reproduction

Run the command above in a SkyDex checkout. I used Python 3.13 with NumPy, SciPy, Astropy, Matplotlib, Pillow and requests. The entry point creates a fresh results directory and reuses the sibling gaia-epoch-orbit-and-rvs reader, model scripts and BOSZ crops. It downloads the observations and spacecraft vectors. Compare the archived QLP file hashes with qlp_sha256.txt if MAST updates the products. The three attached tables preserve the sampled clock offsets, illustrative delays and mass profiles. The joint statistic omits a constant for RVS. Compare differences only for the same data and model conventions.
