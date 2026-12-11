---
parent: gaia-dr4-2025509879656895616
id: epoch-rvs-match-dark-companion
title: "Gaia's epoch RVs, now downloadable, match a dark companion (K = 17.1 +/- 1.8 vs 17.7 km/s): the companion gives under ~8% of the light"
kind: follow-up
author: Tharindu Jayasinghe (@tjayasinghe)
date: '2026-12-11'
summary: "Gaia DR4 epoch RVs, missing from the page, now download: 45 epochs give K = 17.1 +/- 1.8 km/s against 17.7 for a dark companion (K/K_dark 0.97; 95%: 0.77-1.17), so the companion gives under ~8% of the light. An independent orbit refit and the G photometry agree."
evidence:
- label: Data checked
  value: "Gaia DR4 DataLink (DATA_STRUCTURE=DATAMODEL_STANDARD) EPOCH_PARAMETERS_RVS_SINGLE (47 epochs), EPOCH_ASTROMETRY (135 transits after nssvet parsing) and EPOCH_PHOTOMETRY (142 G epochs); gaiadr4 gaia_source, nss_two_body_orbit, nss_two_body_orbit_supp (no rows), nss_masses, rvs_two_body_orbit, spurious_signal, all_source_rvs, all_source_flags (retrieved 2026-12-11 UTC, when the data server answered normally)"
- label: Epoch RVs
  value: "47 epochs over 1902 d, all rv_validity_flag true; 45 kept after dropping the 2 with rv_outlier_probability > 0.5 (59.7 +/- 13.9 and -19.9 +/- 18.0 km/s). Median error 5.1 km/s (2.9-23.4). No epoch flagged rv_assumed_sb2 or emission lines; fraction_double_lined = 0. The fit needs 3.6 km/s of extra scatter"
- label: RVs alone
  value: "A Keplerian beats a constant velocity by delta chi2 = 94 (134.4 to 40.2 for 45 epochs): P = 1253 +/- 46 d, e = 0.48 +/- 0.09, omega = 164 +/- 12 deg, K = 19.6 +/- 3.0 km/s, the same orbit as the astrometry (omega 157 deg). The RVs alone do not fix the period: a ~3800 d solution is only delta chi2 ~ 6 worse on the same grid"
- label: Joint fit
  value: "Astrometry + RVs (nssvet joint_fit): P = 1246.9 +/- 2.2 d, e = 0.373, a0 = 1.987 +/- 0.007 mas, i = 80.9 +/- 0.3 deg, parallax 1.0426 mas after the DR4 tentative bias (-0.0541 mas). K = 17.1 +/- 1.8 km/s against K_dark = 17.70 km/s: K/K_dark = 0.97 (68%: 0.87-1.07; 95%: 0.77-1.17). omega from the RVs minus omega from the astrometry = -0.2 +/- 5.9 deg; the RVs pick the branch at 9.6 sigma. chi2 132.4 for 133 transits, 41.9 for 45 RVs"
- label: Light limit
  value: "A luminous companion makes K/K_dark = B/(B - beta) > 1 (B = M2/(M1+M2) = 0.556; M1 from the four Gaia estimators). The ratio caps the companion's share of the G light at beta < 0.084 (97.5%) and < 0.11 (3 sigma), with no mass-luminosity model. That rules out a single luminous ~1.9 Msun companion, which would outshine the subgiant; it does not by itself rule out the faintest inner star pairs (beta ~ 0.05 for two 0.8 Msun dwarfs), which the page's photocentre argument excludes"
- label: Astrometric refit
  value: "Independent code (nssvet, not the page's eafit.py). The same two transits stand out at -3.19 and -3.22 mas (more than 8x the robust scatter) and were dropped. 133 transits: P = 1246.9 +/- 2.2 d, e = 0.3724, jitter 0.014 mas, chi2 132.3. Matches the page's refit (1246.8 d, 0.3725) and the DR4 orbit (1245.5 +/- 2.3 d, 0.373)"
- label: Dark mass
  value: "a1 = 1.906 AU, f(M) = 0.594 Msun. Dark M2 = 1.58 / 1.79 / 1.85 / 1.93 / 2.07 Msun for M1 = 1.00 / 1.32 / 1.42 / 1.54 / 1.79 Msun: above 1.4 Msun for any plausible M1. Without the tentative parallax bias the mass is larger. DR4 nss_masses (ORBITAL_LIA_M1): M2 = 2.05 (1.68-2.46) Msun, flux ratio 0.039 (-0.031 to 0.110)"
