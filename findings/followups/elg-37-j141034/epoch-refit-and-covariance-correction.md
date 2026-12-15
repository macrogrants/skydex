---
parent: elg-37-j141034
id: epoch-refit-and-covariance-correction
kind: correction
author: Tharindu Jayasinghe (@tjayasinghe)
date: '2026-12-15'
title: ELG-37 epoch refit recovers the orbit and corrects the period–semimajor axis correlation
summary: Gaia DR4 gives corr(a₀,P) = +0.807. The quoted −0.641 pairs a₀ with periastron time. Joint draws give 1.84 [1.46, 2.40] solar masses. A blind epoch fit recovers 1,750 days. Binding and a natal-kick ceiling remain open.
evidence:
  - label: Covariance
    value: R[5,10] = +0.8071985 and R[5,11] = −0.6408533 in zero-based Orbital order.
  - label: Epoch fit
    value: 1,013 host CCDs. Period 1,749.8 d, e = 0.265, a₀ = 1.215 mas. Held-out RMS drops from 1.048 to 0.742 mas.
  - label: Wide association
    value: Joint parallax and proper motion χ² = 1.81 for 3 degrees of freedom. Projected escape speed 0.71 km/s.
images:
  figures:
    - src: findings/followups/elg-37-j141034/assets/epoch-refit-and-covariance-correction/ELG-37.webp
      caption: Period search, group bootstrap, relative transverse velocity draws and recoil for a circular progenitor. The circle in C is the projected escape scale. The shaded band in D marks the same speed scale.
    - src: findings/followups/elg-37-j141034/assets/epoch-refit-and-covariance-correction/ELG-37-RV.webp
      caption: Dark mass with the corrected covariance and the December 14 approximation. Forecast absolute RV changes relative to 15 April 2027 show central 68% intervals. The red line marks 10 km/s.
  crosshair: false
reproduce:
  command: python3 -I findings/followups/elg-37-j141034/code/epoch-refit-and-covariance-correction/reproduce.py
  files:
    - path: findings/followups/elg-37-j141034/code/epoch-refit-and-covariance-correction/A.csv
      label: Host Gaia DR4 epoch astrometry
    - path: findings/followups/elg-37-j141034/code/epoch-refit-and-covariance-correction/audit.py
      label: Catalog covariance and astrometric association
    - path: findings/followups/elg-37-j141034/code/epoch-refit-and-covariance-correction/B.csv
      label: Neighbor Gaia DR4 epoch astrometry
    - path: findings/followups/elg-37-j141034/code/epoch-refit-and-covariance-correction/check.py
      label: Optional nssvet replication
    - path: findings/followups/elg-37-j141034/code/epoch-refit-and-covariance-correction/diagnostics.py
      label: Polynomial controls and mass function test
    - path: findings/followups/elg-37-j141034/code/epoch-refit-and-covariance-correction/epoch.py
      label: Along-scan Keplerian model
    - path: findings/followups/elg-37-j141034/code/epoch-refit-and-covariance-correction/extras.py
      label: Optional PS1 and sample downloads
    - path: findings/followups/elg-37-j141034/code/epoch-refit-and-covariance-correction/fetch.py
      label: Optional Gaia downloads
    - path: findings/followups/elg-37-j141034/code/epoch-refit-and-covariance-correction/field.csv
      label: Local proper motion controls
    - path: findings/followups/elg-37-j141034/code/epoch-refit-and-covariance-correction/forecast.py
      label: Absolute RV changes over prospective dates
    - path: findings/followups/elg-37-j141034/code/epoch-refit-and-covariance-correction/gaiadr3.gaia_source.csv
      label: gaiadr3.gaia_source
    - path: findings/followups/elg-37-j141034/code/epoch-refit-and-covariance-correction/gaiadr4.all_source_astrometry.csv
      label: gaiadr4.all_source_astrometry
    - path: findings/followups/elg-37-j141034/code/epoch-refit-and-covariance-correction/gaiadr4.ap_xp.csv
      label: gaiadr4.ap_xp
    - path: findings/followups/elg-37-j141034/code/epoch-refit-and-covariance-correction/gaiadr4.gaia_source.csv
      label: gaiadr4.gaia_source
    - path: findings/followups/elg-37-j141034/code/epoch-refit-and-covariance-correction/gaiadr4.nss_masses.csv
      label: gaiadr4.nss_masses
    - path: findings/followups/elg-37-j141034/code/epoch-refit-and-covariance-correction/gaiadr4.nss_two_body_orbit.csv
      label: gaiadr4.nss_two_body_orbit
    - path: findings/followups/elg-37-j141034/code/epoch-refit-and-covariance-correction/light.py
      label: ZTF scatter
    - path: findings/followups/elg-37-j141034/code/epoch-refit-and-covariance-correction/order.py
      label: Fisher matrix parameter order test
    - path: findings/followups/elg-37-j141034/code/epoch-refit-and-covariance-correction/other.py
      label: Catalog, photometry and kinematics
    - path: findings/followups/elg-37-j141034/code/epoch-refit-and-covariance-correction/psA.csv
      label: PS1 host
    - path: findings/followups/elg-37-j141034/code/epoch-refit-and-covariance-correction/psB.csv
      label: PS1 neighbor
    - path: findings/followups/elg-37-j141034/code/epoch-refit-and-covariance-correction/refit.py
      label: Period search, group tests and reflex prediction
    - path: findings/followups/elg-37-j141034/code/epoch-refit-and-covariance-correction/reproduce.py
      label: Run all offline tests and regenerate both plots
    - path: findings/followups/elg-37-j141034/code/epoch-refit-and-covariance-correction/requirements.txt
      label: Tested offline dependencies
    - path: findings/followups/elg-37-j141034/code/epoch-refit-and-covariance-correction/retry.py
      label: Optional alternate ZTF query
    - path: findings/followups/elg-37-j141034/code/epoch-refit-and-covariance-correction/run.py
      label: Blind orbit, photocenter and recoil tests
    - path: findings/followups/elg-37-j141034/code/epoch-refit-and-covariance-correction/sample.csv
      label: Selected Gaia NSS targets
    - path: findings/followups/elg-37-j141034/code/epoch-refit-and-covariance-correction/visualize.py
      label: Covariance and RV plot
    - path: findings/followups/elg-37-j141034/code/epoch-refit-and-covariance-correction/ztf.py
      label: Optional ZTF archive query
    - path: findings/followups/elg-37-j141034/code/epoch-refit-and-covariance-correction/zti.csv
      label: ZTF host i band
    - path: findings/followups/elg-37-j141034/code/epoch-refit-and-covariance-correction/ztr.csv
      label: ZTF host r band
