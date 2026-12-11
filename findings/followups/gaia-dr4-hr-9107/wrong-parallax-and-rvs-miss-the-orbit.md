---
parent: gaia-dr4-hr-9107
id: wrong-parallax-and-rvs-miss-the-orbit
title: "The 1.63 Msun mass uses the orbit-corrupted parallax (1.15 Msun with the orbital one), and Gaia's RVs do not follow the 700-d orbit"
kind: refutation
author: Tharindu Jayasinghe (@tjayasinghe)
date: '2026-12-11'
summary: "The page's f(M) = 0.627 uses gaia_source's 22.36 mas parallax; the orbital 28.91 mas gives f(M) = 0.288 and a dark M2 of ~1.15 Msun. And 41 DR4 RVS velocities show K = 1.0 +/- 0.8 km/s at 700 d, against 6.4 km/s for a dark companion: no reliable mass."
evidence:
- label: Data checked
  value: "Gaia DR4 DataLink (DATA_STRUCTURE=DATAMODEL_STANDARD) EPOCH_ASTROMETRY (72 transits after nssvet parsing), EPOCH_PARAMETERS_RVS_SINGLE (41 epochs) and EPOCH_PHOTOMETRY; gaiadr4 gaia_source, nss_two_body_orbit (OrbitalAlternative), nss_masses, nss_orbital_alternative_validation_criteria_k1_a0, ap_xp, ap_rvs; gaiadr3 gaia_source and nss_two_body_orbit; public.hipparcos and public.hipparcos_newreduction (retrieved 2026-12-11 UTC)"
- label: Which parallax
  value: "gaia_source keeps a single-star fit with the orbit unmodelled: parallax 22.364 +/- 1.069 mas, RUWE 67.1, excess noise 12.6 mas (44.7 pc). The orbital solution gives 28.911 +/- 0.070 mas (34.6 pc). The page's f(M) = 0.627 and M2 >= 1.63 Msun use the former; the latter gives f(M) = 0.288 Msun and a dark M2 = 1.04 / 1.07 / 1.15 / 1.17 Msun for M1 = 0.93 / 1.0 / 1.14 / 1.18 Msun. DR4 nss_masses (ORBITAL_M1, flux ratio fixed at 0): M2 = 1.145 (1.097-1.191) Msun"
- label: Astrometric orbit
  value: "nssvet free refit: P = 700.2 +/- 0.2 d, e = 0.747, a0 = 29.44 +/- 0.05 mas, i = 15.6 +/- 0.6 deg, parallax 29.00 mas; jitter falls from 5.00 mas (single star) to 0.142 mas, 2 delta lnL = 922. DR4 OrbitalAlternative: 700.64 +/- 0.34 d, 0.747, 29.55 mas, 16.3 deg (strict_sample True, gold_sample False)"
- label: RVs against the orbit
  value: "41 RVS epochs, median error 0.16 km/s; the 10 pairs taken 2-4 h apart agree within 1.5 sigma. At the astrometric period and shape the RVs give K = 1.00 +/- 0.78 km/s; the joint fit gives K/K_dark = 0.15 (68%: 0.03-0.28; 95%: -0.08 to 0.41) against K_dark = 6.38 km/s. The dark-companion RV curve fits worse than a constant (delta chi2 = +46.5 with 1.9 km/s extra scatter). Four RVs 14-19 d before the periastron at -942 d read 4.9-6.6 km/s where the dark curve predicts 9.7-11 km/s"
- label: Why no mass follows
  value: "For any two-body system K/K_dark >= 1: a luminous companion shrinks the photocentre orbit (ratio B/(B - beta)) and fully blended lines give 1. A ratio of 0.15 needs an inclination near 2-4 deg instead of the fitted 15.6 +/- 0.6 deg, or a photocentre signal that is not the reflex motion of the star in the spectrum. DR4 produced no SB1 or AstroSpectroSB1 solution despite 41 precise RVs"
