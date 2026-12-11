---
parent: gaia-dr4-3401898906303342848
id: composite-giant-with-be-companion
title: "Cool giant with a luminous B/Be companion, not a black hole: XP/RVS Teff split, H-alpha emission, colour dilution, photocentre test"
kind: refutation
author: Tharindu Jayasinghe (@tjayasinghe)
date: '2026-12-11'
summary: "The 35.66 d SB1 orbit is real (f(M) = 3.50 Msun), but Gaia DR4 shows a second, hot star: RVS Teff 5400 K vs XP 12,100 K, XP H-alpha emission (Be), BP-diluted ellipsoidal amplitude, and a photocentre orbit 0.31 of the RV orbit. M2_min = 8.54 rests on a composite fit."
evidence:
- label: Data checked
  value: "Gaia DR4 DataLink EPOCH_PARAMETERS_RVS_SINGLE (28 epochs, 26 used), EPOCH_PHOTOMETRY (69 G / 64 BP / 66 RP transits), EPOCH_ASTROMETRY (64 transits); gaiadr4 gaia_source, nss_two_body_orbit, nss_masses, vari_compact_companion, ap_rvs, ap_xp, ap_hot, ap_emission, bh_two_body_orbit; 10-arcsec cone (retrieved 2026-12-11 UTC)"
- label: RV orbit refit
  value: "Circular-orbit period search 1.2-1500 d: chi2 9340 (constant) -> 58.3 at 35.66 d, next alias (6.83 d) 2799. Keplerian MCMC with jitter: P = 35.6574 (35.6538-35.6611) d, K = 98.32 (97.12-99.54) km/s, e = 0.048 (0.035-0.062), f(M) = 3.498 (3.372-3.630) Msun. Confirms DR4 SB1 (K = 98.69 +/- 2.19 km/s, gof 5.859)"
- label: Two Gaia temperatures
  value: "ap_rvs (RVS spectrum, the RV star): teff_gspspec_calib = 5404 K (5111-5659), logg_gspspec_calib = 2.576. ap_xp / ap_hot (XP spectrum): teff_gspphot = 12133 K, logg 3.31, mh_gspphot = +0.798, ag 2.50; teff_esphs = 11893 +/- 346 K. Incompatible for one star"
- label: Emission lines
  value: "ap_xp ESP-ELS: spectraltype_espels = B, ew_espels_halpha = -0.678 +/- 0.075 nm (emission), ew_espels_halpha_probability = 0.976; ap_emission classlabel_espels = beStar (classprob 0.65)"
- label: Light curve vs RV phase
  value: "Fourier fit (3 harmonics) phased on the RV orbit: cos(2 phi) term peaks within 5.7 deg of the RV star's conjunctions; deeper minimum at its superior conjunction (cos phi = +0.0107 +/- 0.0019 mag). The distorted star is the RV star"
- label: Colour dilution
  value: "cos(2 phi) semi-amplitude G 0.0781 +/- 0.0019, BP 0.0562 +/- 0.0051, RP 0.0936 +/- 0.0040 mag; BP/RP = 0.60 +/- 0.06. BP-RP varies as cos(2 phi) with -0.0357 +/- 0.0029 mag (redder when brighter); corr(G, BP-RP) = -0.83 over 64 transits. Implies constant hot light, about 48% of G for 5400 K + 15000 K blackbodies"
- label: Photocentre test
  value: "Epoch astrometry at the RV P, e, Tp: single-star chi2 114.4 -> 59.1 (dchi2 = 55.3, 4 parameters). Photocentre a0 sin i = 0.0354 (0.0256-0.0453) mas vs RV a1 sin i = 0.1148 mas (0.3219 AU at corrected plx 0.3565 mas): ratio 0.309 (0.223-0.396), 95% upper 0.494; joint fit K/K_dark = 2.78 (1.58-3.89). Dark companion (ratio 1) excluded"
- label: Mass inputs
  value: "M2_min = 8.54 Msun is nss_masses m2_lower with m1 = 5.2438 Msun (m1_ref FLAME_GSPPHOT), i.e. a single-star fit to the composite XP spectrum. Data alone require M2 >= f(M) = 3.5 Msun; vari_compact_companion mod_min_mass_ratio = 0.953 (3-sigma lower 0.414)"
