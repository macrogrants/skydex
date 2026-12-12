---
parent: gaia-dr4-dark-6699674615509460352
id: epoch-refit-confirms-orbit-mass-slightly-higher
title: "Epoch refit and MCMC confirm the unique 1041-d orbit; M2 = 1.49 Msun with P(M2 > 1.38) = 75%, a little above the page's 61%"
kind: audit
author: Tharindu Jayasinghe (@tjayasinghe)
date: '2026-12-11'
summary: "DR4 epoch astrometry confirms a unique 1041-d orbit that is already visible in the DR3-era transits. An MCMC gives M2 = 1.49 (1.34-1.69) Msun and P(M2 > 1.38) = 75%. Gaia RVS spectra favour the predicted K weakly but do not detect it."
evidence:
- label: Data checked
  value: "Gaia DR4 DataLink (DATA_STRUCTURE=DATAMODEL_STANDARD) EPOCH_ASTROMETRY (54 rows, 50 transits used by AGIS), EPOCH_PARAMETERS_RVS_SINGLE (22 rows) and EPOCH_SPECTRUM_RVS (22 transit spectra); gaiadr4 gaia_source, nss_two_body_orbit, nss_two_body_orbit_supp (no rows), nss_masses, rvs_two_body_orbit (no rows), all_source_rvs, all_source_flags, spurious_signal, ap_xp; gaiadr3 gaia_source and nss_two_body_orbit (no rows) (retrieved 2026-12-11 UTC)"
- label: DR4 solution
  value: "Orbital: P = 1046.22 +/- 9.93 d, e = 0.657 +/- 0.063, a0 = 1.232 +/- 0.051 mas, i = 84.4 deg, significance 24.0, gof 1.23, flags 0, jitter 0.062 mas, 382 of 440 AL observations good, parallax 0.7009 +/- 0.0365 mas, tentative_parallax_bias = -0.0540 mas. nss_masses (ORBITAL_M1): M1 = 0.917 (0.846-0.986), M2 = 1.424 (1.266-1.614) Msun"
- label: The orbit is real and unique
  value: "50 transits over 1875 d (1.8 orbits), median error 0.100 mas. A single-star model needs 0.52 mas of extra jitter; the DR4 orbit needs none (2 delta lnL = 162). Blind periodogram (5-4000 d, with that jitter): 1003 d (delta chi2 = 42.0), then 17.6 d (39.8) and 51.6 d (33.1); Keplerian refits at the next five peaks are worse by 2 delta lnL >= 45. DR4's own P, e and Tp fit the epoch data only delta chi2 = 0.6 worse than my refit"
- label: Seen from the start
  value: "The 26 transits from DR3's time span (before 2017-05-28) already need 0.31 mas of extra jitter as a single star, matching DR3's RUWE of 1.65 and excess noise of 0.345 mas (14.6 sigma); the 24 later transits need 0.62 mas. The wobble is present throughout, unlike solutions that appear only when DR3 and later data are combined"
- label: Refit
  value: "P = 1041.1 d, e = 0.685, a0 = 1.231 +/- 0.036 mas, i = 84.8 deg, omega = 29.7 deg, parallax 0.689 +/- 0.029 mas (0.743 after the bias), chi2 = 51.9 for 50 transits (chi2/dof = 1.40), largest residual 2.1 sigma, 9 transits within 0.1 in phase of periastron. This matches the page's own refit (1040.89 d, e = 0.663, a0 = 1.2168 mas, chi2 = 52.96). Predicted K1 = 23.7 km/s"
- label: Mass posterior
  value: "MCMC in P, e and Tp (4 chains, R-hat 1.00, linear terms marginalised; bias -0.0540 +/- 0.015 mas; M1 split normal 0.846-0.986 Msun): P = 1041.8 +/- 8.5 d, e = 0.695 +/- 0.056, M2 = 1.49 Msun, 1.34-1.69 (68%), 1.21-1.94 (95%); P(M2 > 1.38) = 75%, P(M2 > 1.40) = 71%. The page has 1.428 (1.263-1.621) Msun and 60.9%; the difference comes from my refit's slightly smaller parallax and higher eccentricity. corr(parallax, a0) = -0.10, as on the page"
- label: Error bars and flags
  value: "chi2/dof = 1.40 (the page reports 1.394) and DR4 fits 0.062 mas of jitter, so the per-transit errors are not overestimated here. The rejected AL observations, jitter and raised ipd_gof_harmonic_amplitude that the page discloses leave no trace in the epoch fit: the largest residual is 2.1 sigma and astro_scanangle_sig35 = 1.92"
- label: Gaia RVS
  value: "All 22 epoch RVs are invalid (rv_invalid_reason 2048), and all_source_rvs gives 11.9 +/- 6.5 km/s, flagged invalid (rv_invalid_reason 8388608, expected S/N 1.74). The 22 epoch spectra have S/N 0.12-0.54 (median 0.34) per sample. With albireo (BOSZ 5750 K, log g 4.5, [M/H] 0; v sin i fixed at 4 km/s) the mean spectrum's deepest dip is at +12 km/s (delta chi2 = -45), at the catalogue RV, but the next noise dip is -37: a marginal detection"
