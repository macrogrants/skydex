---
parent: elg-7-j110718
id: mass-tied-to-parallax-rvs-cannot-test
title: "The 423-d orbit is real and unique, but its near-annual period ties the mass to the parallax (1.55-2.1 Msun, 68%); Gaia RVS cannot test it"
kind: audit
author: Tharindu Jayasinghe (@tjayasinghe)
date: '2026-12-11'
summary: "DR4 epoch astrometry confirms a unique 422.7-d orbit, but a0 trades off against the parallax: M2 = 1.78 Msun, 1.55-2.1 (68%), 1.35-2.5 (95%). Zero jitter reflects overestimated errors, and the RVS spectra are too faint to show the star's lines."
evidence:
- label: Data checked
  value: "Gaia DR4 DataLink (DATA_STRUCTURE=DATAMODEL_STANDARD) EPOCH_ASTROMETRY (86 transits after nssvet parsing), EPOCH_PARAMETERS_RVS_SINGLE (47 rows), EPOCH_SPECTRUM_RVS (47 transit spectra) and EPOCH_PHOTOMETRY; gaiadr4 gaia_source, nss_two_body_orbit, nss_two_body_orbit_supp (no rows), nss_masses, rvs_two_body_orbit (no rows), spurious_signal, all_source_rvs, all_source_flags, ap_xp; gaiadr3 gaia_source and nss_two_body_orbit (no rows) (retrieved 2026-12-11 UTC)"
- label: DR4 solution
  value: "Orbital: P = 422.77 +/- 1.70 d, e = 0.361 +/- 0.074, a0 = 0.899 +/- 0.050 mas, i = 58.7 +/- 3.4 deg, significance 18.1, gof -1.13, jitter 0, parallax 0.7674 +/- 0.0479 mas, tentative_parallax_bias = -0.0588 mas. nss_masses (ORBITAL_M1, flux ratio fixed at 0): M1 = 0.759, M2 = 1.896 (1.597-2.263) Msun, which matches the bias-corrected parallax (f(M) = 0.96 Msun); the page's f_M = 1.201 Msun uses the raw parallax"
- label: The orbit is real and unique
  value: "86 transits over 1891 d, median error 0.134 mas. A single-star model needs 0.402 mas of extra jitter; an orbit needs none (2 delta lnL = 225). Blind periodogram (with that jitter): 426.8 d (delta chi2 = 77.5), then 61.1 d (46.5) and 41.7 d (40.8). Keplerian refits at the next four peaks (61, 42, 20, 13.5 d) are worse by 2 delta lnL >= 140"
- label: Refit
  value: "P = 422.65 d, e = 0.34, a0 = 0.882 +/- 0.044 mas, parallax 0.779 +/- 0.037 mas (0.838 after the bias), chi2 = 55.6 for 86 transits. f(M) = 0.87 Msun and M2 = 1.78 Msun for M1 = 0.76 Msun; predicted K = 24.6 km/s"
- label: Mass against parallax
  value: "With the 1.16-yr period the orbit and the parallax trade off: holding the measured parallax at 0.70 / 0.75 / 0.80 / 0.85 / 0.90 mas and refitting gives a0 = 0.913 / 0.894 / 0.875 / 0.857 / 0.839 mas, delta chi2 = 2.3 / 0.2 / 0 / 1.9 / 5.9 and M2 = 2.32 / 1.95 / 1.67 / 1.44 / 1.26 Msun. So M2 = 1.55-2.1 Msun at delta chi2 <= 1 and 1.35-2.5 Msun at delta chi2 <= 4, wider and lower than the page's 1.60-2.26"
- label: Zero jitter
  value: "chi2 = 55.6 for 86 transits and 13 fitted parameters is chi2/dof = 0.76: at G = 16.3 the per-transit errors are ~15% too large, so any small excess scatter disappears into them. DR4's gof of -1.13 says the same; zero jitter is not a quality signal"
- label: DR3 parallax
  value: "DR3 gave 1.505 +/- 0.063 mas (RUWE 1.31, excess noise 0.31 mas at 8.8 sigma). The DR4 epoch data reject it (delta chi2 > 200 at 1.5 mas): DR3's single-star fit could not separate a near-annual orbit from the parallax. At the DR4 bias-corrected distance (~1.19 kpc) M_G is ~5.9, as expected for a K1 dwarf"
