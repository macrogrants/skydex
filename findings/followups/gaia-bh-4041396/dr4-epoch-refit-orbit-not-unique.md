---
parent: gaia-bh-4041396
id: dr4-epoch-refit-orbit-not-unique
title: "Independent DR4 epoch refit: orbit not unique, f(M) = 0.56 (95%: 0.24-1.72) Msun, hidden K-dwarf pair viable"
kind: audit
author: Tharindu Jayasinghe (@tjayasinghe)
date: '2026-12-11'
summary: "Refit of 83 DR4 transits: signal real but ~1 cycle; orbit fails uniqueness, split-half and bootstrap tests. With scan-angle terms and jitter, plx = 0.271 mas and f(M) = 0.56 (0.36-0.90) Msun; a dark M2 ~1.7 Msun or an inner K-dwarf pair fit. Not a BH candidate yet."
evidence:
- label: Data checked
  value: "Gaia DR4 DataLink EPOCH_ASTROMETRY (83 FoV transits, 2015.16-2019.78, span 1689.6 d) and EPOCH_PARAMETERS_RVS_SINGLE (21 epochs); gaiadr4.gaia_source, gaiadr4.nss_two_body_orbit, 5-arcsec cone (retrieved 2026-12-11 UTC)"
- label: DR4 catalogue orbit
  value: "nss_two_body_orbit already lists an Orbital solution: P = 1576.15 +/- 108.06 d, e = 0.5659 +/- 0.0671, a0 = 0.8669 +/- 0.0630 mas, plx = 0.22167 +/- 0.02536 mas, significance 13.75, GoF 2.244, tentative_parallax_bias = -0.0532 mas"
- label: Blind search
  value: "Periodogram 10-3000 d peaks at 1589 d (z = 338 vs 99% null 28); single-star chi2 = 1251.4 (73 dof), orbit chi2 = 180.7 (66 dof); best Keplerian P = 1672 +/- 176 d but only 1.05 in lnL above an alternative solution (not unique)"
- label: Stability tests
  value: "Half-data refits give P = 1338 d vs 2090 d; 500-resample transit bootstrap unreliable (34% of refits at parameter bounds, period bimodal, dip-test p = 0.001)"
- label: Posterior (MCMC)
  value: "72,000 draws, 3rd/5th scan-angle harmonics + fitted jitter 0.094 mas: P = 1863 (1613-2157) d, e = 0.56 (0.41-0.70), a0 = 0.780 (0.704-0.886) mas, i = 131.8 (124.4-140.6) deg, raw plx = 0.271 (0.239-0.304) mas"
- label: Mass function
  value: "With the +0.0532 mas zero point: f(M) = 0.556 (0.365-0.900) Msun, 95% 0.242-1.719; corr(plx, ln f) = -0.66. Partial-orbit grid (allowed P 1388-5537 d at dchi2 < 6.63): minimum f(M) = 0.248 Msun"
- label: Companion if dark
  value: "M2 = 1.67 (1.29-2.23) Msun, 95% 1.03-3.26, P(M2 > 3) = 0.037, for M1 = 1.2 +/- 25%; M1 = 1.0: 1.53 (1.20-2.00); M1 = 1.5: 1.84 (1.47-2.37)"
- label: Luminous alternative
  value: "Giant host (dereddened M_G = 0.82, 0.49-1.12): one main-sequence companion reproduces a0 in <= 2% of draws, but an equal-mass pair of ~0.75-0.8 Msun dwarfs does in 46-78% (M1 = 1.5-1.0) while adding 1-2% of the G light"
- label: Gaia RVS epochs
  value: "6 of 21 epochs pass rv_validity_flag; median error 9.2 km/s, all within 2015.8-2017.3; joint astrometry+RV fit K/K_dark = 1.33 (0.13-2.71): no constraint"
---

## Findings

- **The astrometric signal is real, but DR4 covers about one orbit.** The 83 transits span 1689.6 d, and every period from about 1400 d to 5500 d remains within dchi2 = 6.63 of the best fit. A blind periodogram finds the signal at 1589 d, but the Keplerian solution fails three stability tests: it is not unique, refits of each half of the data disagree (P = 1338 d vs 2090 d), and a 500-resample transit bootstrap is unreliable.
- **The DR4 catalogue already has this orbit.** `gaiadr4.nss_two_body_orbit` lists an Orbital solution (P = 1576.15 +/- 108.06 d, e = 0.5659, a0 = 0.8669 mas, significance 13.75), so it has been published as an astrometric binary, though not in DR4's black-hole table.
- **The parent's mass function depends on its parallax.** With third- and fifth-harmonic scan-angle terms and a fitted per-transit jitter (0.094 mas; formal errors 0.073 mas), the raw parallax comes out at 0.271 (0.239-0.304) mas rather than 0.234 mas. Because f(M) scales as plx^-3, this gives f(M) = 0.556 (0.365-0.900) Msun after the DR4 zero-point correction, against 1.51-2.76 Msun in the parent. Parallax and f(M) are strongly anticorrelated in the posterior (r = -0.66).
- **If the companion is dark, it is not black-hole mass.** For a red-giant host of 1.0-1.5 Msun (GSP-Phot Teff = 4577 K, log g = 2.25; dereddened M_G = 0.82 at the refit parallax), M2 = 1.53-1.84 Msun at the median, with P(M2 > 3 Msun) = 0.037 for M1 = 1.2 Msun.
- **An ordinary hidden companion also fits.** A single main-sequence companion massive enough to move the photocentre this far would add enough light to shrink the orbit, and almost never fits. An inner pair of ~0.75-0.8 Msun dwarfs, each lighter than the giant and together 1-2% of its light, reproduces a0 in about half to three quarters of the posterior draws. This is the luminous inner-binary case the parent lists as open.
- **Gaia's own RVs cannot decide.** Only 6 of the 21 RVS epochs are valid, with ~9 km/s errors over 1.5 yr, and a joint fit leaves K unconstrained.
- **Crowding is mild.** The field is in the bulge (l = 354.92 deg, b = -2.57 deg), with 8 Gaia sources within 5 arcsec, the brightest G = 18.74 at 2.39 arcsec (3.7 mag fainter); ipd_frac_multi_peak = 0.

## Conclusion

The source is a long-period astrometric binary around a bulge red giant, but DR4 alone does not fix its orbit or mass function. On current data it is not a black-hole candidate: a dark companion would be ~1.7 Msun, and a hidden pair of K dwarfs fits as well. If the companion is dark, the predicted primary semi-amplitude is K1 = 12.7 (9.8-16.8) km/s, so radial-velocity monitoring over most of a ~5-yr orbit, or the longer Gaia DR5 baseline, is needed.

## Method

Per-transit along-scan positions from DR4 epoch astrometry were fitted with a single-star model plus third- and fifth-harmonic scan-angle terms, then with a Keplerian photocentre orbit found by a blind periodogram (10-3000 d) and refined by non-linear least squares. Uncertainties come from an MCMC with a free per-transit jitter, a transit bootstrap (500 resamples) and refits of data halves, odd/even transits and each field of view. The partial-orbit search scanned P from 1000 d to 150 yr and e from 0 to 0.95 with the Thiele-Innes constants solved linearly. The parallax was corrected by the DR4 `tentative_parallax_bias`. The light test placed a main-sequence companion (PARSEC, Z = 0.0152) beside a giant of fixed mass and the observed total flux, with A_G = 1.85 E(BP-RP).
