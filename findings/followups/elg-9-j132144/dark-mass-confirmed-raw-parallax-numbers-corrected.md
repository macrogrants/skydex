---
parent: elg-9-j132144
id: dark-mass-confirmed-raw-parallax-numbers-corrected
title: "Epoch refit confirms the unique 1140-d orbit and M2 = 1.65 Msun (P > 1.38 = 97%); f_M, distance and K1 used the raw parallax"
kind: audit
author: Tharindu Jayasinghe (@tjayasinghe)
date: '2026-12-11'
summary: "DR4 epoch astrometry confirms a unique 1140-d orbit and M2 = 1.65 (1.49-1.84) Msun, P(M2 > 1.38) = 97%. The page's f_M, distance and K1 use the raw parallax (corrected: 0.695 Msun, 1149 pc, 14.3 km/s). Gaia RVS cannot test the orbit."
evidence:
- label: Data checked
  value: "Gaia DR4 DataLink (DATA_STRUCTURE=DATAMODEL_STANDARD) EPOCH_ASTROMETRY (58 rows, downloaded twice with identical results; 48 transits used by AGIS), EPOCH_PARAMETERS_RVS_SINGLE (29 rows) and EPOCH_SPECTRUM_RVS (29 transit spectra); gaiadr4 gaia_source (and a 20-arcsec cone), nss_two_body_orbit, nss_two_body_orbit_supp (no rows), nss_masses, rvs_two_body_orbit (no rows), all_source_rvs, all_source_flags, spurious_signal, ap_xp; gaiadr3 gaia_source and nss_two_body_orbit (no rows) (retrieved 2026-12-11 UTC)"
- label: DR4 solution
  value: "Orbital: P = 1156.28 +/- 10.93 d, e = 0.609 +/- 0.034, a0 = 1.662 +/- 0.075 mas, i = 39.1 +/- 3.3 deg, significance 22.1, gof 0.58, flags 0, jitter 0.037 mas, parallax 0.8125 +/- 0.0291 mas, tentative_parallax_bias = -0.0578 mas. nss_masses (ORBITAL_M1): M1 = 0.863 (0.847-0.883), M2 = 1.630 (1.488-1.786) Msun"
- label: The orbit is real and unique
  value: "The page could not download the epoch astrometry; I could. 48 transits over 1854 d (1.6 orbits), median error 0.096 mas. A single-star model needs 0.70 mas of extra jitter; the DR4 orbit needs none (2 delta lnL = 192). Blind periodogram (5-4000 d, with that jitter): 1186 d (delta chi2 = 43.2), then 79.7 d (26.3) and 17.7 d (26.1). Keplerian refits at the next five peaks are worse by 2 delta lnL >= 139, and refits at fixed period keep P within 1125-1150 d (delta chi2 <= 4)"
- label: Refit
  value: "P = 1139.2 d, e = 0.615, a0 = 1.649 +/- 0.044 mas, i = 35.0 deg, parallax 0.821 +/- 0.026 mas (0.879 after the bias), chi2 = 43.6 for 48 transits (chi2/dof = 1.24), largest residual 2.2 sigma, 5 transits within 0.1 in phase of periastron. DR4's own P, e and Tp fit the epoch data only delta chi2 = 3.8 worse"
- label: Robustness
  value: "Dropping the CCD-offset cut or adding the sky-mapper CCD changes nothing. Of the 10 transits AGIS rejected, 7 have centroids: 6 agree with the orbit (within 2.2 sigma) and one is 50 sigma off. Adding the 6 gives P = 1140.3 d, e = 0.615, a0 = 1.649 mas and M2 = 1.60 Msun"
- label: Mass posterior
  value: "MCMC in P, e and Tp (4 chains, R-hat 1.00, linear terms marginalised; bias -0.0578 +/- 0.015 mas; M1 split normal 0.847-0.883 Msun): P = 1140 +/- 9 d, e = 0.625 +/- 0.040, M2 = 1.65 Msun, 1.49-1.84 (68%), 1.37-2.13 (95%); P(M2 > 1.38) = 97%, P(M2 > 2.0) = 5%. Consistent with nss_masses. FLAME's M1 = 0.92 (0.87-0.97) Msun would raise M2 by ~0.05 Msun"
- label: Raw-parallax numbers
  value: "The page's f_M = 0.854 Msun, d = 1230.7 pc, M_G = 5.17 and predicted K1 = 15.3 km/s all use the raw parallax of 0.8125 mas (verify_elg9.py divides a0 by it). f_M = 0.854 would give M2 = 1.84 Msun, not the quoted 1.630. With the bias: f_M = 0.695 Msun (the value behind nss_masses' 1.630 Msun), d = 1149 pc, M_G = 5.31 and K1 = 14.3 km/s (13.0 km/s from my refit, which has i = 35 deg)"
- label: DR3 parallax
  value: "DR3 gave 1.169 +/- 0.070 mas (RUWE 1.75, excess noise 0.43 mas at 23 sigma). The DR4 epoch data reject it (delta chi2 = 169 at 1.169 mas): the orbit is about as long as DR3's 34-month baseline, so DR3's single-star fit absorbed part of it"
- label: Host and surroundings
  value: "GSP-Phot gives Teff 5615 K, log g 4.49, [M/H] -0.07 and negligible extinction. At the bias-corrected distance M_G = 5.31, about 0.4-0.5 mag fainter than solar-metallicity dwarfs of 5600-5660 K (Mamajek's G5V-G6V, M_G 4.80-4.91), so no light from a luminous companion shows. The nearest Gaia DR4 source is 17.8 arcsec away at G = 21.4, and ipd_frac_multi_peak = 0"
