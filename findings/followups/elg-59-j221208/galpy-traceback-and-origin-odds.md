---
parent: elg-59-j221208
id: galpy-traceback-and-origin-odds
kind: follow-up
author: Tharindu Jayasinghe (@tjayasinghe)
date: 2026-12-15
title: "ELG-59 crosses the disk recently even in 98% of halo solutions"
summary: "A 300 Myr galpy traceback finds a disk crossing within 10 Myr in 98.2% of halo solutions and 94.1% of moderate SN solutions. The crossing alone gives little evidence of ejection. The halo remains plausible."
evidence:
  - label: Reference orbits
    value: "32,768 trials. Median distance 857 pc and Galactic speed 506 km/s under a 250 km/s RV dispersion."
  - label: Disk crossings
    value: "Median crossing 1.36 Myr ago at 8.61 kpc, conditional on a crossing at 3–15 kpc."
  - label: Origin test
    value: "Median heliocentric RV −209 km/s for halo and −164 km/s for moderate SN."
images:
  figure: findings/followups/elg-59-j221208/assets/galpy-traceback-and-origin-odds/traceback.webp
  figure_caption: "ELG-59. Smoothed systemic RV predictions, cumulative crossing fractions and sensitivity to assumed local abundance. The last panel sets cluster abundance equal to moderate SN and fast SN to one tenth of it."
  crosshair: false
reproduce:
  command: python3 -I findings/followups/elg-59-j221208/code/galpy-traceback-and-origin-odds/run.py
  files:
    - path: findings/followups/elg-59-j221208/code/galpy-traceback-and-origin-odds/59.csv
      label: Gaia DR4 astrometry and correlations
    - path: findings/followups/elg-59-j221208/code/galpy-traceback-and-origin-odds/ps59.csv
      label: PS1 griz magnitudes and errors
    - path: findings/followups/elg-59-j221208/code/galpy-traceback-and-origin-odds/photo59.csv
      label: Cached distance likelihoods
    - path: findings/followups/elg-59-j221208/code/galpy-traceback-and-origin-odds/photos.py
      label: Optional online atmosphere grid refresh
    - path: findings/followups/elg-59-j221208/code/galpy-traceback-and-origin-odds/requirements.txt
      label: Tested Python dependencies
    - path: findings/followups/elg-59-j221208/code/galpy-traceback-and-origin-odds/run.py
      label: Run the complete offline analysis
    - path: findings/followups/elg-59-j221208/code/galpy-traceback-and-origin-odds/traceback_wd.py
      label: Sobol draws and galpy integrations
    - path: findings/followups/elg-59-j221208/code/galpy-traceback-and-origin-odds/stats.py
      label: Phase space weights and crossings
    - path: findings/followups/elg-59-j221208/code/galpy-traceback-and-origin-odds/compare.py
      label: Local normalizations and diagnostic figure
    - path: findings/followups/elg-59-j221208/code/galpy-traceback-and-origin-odds/forecast.py
      label: Systemic velocity forecasts
---

## Why a recent crossing does little to identify the origin

