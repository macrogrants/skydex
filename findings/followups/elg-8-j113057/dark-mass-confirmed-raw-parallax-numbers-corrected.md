---
parent: elg-8-j113057
id: dark-mass-confirmed-raw-parallax-numbers-corrected
title: "Epoch refit confirms the unique 314-d orbit and M2 = 1.71 Msun (P > 1.38 = 95%); f_M, distance and K1 used the raw parallax"
kind: audit
author: Tharindu Jayasinghe (@tjayasinghe)
date: '2026-12-11'
summary: "DR4 epoch astrometry confirms a unique 313.6-d orbit and M2 = 1.71 (1.50-1.99) Msun, P(M2 > 1.38) = 95%. The page's f_M, distance and K1 use the raw parallax (corrected: 0.74 Msun, 1412 pc, 32.4 km/s). RVS spectra show the star but cannot measure K."
evidence:
- label: Data checked
  value: "Gaia DR4 DataLink (DATA_STRUCTURE=DATAMODEL_STANDARD) EPOCH_ASTROMETRY (98 transits after nssvet parsing), EPOCH_PARAMETERS_RVS_SINGLE (53 rows) and EPOCH_SPECTRUM_RVS (53 transit spectra); gaiadr4 gaia_source (and a 20-arcsec cone), nss_two_body_orbit, nss_two_body_orbit_supp (no rows), nss_masses, all_source_rvs, all_source_flags, spurious_signal, ap_xp; gaiadr3 gaia_source and nss_two_body_orbit (no rows) (retrieved 2026-12-11 UTC)"
- label: DR4 solution
  value: "Orbital: P = 313.46 +/- 1.72 d, e = 0.505 +/- 0.108, a0 = 0.579 +/- 0.036 mas, i = 80.3 +/- 3.3 deg, significance 16.1, gof -1.98, flags 0, jitter 0, parallax 0.6501 +/- 0.0313 mas, tentative_parallax_bias = -0.0582 mas. nss_masses (ORBITAL_M1): M1 = 0.871 (0.870-0.901), M2 = 1.696 (1.484-1.939) Msun"
- label: The orbit is real and unique
  value: "The page could not download the epoch astrometry; I could. 98 transits over 1888 d, median error 0.129 mas. A single-star model needs 0.242 mas of extra jitter; the DR4 orbit needs none (2 delta lnL = 184). Blind periodogram (5-3000 d, with that jitter): 313.1 d (delta chi2 = 80.2), then 55.0 d (42.2) and 72.5 d (39.0). Keplerian refits at the next five peaks (72.5, 55.1, 23.5, 5.9, 5.3 d) are worse by 2 delta lnL >= 123"
- label: Refit
  value: "P = 313.6 +/- 1.6 d, e = 0.52 +/- 0.13, a0 = 0.575 +/- 0.031 mas, i = 78.6 deg, parallax 0.650 +/- 0.029 mas (0.708 after the bias), chi2 = 61.6 for 98 transits. f(M) = 0.725 Msun and M2 = 1.68 Msun for M1 = 0.871 Msun; predicted K1 = 32.4 km/s"
- label: Mass posterior
  value: "6000 draws (Laplace approximation in P, e, Tp; linear covariance for parallax and Thiele-Innes terms; bias -0.0582 +/- 0.015 mas; M1 split normal 0.870-0.901 Msun): M2 = 1.71 Msun, 1.50-1.99 (68%), 1.33-2.37 (95%); P(M2 > 1.38) = 95%, P(M2 > 2.0) = 15%. a0 and the parallax are uncorrelated (r = 0.03). FLAME's M1 = 0.92 (0.87-0.96) Msun would raise M2 by ~0.04 Msun"
