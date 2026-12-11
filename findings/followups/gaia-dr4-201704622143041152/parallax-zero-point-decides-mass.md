---
parent: gaia-dr4-201704622143041152
id: parallax-zero-point-decides-mass
title: "Orbit is robust to the RV gap, but the 3.2-5.0 Msun dark mass needs DR4's own parallax correction (-0.064 mas) to be wrong"
kind: audit
author: Tharindu Jayasinghe (@tjayasinghe)
date: '2026-12-11'
summary: "A joint refit keeps K at 21.5-22.6 km/s whichever RV year is dropped, so the gap matters less than feared. But DR4's parallax bias (-0.064 mas, 28% of the parallax) is unapplied: with it, K/K_dark = 1.30 (companion ~15% of G light) and a dark M2 is only 1.8-2.7 Msun."
evidence:
- label: Data checked
  value: "Gaia DR4 DataLink (DATA_STRUCTURE=DATAMODEL_STANDARD) EPOCH_ASTROMETRY (66 transits after nssvet parsing), EPOCH_PARAMETERS_RVS_SINGLE (20 epochs, median error 1.49 km/s) and EPOCH_PHOTOMETRY; gaiadr4 gaia_source, nss_two_body_orbit (AstroSpectroSB1), nss_masses, ap_xp, ap_rvs (retrieved 2026-12-11 UTC)"
- label: Joint orbit refit
  value: "nssvet joint_fit of 66 transits + 20 RVs: P = 1867 +/- 124 d, e = 0.292, a0 = 0.783 +/- 0.016 mas, i = 94.1 deg, K = 21.51 +/- 0.74 km/s; chi2 67 for 66 transits (jitter 0.026 mas), 19.4 for 20 RVs; delta omega = -4.8 +/- 2.8 deg. Refit parallax 0.2250 mas (DR4 0.2419 +/- 0.0162; page 0.2331). f(M)/sin^3 i = 1.70 Msun, against the page's f_dyn = 2.24 and DR4's 1.96"
- label: RV gap
  value: "With the orbit shape fixed by the astrometry, dropping each RV year gives K = 21.58 (2015), 22.62 (2016), 21.86 (2018) and 25.30 km/s (2019), against 21.51 with all. The page's drop-2015 f_dyn = 1.15 Msun is not reproduced; no single season lowers K"
- label: Parallax correction
  value: "DR4 tentative_parallax_bias = -0.0636 mas, 28% of the refit parallax and larger than the page's stress test (Lindegren+2021, up to +0.040 mas). Distance 4.4 kpc uncorrected, 4.0 kpc with +0.025, 3.5 kpc with the DR4 value"
- label: Dark-companion test
  value: "K/K_dark = 1.009 (68%: 0.878-1.143) with no correction, 1.122 (0.978-1.270) with +0.025 mas, 1.298 (1.134-1.461; 95%: 1.006-1.630) with the DR4 correction. With the DR4 value the companion supplies about 15% (7.5-21.5%) of the G light, matching DR4's nss_masses fluxratio = +0.228 (0.065-0.413)"
- label: Companion mass
  value: "If dark, for M1 = 1.0 / 1.73 / 2.43 / 3.0 Msun: 2.91 / 3.56 / 4.09 / 4.48 Msun uncorrected; 2.37 / 2.95 / 3.43 / 3.78 with +0.025 mas; 1.83 / 2.32 / 2.73 / 3.03 with the DR4 correction. From K and i (luminous case): 3.01 / 3.67 / 4.22 / 4.62 Msun"
- label: Giant mass
  value: "FLAME 1.73 Msun (XP) and 3.46 Msun (RVS); DPAC IsocLum 2.43 (2.21-2.66); GSP-Spec calibrated Teff = 4658 K, log g = 2.14, [M/H] = -0.14; GSP-Phot A_G = 1.05. The giant mass alone moves the companion by about +/-1 Msun"