- label: Photometry
  value: "142 G epochs; 3 faint outliers (36-43 mmag) dropped; rms 2.9 mmag. Strongest periodogram peak 2.11 d, semi-amplitude 1.8 mmag, power 0.202: 1 of 80 shuffled light curves reaches it (false-alarm rate ~1%), so it is not evidence of a signal. Next peaks at 1500-1700 d and 1.21 d, power ~0.18. Gaia phot_variable_flag NON_VARIABLE. No eclipses are possible at i = 80.9 deg and a separation of 460-1010 Rsun"
- label: RVS-only orbit
  value: "DR4 rvs_two_body_orbit: P = 1248.5 +/- 2.3 d, e = 0.379, K = 18.8 +/- 2.1 km/s from the same 47 transits. It reports an inclination (81.0 deg), so it was seeded by the astrometric orbit; the epoch-level fit above gives the tighter and independent K"
plot:
  mode: phase
  x_label: "Orbital phase (0 = periastron, joint fit P = 1246.9 d)"
  y_label: "Radial velocity (km/s)"
  y_ref: 3.0
  series:
    - label: "Gaia DR4 RVS epoch velocities (45 kept)"
      color: "#111827"
      style: points
      points:
        - [0.0071, -22.74, 4.84]
        - [0.093, -27.24, 7.29]
        - [0.0932, -3.77, 6.37]
        - [0.0933, -25.37, 9.53]
        - [0.0934, -18.64, 5.68]
        - [0.1409, -12.59, 10.9]
        - [0.1459, -3.68, 4.47]
        - [0.1745, -8.37, 7.46]
        - [0.2281, 2.02, 2.92]
        - [0.2283, 5.08, 4.39]
        - [0.2344, 10.06, 5.02]
        - [0.2522, -3.98, 23.4]
        - [0.2659, 6.98, 4.99]
        - [0.266, -0.17, 3.75]
        - [0.3342, 9.42, 11.23]
        - [0.3537, 0.08, 11.26]
        - [0.3677, 6.63, 3.89]
        - [0.3678, 3.45, 7.23]
        - [0.3964, 9.9, 3.61]
        - [0.3966, 8.46, 4.05]
        - [0.4108, 14.15, 6.59]
        - [0.4109, 14.93, 4.64]
        - [0.4215, 5.3, 3.53]
        - [0.4805, 7.98, 6.54]
        - [0.4806, -1.57, 4.92]
        - [0.4874, 20.44, 4.59]
        - [0.4938, 20.3, 15.85]
        - [0.5367, 20.43, 4.5]
        - [0.5452, 14.19, 4.24]
        - [0.5452, 16.47, 4.33]
        - [0.5571, 3.21, 4.28]
        - [0.5572, 8.25, 5.02]
        - [0.5609, 11.99, 3.55]
        - [0.561, 20.58, 3.58]
        - [0.5932, 16.77, 4.59]
        - [0.6201, 22, 5.35]
        - [0.6712, 18.1, 5.87]
        - [0.7054, -9.97, 7.61]
        - [0.7874, 11.14, 6.48]
        - [0.7875, 14.09, 5.37]
        - [0.7877, 9.3, 6.04]
        - [0.7974, 13.07, 9.34]
        - [0.7976, 13.14, 9.22]
        - [0.9175, -5.99, 3.84]
        - [0.9175, 3.99, 5.09]
    - label: "Dark companion predicted from the astrometric orbit (K = 17.7 km/s)"
      color: "#dc2626"
      style: line
      points:
        - [0, -19.39]
        - [0.01, -20.24]
        - [0.02, -20.7]
        - [0.03, -20.8]
        - [0.04, -20.54]
        - [0.05, -19.99]
        - [0.06, -19.18]
        - [0.07, -18.18]
        - [0.08, -17.04]
        - [0.09, -15.8]
        - [0.1, -14.51]
        - [0.11, -13.19]
        - [0.12, -11.87]
        - [0.13, -10.56]
        - [0.14, -9.28]
        - [0.15, -8.04]
        - [0.16, -6.84]
        - [0.17, -5.69]
        - [0.18, -4.58]
        - [0.19, -3.52]
        - [0.2, -2.51]
        - [0.21, -1.55]
        - [0.22, -0.63]
        - [0.23, 0.25]
        - [0.24, 1.08]
        - [0.25, 1.88]
        - [0.26, 2.64]
        - [0.27, 3.37]
        - [0.28, 4.06]
        - [0.29, 4.71]
        - [0.3, 5.34]
        - [0.31, 5.94]
        - [0.32, 6.51]
        - [0.33, 7.06]
        - [0.34, 7.58]
        - [0.35, 8.07]
        - [0.36, 8.54]
        - [0.37, 9]
        - [0.38, 9.43]
        - [0.39, 9.84]
        - [0.4, 10.23]
        - [0.41, 10.6]
        - [0.42, 10.95]
        - [0.43, 11.29]
        - [0.44, 11.61]
        - [0.45, 11.91]
        - [0.46, 12.2]
        - [0.47, 12.47]
        - [0.48, 12.72]
        - [0.49, 12.96]
        - [0.5, 13.18]
        - [0.51, 13.39]
        - [0.52, 13.58]
        - [0.53, 13.75]
        - [0.54, 13.91]
        - [0.55, 14.06]
        - [0.56, 14.18]
        - [0.57, 14.3]
        - [0.58, 14.39]
        - [0.59, 14.47]
        - [0.6, 14.53]
        - [0.61, 14.57]
        - [0.62, 14.59]
        - [0.63, 14.59]
        - [0.64, 14.58]
        - [0.65, 14.54]
        - [0.66, 14.47]
        - [0.67, 14.39]
        - [0.68, 14.27]
        - [0.69, 14.13]
        - [0.7, 13.96]
        - [0.71, 13.76]
        - [0.72, 13.53]
        - [0.73, 13.26]
        - [0.74, 12.95]
        - [0.75, 12.6]
        - [0.76, 12.2]
        - [0.77, 11.75]
        - [0.78, 11.25]
        - [0.79, 10.69]
        - [0.8, 10.06]
        - [0.81, 9.36]
        - [0.82, 8.59]
        - [0.83, 7.73]
        - [0.84, 6.78]
        - [0.85, 5.73]
        - [0.86, 4.58]
        - [0.87, 3.31]
        - [0.88, 1.92]
        - [0.89, 0.4]
        - [0.9, -1.24]
        - [0.91, -3.01]
        - [0.92, -4.88]
        - [0.93, -6.86]
        - [0.94, -8.9]
        - [0.95, -10.96]
        - [0.96, -12.99]
        - [0.97, -14.92]
        - [0.98, -16.68]
        - [0.99, -18.19]
        - [1, -19.39]