- label: K at the orbit
  value: "Per-transit albireo chi2 curves summed at gamma + K x the refitted orbit shape give K = -24 km/s (-29 to -20 at delta chi2 <= 1, -37 to +14 at <= 4): the predicted size (23.7 km/s) with the sign of the mirror-image orientation that astrometry alone cannot exclude. But K = 0 is worse by only delta chi2 = 3.3, random orbital phases do as well 39% of the time, and even a true |K| = 23.7 km/s would be preferred over K = 0 by only delta chi2 ~12 in these spectra. Consistent with the orbit, not a detection"
- label: Host
  value: "GSP-Phot gives Teff 5781 K, log g 4.46, [M/H] -0.04, A_G 0.15. At the bias-corrected distance (1325 pc) M_G = 4.98, slightly fainter than a solar-type dwarf, so no light from a luminous companion shows. FLAME gives M1 = 0.977 (0.914-1.035) Msun; the page adopts nss_masses' 0.917, and FLAME's value would raise M2 by ~0.04 Msun"
- label: What M2 allows
  value: "1.21-1.94 Msun (95%) covers a low-mass neutron star and an ultra-massive white dwarf, as the page says, and also a dark inner pair: a double white dwarf, or a massive white dwarf with a faint M dwarf"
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
        - [0.925, 0.0]
        - [0.975, 0.003]
        - [1.025, 0.003]
        - [1.075, 0.027]
        - [1.125, 0.117]
        - [1.175, 0.324]
        - [1.225, 0.634]
        - [1.275, 1.055]
        - [1.325, 1.615]
        - [1.375, 2.036]
        - [1.425, 2.246]
        - [1.475, 2.32]
        - [1.525, 2.093]
        - [1.575, 1.819]
        - [1.625, 1.672]
        - [1.675, 1.121]
        - [1.725, 0.915]
        - [1.775, 0.648]
        - [1.825, 0.474]
        - [1.875, 0.244]
        - [1.925, 0.194]
        - [1.975, 0.134]
        - [2.025, 0.1]
        - [2.075, 0.067]
        - [2.125, 0.043]
        - [2.175, 0.03]
        - [2.225, 0.017]
        - [2.275, 0.013]
        - [2.325, 0.003]
        - [2.375, 0.02]
        - [2.425, 0.0]
        - [2.475, 0.013]
    - label: "16th, 50th and 84th percentiles"
      color: "#dc2626"
      style: points
      points:
        - [1.335, 1.7]
        - [1.491, 2.246]
        - [1.687, 1.074]
---

## Findings
- **The orbit holds up.** The DR4 epoch astrometry confirms a unique 1041-d orbit, the catalogue solution fits the epoch data essentially as well as my refit, and the wobble is already present in the transits from DR3's time span.
- **The mass is slightly higher than the page's.** An MCMC over the orbit gives M2 = 1.49 (1.34-1.69) Msun and P(M2 > 1.38) = 75%, against the page's 1.43 Msun and 61%. Both straddle the Chandrasekhar limit; the odds lean a little more toward a neutron star.
- **The disclosed quality flags do not bite.** The epoch fit is clean (largest residual 2.1 sigma, chi2/dof 1.40, weak scan-angle signal).
- **Gaia RVS weakly favours the predicted orbit.** The star is marginally detected at its catalogue RV, and the K fit lands on the predicted size (-24 km/s), but it beats K = 0 by only delta chi2 = 3.3, so this is not a detection.
- **The list of companions is longer.** A double white dwarf or a massive white dwarf with a faint M dwarf fits the dark mass as well as a single compact object.

## Conclusion
The claim holds up: a dark companion of 1.49 (1.34-1.69) Msun on a unique 1041-d, e = 0.69 orbit, with P(M2 > 1.38) of about 75% rather than 61%. Gaia's RVS spectra are consistent with the predicted K of ~23 km/s but too faint to confirm it. With e = 0.69, spectra bracketing periastron would capture most of the velocity swing and settle both K and the mass.

## Not checked
- The page's SED fit, AMRF calculation, cross-validation, leave-one-group-out tests and archive searches.
- X-ray and radio counterparts.
- CCD-level astrometry: my fits use one along-scan point per transit.

## Method
- Epoch data from the Gaia DR4 data server; catalogue rows by Gaia TAP.
- Astrometry: nssvet transits_from_archive, circular_periodogram (5-4000 d, 300 noise simulations), refit_orbit at each periodogram peak, and single-star fits restricted to before and after 2017-05-28.
- Posterior: Metropolis MCMC in P, e and Tp (4 chains of 12000 steps, 2000 burn-in) with the linear terms marginalised analytically; each of 6000 draws is followed by a draw of the linear terms from their covariance, a0 from the Thiele-Innes constants, the bias drawn as -0.0540 +/- 0.015 mas and M1 from a split normal matching nss_masses.
- RVS spectra: albireo's Gaia DR4 reader and the scripts/gaia_dr4_rv_quality.py stack, measure and transit_curves steps; the K profile sums the per-transit chi2 curves at gamma + K times the orbit shape, with gamma refitted at each K and 400 random periastron times and arguments for calibration.
