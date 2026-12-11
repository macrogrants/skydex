---
parent: gaia-dr4-dark-2682965155260322688
id: dark-mass-holds-one-wd-not-established
title: "Orbit, RVs and a 1.23-1.31 Msun dark companion hold up; the ONe white dwarf, dwarf-barium and spin-up readings are not established"
kind: audit
author: Tharindu Jayasinghe (@tjayasinghe)
date: '2026-12-11'
summary: "An independent refit and a joint fit of the 42 DR4 RVs confirm the orbit and a dark companion (K/K_dark 1.035, under 6% of the light) of 1.23-1.31 Msun. That fits a neutron star or inner WD pair as well as an ONe WD, and the [Ce/Fe] behind the barium story has no error bars."
evidence:
- label: Data checked
  value: "Gaia DR4 DataLink (DATA_STRUCTURE=DATAMODEL_STANDARD) EPOCH_ASTROMETRY (75 transits after nssvet parsing), EPOCH_PARAMETERS_RVS_SINGLE (42 epochs) and EPOCH_PHOTOMETRY (78 G epochs); gaiadr4 gaia_source, nss_two_body_orbit, nss_two_body_orbit_supp, nss_masses, nss_masses_supp, rvs_two_body_orbit, nss_resolved_pair, nss_multiplicity, vari_rotation_modulation, spurious_signal, all_source_rvs, ap_xp, ap_rvs, ap_chem, ap_emission (retrieved 2026-12-11 UTC)"
- label: Four Gaia solutions
  value: "Orbital: P = 412.43 +/- 0.41 d, e = 0.380, a0 = 3.028 +/- 0.022 mas, i = 123.0 deg, parallax 3.630 +/- 0.022 mas (tentative bias -0.060), significance 138. SB1 in the same table: P = 411.6 +/- 2.8 d, K = 20.1 +/- 1.8 km/s. Supplementary AstroSpectroSB1: P = 412.54 d, a0 = 3.023 +/- 0.024 mas, K = 20.3 +/- 0.9 km/s. RVS-only orbit: P = 412.91 d, K = 20.4 +/- 1.7 km/s"
- label: Astrometric refit
  value: "Independent code (nssvet, not the page's pipeline). None of the 75 transits is an outlier. P = 412.95 +/- 0.34 d, e = 0.383, chi2 = 74.8 for 75 transits with 0.006 mas jitter; a single-star fit needs 1.35 mas of jitter. The page's own epoch fit gives 412.90 d"
- label: RVs against the orbit
  value: "Joint fit of astrometry and the 42 RVS epochs (all valid, median error 3.2 km/s): K = 20.47 +/- 0.80 km/s against K_dark = 19.78 km/s, K/K_dark = 1.035 (68%: 0.99-1.08; 95%: 0.96-1.12). omega from the RVs minus omega from the astrometry = -0.7 +/- 2.0 deg; branch picked at 25 sigma. RV chi2 = 42.6 for 42 epochs with no extra jitter; a constant velocity gives 691"
- label: Light limit
  value: "K/K_dark = B/(B - beta) with B = M2/(M1+M2) = 0.585 caps the companion at beta < 0.061 of the G light (97.5%) and < 0.077 (3 sigma). An inner pair of main-sequence stars gives at most a0 = 2.43 / 2.36 / 2.31 mas for M1 = 0.83 / 0.90 / 0.95 Msun (best at two 0.51 Msun stars, beta 0.053) against the observed 3.02 mas, so it is excluded, as the page says. Gaia's nss_masses_supp (ASTROSPECTROSB1_M1): flux ratio 0.020 (-0.007 to 0.048)"