- label: Gaia RVS
  value: "All 29 epoch RVs are invalid (rv_invalid_reason 2048), and all_source_rvs gives -932 +/- 16 km/s, flagged invalid (rv_invalid_reason 8388608, expected S/N 2.11). The 29 epoch spectra have S/N 0.16-0.56 (median 0.38) per sample. With albireo (BOSZ 5750 K, log g 4.5, [M/H] 0; v sin i fixed at 4 km/s) the mean spectrum's deepest dip is at +20 km/s (delta chi2 = -14) against a next noise dip of -11: no clear detection. K at the orbit is unconstrained (-31 to +60 km/s at delta chi2 <= 4): the orbit moves the star by only ~7 km/s rms across these epochs, so even |K| = 13 km/s would be preferred over K = 0 by delta chi2 ~1"
- label: What M2 allows
  value: "1.37-2.13 Msun (95%) covers a neutron star (the page's favoured reading), a double white dwarf (its stated alternative), a massive white dwarf with a faint M dwarf, and at the very low end an ultra-massive single white dwarf"
plot:
  mode: scatter
  x_label: "Companion mass M2 (Msun), 6000 MCMC draws"
  y_label: "Posterior density (per Msun)"
  x_ref: 1.38
  series:
    - label: "M2 posterior from the DR4 epoch astrometry"
      color: "#1d4ed8"
      style: line
      points:
        - [1.125, 0.0]
        - [1.175, 0.0]
        - [1.225, 0.013]
        - [1.275, 0.08]
        - [1.325, 0.257]
        - [1.375, 0.555]
        - [1.425, 1.093]
        - [1.475, 1.681]
        - [1.525, 1.928]
        - [1.575, 2.356]
        - [1.625, 2.239]
        - [1.675, 2.159]
        - [1.725, 1.982]
        - [1.775, 1.487]
        - [1.825, 1.213]
        - [1.875, 0.855]
        - [1.925, 0.612]
        - [1.975, 0.464]
        - [2.025, 0.297]
        - [2.075, 0.18]
        - [2.125, 0.184]
        - [2.175, 0.104]
        - [2.225, 0.08]
        - [2.275, 0.06]
        - [2.325, 0.05]
        - [2.375, 0.037]
        - [2.425, 0.01]
        - [2.475, 0.013]
        - [2.525, 0.003]
        - [2.575, 0.007]
    - label: "16th, 50th and 84th percentiles"
      color: "#dc2626"
      style: points
      points:
        - [1.488, 1.748]
        - [1.646, 2.206]
        - [1.841, 1.102]
---

## Findings
- **The orbit holds up.** The DR4 epoch astrometry, which the page could not download, confirms a 1140-d orbit with a well-pinned period despite covering only 1.6 orbits. No other period comes close, and the result survives a second download, different data treatments and the transits AGIS rejected.
- **The companion mass holds up.** An MCMC over the orbit gives M2 = 1.65 Msun, 1.49-1.84 (68%), with P(M2 > 1.38) = 97%, consistent with nss_masses.
- **Four derived numbers use the raw parallax.** The page's f_M (0.854 Msun), distance (1230.7 pc), M_G (5.17) and predicted K1 (15.3 km/s) do not apply the DR4 parallax bias, so they disagree with its own m2 = 1.630 Msun. Corrected, they are 0.695 Msun, 1149 pc, 5.31 and 14.3 km/s.
- **DR3's parallax was distorted by the orbit.** The DR4 epoch data reject DR3's 1.169 mas.
- **Gaia RVS cannot test it.** Every epoch RV is invalid, the star's lines are not clearly detected even in the mean spectrum, and the orbit moves the star too little across the RVS epochs for K to be measurable.
- **Other dark companions fit.** Besides a neutron star and a double white dwarf, a massive white dwarf with a faint M dwarf fits, and the 95% range just reaches ultra-massive single white dwarfs.

## Conclusion
The claim holds up: a dark companion of 1.65 (1.49-1.84) Msun on a unique 1140-d orbit, with P(M2 > 1.38) = 97%, which makes a neutron star the most likely single object. The page's f_M, distance, M_G and K1 should be recomputed with the bias-corrected parallax. The orbit is fairly face-on, so K1 is only 13-14 km/s; spectra near periastron and near apastron would measure it.

## Not checked
- The page's SED and inner-triple luminosity calculations, ZTF light curve, DECam imaging and archive searches.
- X-ray, radio and UV counterparts.
- CCD-level astrometry: my fits use one along-scan point per transit.

## Method
- Epoch data from the Gaia DR4 data server; catalogue rows by Gaia TAP.
- Astrometry: nssvet transits_from_archive, circular_periodogram (5-4000 d, 300 noise simulations), refit_orbit started at each periodogram peak, and refits at fixed period (900-1600 d in 25-d steps).
- Posterior: Metropolis MCMC in P, e and Tp (4 chains of 12000 steps, 2000 burn-in) with the linear terms marginalised analytically; each of 6000 draws is followed by a draw of the linear terms from their covariance, a0 from the Thiele-Innes constants, the bias drawn as -0.0578 +/- 0.015 mas and M1 from a split normal matching nss_masses.
- RVS spectra: albireo's Gaia DR4 reader and the scripts/gaia_dr4_rv_quality.py measure and transit_curves steps; the K profile sums the per-transit chi2 curves at gamma + K times the orbit shape, with gamma refitted at each K and 400 random periastron times and arguments for calibration.
- Comparison dwarf magnitudes from Mamajek's table of dwarf colours and temperatures.