- label: Sibling 4124872198717934720
  value: "RVS refit: P = 38.867 d, K = 65.6 +/- 2.5 km/s, f(M) = 1.124 Msun; M2_min = 3.54 again uses a FLAME_GSPPHOT m1 = 2.98 Msun, while teff_gspspec = 4248 K vs teff_gspphot = 6317 K; BP/RP amplitude ratio 0.92 +/- 0.04, MMR 1.226 (3-sigma 0.520): unresolved, not a BH case"
---

## Findings

- **The spectroscopic orbit and its mass function hold up.** A refit of Gaia's 26 good epoch radial velocities finds only the 35.66 d period and gives f(M) = 3.50 (3.37-3.63) Msun, so the companion has at least 3.5 Msun.
- **The ellipsoidal light curve belongs to the RV star.** Phased on the RV orbit, the light minima fall at that star's conjunctions, with the deeper minimum when its inner face points to us.
- **Gaia sees two stars.** The RVS spectrum, which carries the radial velocities, gives a cool giant (5400 K, log g 2.6). The XP spectrum gives a 12,100 K star with an implausible [M/H] = +0.80, and ESP-ELS types it as B with H-alpha in emission (Be star, 0.65).
- **The variability is diluted by constant blue light.** The ellipsoidal semi-amplitude is 0.056 mag in BP against 0.094 mag in RP, and the system is redder when brighter. Gravity darkening of a single star would make it bluer at maximum, so a hot, non-varying source supplies roughly half of the G light.
- **The photocentre confirms a luminous companion.** DR4 publishes no astrometric orbit, but the epoch astrometry shows the 35.66 d motion. Its size is only 0.31 (95% upper limit 0.49) of the RV star's orbit, where a dark companion would give 1. This implies the companion supplies about 55-60% of the G light (for M2/(M1+M2) = 0.8-0.9), consistent with the colour test.
- **The 8.54 Msun minimum is not supported.** It is DR4's `nss_masses` lower limit with M1 = 5.24 Msun from FLAME on the composite XP fit. A B/Be star of a few solar masses satisfies f(M) = 3.5 Msun and the hot light; with the astrometric inclination (117-144 deg) and a low-mass stripped giant, M2 would be about 5-9 Msun, i.e. an early-to-mid B star. Gaia's own compact-companion statistic (minimum mass ratio 0.95, 3-sigma 0.41) also does not indicate a compact object.
- **Distance.** The preprint's 3.39 kpc uses the uncorrected parallax (0.29498 mas). With the DR4 `tentative_parallax_bias` (-0.0626 mas) the distance is 2.80 kpc.
- **Neighbours and image shape.** No Gaia source lies within 10 arcsec and `ipd_frac_multi_peak` = 0, but `ipd_gof_harmonic_amplitude` = 0.372 is high.

## Conclusion

Gaia DR4 3401898906303342848 is best explained as a cool, Roche-distorted (probably stripped) giant in a 35.66 d orbit with a luminous B/Be companion, the configuration of earlier black-hole claims such as LB-1 and HR 6819 that proved to be stripped stars with Be companions. The orbit is real, but the companion is not dark. An accretion disk supplying half the light would require one of the brightest X-ray binaries in the sky. The sibling 4124872198717934720 has f(M) = 1.12 Msun and a host mass from the same kind of single-star fit; its data do not make a black-hole case. Two epochs of spectroscopy should show a composite spectrum: broad B-star absorption and Balmer emission alongside the giant's lines.

## Not checked

SIMBAD returned "page unavailable" and VizieR (eRASS1, 2RXS) could not be reached, so literature and X-ray catalogues were not searched. The TESS amplitude was not re-measured; the Gaia epoch photometry was used instead.

## Method

Keplerian fits to the DR4 RVS epochs (valid, outlier probability < 0.5) with a free jitter (emcee). Three-harmonic Fourier fits to G, BP and RP epoch photometry phased on the RV orbit. Epoch astrometry fitted with a single-star model plus third- and fifth-harmonic scan-angle terms, then with a photocentre orbit at the RV period, eccentricity and periastron time (Thiele-Innes constants linear), and jointly with the RVS epochs (nssvet joint_fit, 20,000 draws). Parallax corrected by the DR4 `tentative_parallax_bias`.