- label: Primary mass
  value: "nss_masses gives M1 = 0.832 Msun (IsocLum_A0map_MHphot) from the GSP-Phot chain (5726 K, [M/H] = 0.30, distance 408 pc), which the page itself calls biased. At the orbital parallax (3.659 mas after the bias) with the RVS Teff (5381 calibrated, 5548 ANN, 5486 rvs_star; 5480 +/- 120 K used) and A_G = 0.10-0.20: M_G0 = 5.41, L = 0.52 Lsun, R = 0.80 Rsun; the Eker et al. (2018) mass-luminosity relation gives 0.90 Msun. FLAME's 1.08 (XP) and 0.95 Msun (RVS) use luminosities of 1.20 and 0.87 Lsun, too high for this distance"
- label: Dark mass
  value: "f(M) = 0.439 Msun (0.434-0.446) from the joint fit; 0.434 from the DR4 Orbital row with the bias. Dark M2 = 1.23 / 1.26 / 1.28 / 1.31 / 1.34 Msun for M1 = 0.83 / 0.88 / 0.90 / 0.95 / 1.00 Msun; M2 reaches 1.35 Msun only for M1 >= 1.02 and 1.38 Msun for M1 >= 1.07. nss_masses_supp: M2 = 1.30 (1.20-1.39) Msun"
- label: Cerium value
  value: "ap_chem fills only cefe_gspspec_calib = +0.405 for Ce. The raw cefe_gspspec, its lower and upper bounds, nlines, linescatter and ulim are all empty, and only 10 of 223 ap_chem columns are filled for this star. No Nd or Zr values"
- label: Rotation and activity
  value: "vari_rotation_modulation: best period 5.485 +/- 0.725 d from 2 valid of 7 segments, whose periods include 2.46, 24.5 and 36.3 d. My periodogram of the 75 G epochs (3 outliers dropped, rms 4.1 mmag) peaks at 4.97 d with a 4.0 mmag semi-amplitude, above the highest peak in 40 shuffled light curves (power 0.435 vs 0.358); next peaks 2.60, 3.85 and 6.97 d. ap_emission Ca II activity index 0.0192 +/- 0.0015"
