---
parent: elg-60-j041232
id: galpy-traceback-and-origin-odds
kind: follow-up
author: Tharindu Jayasinghe (@tjayasinghe)
date: 2026-12-15
title: "ELG-60 favors supernova ejection at equal local abundance, but halo membership remains viable"
summary: "A 65,536-trial galpy traceback gives moderate SN to halo likelihood ratios of 37 at equal local density and 7.5 for a hotter halo. The predicted median systemic RV is +289 km/s for halo and +454 km/s for moderate SN."
evidence:
  - label: Reference orbits
    value: "Median distance 514 pc, Galactic speed 540 km/s and 99.6% prograde under a 250 km/s RV dispersion."
  - label: Disk crossings
    value: "Only 1.6% cross the plane at radii 3–15 kpc within 10 Myr under that reference prior."
  - label: Origin test
    value: "The moderate SN model ties the halo at a local abundance ratio of 2.7%, rising to 13% for a hotter halo."
images:
  figure: findings/followups/elg-60-j041232/assets/galpy-traceback-and-origin-odds/traceback.webp
  figure_caption: "ELG-60. Smoothed systemic RV predictions, cumulative crossing fractions and sensitivity to assumed local abundance. The last panel sets cluster abundance equal to moderate SN and fast SN to one tenth of it."
  crosshair: false
reproduce:
  command: python3 -I findings/followups/elg-60-j041232/code/galpy-traceback-and-origin-odds/run.py
  files:
    - path: findings/followups/elg-60-j041232/code/galpy-traceback-and-origin-odds/60.csv
      label: Gaia DR4 astrometry and correlations
    - path: findings/followups/elg-60-j041232/code/galpy-traceback-and-origin-odds/ps60.csv
      label: PS1 griz magnitudes and errors
    - path: findings/followups/elg-60-j041232/code/galpy-traceback-and-origin-odds/photo60.csv
      label: Cached distance likelihoods
    - path: findings/followups/elg-60-j041232/code/galpy-traceback-and-origin-odds/photos.py
      label: Optional online atmosphere grid refresh
    - path: findings/followups/elg-60-j041232/code/galpy-traceback-and-origin-odds/requirements.txt
      label: Tested Python dependencies
    - path: findings/followups/elg-60-j041232/code/galpy-traceback-and-origin-odds/run.py
      label: Run the complete offline analysis
    - path: findings/followups/elg-60-j041232/code/galpy-traceback-and-origin-odds/traceback_wd.py
      label: Sobol draws and galpy integrations
    - path: findings/followups/elg-60-j041232/code/galpy-traceback-and-origin-odds/stats.py
      label: Phase space weights and crossings
    - path: findings/followups/elg-60-j041232/code/galpy-traceback-and-origin-odds/compare.py
      label: Local normalizations and diagnostic figure
    - path: findings/followups/elg-60-j041232/code/galpy-traceback-and-origin-odds/forecast.py
      label: Systemic velocity forecasts
---

## The inbound trajectory depends on the unknown velocity

