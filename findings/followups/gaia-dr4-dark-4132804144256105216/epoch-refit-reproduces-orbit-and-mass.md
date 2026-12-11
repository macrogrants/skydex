---
parent: gaia-dr4-dark-4132804144256105216
id: epoch-refit-reproduces-orbit-and-mass
title: "Independent DR4 epoch refit reproduces the unique 442-d orbit and M2 = 1.49 Msun (P > 1.38 = 72%); dark inner pairs also fit"
kind: audit
author: Tharindu Jayasinghe (@tjayasinghe)
date: '2026-12-11'
summary: "DR4 epoch astrometry confirms a unique 442-d orbit. Independent posterior draws give M2 = 1.49 (1.31-1.69) Msun and P(M2 > 1.38) = 71.5%, as on the page. Gaia RVS cannot test it, and a double WD or WD + M dwarf fits the mass too."
evidence:
- label: Data checked
  value: "Gaia DR4 DataLink (DATA_STRUCTURE=DATAMODEL_STANDARD) EPOCH_ASTROMETRY (47 transits after nssvet parsing), EPOCH_PARAMETERS_RVS_SINGLE (24 rows) and EPOCH_SPECTRUM_RVS (24 transit spectra); gaiadr4 gaia_source, nss_two_body_orbit, nss_two_body_orbit_supp (no rows), nss_masses, all_source_rvs, spurious_signal, ap_xp; gaiadr3 gaia_source (retrieved 2026-12-11 UTC)"
- label: DR4 solution
  value: "Orbital: P = 443.22 +/- 2.81 d, e = 0.504 +/- 0.099, a0 = 0.799 +/- 0.041 mas, i = 81.0 +/- 3.6 deg, significance 19.3, gof -1.22, flags 0, jitter 0, parallax 0.7924 +/- 0.0351 mas, tentative_parallax_bias = -0.0519 mas. nss_masses (ORBITAL_M1): M1 = 0.896 (0.824-0.975), M2 = 1.488 (1.319-1.676) Msun"
- label: The orbit is real and unique
  value: "47 transits over 1689 d, median error 0.114 mas. A single-star model needs 0.374 mas of extra jitter; the DR4 orbit needs none (2 delta lnL = 139). Blind periodogram (5-3000 d, with that jitter): 437 d (delta chi2 = 43.7), then 8.5, 7.2, 7.0 and 22 d (30-33). Keplerian refits at the next five peaks (8.5, 7.0, 7.2, 10.4, 22 d) are worse by 2 delta lnL >= 78"
- label: Refit
  value: "P = 442.2 +/- 3.0 d, e = 0.42 +/- 0.11, a0 = 0.786 +/- 0.037 mas, i = 81.7 deg, parallax 0.794 +/- 0.033 mas (0.846 after the bias), chi2 = 23.0 for 47 transits, matching the page's own refit (442.82 d, e 0.419, a0 0.7854 mas). f(M) = 0.548 Msun; predicted K = 24.9 km/s (the page's 26.6 km/s uses the DR4 e = 0.504)"
- label: Mass posterior
  value: "6000 draws (Laplace approximation in P, e, Tp; linear covariance for parallax and Thiele-Innes terms; bias -0.0519 +/- 0.015 mas; M1 split normal 0.824-0.975 Msun): M2 = 1.49 Msun, 1.31-1.69 (68%), 1.17-1.91 (95%), P(M2 > 1.38) = 71.5%. This reproduces the page's 1.482 (1.308-1.681) Msun and 71.5%. With M1 and the bias held fixed: 1.48 (1.33-1.67) Msun, 73%"
- label: No orbit-parallax trade-off
  value: "Despite the 1.21-yr period, a0 and the parallax are uncorrelated in the draws (r = -0.02): holding the parallax at 0.70-0.90 mas moves a0 only between 0.785 and 0.792 mas. The orbit lies nearly north-south (node 166 deg, i = 81 deg) while at ecliptic latitude 5.8 deg the parallax motion is almost east-west, so the fit separates them. The parallax profile gives M2 = 1.37-1.55 Msun at delta chi2 <= 1 and 1.27-1.66 at delta chi2 <= 4"
- label: Zero jitter
  value: "chi2 = 23.0 for 47 transits and 13 fitted parameters is chi2/dof = 0.68 (the page reports 0.666): at G = 15.9 the per-transit errors are ~20% too large, so zero astrometric jitter follows from the errors and is not by itself a sign of an unusually clean orbit"
- label: DR3 parallax
  value: "DR3 gave 1.163 +/- 0.073 mas (RUWE 1.57, excess noise 0.40 mas). The DR4 epoch data reject it (delta chi2 = 67 at 1.10 mas), as the page explains. GSP-Phot gives Teff 5715 K, log g 4.48, [M/H] -0.16, A_G 0.72 and M_G 4.94 (FLAME Teff 5633 K): a G dwarf, consistent with the DR4 distance (~1.18 kpc) and M1 ~0.9 Msun"
