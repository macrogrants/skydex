---
parent: hd-67065-hd-39660-dark-companions
id: light-fractions-do-not-exclude-twins
title: "Heavy companions confirmed, but light fractions are wrong: HD 67065 shows twin-level light; HD 39660's 1-yr period limits the test"
kind: refutation
author: Tharindu Jayasinghe (@tjayasinghe)
date: '2026-12-11'
summary: "DR4 orbits and refits give ~1.7-1.8 Msun companions, but DR4's own flux ratios are +0.022 and -0.002, not -0.056 and -0.077. HD 67065's companion gives 1.6% (0.5-2.6%) of the G light, as a K-dwarf pair would; HD 39660's near-1-yr period makes its light test unreliable."
evidence:
- label: Data checked
  value: "Gaia DR4 DataLink (DATA_STRUCTURE=DATAMODEL_STANDARD) EPOCH_ASTROMETRY (64 and 65 transits after nssvet parsing), EPOCH_PARAMETERS_RVS_SINGLE (38 and 42 epochs) and EPOCH_PHOTOMETRY for 908925688127793792 (HD 67065) and 192035070208792832 (HD 39660); gaiadr4 gaia_source, nss_two_body_orbit (Orbital, OrbitalAlternative, SB1), nss_masses, nss_orbital_alternative_validation_criteria_k1_a0, rvs_two_body_orbit, ap_xp, ap_rvs; public.hipparcos and public.hipparcos_newreduction (retrieved 2026-12-11 UTC)"
- label: Orbits reproduced
  value: "DR4 Orbital significance 345.9 and 103.3 (OrbitalAlternative 396.0 and 123.3); RV-only orbits P = 1432.7 and 352.4 d. Joint refit of epoch astrometry and RVS epochs: HD 67065 P = 1433.4 +/- 0.7 d, e = 0.567, a0 = 9.100 +/- 0.016 mas, i = 58.90 deg; HD 39660 P = 351.9 +/- 0.2 d, e = 0.388, a0 = 4.285 +/- 0.029 mas, i = 91.01 deg; chi2 64.2/64 and 63.9/65 transits, 34.4/38 and 39.6/42 RVs"
- label: Companion mass vs primary mass
  value: "Dark companion on the DR4 photocentre orbit, M1 = 1.5 / 1.8 / 2.0 / 2.2 / 2.4 Msun: HD 67065 M2 = 1.38 / 1.52 / 1.61 / 1.69 / 1.77; HD 39660 M2 = 1.45 / 1.59 / 1.68 / 1.77 / 1.85. FLAME gives M1 = 2.00 and 2.13 Msun, DPAC IsocLum 2.21 and 2.24. Companions exceed 1.4 Msun for M1 above about 1.5 Msun"
- label: DR4 flux ratios
  value: "nss_masses (ORBITAL_SB1_M1) fluxratio = +0.022 (0.0046 to 0.0412) for HD 67065 and -0.0015 (-0.0127 to +0.0100) for HD 39660, not the page's beta = -0.056 and -0.077 (84% upper -0.033 and -0.047). From the DR4 Orbital solutions (covariance draws) and the RV-only amplitudes: HD 67065 K/K_dark = 1.051 (1.011-1.091) with the SB1 K and 1.033 (1.019-1.046) with the rvs_two_body_orbit K (13.81 +/- 0.15 km/s), beta = +0.022 and +0.014; HD 39660 0.997 (0.970-1.023) and 0.983 (0.959-1.007), beta = -0.002 and -0.008"
- label: "HD 67065: light detected"
  value: "Joint refit: K = 13.93 +/- 0.35 km/s vs K_dark = 13.44: K/K_dark = 1.037 (68%: 1.010-1.063; 95%: 0.984-1.089), above 1 in 91% of 4000 draws; beta_G = +0.016 (0.0045-0.026) for M1 = 2.21, M2 = 1.79 Msun. An equal pair of ~0.85-0.9 Msun dwarfs predicts 1.8-2.5% (the page's own 2.5%), inside the measured range; a dark companion sits 1.4-2.4 sigma away"
- label: "HD 39660: 1-yr degeneracy"
  value: "P = 351.9 d beats with the parallax motion on a 9,628-d (26-yr) period, so orbit and parallax are nearly degenerate over DR4: parallax error 0.087 mas (0.025 for HD 67065), corr(parallax, a0) = -0.62. The refit lands at parallax 5.929 mas (5.984 corrected) against DR4's 6.092 and gives K/K_dark = 0.944 (0.921-0.967; above 1 in 0.7% of draws), i.e. negative light: solution systematics (~5%) exceed the 2.4% twin signal. Unmodelled, the orbit pulled the Hipparcos parallax to 8.48 +/- 0.56 mas (2007) and 8.52 +/- 0.83 (1997)"
- label: Fainter hidden companions
  value: "Approximate main-sequence magnitudes, primary M_G = +0.62 and +0.54: equal dwarf pair 1.8% and 2.1%; three equal dwarfs 0.35% and 0.41%; massive white dwarf (1.0-1.2 Msun) + K/M dwarf 0.06-0.5%. Mardling & Aarseth (2001) allow inner pairs with P_in < 48 d (HD 67065) and < 23 d (HD 39660). Excluding an equal twin would not establish a neutron star"