- label: Gaia RVS
  value: "All 47 epoch RVs are invalid (rv_invalid_reason 2048), and all_source_rvs gives 575 +/- 51 km/s, itself flagged invalid (rv_invalid_reason 8388608, expected S/N 1). The 47 RVS epoch spectra have S/N 0.10-0.39 (median 0.24) per sample; albireo could not detect a BOSZ (5500 K, log g 4.5, [M/H] 0) template even in the mean of all 47, so Gaia cannot test the predicted K of ~25 km/s"
- label: What M2 allows
  value: "1.35-2.5 Msun covers a neutron star, an inner white dwarf with a faint M dwarf, a double white dwarf and, at the low end, a single massive white dwarf. A single luminous companion of that mass is excluded, as the page says, since it would outshine the K dwarf"
plot:
  mode: scatter
  x_label: "Measured parallax held fixed in the orbit refit (mas)"
  y_label: "Companion mass for M1 = 0.76 Msun (Msun)"
  y_ref: 1.4
  series:
    - label: "Refits at fixed parallax"
      color: "#93c5fd"
      style: line
      points:
        - [0.6, 3.459]
        - [0.65, 2.802]
        - [0.7, 2.318]
        - [0.75, 1.951]
        - [0.8, 1.668]
        - [0.85, 1.444]
        - [0.9, 1.264]
        - [0.95, 1.117]
        - [1, 0.997]
        - [1.05, 0.897]
    - label: "Allowed at delta chi2 <= 4"
      color: "#1d4ed8"
      style: points
      points:
        - [0.7, 2.318]
        - [0.75, 1.951]
        - [0.8, 1.668]
        - [0.85, 1.444]
    - label: "Allowed at delta chi2 <= 1"
      color: "#dc2626"
      style: points
      points:
        - [0.75, 1.951]
        - [0.8, 1.668]
---

## Findings
- **The orbit holds up.** The epoch astrometry, which the page could not download, confirms a 422.7-d orbit, and no other period comes close. Unlike ELG-6 there is no alias.
- **The mass is less certain than stated.** The period is close to a year, so the orbit size and the parallax trade off in the fit: a parallax 0.05 mas lower raises the companion mass by ~0.3 Msun. Holding the parallax at a range of values gives M2 = 1.55-2.1 Msun at 68% and 1.35-2.5 Msun at 95%, around a best value of 1.78 Msun.
- **Mass function inconsistency.** The page's f_M = 1.201 Msun uses the raw parallax, while Gaia's m2 = 1.90 Msun uses the bias-corrected one.
- **Zero jitter reflects the errors, not the orbit.** The per-transit errors are ~15% too large at this magnitude, so the fit absorbs any small excess scatter.
- **DR3's parallax is unusable here.** At 1.5 mas it is nearly twice DR4's and the DR4 epoch data reject it; the DR4 distance fits a K1 dwarf.
- **Gaia's RVS data cannot confirm it.** Every epoch RV is invalid, the catalogue RV is flagged as meaningless, and the epoch spectra are too faint to show the star's lines even when all 47 are averaged.

## Conclusion
A massive, probably dark companion on a 423-d orbit is real, but its mass is 1.35-2.5 Msun (95%) rather than a firm 1.90 Msun, and its lower end reaches massive white dwarfs. Gaia's RVS data cannot test it. Two spectra a few months apart would measure K (~25 km/s predicted) and, with the astrometry, pin both the parallax and the mass.

## Not checked
- The page's SPHEREx, X-ray, radio and UV checks.
- CCD-level astrometry: my fits use one along-scan point per transit.
- The uncertainty of the DR4 tentative parallax bias itself, which would widen the mass range a little further.

## Method
- Epoch data from the Gaia DR4 data server; catalogue rows by Gaia TAP.
- Astrometry: nssvet transits_from_archive, circular_periodogram (5-3000 d, 300 noise simulations) and refit_orbit started at each periodogram peak. Parallax profile: the measured parallax held at 0.45-1.65 mas in 0.05 mas steps, the other linear terms solved by weighted least squares and P, e, Tp re-optimised (Nelder-Mead from four periastron phases), with no jitter.
- RVS spectra: albireo's Gaia DR4 reader and the scripts/gaia_dr4_rv_quality.py measure step, BOSZ template at the RVS pipeline's own template parameters (5500 K, log g 4.5, [M/H] 0).
