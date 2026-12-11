---
parent: gaia-dr4-428578779134815744
id: mass-distance-and-darkness-not-established
title: "Orbit is real, but with DR4's parallax bias the giant is ~1.6-2.4 Msun at ~4.6 kpc and the companion 2.4-3.7 Msun (68%), not shown dark"
kind: audit
author: Tharindu Jayasinghe (@tjayasinghe)
date: '2026-12-11'
summary: "DR4's own parallax bias (-0.060 mas) puts the giant at 4.5-4.7 kpc, not 6.1, where the page's mass method gives 1.6-2.4 Msun. With 0.7 orbits covered, f(M) = 1.20 (68%: 0.88-1.55), so M2 = 2.4-3.7 Msun; K/K_dark = 1.15 hints at light. An F-dwarf pair fits."
evidence:
- label: Data checked
  value: "Gaia DR4 DataLink (DATA_STRUCTURE=DATAMODEL_STANDARD) EPOCH_ASTROMETRY (109 transits after nssvet parsing), EPOCH_PARAMETERS_RVS_SINGLE (55 epochs) and EPOCH_PHOTOMETRY; gaiadr4 gaia_source, nss_two_body_orbit, nss_two_body_orbit_supp (no rows), nss_masses, rvs_two_body_orbit (no rows), spurious_signal, all_source_rvs, ap_xp, ap_rvs; gaiadr3 gaia_source and nss_two_body_orbit (no rows) (retrieved 2026-12-11 UTC)"
- label: DR4 solution
  value: "AstroSpectroSB1: P = 2696 +/- 299 d, e = 0.380 +/- 0.055, a0 = 0.762 +/- 0.057 mas, i = 125.7 +/- 2.8 deg, K = 14.2 +/- 2.2 km/s, significance 13.3, parallax 0.1636 +/- 0.0084 mas, tentative_parallax_bias = -0.0599 mas. nss_masses (ASTROSPECTROSB1_M1, flag M): M1 = 2.75 Msun (IsocLum_A0phot_MHphot), M2 = 3.65 (2.64-4.89) Msun, flux ratio 0.095 (-0.029 to 0.231)"
- label: Parallax and distance
  value: "The page uses the raw 0.1636 mas (6.11 kpc) and tests a +0.025 mas DR3-era shift. DR4's own bias gives 0.2235 mas (4.47 kpc); my refit gives 0.1513 mas raw, 0.2112 mas (4.73 kpc) with the bias. DR3's independent 5-parameter parallax is 0.181 +/- 0.013 mas (RUWE 1.12) before any zero-point correction"
- label: Giant's mass
  value: "The page's log g + radius mass (2.98-3.97 Msun at 6.11 kpc) scales with distance squared: 1.60-2.13 Msun at 4.47 kpc, 1.79-2.38 Msun at 4.73 kpc, 2.43-3.23 Msun at the raw DR3 distance. The page's own [C/N] = -0.338 points to ~1.4-1.8 Msun. Gaia's FLAME masses disagree: 2.73 Msun from XP (age 0.48 Gyr, at the 5.08 kpc GSP-Phot distance) and 0.91 Msun from RVS (GSP-Spec log g 1.39, [M/H] -0.54)"
- label: Orbit coverage
  value: "109 transits (none rejected) and 55 RVs (median error 2.3 km/s) over 1880 d, about 0.7 of an orbit. An orbit cuts the astrometric jitter from 0.318 to 0.037 mas, but astrometry alone gives P = 3240 +/- 970 d and its chi2 is flat (108.07-108.09) from 2000 to 5000 d. Joint fit (nssvet): P = 2570 +/- 305 d, e = 0.36, i = 127.8 +/- 3.0 deg, K = 14.2 +/- 0.7 km/s; periods 2200-3600 d lie within 2 delta lnL = 4"
- label: Mass function
  value: "Dynamical f(M) from K, P, e and i, which does not depend on the parallax: 1.20 Msun (68%: 0.88-1.55; 95%: 0.57-1.99) over 4000 Monte Carlo draws, and 0.89-1.77 Msun across the favoured periods. The page quotes 1.385 (its CCD fit), 1.329 and 1.187 Msun (DR4)"