- label: Extra RV scatter
  value: "RV mean 4.46 km/s, standard deviation 1.89 km/s (12x the errors) with no clear period (periodogram peaks at 4.44, 5.91, 0.95, 1.75 and 236 d of similar power). DR3 already flagged the star RV-variable: rv_chisq_pvalue = 0, rv_amplitude_robust = 22.0 km/s over 22 transits"
- label: Inner-pair stability
  value: "Mardling & Aarseth (2001) for M1 = 1.14 and M2 = 1.15 or 1.63 Msun (outer a = 2.0-2.2 AU, e = 0.747): an inner pair is stable for P_in < 8.4-8.5 d, not < 1.09 d"
- label: Prior detection
  value: "Hipparcos flagged HIP 394 in 1997 (multiplicity flag X, stochastic solution) and the 2007 reduction gives a stochastic solution with 14.3 mas cosmic noise; DR3 could fit only a 2-parameter position (excess noise 10.4 mas)"
- label: Primary
  value: "GSP-Spec calibrated Teff = 5565 K, log g = 3.61, [M/H] = -0.46 (old, metal-poor subgiant); FLAME mass 1.18 Msun (RVS) and 1.37 Msun (XP, at the 45 pc distance); DR4 validation table EEM mass 0.93 Msun"
plot:
  mode: timeseries
  x_label: "Time (days from J2017.5)"
  y_label: "Radial velocity (km/s)"
  series:
    - label: "Gaia DR4 RVS epoch velocities"
      color: "#111827"
      style: points
      points:
        - [-1043.8, 2.14, 0.21]
        - [-961.8, 4.91, 0.16]
        - [-961.7, 5.25, 0.16]
        - [-956.9, 6.54, 0.16]
        - [-956.8, 6.59, 0.16]
        - [-864.2, 6.18, 0.17]
        - [-739.5, 7.62, 0.28]
        - [-685.5, 4.89, 0.16]
        - [-589.2, 5.49, 0.16]
        - [-589.2, 5.68, 0.16]
        - [-576.5, 2.39, 0.16]
        - [-504.5, 5.41, 0.16]
        - [-490.0, 6.47, 0.16]
        - [-490.0, 6.53, 0.16]
        - [-415.7, 1.86, 0.17]
        - [-415.5, 2.08, 0.16]
        - [-403.2, 1.92, 0.18]
        - [-363.0, 0.96, 0.16]
        - [-325.5, 6.24, 0.16]
        - [-325.5, 6.35, 0.16]
        - [-215.1, 3.58, 0.16]
        - [-197.4, 4.69, 0.16]
        - [-164.7, 5.02, 0.16]
        - [-41.7, 7.51, 0.16]
        - [-41.6, 7.42, 0.16]
        - [-20.3, 5.20, 0.17]
        - [55.1, 2.65, 0.16]
        - [55.1, 2.72, 0.16]
        - [62.6, 2.74, 0.15]
        - [62.8, 2.86, 0.16]
        - [159.7, 6.16, 0.16]
        - [181.7, 3.35, 0.17]
        - [334.1, 0.25, 0.17]
        - [534.8, 2.62, 0.17]
        - [560.9, 2.28, 0.17]
        - [586.7, 4.69, 0.17]
        - [710.4, 5.71, 0.17]
        - [745.3, 4.78, 0.17]
        - [745.3, 4.72, 0.18]
        - [772.5, 3.90, 0.17]
        - [924.0, 4.33, 0.18]
    - label: "Dark companion on the DR4 photocentre orbit (K = 6.4 km/s)"
      color: "#dc2626"
      style: line
      points:
        - [-1080, 3.34]
        - [-1050, 3.69]
        - [-1020, 4.33]
        - [-990, 5.75]
        - [-978, 6.84]
        - [-974, 7.36]
        - [-970, 7.99]
        - [-966, 8.75]
        - [-962, 9.68]
        - [-958, 10.81]
        - [-954, 12.14]
        - [-950, 13.58]
        - [-946, 14.87]
        - [-942, 15.59]
        - [-938, 15.48]
        - [-934, 14.68]
        - [-930, 13.56]
        - [-926, 12.42]
        - [-922, 11.38]
        - [-918, 10.48]
        - [-914, 9.72]
        - [-910, 9.07]
        - [-906, 8.52]
        - [-900, 7.79]
        - [-870, 5.81]
        - [-840, 4.85]
        - [-810, 4.27]
        - [-780, 3.88]
        - [-750, 3.61]
        - [-720, 3.40]
        - [-690, 3.25]
        - [-660, 3.12]
        - [-630, 3.03]
        - [-600, 2.97]
        - [-570, 2.92]
        - [-540, 2.90]
        - [-510, 2.89]
        - [-480, 2.92]
        - [-450, 2.98]
        - [-420, 3.08]
        - [-390, 3.26]
        - [-360, 3.55]
        - [-330, 4.06]
        - [-300, 5.09]
        - [-278, 6.84]
        - [-274, 7.36]
        - [-270, 7.95]
        - [-266, 8.75]
        - [-262, 9.68]
        - [-258, 10.81]
        - [-254, 12.14]
        - [-250, 13.58]
        - [-246, 14.87]
        - [-242, 15.59]
        - [-240, 15.65]
        - [-238, 15.48]
        - [-234, 14.68]
        - [-230, 13.56]
        - [-226, 12.42]
        - [-222, 11.38]
        - [-218, 10.48]
        - [-214, 9.72]
        - [-210, 9.10]
        - [-206, 8.52]
        - [-180, 6.33]
        - [-150, 5.13]
        - [-120, 4.45]
        - [-90, 4.01]
        - [-60, 3.70]
        - [-30, 3.47]
        - [0, 3.30]
        - [30, 3.16]
        - [60, 3.06]
        - [90, 2.99]
        - [120, 2.93]
        - [150, 2.90]
        - [180, 2.89]
        - [210, 2.91]
        - [240, 2.95]
        - [270, 3.04]
        - [300, 3.19]
        - [330, 3.43]
        - [360, 3.84]
        - [390, 4.63]
        - [420, 6.52]
        - [423, 6.84]
        - [427, 7.36]
        - [431, 7.99]
        - [435, 8.75]
        - [439, 9.68]
        - [443, 10.81]
        - [447, 12.14]
        - [450, 13.27]
        - [451, 13.58]
        - [455, 14.87]
        - [459, 15.59]
        - [463, 15.48]
        - [467, 14.68]
        - [471, 13.56]
        - [475, 12.42]
        - [479, 11.38]
        - [480, 11.11]
        - [483, 10.48]
        - [487, 9.72]
        - [491, 9.07]
        - [495, 8.52]
        - [510, 7.03]
        - [540, 5.47]
        - [570, 4.65]
        - [600, 4.14]
        - [630, 3.80]
        - [660, 3.54]
        - [690, 3.35]
        - [720, 3.21]
        - [750, 3.10]
        - [780, 3.01]
        - [810, 2.95]
        - [840, 2.91]
        - [870, 2.89]
        - [900, 2.90]
        - [930, 2.93]
        - [960, 3.00]
    - label: "Best fit at the astrometric period (K = 1.0 km/s)"
      color: "#1d4ed8"
      style: line
      points:
        - [-1080, 4.28]
        - [-1040, 4.36]
        - [-1000, 4.56]
        - [-960, 5.38]
        - [-920, 5.45]
        - [-880, 4.74]
        - [-840, 4.52]
        - [-800, 4.40]
        - [-760, 4.34]
        - [-720, 4.29]
        - [-680, 4.26]
        - [-640, 4.24]
        - [-600, 4.22]
        - [-560, 4.21]
        - [-520, 4.21]
        - [-480, 4.21]
        - [-440, 4.23]
        - [-400, 4.26]
        - [-360, 4.31]
        - [-320, 4.43]
        - [-280, 4.79]
        - [-240, 6.21]
        - [-200, 4.99]
        - [-160, 4.61]
        - [-120, 4.45]
        - [-80, 4.37]
        - [-40, 4.31]
        - [0, 4.27]
        - [40, 4.25]
        - [80, 4.23]
        - [120, 4.22]
        - [160, 4.21]
        - [200, 4.21]
        - [240, 4.22]
        - [280, 4.24]
        - [320, 4.28]
        - [360, 4.36]
        - [400, 4.55]
        - [440, 5.32]
        - [480, 5.50]
        - [520, 4.76]
        - [560, 4.52]
        - [600, 4.41]
        - [640, 4.34]
        - [680, 4.29]
        - [720, 4.26]
        - [760, 4.24]
        - [800, 4.22]
        - [840, 4.21]
        - [880, 4.21]
        - [920, 4.21]
        - [960, 4.23]
