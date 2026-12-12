---
parent: tyc-3134-244-1
id: dark-2msun-companion-confirmed-kepler-spot-signal
title: "Joint Gaia astrometry + RV fit confirms a dark ~2 Msun companion; the Kepler 4.86-d signal is starspots on a second star, not the giant"
kind: audit
author: Tharindu Jayasinghe (@tjayasinghe)
date: '2026-12-11'
summary: "An independent Gaia DR4 joint fit gives K/K_dark = 1.04 (companion light <= 5.5%) and M2 = 1.9-2.1 Msun. The Kepler 4.86-d signal is evolving spot modulation the giant cannot produce, pointing to a rapidly rotating dwarf in the system or a blend."
evidence:
- label: Data checked
  value: "Gaia DR4 DataLink (DATA_STRUCTURE=DATAMODEL_STANDARD) EPOCH_ASTROMETRY (94 transits after nssvet parsing) and EPOCH_PARAMETERS_RVS_SINGLE (35 valid RVs); gaiadr4 gaia_source (and a 20-arcsec cone), nss_two_body_orbit, rvs_two_body_orbit, nss_masses, all_source_rvs, ap_xp, spurious_signal, bh_two_body_orbit (no rows); gaiadr3 gaia_source and nss_non_linear_spectro; Kepler long-cadence light curves for quarters 0-17 (MAST kplr003443483_lc_Q111111111111111111.tar) (retrieved 2026-12-11 UTC)"
- label: DR4 solutions
  value: "nss_two_body_orbit AstroSpectroSB1: P = 2123.6 +/- 23.9 d, e = 0.203 +/- 0.008, a0 = 2.962 +/- 0.023 mas, i = 136.2 +/- 0.5 deg, K1 = 10.12 +/- 0.33 km/s, significance 130, gof -0.91, jitter 0.018 mas, flags 2^56. rvs_two_body_orbit SB1: P = 2118 +/- 27 d, e = 0.211, K1 = 10.14 +/- 0.65 km/s. nss_masses (ASTROSPECTROSB1_M1, flag M): M1 = 1.622 (1.491-1.753), M2 = 2.063 (1.912-2.222) Msun, flux ratio 0.012 (-0.011 to 0.037). Parallax 1.0293 +/- 0.0058 mas, tentative_parallax_bias = -0.0506 mas"
- label: Joint fit
  value: "nssvet joint fit of the 94 transits and 35 Gaia RVs: P = 2146 +/- 23 d, e = 0.210, a0 = 2.973 +/- 0.008 mas, i = 136.6 deg, parallax 1.0855 mas after the bias, K1 = 10.16 +/- 0.29 km/s; chi2 = 101 for 94 transits (jitter 0.012 mas) and 19 for 35 RVs. This matches the page's joint refit (P = 2145.05 +/- 20.82 d, e = 0.210, i = 136.59 deg)"
- label: The companion is dark
  value: "K1/K_dark = 1.041 (1.008-1.074 at 68%, 0.977-1.106 at 95%; K_dark = 9.76 km/s), so the companion supplies ~2% of the G-band light at best fit and at most 5.5% (97.5%), consistent with Gaia's flux ratio. A pair of 0.95-1.0 Msun dwarfs (8-11% of the light) would give 1.16-1.24, excluded at ~3.7-6 sigma; a single 2 Msun main-sequence star would be about as bright as the whole system"
- label: Companion mass
  value: "For the APOKASC-2 primary mass (1.469 +/- 0.082 Msun): M2 = 1.89 (1.83-1.94) Msun assuming a dark companion, and 2.01 (1.90-2.13) Msun from K1 and i alone, which needs neither the parallax nor the light assumption. For nss_masses' M1 = 1.622: 1.98 and 2.10 Msun. FLAME's 2.08 Msun, unreliable for a giant, would give 2.23 and 2.37. P(M2 > 1.38) is ~100% in every case"
- label: Kepler 4.86-d signal
  value: "18 quarters, 57,952 quality-0 cadences: the strongest PDCSAP peak between 0.5 and 50 d is at P = 4.859 d, 78 +/- 2 ppm, ~14 times the local noise. It appears in all four Kepler seasons on four CCD modules (60-97 ppm per season); CROWDSAP = 1.00 in every quarter, and the flux-weighted centroids show no motion at this period (< ~5e-4 pixel)"
- label: Spots, not an orbit
  value: "The folded light curve is close to a sinusoid, with no harmonic at P/2 (6 +/- 2 ppm) and equal minima when folded at 2P, so there are no eclipses or ellipsoidal variations. From quarter to quarter the amplitude ranges from 11 to 216 ppm and the phase drifts by ~150 deg, and the peak is 2.3 times wider than the frequency resolution: evolving starspots on a star rotating in ~4.86 d"
- label: Not the giant
  value: "At R = 5.7 Rsun, a 4.86-d spin means v_eq = 59 km/s, or 41 km/s projected at the orbital inclination, against Gaia's vbroad of 8.5 km/s. The rotating, spotted star is a second star"
- label: Where the spots could be
  value: "A K or M dwarf giving 1-3% of the light needs 0.3-0.8% spot modulation, common for active stars. A dwarf as old as the system (~2-3 Gyr for a 1.5 Msun giant) would rotate in weeks, so a 4.86-d spin points to tidal locking in a close orbit: e.g. a ~1.3 Msun white dwarf with a ~0.7 Msun K dwarf in a 4.86-d inner orbit would supply both the ~2 Msun of dark mass and the ~2% of light the joint fit allows, with no neutron star or black hole. An unrelated spotted star blended within ~0.5 arcsec is the alternative"
