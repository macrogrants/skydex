---
parent: gaia-dr4-5805568321200905728
id: independent-refit-supports-dark-companion
title: "Independent refit confirms a unique orbit and a companion too massive to be luminous; the mass tail reaches ~2.4 Msun (68%)"
kind: audit
author: Tharindu Jayasinghe (@tjayasinghe)
date: '2026-12-11'
summary: "A refit of 106 DR4 transits reproduces the 1217-d, e = 0.73 orbit (no other period within 2 dlnL = 419). AMRF = 0.86 (bootstrap >= 0.79) excludes any luminous companion. M2 = 1.7-2.4 Msun (68%), wider than stated, as only one periastron was observed."
evidence:
- label: Data checked
  value: "Gaia DR4 DataLink (DATA_STRUCTURE=DATAMODEL_STANDARD) EPOCH_ASTROMETRY (112 rows, 106 transits after nssvet parsing, 1,865-d span), EPOCH_PARAMETERS_RVS_SINGLE (54 transits) and EPOCH_PHOTOMETRY; gaiadr4 gaia_source, nss_two_body_orbit (Orbital), nss_masses, ap_xp, the three nss_orbital_alternative_validation_criteria tables, nss_acceleration_astro, bh_two_body_orbit; gaiadr3 gaia_source, nss_two_body_orbit, nss_acceleration_astro, nss_non_linear_spectro, binary_masses; Zenodo record 10.5281/zenodo.24764959 (retrieved 2026-12-11 UTC)"
- label: Orbit refit
  value: "nssvet free refit: P = 1216.8 +/- 12.5 d, e = 0.725 +/- 0.028, a0 = 1.774 +/- 0.023 mas, i = 71.3 deg, parallax 0.826 mas, jitter 0.048 mas (single-star model: 0.627 mas; 2 delta lnL = 440 for the DR4 orbit). DR4: 1224.0 +/- 13.9 d, 0.711, 1.720 +/- 0.070 mas, 71.9 deg"
- label: Uniqueness
  value: "Fits from 91 starting points (the DR4 orbit plus P = 350-2800 d, e = 0.1-0.9 and three periastron times) converge to the 1217-d orbit or to e -> 0.99 spikes with jitter 0.56-0.60 mas; the best alternative (P = 483 d) is worse by 2 delta lnL = 419"
- label: Luminous companions excluded
  value: "AMRF = 0.855 (refit) and 0.831 (DR4 catalogue) for M1 = 1.15 Msun and the bias-corrected parallax; 300 transit bootstraps give 0.863 (68%: 0.824-0.996; 2.5th percentile 0.792), never below the page's equal main-sequence pair ceiling of 0.565 (single star 0.357). The companion must be far fainter than any main-sequence star or pair of its mass"
- label: Companion mass
  value: "Bootstrap, bias-corrected parallax: M1 = 1.05 Msun gives M2 = 1.83 (68%: 1.69-2.37; 95%: 1.58-3.76) Msun; M1 = 1.15 gives 1.90 (1.76-2.45; 95%: 1.65-3.87); P(M2 < 1.4) = 0. The uncorrected parallax adds ~0.25 Msun. The page's 1.65-1.94 Msun and DR4's 1.72 (1.57-1.87, m1 = 1.05) understate the upper tail"
- label: One periastron passage
  value: "Only the periastron near J2017.5 (-13 d) lies inside the 1,865-d span, with 9 transits within +/-5% of the period; resampling them moves e to 0.73 (68%: 0.707-0.80; 97.5%: 0.87) and a0 to 1.79 (1.72-2.06; 97.5%: 2.58) mas, which drives the mass tail. Later passages fall near 2020.8, 2024.1 and 2027.5"
- label: Flux ratio and RVs
  value: "DR4 nss_masses uses ORBITAL_M1, which fixes fluxratio at 0 (bounds 0-0): an assumption, not a measurement, so darkness rests on the AMRF. The 54 RVS transits carry no valid epoch RV (G_RVS = 14.01, expected S/N 5.6); the combined RV is 31.05 +/- 3.95 km/s. The page's Ca II phase-test bin at -16 km/s has a 68% range of -22 to +76 km/s, so the RV support is weak and the mass rests on astrometry alone"