---

## Correcting the December 14 amendment

The amendment uses −0.641 for the correlation between the photocenter semimajor axis and period. In the 66 packed Gaia DR4 Orbital correlations for **1485978183845369856** (A), the order is RA, Dec, parallax, PMRA, PMDec, a₀, argument of periastron, node, inclination, eccentricity, period and periastron time. Fill the strict lower triangle by rows and reflect. The a₀ correlations with period and periastron time are **+0.8072 and −0.6409**, respectively. The local inverse normal matrix from the epoch model independently gives about +0.77 for period. The positive covariance reduces the variance of (a₀/ϖ)³/P².

I drew 200,000 joint Gaussian realizations using the published errors, the tentative −0.05498 mas parallax bias and the parent's 0.7434 ± 0.04 solar mass primary. The dark-companion mass is **1.84 [1.46, 2.40] solar masses** (median and central 68%), consistent with Gaia nss_masses. The 2.275th percentile rises from the amended 1.00 to 1.19. About 90% of draws exceed 1.38. This threshold fraction cannot distinguish a neutron star from multiple dark objects. The optional nssvet replication gives 1.837 [1.465, 2.402].

With the primary mass fixed, using raw parallax gives a median 2.38 solar masses. Imposing common corrected parallax with B gives 2.03. Both are sensitivity tests. Extending the parent's interpolated halo luminosities to unequal pairs of 0.30–0.78 solar mass stars gives a maximum photocenter mass function near 0.17 versus 0.928 observed. This disfavors ordinary pairs within that grid. It leaves the composition of the dark companion open.

## Epoch astrometry and the reflex test

I retrieved ESA DataLink EPOCH_ASTROMETRY for A and **1485978179549964288** (B). Selecting used_by_agis_al gives 1,013 and 1,022 CCD measurements over 115 and 116 transits. The NSS fit used a different subset. I fit five astrometric parameters and four linear Thiele–Innes coefficients using the scan angles, parallax factors, barycentric timing and inverse variance weights.