- label: Page facts
  value: "DR4 epoch RVs exist: DataLink EPOCH_PARAMETERS_RVS_SINGLE returns 38 and 42 RVS epochs (median errors 0.49 and 0.39 km/s; fitted extra RV scatter 1.15 and 0.93 km/s, vbroad 140 and 134 km/s). HD 67065 (HIP 39785) was already an astrometric binary in Hipparcos: acceleration (G) solution in 1997, stochastic solution with 3.2 mas cosmic noise in the 2007 reduction"
plot:
  mode: scatter
  x_label: "Star: 1 = HD 67065, 2 = HD 39660"
  y_label: "Companion share of the G-band light (beta_G)"
  series:
    - label: "DR4 nss_masses flux ratio"
      color: "#f59e0b"
      style: points
      points:
        - [0.9, 0.022, 0.018]
        - [1.9, -0.0015, 0.0113]
    - label: "This refit (68% range)"
      color: "#dc2626"
      style: points
      points:
        - [1.0, 0.0158, 0.0109]
        - [2.0, -0.0258, 0.0115]
    - label: "Page's beta"
      color: "#111827"
      style: points
      points:
        - [1.1, -0.056]
        - [2.1, -0.077]
    - label: "Equal dwarf pair (page's own prediction)"
      color: "#1d4ed8"
      style: points
      points:
        - [1.2, 0.025]
        - [2.2, 0.024]
    - label: "Dark companion: 0"
      color: "#6b7280"
      style: line
      points:
        - [0.5, 0.0]
        - [2.5, 0.0]
---

## Findings

- **The orbits and companion masses hold up.** Both DR4 astrometric orbits are strong, the RV-only orbits agree, and a joint refit of the epoch astrometry and RVS velocities reproduces them. The companions are 1.7–1.8 Msun for a 2.2 Msun primary and stay above 1.4 Msun for any primary heavier than about 1.5 Msun.
- **The page's light fractions are wrong.** DR4's own `nss_masses` table gives flux ratios of +0.022 (0.005–0.041) for HD 67065 and −0.0015 (−0.013 to +0.010) for HD 39660, not β = −0.056 and −0.077. Recomputing from the DR4 orbits and RV amplitudes gives the same: +1.4% to +2.2% and −0.8% to −0.2%.
- **HD 67065 shows light at the twin level.** The refit gives K/K_dark = 1.037 (1.010–1.063), so the companion supplies 1.6% (0.5–2.6%) of the G light. An equal pair of K dwarfs predicts 1.8–2.5%, inside that range; it is not excluded, and a dark companion is the less favoured of the two.
- **HD 39660 cannot be settled from Gaia alone.** Its 352-day period is 13 days short of a year, so orbit and parallax are nearly degenerate over the DR4 baseline. DR4's solution gives K/K_dark = 0.997 ± 0.027, which disfavours the twin at 2–3σ, but the refit converges 0.16 mas lower in parallax and gives an unphysical 0.944, showing systematics of about 5%, larger than the 2.4% twin signal.
- **An equal twin is the brightest faint option.** An inner binary of a massive white dwarf and a K or M dwarf, or three dwarfs, would contribute 0.06–0.5% of the light and fit stably inside both orbits, so excluding a twin would not by itself point to a neutron star.
- **Two factual corrections.** DR4 does have epoch RVs for both stars (38 and 42 RVS epochs via DataLink), and HD 67065 was already an astrometric binary in Hipparcos (acceleration solution).

## Conclusion

Both stars have genuine 1.7–1.8 Msun companions, but the claim that each contributes under 2% of the light and excludes an equal-mass twin does not hold. HD 67065's companion gives about 1.6% of the G light, exactly what a pair of K dwarfs would; HD 39660's light test is limited by its year-long period. Neither is shown to be dark. Spectra that search for the companion's lines, or a UV measurement sensitive to a hot white dwarf, would separate a neutron star from a hidden stellar or white-dwarf pair.

## Not checked

The SPHEREx and HGCA analyses were not redone. The light shares of the hidden alternatives use approximate main-sequence magnitudes, not isochrones. Photometric variability (both stars are flagged VARIABLE by Gaia) was not analysed.

## Method

Joint Keplerian fit of the DR4 epoch astrometry and RVS epochs with nssvet `joint_fit` (maximum-likelihood jitters, 4000 Monte Carlo draws), started at the DR4 Orbital solution, parallax corrected by `tentative_parallax_bias`. Catalogue-level K_dark from 20,000 draws of each DR4 Orbital and OrbitalAlternative solution using its covariance, divided by the SB1 and `rvs_two_body_orbit` amplitudes. β_G = B(1 − 1/(K/K_dark)) with B = M2/(M1 + M2). Inner-pair stability from Mardling & Aarseth (2001). Plotted errors are half the 68% range.