plot:
  mode: phase
  x_label: "Orbital phase (0 = periastron, joint fit P = 412.93 d)"
  y_label: "Radial velocity (km/s)"
  y_ref: -11.7
  series:
    - label: "Gaia DR4 RVS epoch velocities (42)"
      color: "#111827"
      style: points
      points:
        - [0.0902, -33.42, 3.25]
        - [0.1811, -30.76, 2.34]
        - [0.1834, -30.21, 3.23]
        - [0.1838, -30.77, 3.07]
        - [0.1844, -33.29, 3.01]
        - [0.1984, -31.08, 2.85]
        - [0.1986, -19.76, 5.37]
        - [0.199, -32.06, 5.16]
        - [0.1992, -19.11, 5.4]
        - [0.2575, -28.76, 4.3]
        - [0.3134, -26.72, 4.02]
        - [0.3375, -13.6, 5.3]
        - [0.3639, -18.32, 2.15]
        - [0.3938, -15.38, 3.55]
        - [0.394, -20.66, 5.69]
        - [0.411, -16.64, 4.12]
        - [0.437, -14.54, 2.55]
        - [0.4372, -22.36, 3.45]
        - [0.4397, -15.38, 2.98]
        - [0.5292, -9.07, 5.47]
        - [0.6295, 1.83, 2.45]
        - [0.6296, -3.88, 4.28]
        - [0.6301, -3.85, 2.49]
        - [0.6302, -4.33, 3.46]
        - [0.643, 4.08, 3.02]
        - [0.6434, -4.17, 2.72]
        - [0.6436, 1.6, 3.07]
        - [0.7036, 2.04, 2.75]
        - [0.7081, 5.88, 7.41]
        - [0.743, -10.33, 5.09]
        - [0.7659, 4.99, 2.08]
        - [0.7819, 5.3, 4.44]
        - [0.7821, 6.3, 6.42]
        - [0.8148, 8.62, 3.08]
        - [0.836, 8.46, 3.31]
        - [0.861, 3.18, 3.68]
        - [0.9775, -4.82, 2.87]
        - [0.9777, -7.03, 2.21]
        - [0.9993, -17.05, 3.41]
        - [0.9995, -17.9, 2.94]
        - [0.9995, -11.92, 2.17]
        - [0.9997, -14.12, 3.03]
    - label: "Dark companion predicted from the astrometric orbit (K = 19.8 km/s)"
      color: "#dc2626"
      style: line
      points:
        - [0, -14.51]
        - [0.01, -17.47]
        - [0.02, -20.28]
        - [0.03, -22.86]
        - [0.04, -25.13]
        - [0.05, -27.06]
        - [0.06, -28.65]
        - [0.07, -29.91]
        - [0.08, -30.86]
        - [0.09, -31.53]
        - [0.1, -31.96]
        - [0.11, -32.19]
        - [0.12, -32.24]
        - [0.13, -32.16]
        - [0.14, -31.95]
        - [0.15, -31.65]
        - [0.16, -31.27]
        - [0.17, -30.82]
        - [0.18, -30.33]
        - [0.19, -29.8]
        - [0.2, -29.23]
        - [0.21, -28.64]
        - [0.22, -28.03]
        - [0.23, -27.41]
        - [0.24, -26.78]
        - [0.25, -26.13]
        - [0.26, -25.49]
        - [0.27, -24.84]
        - [0.28, -24.19]
        - [0.29, -23.53]
        - [0.3, -22.88]
        - [0.31, -22.23]
        - [0.32, -21.58]
        - [0.33, -20.94]
        - [0.34, -20.29]
        - [0.35, -19.65]
        - [0.36, -19.02]
        - [0.37, -18.38]
        - [0.38, -17.75]
        - [0.39, -17.13]
        - [0.4, -16.5]
        - [0.41, -15.88]
        - [0.42, -15.26]
        - [0.43, -14.65]
        - [0.44, -14.04]
        - [0.45, -13.43]
        - [0.46, -12.82]
        - [0.47, -12.22]
        - [0.48, -11.62]
        - [0.49, -11.02]
        - [0.5, -10.42]
        - [0.51, -9.82]
        - [0.52, -9.23]
        - [0.53, -8.64]
        - [0.54, -8.05]
        - [0.55, -7.46]
        - [0.56, -6.87]
        - [0.57, -6.28]
        - [0.58, -5.7]
        - [0.59, -5.11]
        - [0.6, -4.53]
        - [0.61, -3.95]
        - [0.62, -3.37]
        - [0.63, -2.79]
        - [0.64, -2.21]
        - [0.65, -1.64]
        - [0.66, -1.07]
        - [0.67, -0.5]
        - [0.68, 0.07]
        - [0.69, 0.63]
        - [0.7, 1.19]
        - [0.71, 1.74]
        - [0.72, 2.28]
        - [0.73, 2.82]
        - [0.74, 3.34]
        - [0.75, 3.85]
        - [0.76, 4.35]
        - [0.77, 4.82]
        - [0.78, 5.28]
        - [0.79, 5.71]
        - [0.8, 6.1]
        - [0.81, 6.46]
        - [0.82, 6.76]
        - [0.83, 7.01]
        - [0.84, 7.2]
        - [0.85, 7.3]
        - [0.86, 7.3]
        - [0.87, 7.19]
        - [0.88, 6.94]
        - [0.89, 6.53]
        - [0.9, 5.93]
        - [0.91, 5.11]
        - [0.92, 4.03]
        - [0.93, 2.68]
        - [0.94, 1.03]
        - [0.95, -0.93]
        - [0.96, -3.2]
        - [0.97, -5.76]
        - [0.98, -8.55]
        - [0.99, -11.5]
        - [1, -14.51]
---