- label: What M2 allows
  value: "1.8-2.2 Msun of nearly dark mass: a heavy neutron star, a low-mass black hole, a double white dwarf, or a white dwarf with a dwarf of up to ~0.9 Msun (about 3% of the light, within the 95% range)"
plot:
  mode: phase
  x_label: "Phase at P = 4.859 d (Kepler PDCSAP, quarters 1-17, shown twice)"
  y_label: "Relative flux (ppm)"
  y_ref: 0
  series:
    - label: "Binned Kepler flux (20 bins per cycle)"
      color: "#1d4ed8"
      style: points
      points:
        - [0.025, -28.7, 4.8]
        - [0.075, -65.9, 4.9]
        - [0.125, -73.3, 4.8]
        - [0.175, -75.5, 4.7]
        - [0.225, -78.9, 4.9]
        - [0.275, -56.2, 4.9]
        - [0.325, -58.3, 4.8]
        - [0.375, -50.4, 4.9]
        - [0.425, -28.0, 4.8]
        - [0.475, 3.3, 4.8]
        - [0.525, 24.6, 4.9]
        - [0.575, 59.1, 4.6]
        - [0.625, 51.0, 4.9]
        - [0.675, 69.2, 4.8]
        - [0.725, 79.3, 5.0]
        - [0.775, 59.1, 4.8]
        - [0.825, 72.1, 4.8]
        - [0.875, 53.3, 4.8]
        - [0.925, 29.9, 4.9]
        - [0.975, 12.8, 5.0]
        - [1.025, -28.7, 4.8]
        - [1.075, -65.9, 4.9]
        - [1.125, -73.3, 4.8]
        - [1.175, -75.5, 4.7]
        - [1.225, -78.9, 4.9]
        - [1.275, -56.2, 4.9]
        - [1.325, -58.3, 4.8]
        - [1.375, -50.4, 4.9]
        - [1.425, -28.0, 4.8]
        - [1.475, 3.3, 4.8]
        - [1.525, 24.6, 4.9]
        - [1.575, 59.1, 4.6]
        - [1.625, 51.0, 4.9]
        - [1.675, 69.2, 4.8]
        - [1.725, 79.3, 5.0]
        - [1.775, 59.1, 4.8]
        - [1.825, 72.1, 4.8]
        - [1.875, 53.3, 4.8]
        - [1.925, 29.9, 4.9]
        - [1.975, 12.8, 5.0]
images:
  figure: findings/followups/tyc-3134-244-1/assets/dark-2msun-companion-confirmed-kepler-spot-signal/kepler_4p86d.webp
  figure_caption: "Kepler PDCSAP light curve of KIC 3443483: (a) amplitude spectrum, 0.5-50 d; (b) light curve folded at 4.859 d; (c) amplitude (red) and phase (grey) of the 4.859-d signal in each quarter."
---

## Findings
- **The orbit and the dark companion hold up.** An independent joint fit of the Gaia DR4 epoch astrometry and RVs reproduces the page's orbit and gives K1/K_dark = 1.04: the companion supplies at most ~5.5% of the light. Its mass is 1.9-2.1 Msun for the asteroseismic primary mass, too heavy for a single white dwarf.
- **The Kepler 4.86-d signal is starspots on a second star.** It is real (78 ppm, in every season and on every CCD module, with a clean aperture), but its amplitude and phase change from quarter to quarter and it has no eclipses or harmonics: spot modulation, not an orbit. The giant cannot be the rotator, since a 4.86-d spin would broaden its lines far beyond Gaia's 8.5 km/s.
- **That second star may be part of the dark companion.** A tidally locked K or M dwarf in a 4.86-d orbit with a ~1.3 Msun white dwarf would explain both the spots and the ~2 Msun of nearly dark mass, without a neutron star or black hole. A spotted star blended within ~0.5 arcsec cannot yet be excluded.

## Conclusion
TYC 3134-244-1 has a nearly dark companion of 1.9-2.1 Msun on a 5.9-yr orbit, as the page says. The Kepler data add a lead: the unexplained 4.86-d signal comes from a rapidly rotating spotted star that is not the giant, which makes a white dwarf + dwarf inner binary a natural reading of the "dark" mass. Kepler target-pixel difference images at 4.86 d would show whether the spotted star sits on the target, and a few high-S/N spectra could reveal a faint second set of lines moving by ~100 km/s over a few days.

## Not checked
- Kepler target pixel files (difference imaging to locate the spotted star).
- The APOGEE and LAMOST velocities: my joint fit uses the Gaia RVs only.
- The meaning of the DR4 orbit's flags value (2^56); the epoch fit itself is clean.
- The page's GALEX, infrared and X-ray checks.

## Method
- Gaia epoch data from the DR4 data server; catalogue rows by Gaia TAP.
- Joint fit: nssvet joint_fit of the per-transit along-scan astrometry and the valid Gaia RVS epoch velocities, started at the DR4 orbit, with fitted astrometric and RV jitter, the DR4 parallax bias and 4000 Monte Carlo draws; K_dark is the semi-amplitude a dark companion would give at the fitted a0, parallax, P, e and i. Masses solve the mass function for M2 at each draw with M1 drawn from a normal distribution.
- Kepler: long-cadence PDCSAP and SAP flux with SAP_QUALITY = 0, each quarter normalised by its median; Lomb-Scargle amplitude spectra (astropy) of flux and MOM_CENTR1/2 centroids from 0.5 to 50 d; per-quarter sinusoid fits at 4.859 d after subtracting a running median over three periods.