- label: Companion mass
  value: "M1 = 1.5 Msun: M2 = 2.82 (68%: 2.36-3.31; 95%: 1.87-3.81), P(M2 < 2.8) = 0.49, P(M2 < 2.2) = 0.10. M1 = 2.0 Msun: 3.18 (68%: 2.68-3.71; 95%: 2.15-4.25), P(< 2.8) = 0.22, P(< 2.2) = 0.03. M1 = 2.75 Msun: 3.67 (3.12-4.25). The page's 5th-percentile floor of 3.17 Msun is too tight"
- label: Light share
  value: "At the raw parallax the photocentre orbit is too large for the RVs (K/K_dark ~0.86, impossible for a two-body system); the page fixes this with a +0.025 mas shift chosen to give exactly 1. With DR4's bias, K/K_dark = 1.15 (68%: 1.03-1.28; 95%: 0.89-1.40) and 1.06-1.26 at every favoured period: a companion giving ~3-12% of the G light is favoured, dark is allowed at ~1.5 sigma. DR4's own flux ratio: 0.095 (-0.029 to 0.231)"
- label: Inner dwarf pair
  value: "Twin main-sequence pairs of 1.3-1.5 Msun (Teff ~6900-7700 K, L ~3-6 Lsun each, Eker et al. 2018 relation) around a 1.5-2.0 Msun giant at 4.73 kpc give f(M) = 0.9-1.2 Msun, a G-band light share of 2-4% and K/K_dark = 1.03-1.06, all inside the measured ranges. The page tested only a 1.94 + 1.94 Msun A5V pair"
plot:
  mode: scatter
  x_label: "Orbital period held fixed in the joint fit (days)"
  y_label: "Companion mass from the dynamical mass function (Msun)"
  y_ref: 2.8
  series:
    - label: "M1 = 1.5 Msun, all periods tried"
      color: "#93c5fd"
      style: line
      points:
        - [2000, 2.03]
        - [2100, 2.2]
        - [2200, 2.37]
        - [2300, 2.53]
        - [2400, 2.67]
        - [2500, 2.81]
        - [2600, 2.93]
        - [2700, 3.04]
        - [2800, 3.14]
        - [2900, 3.22]
        - [3000, 3.3]
        - [3100, 3.36]
        - [3200, 3.42]
        - [3300, 3.47]
        - [3400, 3.51]
        - [3500, 3.54]
        - [3600, 3.57]
        - [3700, 3.59]
        - [3800, 3.6]
        - [3900, 3.61]
        - [4000, 3.62]
        - [4500, 3.6]
        - [5000, 3.55]
    - label: "M1 = 2.0 Msun, all periods tried"
      color: "#fca5a5"
      style: line
      points:
        - [2000, 2.32]
        - [2100, 2.51]
        - [2200, 2.7]
        - [2300, 2.87]
        - [2400, 3.03]
        - [2500, 3.17]
        - [2600, 3.3]
        - [2700, 3.42]
        - [2800, 3.53]
        - [2900, 3.62]
        - [3000, 3.7]
        - [3100, 3.77]
        - [3200, 3.83]
        - [3300, 3.88]
        - [3400, 3.92]
        - [3500, 3.96]
        - [3600, 3.99]
        - [3700, 4.01]
        - [3800, 4.02]
        - [3900, 4.03]
        - [4000, 4.04]
        - [4500, 4.03]
        - [5000, 3.96]
    - label: "M1 = 1.5 Msun, favoured periods (2 delta lnL <= 4)"
      color: "#1d4ed8"
      style: points
      points:
        - [2200, 2.37]
        - [2300, 2.53]
        - [2400, 2.67]
        - [2500, 2.81]
        - [2600, 2.93]
        - [2700, 3.04]
        - [2800, 3.14]
        - [2900, 3.22]
        - [3000, 3.3]
        - [3100, 3.36]
        - [3200, 3.42]
        - [3300, 3.47]
        - [3400, 3.51]
        - [3500, 3.54]
        - [3600, 3.57]
    - label: "M1 = 2.0 Msun, favoured periods (2 delta lnL <= 4)"
      color: "#dc2626"
      style: points
      points:
        - [2200, 2.7]
        - [2300, 2.87]
        - [2400, 3.03]
        - [2500, 3.17]
        - [2600, 3.3]
        - [2700, 3.42]
        - [2800, 3.53]
        - [2900, 3.62]
        - [3000, 3.7]
        - [3100, 3.77]
        - [3200, 3.83]
        - [3300, 3.88]
        - [3400, 3.92]
        - [3500, 3.96]
        - [3600, 3.99]