- label: Raw-parallax numbers
  value: "The page's f_M = 0.957 Msun, d = 1538 pc, M_G = 5.21 and predicted K1 = 35.3 km/s all use the raw parallax of 0.6501 mas (verify_elg8.py divides a0 by it). f_M = 0.957 would give M2 = 1.98 Msun, not the quoted 1.696. With the bias: f_M = 0.740 Msun (the value behind nss_masses' 1.696 Msun), d = 1412 pc, M_G = 5.39 (A_G = 0.016) and K1 = 32.4 km/s"
- label: Zero jitter
  value: "chi2 = 61.6 for 98 transits and 13 fitted parameters is chi2/dof = 0.72: at G = 16.2 the per-transit errors are ~18% too large, so zero astrometric jitter follows from the errors and is not by itself a sign of an unusually clean orbit"
- label: Host and surroundings
  value: "GSP-Phot gives Teff 5564 K, log g 4.51, [M/H] -0.03. At the bias-corrected distance M_G = 5.39, about 0.4 mag fainter than a solar-metallicity 5550 K dwarf (Mamajek's G7V, M_G 5.01), so no light from a luminous companion shows. DR3 gave 0.732 +/- 0.048 mas (RUWE 1.17), consistent with the bias-corrected DR4 parallax. The nearest Gaia DR4 source is 10.9 arcsec away at G = 20.6, and ipd_frac_multi_peak = 0"
- label: Gaia RVS
  value: "All 53 epoch RVs are invalid (rv_invalid_reason 2048), and all_source_rvs gives 7.2 +/- 10.7 km/s, flagged invalid (rv_invalid_reason 8388608, expected S/N 1.83). The 53 epoch spectra have S/N 0.12-0.42 (median 0.25) per sample, and 12 were deblended from a neighbour. With albireo and the RVS pipeline's own template (BOSZ 5750 K, log g 4.5, [M/H] 0) at v sin i = 4 km/s, the mean spectrum shows the star at +1 km/s (delta chi2 = -25, template amplitude 0.93; the next-deepest dip is -15)"
- label: K at the orbit
  value: "Per-transit albireo chi2 curves summed at gamma + K x the refitted orbit shape: all 53 transits give K = -30 km/s (-36 to -25 at delta chi2 <= 1), but K = 0 is worse by only 2.4 (random orbital phases do that well 37% of the time) and K = +32.4 by 7.3. Without the 12 deblended transits the best K is +18 km/s, with 0 and +/-32.4 all within delta chi2 = 1.6. Even if |K| = 32.4 km/s, these spectra could prefer it over K = 0 by only delta chi2 ~6, so Gaia RVS cannot measure K"
- label: What M2 allows
  value: "1.33-2.37 Msun (95%) covers a neutron star (the page's favoured reading), a double white dwarf (its stated alternative), a massive white dwarf with a faint M dwarf, and at the low end an ultra-massive single white dwarf"
plot:
  mode: scatter
  x_label: "Companion mass M2 (Msun), 6000 posterior draws"
  y_label: "Posterior density (per Msun)"
  x_ref: 1.38
  series:
    - label: "M2 posterior from the DR4 epoch astrometry"
      color: "#1d4ed8"
      style: line
      points:
        - [1.025, 0.0]
        - [1.075, 0.007]
        - [1.125, 0.007]
        - [1.175, 0.057]
        - [1.225, 0.097]
        - [1.275, 0.17]
        - [1.325, 0.374]
        - [1.375, 0.598]
        - [1.425, 0.818]
        - [1.475, 1.208]
        - [1.525, 1.419]
        - [1.575, 1.542]
        - [1.625, 1.569]
        - [1.675, 1.709]
        - [1.725, 1.629]
        - [1.775, 1.526]
        - [1.825, 1.302]
        - [1.875, 1.165]
        - [1.925, 1.015]
        - [1.975, 0.795]
        - [2.025, 0.664]
        - [2.075, 0.578]
        - [2.125, 0.404]
        - [2.175, 0.284]
        - [2.225, 0.244]
        - [2.275, 0.154]
        - [2.325, 0.134]
        - [2.375, 0.137]
        - [2.425, 0.073]
        - [2.475, 0.06]
        - [2.525, 0.083]
        - [2.575, 0.053]
        - [2.625, 0.033]
        - [2.675, 0.023]
        - [2.725, 0.023]
        - [2.775, 0.01]
        - [2.825, 0.01]
        - [2.875, 0.013]
        - [2.925, 0.003]
        - [2.975, 0.01]
    - label: "16th, 50th and 84th percentiles"
      color: "#dc2626"
      style: points
      points:
        - [1.495, 1.294]
        - [1.714, 1.647]
        - [1.989, 0.758]