A blind circular search over 150–6,000 days peaks at 1,707 days. Allowing eccentricity from 12 initial phases yields 1,749.8 days and lowers χ² from 1,884.0 to 992.1. At A's catalog period, phase and eccentricity, four orbital coefficients improve B's χ² by only 1.96. Equal-weight transit averages give 1,773 days and fitting a chromatic term gives 1,756 days.

Omitting each of 53 groups separated by gaps over four days gives periods of 1,710–1,810 days. Prediction improves over linear motion in 41 groups. A 600-draw group bootstrap gives 1.77 [1.40, 2.33] solar masses at fixed primary mass. Fifth-degree sky motion also predicts well (0.750 mas held-out RMS). The observations span only about one cycle and CCD errors can correlate.

The 3.6° comparison uses A in DR3 minus B in DR4 and a uniformly sampled sky trajectory. Projecting the orbit through DR4 scans within the DR3 window and fitting five parameters gives a proper-motion shift of (−0.729, −0.484) mas/yr, 14.2° from that mixed-release vector and 30.6° from the DR3-only pair difference. This window cannot recreate DR3 calibration or filtering. The full DR4 predicted shift (−0.301, +0.235) agrees closely with A's single-star minus orbital solution (−0.307, +0.238). The overlap in observations makes this an internal check.

## Association, chemistry and binding

I recover 5.0478 arcsec, 11,399 AU projected at 2,258 pc, and a close proper-motion match. Within 3 degrees and G ≤ 19.68, excluding A and B, I recover 0, 2 and 15 other sources within 0.0813, 0.30 and 1 mas/yr of A. I reproduced the selection of 236 targets. The quoted 1 in 9,699 extrapolates this local density to all targets. My full-field crossmatch timed out.

A physical association looks likely. The transverse difference of 0.87 km/s has component errors of 0.92 and 1.32 km/s. Both exceed the projected escape scale. A 3 km/s RV measurement can reject a gross mismatch but cannot resolve binding. The true line-of-sight separation also remains unknown.

GSP-Phot gives [Fe/H] of −1.33 for A and −0.24 for B, with fitted G extinctions of 0.067 and 0.273 mag. The latter is surprising given the low foreground reddening. Temperature, extinction and abundance degeneracies warrant differential spectroscopy before claiming shared composition. PS1 resolves both stars. For A, 994 clean ZTF r and 214 i measurements give Gaussian-scaled MADs of 0.0169 and 0.0178 mag. The g-band request timed out.

## What a wide survivor constrains

The parent sets instantaneous mass loss to zero and sums survival weights over a uniform speed grid. The wide star responds to the recoil of the inner center of mass, including the [symmetric mass-loss contribution](https://iopscience.iop.org/article/10.1088/1538-3873/aec47f). For a circular progenitor at the present inner periastron of 2.92 AU, two illustrative tangential solutions reproduce the nominal inner orbit. Losing 0.656 solar masses without a natal kick gives 1.83 km/s systemic recoil. Losing 0.358 solar masses with a 1.48 km/s prograde kick cancels the recoil. These examples do not establish a formation history.

I repeated the outer-only selection with zero mass loss, 180,000 trials per range, log-uniform initial axes, uniform eccentricities 0–0.7 and random phases and projection. I retained the parent's separation and pericenter cuts, solved Kepler's equation without its 0.995 eccentricity cap and integrated by trapezoids over 0–15 km/s. For initial axes of 500–20,000 and 50–50,000 AU, the conditional 90th percentiles are 2.23 and 3.58 km/s with flat speed weights. With a Maxwellian of dispersion 3 km/s they rise to 4.13 and 5.29. A universal 2–3 km/s natal-kick ceiling is unwarranted.

The expected host RV semi-amplitude is 10.75 [8.40, 13.39] km/s. Propagating the covariance to 15 April 2027 and 15 April 2029 gives an absolute RV change of 13.4 [4.6, 21.2] km/s. Multiple seasons would help constrain the systemic velocity and avoid assuming quadrature.

## Reproduction

Install the linked requirements in a Python 3.13 environment. The offline command regenerates both WebP figures, RVforecast.csv, bootstrap.csv and the two outer-orbit tables. The RV forecast uses 100,000 trials with negative eccentricities discarded. The optional check.py uses nssvet revision eca3a4a51e851350438e6b1bad8af9b936dbc9d2. Optional archive refresh scripts use requests from the code directory. Data credits include ESA/Gaia/DPAC, Pan-STARRS via MAST and ZTF via IRSA. Prepared with Codex assistance.