- label: History and novelty
  value: "DR3 has no NSS solution (RUWE 2.55, excess noise 0.43 mas). Paliwal (Zenodo, 2026-12-02) lists Gaia DR4 5805568321200905728 by name with M2 = 1.72 Msun; the page already reclassifies itself as a confirmation"
plot:
  mode: scatter
  x_label: "Primary mass M1 (Msun)"
  y_label: "Astrometric mass-ratio function (AMRF)"
  series:
    - label: "Observed, transit bootstrap (68% range)"
      color: "#dc2626"
      style: points
      points:
        - [1.05, 0.890, 0.089]
        - [1.15, 0.863, 0.086]
    - label: "DR4 catalogue orbit"
      color: "#f59e0b"
      style: points
      points:
        - [1.15, 0.831]
    - label: "Ceiling for an equal main-sequence pair (page, M1 = 1.15)"
      color: "#1d4ed8"
      style: line
      points:
        - [1.0, 0.565]
        - [1.2, 0.565]
    - label: "Ceiling for a single main-sequence star (page, M1 = 1.15)"
      color: "#6b7280"
      style: line
      points:
        - [1.0, 0.357]
        - [1.2, 0.357]
---

## Findings

- **The orbit is real and unique.** An independent refit of the 106 DR4 transits reproduces the catalogue orbit (P = 1217 ± 13 d, e = 0.725, a0 = 1.774 mas, i = 71.3°), cutting the astrometric scatter from 0.63 to 0.048 mas. Fits from 91 starting points either return to this orbit or end in e → 0.99 spikes that are worse by 2ΔlnL ≥ 419.
- **No luminous companion can make this wobble.** The astrometric mass-ratio function is 0.86 (refit) and 0.83 (DR4), and none of 300 transit bootstraps falls below 0.79, well above the 0.565 that even an equal pair of main-sequence stars could reach for a 1.15 Msun primary. A neutron star, or a faint inner pair such as two white dwarfs or a white dwarf with an M dwarf, remain.
- **The mass range should be wider at the top.** The bootstrap gives M2 = 1.83–1.90 Msun (median) with a 68% range of 1.69–2.45 and a 95% range reaching 3.8 Msun, never below 1.4. The page's 1.65–1.94 Msun understates the upper tail, because DR4 observed only one periastron passage and the eccentricity and wobble size rest on the few transits near it.
- **Two clarifications.** DR4's flux ratio for this star is fixed at zero by its ORBITAL_M1 method, so it does not measure darkness; the AMRF does. And DR4 has no valid epoch RVs at this brightness, so the mass rests on astrometry alone; the page's spectral phase test is weak, as it says, but not needed.

## Conclusion

The candidate holds up: a 1.05–1.15 Msun G dwarf has an unseen companion of about 1.7–2.5 Msun (most likely 1.8–1.9 Msun) that no luminous star or star pair can explain. Whether it is a neutron star, a lower mass-gap object or a faint white-dwarf pair is open, and the mass tail is wider than stated. Ground-based RVs through the next periastron passage (near 2027.5) would fix the eccentricity and the mass; X-ray or radio searches would test the neutron-star option.

## Not checked

The SED fit, GALEX NUV detection and SkyMapper photometry were not redone; the main-sequence AMRF ceilings are the page's values at M1 = 1.15 Msun. The RVS Ca II triplet test was not reproduced.

## Method

nssvet per-transit along-scan fits with a maximum-likelihood jitter: single-star model, the DR4 orbit held fixed, a free (P, e, Tp) refit, 91 multi-start refits compared by likelihood, and 300 transit bootstraps at fixed jitter. AMRF = (a0 / parallax) / (M1^(1/3) P^(2/3)) with the DR4 `tentative_parallax_bias` (−0.062 mas) applied; companion masses from the astrometric mass function (a0 / parallax)³ / P² for a dark companion. Plotted AMRF errors are half the 68% range; the M1 = 1.05 point scales the bootstrap by (1.15/1.05)^(1/3).