---

## Findings
- **The orbit holds up.** The DR4 epoch astrometry, which the page could not download, confirms a 313.6-d orbit, and no other period comes close: the next periodogram peaks are all worse by 2 delta lnL >= 123.
- **The companion mass holds up.** Independent posterior draws give M2 = 1.71 Msun, 1.50-1.99 (68%), with P(M2 > 1.38) = 95%, matching nss_masses.
- **Four derived numbers use the raw parallax.** The page's f_M (0.957 Msun), distance (1538 pc), M_G (5.21) and predicted K1 (35.3 km/s) do not apply the DR4 parallax bias, so they disagree with its own m2 = 1.696 Msun. Corrected, they are 0.740 Msun, 1412 pc, 5.39 and 32.4 km/s.
- **Zero jitter reflects the errors.** The fit has chi2/dof = 0.72, so the per-transit errors are ~18% too large.
- **Gaia RVS sees the star but cannot measure K.** At slow rotation the mean of the 53 spectra shows the star's lines at +1 km/s. The per-transit spectra are too faint to measure K: the best fit is close to the predicted size (K = -30 km/s), but K = 0 is only delta chi2 = 2.4 worse, and the preference vanishes without the 12 deblended transits.
- **Other dark companions fit.** Besides a neutron star and a double white dwarf, a massive white dwarf with a faint M dwarf fits, and the 95% range reaches ultra-massive single white dwarfs.

## Conclusion
The claim holds up: a dark companion of 1.71 (1.50-1.99) Msun on a unique 313.6-d orbit, with P(M2 > 1.38) = 95%, which makes a neutron star the most likely single object. The page's f_M, distance, M_G and K1 should be recomputed with the bias-corrected parallax. Gaia's RVS spectra give the systemic velocity (about +1 km/s) but not K; two ground-based spectra a few months apart would measure the predicted K1 of ~32 km/s.

## Not checked
- The page's SED and inner-triple luminosity calculations, DSS imaging and archive searches.
- X-ray, radio and UV counterparts.
- CCD-level astrometry: my fits use one along-scan point per transit.
- The quality of Gaia's deblending of the 12 RVS transits.

## Method
- Epoch data from the Gaia DR4 data server; catalogue rows by Gaia TAP.
- Astrometry: nssvet transits_from_archive, circular_periodogram (5-3000 d, 300 noise simulations) and refit_orbit started at each periodogram peak.
- Posterior: a Laplace approximation to the chi2 surface in P, e and Tp (finite-difference Hessian, linear terms solved by weighted least squares at each point), 6000 draws, each followed by a draw of the linear terms from their covariance; a0 from the Thiele-Innes constants; the bias drawn as -0.0582 +/- 0.015 mas and M1 from a split normal matching nss_masses.
- RVS spectra: albireo's Gaia DR4 reader and the scripts/gaia_dr4_rv_quality.py measure and transit_curves steps (BOSZ 5750 K, log g 4.5, [M/H] 0; v sin i fixed at 4 km/s). The K profile sums the per-transit chi2 curves at gamma + K times the orbit shape, with gamma refitted at each K; 400 random periastron times and arguments calibrate the improvement over K = 0.
- Comparison dwarf magnitudes from Mamajek's table of dwarf colours and temperatures.