- label: Gaia RVS
  value: "All 24 epoch RVs are invalid (rv_invalid_reason 2048), and all_source_rvs gives -361 +/- 11 km/s, itself flagged invalid (rv_invalid_reason 8388608, expected S/N 1.69). The 24 RVS epoch spectra have S/N 0.18-0.53 (median 0.36) per sample. albireo's fit to their mean lands at -242 +/- 34 km/s (BOSZ 5750 K) and -239 +/- 35 km/s (5500 K, [M/H] -0.5), with v sin i pinned at the 300 km/s grid edge: it fits noise, not the star's lines. Gaia cannot test the predicted K of ~25 km/s"
- label: What M2 allows
  value: "The page's AMRF and 19-band SED vetoes exclude a single luminous companion and an equal-mass MS+MS pair. They do not exclude a dark inner pair of 1.3-1.7 Msun: a double white dwarf, or a massive WD with an M dwarf. For example, 0.95 + 0.50 Msun (M1V: M_G 8.82, M_Ks 5.64, Mamajek's dwarf table) adds 2.8% of the G-band light (0.03 mag) and 14% in Ks (0.15 mag); I did not refit the SED to test that case"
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
        - [0.925, 0.007]
        - [0.975, 0.007]
        - [1.025, 0.043]
        - [1.075, 0.104]
        - [1.125, 0.187]
        - [1.175, 0.438]
        - [1.225, 0.939]
        - [1.275, 1.162]
        - [1.325, 1.647]
        - [1.375, 1.997]
        - [1.425, 1.991]
        - [1.475, 2.201]
        - [1.525, 1.994]
        - [1.575, 1.767]
        - [1.625, 1.543]
        - [1.675, 1.059]
        - [1.725, 0.985]
        - [1.775, 0.631]
        - [1.825, 0.451]
        - [1.875, 0.347]
        - [1.925, 0.144]
        - [1.975, 0.117]
        - [2.025, 0.094]
        - [2.075, 0.07]
        - [2.125, 0.04]
        - [2.175, 0.023]
        - [2.225, 0.01]
        - [2.275, 0.003]
    - label: "16th, 50th and 84th percentiles"
      color: "#dc2626"
      style: points
      points:
        - [1.31, 1.498]
        - [1.485, 2.162]
        - [1.688, 1.039]
---

## Findings
- **The orbit holds up.** The DR4 epoch astrometry confirms a 442-d orbit, and no other period comes close: the next periodogram peaks are all worse by 2 delta lnL >= 78. My refit matches the page's own.
- **The mass and its probability are reproduced.** Independent posterior draws give M2 = 1.49 Msun, 1.31-1.69 (68%), and P(M2 > 1.38) = 71.5%, the same as the page and nss_masses.
- **The near-annual period does no harm here.** Unlike ELG-7, the orbit size and the parallax are uncorrelated (r = -0.02), because the orbit runs nearly north-south while the parallax motion at this low ecliptic latitude is almost east-west.
- **Zero jitter reflects the errors.** The fit has chi2/dof = 0.68, so the per-transit errors are ~20% too large; the page reports this itself.
- **Gaia's RVS data cannot test it.** Every epoch RV is invalid, the catalogue RV is flagged invalid, and the epoch spectra are too faint to show the star's lines even when averaged.
- **"WD or NS" is not the full list.** The page's vetoes rule out luminous companions, but a double white dwarf or a massive WD with a faint M dwarf would also give 1.3-1.7 Msun of nearly dark mass.

## Conclusion
The claim holds up: a nearly dark companion of 1.49 (1.31-1.69) Msun on a unique 442-d orbit, with P(M2 > 1.38) of about 72%. What remains open is its nature: an ultra-massive white dwarf, a low-mass neutron star, or a dark inner pair. Two or three spectra a few months apart would measure K (~25 km/s predicted) and confirm the mass; near-infrared photometry or spectra would test the WD + M dwarf option.

## Not checked
- The page's 5-fold cross-validation, leave-one-group-out tests and SED fit.
- The page's X-ray, radio and SPHEREx checks.
- CCD-level astrometry: my fits use one along-scan point per transit.
- The RVS pipeline's own template (5500 K, log g 4.5, [M/H] -0.75): its BOSZ file could not be downloaded here, so I used the two nearest cached templates.

## Method
- Epoch data from the Gaia DR4 data server; catalogue rows by Gaia TAP.
- Astrometry: nssvet transits_from_archive, circular_periodogram (5-3000 d, 300 noise simulations) and refit_orbit started at each periodogram peak.
- Posterior: a Laplace approximation to the chi2 surface in P, e and Tp (finite-difference Hessian, linear terms solved by weighted least squares at each point), 6000 draws, each followed by a draw of the linear terms from their covariance; a0 from the Thiele-Innes constants; the bias drawn as -0.0519 +/- 0.015 mas and M1 from a split normal matching nss_masses. Parallax profile: the measured parallax held at 0.65-0.95 mas in 0.01 mas steps, with P, e and Tp re-optimised (Nelder-Mead from four periastron phases).
- RVS spectra: albireo's Gaia DR4 reader and the scripts/gaia_dr4_rv_quality.py measure step.
- Primary: ap_xp GSP-Phot and FLAME; M-dwarf magnitudes from Mamajek's table of dwarf colours and temperatures.