---

## Findings
- **The missing RVs are now available.** The page left out Gaia's epoch RVs because the data server failed on 2026-12-09. On 2026-12-11 it returned all 47 epochs.
- **The RVs follow the orbit by themselves.** Fitted without the astrometry, they give P = 1253 +/- 46 d, e = 0.48 +/- 0.09 and omega = 164 +/- 12 deg. That is the astrometric orbit, though the RVs alone cannot exclude a ~3800 d period.
- **The amplitude is the dark-companion value.** Fitted jointly with the astrometry, K = 17.1 +/- 1.8 km/s, where a dark companion gives 17.7 km/s (K/K_dark = 0.97, 95% range 0.77-1.17). The dark-companion curve fits the RVs as well as the best fit (chi2 42.0 vs 41.9).
- **That caps the companion's light.** It can give at most ~8% of the G-band light (97.5%), or 11% at 3 sigma. This needs no mass-luminosity relation and rules out a single luminous companion.
- **The orbit and mass check out.** An independent refit drops the same two transits and recovers the orbit to 0.1 d. The dark mass is 1.93 Msun for M1 = 1.54 Msun and stays above 1.4 Msun for M1 down to 1.0 Msun.
- **The photometry is flat.** The G epochs scatter by 2.9 mmag with no significant period.
- **Small wording point.** The short description calls the star "Sun-like". At ~1.5 Msun and ~9 Lsun it is an F/G subgiant, heavier and brighter than the Sun.

## Conclusion
The epoch RVs the page could not use support it. They show the orbit on their own and match the dark-companion amplitude, which limits the companion to under ~8% of the light. The companion stays a >1.4 Msun dark object. Gaia data still cannot tell a neutron star from an inner double white dwarf or a white dwarf with a K dwarf, as the page says. With the joint-fit period the next periastron falls near 2027-12-26, inside the page's +/- 8 d window.

## Not checked
- Gaia XP spectra, TESS, and any ground-based spectra or imaging.
- The primary mass beyond the Gaia estimators the page lists (nss_masses, FLAME XP and RVS, GSP-Phot), and the size of the DR4 tentative parallax bias.
- Whether a K dwarf in an inner pair shows up in high-resolution spectra; a ~2% share of the light is below what Gaia RVS can show.

## Method
- Epoch data from the Gaia DR4 data server; catalogue rows by Gaia TAP.
- Astrometry: nssvet transits_from_archive and refit_orbit; transits more than 8x the robust scatter from the DR4-orbit fit dropped.
- RVs: valid epochs with rv_outlier_probability < 0.5. nssvet joint_fit with RV jitter fitted by REML and 4000 Monte Carlo draws (seed 20261211) for K/K_dark.
- RV-only check: free Keplerian on a 20-4000 d period grid, then refined.
- Light limit from K/K_dark = B/(B - beta), with M1 drawn from 1.42 / 1.74 / 1.52 / 1.55 Msun (5% scatter).
- Photometry: generalised Lomb-Scargle on 0.2-3000 d, with the false-alarm rate from 80 shuffled light curves.