---

## Findings

- **The headline mass uses the wrong parallax.** DR4's `gaia_source` row is a single-star fit that ignores the 29 mas orbit (RUWE 67, parallax 22.36 ± 1.07 mas, 44.7 pc). The page's f(M) = 0.627 Msun and M2 ≥ 1.63 Msun come from it. The orbital solution's parallax is 28.91 ± 0.07 mas (34.6 pc, which the page itself quotes under "Measured"), giving f(M) = 0.288 Msun and a dark companion of 1.04–1.17 Msun; DR4's own mass table gives 1.15 Msun. At that mass a dark companion would be a white dwarf, not a neutron star.
- **The astrometric orbit is clean, but the RVs do not follow it.** A refit reproduces P = 700.2 d, e = 0.747, a0 = 29.4 mas and a nearly face-on i = 15.6°. A dark companion on that orbit would swing the star by K = 6.4 km/s, with a ~+11 km/s spike at each periastron. DR4's 41 RVS velocities (0.16 km/s errors, internally consistent) give K = 1.0 ± 0.8 km/s at that period, and the dark-companion RV curve fits worse than a constant.
- **No two-body configuration produces this.** A luminous companion raises K/K_dark above 1 and blended lines keep it near 1; the measured 0.15 requires either a much more face-on orbit (i ≈ 2–4°) or a photocentre signal that is not the reflex motion of the star whose spectrum Gaia measures. Either way, the astrometric orbit cannot be turned into a companion mass.
- **The system is more complex than one star and one companion.** The RVs scatter by 1.9 km/s (12 times their errors) with no clear period, and DR3 had already flagged the star as RV-variable.
- **Smaller corrections.** The Mardling–Aarseth limit for a hidden inner pair is P_in < 8.4 d, not 1.09 d; and the binarity is not new, since Hipparcos flagged HIP 394 as a stochastic (unmodelled) astrometric binary in 1997.