## Findings
- **The orbit is solid.** Four Gaia solutions agree on it, and an independent refit of the epoch astrometry recovers it with no outlier transits.
- **The RVs match a dark companion.** Fitted jointly with the astrometry, the 42 RVS velocities give K = 20.5 +/- 0.8 km/s against 19.8 km/s for a dark companion (K/K_dark = 1.035). That caps the companion at under ~6% of the G-band light.
- **Hidden star pair excluded.** An inner pair of main-sequence stars can make a photocentre orbit of at most ~2.4 mas, against 3.02 mas observed, so I agree with the page here.
- **The mass is 1.23-1.31 Msun, not a firm 1.22.** The 1.22 Msun headline uses Gaia's M1 = 0.83 Msun, which comes from the GSP-Phot inputs the page itself flags as biased. With the RVS temperature at the orbital distance the star has ~0.52 Lsun and ~0.80 Rsun, which suggests ~0.90 Msun and a companion of ~1.28 Msun, close to the page's own SED estimate.
- **The mass does not pick a white dwarf.** 1.23-1.31 Msun is the top of the white-dwarf mass range and the bottom of the measured neutron-star range. An inner white dwarf plus an M dwarf of <~0.4 Msun (<~2% of the light) also fits under the light cap. The page tests only a main-sequence pair, so the "ultra-massive ONe white dwarf" is one option among several.
- **The dwarf-barium case is not supported.** [Ce/Fe] = +0.41 is the only Ce field filled, with no uncertainty, line count or upper-limit flag. Even if the enrichment were real, it would sit awkwardly with an ONe white dwarf. In the usual picture, barium-star donors are AGB stars that leave ~0.5-0.8 Msun white dwarfs, and the super-AGB progenitors of ONe white dwarfs are not expected to make much Ce.
- **Fast rotation is likely but not proof of spin-up.** A ~5 d period shows in the G photometry and the star is chromospherically active. For a G8-K0 dwarf that most simply means an age of a few hundred Myr; wind-accretion spin-up is not required.
- **The UV and LAMOST points are weak.** An active ~5 d rotator is expected to be bright in the far UV, so the 4.8 sigma GALEX FUV detection does not single out a 16,500 K white dwarf (the page lists the chromosphere as an alternative). The two LAMOST velocities differ by 17.6 +/- 7.6 km/s, which is consistent with the orbit but only a 2.3 sigma change.
- **Small wording point.** At ~0.52 Lsun and ~0.80 Rsun the star is a G8-K0 dwarf, cooler and dimmer than the Sun, not "Sun-like".

## Conclusion
The detection holds: a dark companion of 1.23-1.31 Msun on a 413-d, e = 0.38 orbit, confirmed by Gaia's own RVs. The interpretation goes further than the data. The mass fits a massive white dwarf, a low-mass neutron star or an inner white dwarf with a faint M dwarf equally well. The cerium, rotation and FUV points do not single out an ONe white dwarf, and the cerium value has no stated uncertainty. The next periastron (2027-12-26 from the joint fit) matches the page's 2027-12-25.

## Not checked
- LAMOST, GALEX, SkyMapper, PS1, 2MASS, WISE, ROSAT and radio archives: I took the page's values as given.
- Isochrone fits for M1: the PARSEC server was not reachable from my workspace, so M1 rests on an empirical mass-luminosity relation.
- The 3.15 arcsec co-moving neighbour (Delta G = 7.0 mag; at most ~0.2% of the light).
- The Gaia DR4 NssEpochFlags.

## Method
- Epoch data from the Gaia DR4 data server; catalogue rows by Gaia TAP.
- Astrometry: nssvet transits_from_archive and refit_orbit, with no transit beyond 8x the robust scatter of the fit to the DR4 orbit.
- RVs: valid epochs with rv_outlier_probability < 0.5 (all 42). nssvet joint_fit with RV jitter fitted by REML and 4000 Monte Carlo draws (seed 20261211) for K/K_dark.
- Light limit from K/K_dark = B/(B - beta), with M1 drawn uniformly from 0.83-1.00 Msun.
- Inner main-sequence pairs: twin components of 0.10 Msun up to M1, with G-band light from the Eker et al. (2018) relation and Gaia bolometric corrections.
- Photometry: generalised Lomb-Scargle on 0.2-500 d, with the false-alarm level from 40 shuffled light curves.