The [earlier orbit audit](https://skydex.org/elg-60-j041232#followup-inbound-orbit-and-distance-audit) tested individual velocities at 578 pc. I marginalized distance and systemic RV for Gaia DR4 3176610210722924160. Under a zero-mean Gaussian heliocentric RV with dispersion 250 km/s, distance is 514 [447, 570] pc and Galactocentric speed is 540 [475, 631] km/s (median and central 68%). Median W is +335 km/s, toward the plane. Raising the dark halo amplitude 30% lowers the above-escape fraction from 51% to 25%.

Only 10.7% cross the midplane at radius 3–15 kpc in 300 Myr under that reference prior. Conditional on such a crossing the most recent passage is 25.7 [16.1, 37.5] Myr ago at 7.19 [4.52, 12.06] kpc with median disk-relative speed 557 km/s. Increasing RV dispersion from 100 to 500 km/s raises the 10 Myr crossing fraction from near zero to 13.5%.

## Population comparison

The bound halo and moderate supernova (SN) models give 10 Myr crossing fractions of 4.4% and 21.8%, rising to 66% and 59% by 100 Myr. The disk source has finite height and includes the inner Galaxy. Only 36% of moderate SN source weight lies at 3–15 kpc. A disk launch need not coincide with a crossing in that annulus.

At equal local density the relative likelihoods are 1 for halo, 37 for moderate SN and 0.72 for disk-cluster ejection. The moderate ratio falls to 7.5 against a hotter halo, 15 with ordinary gravity, 20 for births restricted to 3–15 kpc and 28 in the heavier potential. The smaller run gives 39. With illustrative local ratios of 1% each for moderate SN and cluster and 0.1% for fast SN relative to halo, the halo share is 70%. Raising all three ratios tenfold lowers it to 19%. I would prioritize this star for spectroscopy.

The fast SN result is exploratory. Its ratio of about 54 changes to 78 in the smaller run and 0.86 with ordinary gravity. Effective sample size is 167 and 12% of fast-channel weight exceeds final absolute energy drift 0.001 times the squared velocity unit, versus 0.24% for moderate SN.

## A prospective RV test

The halo favors 414 [368, 463] pc and RV +289 [+203, +365] km/s. Moderate SN favors 460 [403, 518] pc and +454 [+374, +530] km/s. With 30 km/s Gaussian systemic uncertainty, hypothetical RVs of +300, +400 and +450 km/s give joint moderate SN to halo likelihood ratios of 7.6, 67 and 280. At +450 this falls to 62 with ordinary gravity. Correct for gravitational redshift and binary motion. Cluster and moderate SN RV predictions overlap, making gravity, composition and rotation especially useful.

## How to reproduce and interpret the weights

I used Gaia DR4 bias-subtracted parallax and both correlated proper motions, with a distance volume factor and a further distance squared for the transverse velocity Jacobian in population models. The [Montréal DA and DB grids](https://www.astro.umontreal.ca/~bergeron/CoolingModels/) receive equal weight with PS1 griz, a 0.035 mag floor, 50–100% foreground extinction, log-uniform temperature 6–30 kK and uniform log g 7–8.5. The ordinary alternative centers log g on 7.88 with dispersion 0.14. An unusual survivor can lie outside these grids.

Scrambled Sobol draws span 0.15–2.5 kpc with a Gaussian plus broad uniform RV proposal. A vectorized leapfrog uses galpy MWPotential2014 forces for 300 Myr with solar radius 8.2 kpc, speed unit 233 km/s and solar (U,V,W) = (11.1,245,7.25) km/s. The first 12 baseline trajectories agree with galpy's adaptive odeint solver within 1.8 pc over the integration. This is a subset check.

The nonrotating halo uses density proportional to radius to the power −3.5 with [stellar halo](https://academic.oup.com/mnras/article/399/3/1223/1073956) radial, azimuthal and polar dispersions 141, 85, 75 km/s (hot variant 160, 110, 100), truncated at escape. I integrate disk injection along all passages with exponential scale length 2.6 kpc and Gaussian height 100 pc. Isotropic speeds relative to circular motion follow truncated Gaussians of 450 ± 160 (100–1200) or 1500 ± 350 (800–2500) km/s. The cluster proxy uses speed to the power −8/3 over 80–800 km/s, motivated by [Perets & Šubr](https://arxiv.org/abs/1202.2356) for young clusters. It does not cover nuclear or globular-cluster ejections.

Each speed density is divided by 4π times speed squared. I normalize each transported model with 32,768 local velocity draws per potential. These comparisons assume steady injection and visibility over the stated horizon. The abundance examples are sensitivity tests. Neither the WD production rates, cooling histories nor survey selection were fitted.

Use Python 3.12 and install requirements.txt from the linked code folder. The command regenerates orbit samples, summary.csv, comparison.csv, forecast.csv and traceback.webp offline. Use the broadg rows of run 600 for baseline results. The optional photos.py refreshes the cached distance likelihoods online. Data credits include ESA/Gaia/DPAC, Pan-STARRS1 and the Montréal model authors. Prepared with Codex assistance.