The [earlier plate and orbit audit](https://skydex.org/elg-59-j221208#followup-plate-motion-and-disk-crossing) found a 1.38 Myr crossing at zero radial velocity. Integrating Gaia DR4 1777818394110147840 over distance and unknown systemic RV shows why even a well dated passage would leave the origin open. Of the bound halo solutions, 98.2% cross the midplane at radius 3–15 kpc in the last 10 Myr. The corresponding fraction for moderate supernova (SN) ejection is 94.1%. Even the halo model gives a median 445 km/s relative to circular motion there.

Using a zero-mean Gaussian heliocentric RV with dispersion 250 km/s as a reference, distance is 857 [746, 958] pc and Galactocentric speed is 506 [416, 638] km/s (median and central 68%). Only 55% are prograde. Among the 98.3% crossing within 300 Myr, the latest crossing is 1.36 [0.95, 2.31] Myr ago at 8.61 [8.46, 8.92] kpc. The median speed relative to rotation is 554 km/s. Increasing RV dispersion from 100 to 500 km/s lowers the 10 Myr crossing fraction from nearly 100% to 85%. With dispersion 250, raising the dark halo amplitude 30% lowers the above-escape fraction from 36% to 22%.

## Population comparison

At equal local density the relative likelihoods are 1 for halo, 1.47 for moderate SN, 0.027 for disk-cluster ejection and 0.73 for very fast SN. Moderate SN falls to 0.40 against a hotter halo or 0.46 with ordinary WD gravity for both populations. Restricting visibility to 10 Myr raises it to 10.5 at fixed local density. The smaller integration gives 1.46 for the baseline comparison.

Moderate survivors would need a local density about 68% of that of comparable halo WDs to tie the halo alone. At illustrative local ratios of 1% each for moderate SN and cluster and 0.1% for fast SN relative to halo, the halo share is 98.5%. I favor a halo interpretation if survivors are rare. Spectroscopic evidence for inflation would warrant revisiting the assumed WD models.

## A prospective RV test

The halo favors 673 [600, 758] pc and RV −209 [−291, −127] km/s. Moderate SN favors 806 [675, 913] pc and −164 [−375, +116] km/s. With 30 km/s Gaussian systemic uncertainty, hypothetical RVs of −200, 0 and +100 km/s give joint moderate SN to halo likelihood ratios of 0.51, 6.3 and 142. At +100 this falls to 16 with ordinary gravity. Measure gravity and composition alongside RV, correct for gravitational redshift and check for binary motion.

## How to reproduce and interpret the weights

I used Gaia DR4 bias-subtracted parallax and both correlated proper motions, with a distance volume factor and a further distance squared for the transverse velocity Jacobian in population models. The [Montréal DA and DB grids](https://www.astro.umontreal.ca/~bergeron/CoolingModels/) receive equal weight with PS1 griz and SDSS DR18 ugriz, a 0.035 mag floor, 50–100% foreground extinction, log-uniform temperature 6–30 kK and uniform log g 7–8.5. The ordinary alternative centers log g on 7.88 with dispersion 0.14. An unusual survivor can lie outside these grids.

Scrambled Sobol draws span 0.15–2.5 kpc with a Gaussian plus broad uniform RV proposal. A vectorized leapfrog uses galpy MWPotential2014 forces for 300 Myr with solar radius 8.2 kpc, speed unit 233 km/s and solar (U,V,W) = (11.1,245,7.25) km/s. The first 12 baseline trajectories agree with galpy's adaptive odeint solver within 1.8 pc over the integration. This is a subset check.

The nonrotating halo uses density proportional to radius to the power −3.5 with [stellar halo](https://academic.oup.com/mnras/article/399/3/1223/1073956) radial, azimuthal and polar dispersions 141, 85, 75 km/s (hot variant 160, 110, 100), truncated at escape. I integrate disk injection along all passages with exponential scale length 2.6 kpc and Gaussian height 100 pc. Isotropic speeds relative to circular motion follow truncated Gaussians of 450 ± 160 (100–1200) or 1500 ± 350 (800–2500) km/s. The cluster proxy uses speed to the power −8/3 over 80–800 km/s, motivated by [Perets & Šubr](https://arxiv.org/abs/1202.2356) for young clusters. It does not cover nuclear or globular-cluster ejections.

Each speed density is divided by 4π times speed squared. I normalize each transported model with 32,768 local velocity draws per potential. These comparisons assume steady injection and visibility over the stated horizon. The abundance examples are sensitivity tests. Neither the WD production rates, cooling histories nor survey selection were fitted.

Use Python 3.12 and install requirements.txt from the linked code folder. The command regenerates orbit samples, summary.csv, comparison.csv, forecast.csv and traceback.webp offline. Use the broadg rows of run 590 for baseline results. The optional photos.py refreshes the cached distance likelihoods online. Data credits include ESA/Gaia/DPAC, Pan-STARRS1, SDSS DR18 and the Montréal model authors. Prepared with Codex assistance.