## Conclusion

The claim of a ≥ 1.63 Msun dark companion does not hold. With the orbital parallax the dark-companion mass would be 1.15 Msun, and even that rests on a 700-day astrometric orbit that Gaia's own precise velocities do not show at the required amplitude. HR 9107 is clearly a multiple system, but its configuration is unresolved. Ground-based RVs through the next periastron passages (near 2028.4, then 2030.3) would show whether the 700-day orbit belongs to this star; high-resolution spectra would test for additional components.

## Not checked

TESS, AllWISE, X-ray and SB9/WDS checks were not redone. The source of the short-timescale RV scatter (a further companion, or a bright-star RVS systematic) was not identified. The astrometric solution was not refit with a resolved-companion model.

## Method

nssvet per-transit along-scan fits (single star, the DR4 orbit held fixed, a free (P, e, Tp) refit) and a joint astrometry + RV Keplerian fit (`joint_fit`, maximum-likelihood jitters, 4000 Monte Carlo draws, DR4 `tentative_parallax_bias` applied). RVs were also fitted alone at the astrometric period, eccentricity, periastron time and argument of periastron, with K and γ free and 1.9 km/s extra scatter; the plotted dark-companion curve fixes K = 6.38 km/s and fits γ. Lomb–Scargle periodogram of the RVs over 0.3–2000 d. Inner-pair stability from Mardling & Aarseth (2001).