---

## Findings
- **The orbit is real.** An orbit cuts the astrometric scatter tenfold, and the 55 RVS velocities show the same orbit (K = 14.2 km/s). A single luminous companion is excluded on evolutionary grounds as well as by the UV, since it would have to be more massive than the giant.
- **The distance ignores DR4's own parallax bias.** The page works at 6.1 kpc from the raw parallax. Gaia DR4 lists a tentative bias of -0.060 mas for this star, which gives 0.211-0.224 mas (4.5-4.7 kpc). DR3's independent parallax also sits above the raw DR4 value.
- **At that distance the giant is not 3-4 Msun.** The page's mass from log g and radius scales with distance squared and drops to ~1.6-2.4 Msun. That agrees with the page's own [C/N] estimate of ~1.4-1.8 Msun.
- **Only ~0.7 of the orbit is covered.** The astrometry alone barely constrains the period, and the RVs allow anything from 2200 to 3600 d. The dynamical mass function runs from 0.89 to 1.77 Msun across those periods; 1.20 Msun (68%: 0.88-1.55) over the Monte Carlo draws.
- **So the companion mass is 2.4-3.7 Msun (68%) for a 1.5-2.0 Msun giant.** It falls below the page's 2.8 Msun double-white-dwarf ceiling 22-49% of the time and below 2.2 Msun 3-10% of the time.
- **The darkness test reverses with the right parallax.** With DR4's bias, K/K_dark = 1.15 (68%: 1.03-1.28), above 1 at every favoured period. That favours a companion giving a few percent of the light, in line with DR4's own flux ratio of 0.095; dark is still allowed at ~1.5 sigma.
- **An inner pair of F dwarfs fits.** Two 1.3-1.5 Msun stars around a 1.5-2.0 Msun giant match the mass function, the light share and K/K_dark. The page's U-g test covered only a pair of 1.94 Msun A5V stars, each 3-4 times more luminous.

## Conclusion
A massive companion on a 6-10 yr orbit is real, but a 3.2-4.0 Msun dark black hole is not established. With DR4's own parallax bias the giant is ~1.6-2.4 Msun and the companion ~2.4-3.7 Msun (68%). That range reaches below the page's neutron-star and double-white-dwarf ceilings, and it admits an inner pair of F dwarfs that the RVs mildly favour. A few new RVs to fix the period and a blue spectrum to look for F-star lines would settle it.

## Not checked
- U-g for an F-dwarf pair: I did not model it. Scaling the page's A5V+A5V numbers by luminosity, it moves U-g by roughly 0.1-0.3 mag, which needs comparing with the reddening uncertainty at E(B-V) ~ 0.73.
- APOGEE spectra (I took the page's parameters), IGAPS, GALEX, ZTF and TESS.
- Isochrone fits for the giant: I only rescaled the page's own log g + radius mass.

## Method
- Epoch data from the Gaia DR4 data server; catalogue rows by Gaia TAP.
- Astrometry: nssvet transits_from_archive and refit_orbit (period bounds 1000-8000 d); no transit beyond 8x the robust scatter.
- RVs: all 55 valid epochs. nssvet joint_fit with the DR4 tentative parallax bias, RV jitter fitted by REML, and 4000 Monte Carlo draws (seed 20261211).
- Dynamical f(M) = 1.0361e-7 (1 - e^2)^1.5 K^3 P / sin^3 i per draw. Period profile: the joint fit repeated with P held at 2000-5000 d.
- Inner pairs: twin components with G-band light from Eker et al. (2018) and Gaia bolometric corrections, against the giant at M_G = -1.56 (A_G = 1.85).