- label: Luminous option
  value: "With the DR4 correction a cool companion of ~3.7-4.2 Msun would give ~15% of the G light (M_G ~ +0.9 beside the giant's ~ -1.0) with no UV excess. A main-sequence star that massive is a B star, which the page's GALEX NUV > 20.5 and U - g limits exclude, and cool giants of that mass would be brighter, so either the DR4 correction overshoots here or the solution has an unmodelled systematic"
plot:
  mode: scatter
  x_label: "Parallax correction applied (mas)"
  y_label: "RV amplitude over dark-companion prediction (K / K_dark)"
  series:
    - label: "This refit (68% range)"
      color: "#dc2626"
      style: points
      points:
        - [0.0, 1.009, 0.133]
        - [0.025, 1.122, 0.146]
        - [0.0636, 1.298, 0.164]
    - label: "Dark companion: 1"
      color: "#6b7280"
      style: line
      points:
        - [0.0, 1.0]
        - [0.07, 1.0]
---

## Findings

- **The orbit is solid and the RV gap matters less than feared.** A joint refit of the 66 astrometric transits and 20 RVS velocities gives P = 1867 ± 124 d, e = 0.29, i = 94° and K = 21.5 ± 0.7 km/s. Because the astrometry fixes the orbit's shape, the RVs only set its amplitude: dropping any single year of RVs leaves K at 21.5–22.6 km/s (25.3 without 2019). The page's drop-2015 solution with f_dyn = 1.15 Msun does not appear in a joint fit.
- **The page's mass function is on the high side.** The refit gives f(M)/sin³i = 1.70 Msun, against the page's f_dyn = 2.24 and DR4's 1.96, because K is 21.5 rather than 23.2 km/s.
- **The parallax correction decides both mass and darkness.** DR4's own `tentative_parallax_bias` for this star is −0.064 mas, 28% of the parallax and beyond the page's stress test. Uncorrected, K/K_dark = 1.01 and the companion is consistent with dark at 2.9–4.1 Msun (M1 = 1.0–2.4). With the DR4 correction, K/K_dark = 1.30 (1.13–1.46): the companion would supply about 15% of the G light, as DR4's flux ratio of +0.23 also says, and even a dark companion would be only 1.8–2.7 Msun.
- **The luminous reading is physically strained.** No ordinary cool companion of ~4 Msun gives 15% of the light without a UV excess, which suggests the DR4 correction overshoots for this star or the solution carries a systematic, but that is an argument, not a measurement.
- **The giant's mass is loose.** Gaia's FLAME gives 1.73 and 3.46 Msun, DPAC 2.43; this alone moves the companion by about ±1 Msun.

## Conclusion

A heavy (≥ 2 Msun) companion on a 5-year orbit is well established, and the RV phase gap is a smaller worry than the page states. The 3.2–5.0 Msun dark black-hole reading, however, holds only if DR4's own parallax correction for this star is mostly wrong: with it, the dark-companion test fails and a dark mass drops to 1.8–2.7 Msun. An independent distance to the giant (or a calibrated parallax zero point at this magnitude and colour) would fix both the mass and the darkness; a high-resolution spectrum would test the light directly.

## Not checked

LAMOST, IGAPS, GALEX, ZTF and TESS were not re-queried; the UV limits are the page's. The giant mass was not re-derived from isochrones. The meaning of the DR4 `flags` bit 2^56 was not established.

## Method

Joint Keplerian fit of the DR4 epoch astrometry and RVS epochs with nssvet `joint_fit` (maximum-likelihood jitters, 4000 Monte Carlo draws), started at the DR4 AstroSpectroSB1 orbit, repeated with parallax corrections of 0, 0.025 mas and the DR4 `tentative_parallax_bias`, and with each RV year left out. K/K_dark is the RV amplitude on the astrometric branch over the amplitude a dark companion on the photocentre orbit would give; β_G = B(1 − 1/(K/K_dark)) with B = M2/(M1 + M2). Dark-companion masses from the photocentre orbit (a0/parallax, P); luminous-case masses from K, i and M1. Plotted errors are half the 68% range.
