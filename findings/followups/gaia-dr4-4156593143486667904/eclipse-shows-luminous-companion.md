---
parent: gaia-dr4-4156593143486667904
id: eclipse-shows-luminous-companion
title: "Companion is luminous, not dark: the deep eclipse occurs with the RV giant in front, and the photocentre orbit is 0.61 of the RV orbit"
kind: refutation
author: Tharindu Jayasinghe (@tjayasinghe)
date: '2026-12-11'
summary: "The 70.47 d SB1 orbit is real (f(M) = 2.63 Msun), but the deep eclipse falls at the RV star's inferior conjunction and removes 28% of the G light, bluer than the giant, and the edge-on photocentre orbit is 0.61 of the RV orbit. The companion is luminous."
evidence:
- label: Data checked
  value: "Gaia DR4 DataLink (DATA_STRUCTURE=DATAMODEL_STANDARD) EPOCH_PARAMETERS_RVS_SINGLE (35 epochs, 34 valid), EPOCH_PHOTOMETRY (82 G / 79 BP / 77 RP transits), EPOCH_ASTROMETRY (79 transits); gaiadr4 gaia_source, nss_two_body_orbit, vari_eclipsing_binary, nss_masses, ap_rvs, ap_xp, ap_class, ap_emission (no row), bh_two_body_orbit (no row); AllWISE and 2MASS via the Gaia archive crossmatch; 15-arcsec Gaia cone; AAVSO VSX (retrieved 2026-12-11 UTC)"
- label: RV orbit refit
  value: "Keplerian MCMC with free jitter on the 34 valid RVS epochs: P = 70.469 +/- 0.025 d, K = 71.26 (+0.75/-0.80) km/s, e = 0.044 +/- 0.016, omega = 43 +/- 17 deg, f(M) = 2.63 +/- 0.09 Msun, a1 sin i = 0.461 AU, rms 3.2 km/s (median error 3.7). Confirms DR4 SB1 (P = 70.4745 +/- 0.0255 d, K = 71.17 +/- 0.84 km/s, significance 84.8)"
- label: Eclipse vs RV phase
  value: "vari_eclipsing_binary primary (Gaussian 1, phase 0.2869, T = 2845.047 in BJD - 2455197.5) lies 0.0134 +/- 0.0046 in phase (about 0.9 d) before the RV star's inferior conjunction, when the RV star is nearest the observer. The 0.03 mag feature (Gaussian 2) lies 0.0003 +/- 0.0062 from its superior conjunction. The giant is in front during the deep eclipse"
- label: Eclipse depth
  value: "No G transit lies within 1 sigma (0.39 d) of the model's primary centre. The three in-eclipse transits sit 1.44-2.08 sigma before it; the deepest (t = 3055.806) is dG = 0.357, dBP = 0.501, dRP = 0.305 mag, which the two-Gaussian model reproduces at 1.44 sigma (1.01 x exp(-1.44^2/2) = 0.36). The 1.01 mag depth is an extrapolation; the observed depth is >= 0.36 mag in G"
- label: Eclipsed light
  value: "At the deepest transit the system loses 28.0% of G, 37.0% of BP and 24.5% of RP flux (photometric errors 0.001-0.005 mag). The removed light has BP-RP = 1.74, the remaining light 2.39 (system 2.19): the hidden source is bluer than the RV giant and supplies at least 28% of the G light"
- label: Photocentre test
  value: "Epoch astrometry (79 transits, median sigma_AL 0.038 mas) at the RV P, e, Tp: chi2 176.2 -> 65.0 for 65 dof (dchi2 = 111.2, errors inflated by 0.022 mas). Photocentre a0 = 0.16 mas at i = 93.1 (89.8-96.3) deg, edge-on as the eclipses require. RV star's orbit at i = 90 deg: 0.461 AU x 0.5697 mas = 0.263 mas. Ratio 0.61 (0.55-0.67; 95% 0.49-0.72). Forcing a0 = 0.263 mas, i = 88 deg (dark companion): dchi2 = +54.7"
- label: Companion light fraction
  value: "For i near 90 deg, a0/a1 = 1 - beta/B with B = M2/(M1+M2), so the companion's G-light fraction is beta = 0.24-0.31 for B = 0.6-0.8, consistent with the eclipse (>= 0.28)"
- label: Spectra
  value: "ap_rvs teff_gspspec_calib = 5548 K (5507-5598), logg 2.62, [M/H] +0.77. ap_xp teff_gspphot = 10516 K, logg 3.13, [M/H] -1.44, A0 = 5.12. ESP-ELS: type F, ew_espels_halpha = +0.089 +/- 0.047 nm, emission probability 0.032; no ap_emission row. No H-alpha emission"
- label: Infrared and catalogues
  value: "AllWISE J183249.85-081709.4: W1 9.067, W2 9.150, W3 7.700 +/- 0.066, W4 5.982 +/- 0.183, cc_flags hhh0 (halo contamination in W1-W3), ph_qual AAAB, at b = +0.33 deg; W3/W4 epoch 10.8 +/- 1.0 d from mid-eclipse. AAVSO VSX lists the star as GDS_J1832498-081709 (VAR, r amplitude 1.02 mag)"
- label: Mass and distance inputs
  value: "nss_masses m2_lower = 4.978 Msun uses m1 = 2.167 Msun (m1_ref IsocLum_A0map, flag M), i.e. all the light assigned to the giant. The data alone require M2 >= f(M) = 2.63 Msun. Parallax 0.5194 mas with tentative_parallax_bias -0.0503 gives 1.76 kpc, not 1.93 kpc"
plot:
  mode: scatter
  x_label: "Orbital phase (0 = RV star at inferior conjunction, P = 70.469 d)"
  y_label: "Gaia G (mag)"
  invert_y: true
  series:
    - label: "Gaia DR4 G epoch photometry (82 transits)"
      color: "#1d4ed8"
      style: points
      points:
        - [-0.4541, 13.4202]
        - [-0.4516, 13.44]
        - [-0.4506, 13.4359]
        - [-0.4142, 13.4296]
        - [-0.4132, 13.4191]
        - [-0.3803, 13.4226]
        - [-0.3734, 13.4167]
        - [-0.3646, 13.4041]
        - [-0.3514, 13.4159]
        - [-0.3489, 13.4157]
        - [-0.3454, 13.4073]
        - [-0.3443, 13.4133]
        - [-0.3418, 13.4138]
        - [-0.3408, 13.4046]
        - [-0.3383, 13.4028]
        - [-0.3347, 13.412]
        - [-0.3312, 13.4033]
        - [-0.3234, 13.4136]
        - [-0.3028, 13.3977]
        - [-0.2992, 13.4131]
        - [-0.2982, 13.4021]
        - [-0.2957, 13.3997]
        - [-0.2946, 13.4028]
        - [-0.2921, 13.4116]
        - [-0.2911, 13.4021]
        - [-0.2886, 13.3969]
        - [-0.2875, 13.404]
        - [-0.1888, 13.4003]
        - [-0.1788, 13.4099]
        - [-0.1777, 13.4146]
        - [-0.1759, 13.4161]
        - [-0.1752, 13.4147]
        - [-0.1748, 13.4134]
        - [-0.1742, 13.4047]
        - [-0.1482, 13.4282]
        - [-0.1472, 13.4283]
        - [-0.0907, 13.4266]
        - [-0.0897, 13.4254]
        - [-0.0434, 13.4466]
        - [-0.0261, 13.5255]
        - [-0.0251, 13.5843]
        - [-0.0226, 13.773]
        - [0.0081, 13.441]
        - [0.0273, 13.4418]
        - [0.0351, 13.4404]
        - [0.082, 13.4309]
        - [0.0865, 13.4262]
        - [0.0875, 13.436]
        - [0.0899, 13.4241]
        - [0.0909, 13.4302]
        - [0.0934, 13.4415]
        - [0.0945, 13.4389]
        - [0.097, 13.4204]
        - [0.098, 13.4262]
        - [0.1016, 13.4341]
        - [0.1427, 13.4171]
        - [0.1438, 13.4208]
        - [0.1542, 13.414]
        - [0.1548, 13.4134]
        - [0.1552, 13.4219]
        - [0.1573, 13.4257]
        - [0.1584, 13.4243]
        - [0.1609, 13.4062]
        - [0.1619, 13.4069]
        - [0.2608, 13.4071]
        - [0.2633, 13.3987]
        - [0.2644, 13.4008]
        - [0.2767, 13.406]
        - [0.2778, 13.4114]
        - [0.2869, 13.4157]
        - [0.3019, 13.4078]
        - [0.3044, 13.4107]
        - [0.3608, 13.4214]
        - [0.3658, 13.417]
        - [0.3668, 13.4508]
        - [0.4167, 13.4424]
        - [0.4176, 13.4377]
        - [0.4186, 13.4326]
        - [0.4337, 13.433]
        - [0.4347, 13.4318]
        - [0.4588, 13.4388]
        - [0.496, 13.4563]
---

## Findings

- **The spectroscopic orbit holds up.** A refit of Gaia's 34 valid epoch radial velocities gives P = 70.469 d, K = 71.3 km/s and f(M) = 2.63 ± 0.09 Msun, matching the DR4 SB1 solution.
- **The deep eclipse hides the companion, not the giant.** It falls within about a day (0.013 ± 0.005 in phase) of the RV star's inferior conjunction, when the RV star, the cool giant seen in the RVS spectrum, is nearest to us and in front. An ε Aur-like disk around the companion would have to block the giant at the opposite conjunction, 35 d later. Only the shallow 0.03 mag feature lies there (offset 0.000 ± 0.006).
- **The 1.01 mag depth is not observed.** No epoch lies within 1σ (0.39 d) of the narrow Gaussian that defines the primary eclipse; the deepest transit is 0.357 mag below normal in G, which the model reproduces at its 1.44σ point. The true depth is at least 0.36 mag and otherwise unknown. The catalogue duration is 0.031 in phase (2.2 d), and a transit 0.6 ± 0.5 d after the RV conjunction (16 cycles earlier) is out of eclipse. The phase plot on the parent page draws an eclipse about 0.2 in phase wide.
- **The hidden light is hotter than the giant.** At the deepest transit the eclipse removes 37% of the BP light but only 24.5% of the RP light. The light removed has BP-RP = 1.74, the light left 2.39.
- **The photocentre confirms a luminous companion.** DR4 publishes only an SB1 solution, but the epoch astrometry shows the 70.47 d motion (Δχ² = 111 with inflated errors) at inclination 93 (90-96)°, as the eclipses require. Its size is 0.61 (95%: 0.49-0.72) of the RV star's orbit, where a dark companion would give 1; forcing the dark-companion size worsens χ² by 55. The implied companion share of the G light, 0.24-0.31 for M2/(M1+M2) = 0.6-0.8, agrees with the eclipse.
- **No sign of an accretion disk.** ESP-ELS finds no H-alpha emission (emission probability 0.03) and the star has no `ap_emission` row, so the eclipsed light is very unlikely to be a disk. The XP spectrum fits a 10,500 K star while the RVS spectrum gives 5,550 K. That is consistent with two stars, but at E(BP-RP) ≈ 2.2 the XP temperature is degenerate with extinction, so it is supporting evidence only.
- **The mid-infrared excess is not established.** AllWISE flags W1-W3 for halo contamination (`cc_flags` hhh0), W4 is a 6σ detection, and the star lies at b = +0.33° in the inner Galactic plane, where W3/W4 backgrounds are bright and structured. The W3/W4 epoch is about 11 d from mid-eclipse, so the colours are not an eclipse artefact.
- **Catalogue and distance.** AAVSO VSX already lists the star as GDS_J1832498-081709, a variable with an r-band amplitude of about 1 mag. The 1.93 kpc distance uses the uncorrected parallax; with the DR4 `tentative_parallax_bias` it is 1.76 kpc. The nearest Gaia source is 11.5 arcsec away (G = 19.8), and none brighter than G = 17.9 lies within 15 arcsec.

## Conclusion

Gaia DR4 4156593143486667904 is a cool giant in a 70.47 d, edge-on orbit that eclipses a hotter, luminous companion supplying roughly a quarter to a third of the G light. The orbit is real, but the companion is not dark, and the eclipse geometry rules out a disk around the companion occulting the giant. The 4.98 Msun minimum mass assumes the giant emits all the light; the data alone give M2 ≥ 2.63 Msun. Spectra near quadrature, and in and out of the 2 d eclipse, should show the companion's own lines and settle what it is.

## Not checked

SIMBAD, WISE/unWISE images, TESS and ZTF light curves (which could measure the full eclipse depth and shape), and X-ray catalogues.

## Method

Keplerian fit to the DR4 RVS epochs (`rv_validity_flag` true, outlier probability < 0.5, times barycentred with `obs_time_bary_corr`) with a free jitter (emcee, 40 walkers, 6000 steps, 2000 discarded); conjunction times where ν + ω = 90° and 270°. Epoch photometry phased on that ephemeris, with the baseline taken as the median outside ±0.06 in phase. Epoch astrometry fitted with a single-star model plus third- and fifth-harmonic scan-angle terms, then with a photocentre orbit at the RV period, eccentricity and periastron time (Thiele-Innes constants linear), drawing 2000 orbits from the RV posterior; the dark-companion test fixes a0 to the RV star's orbit at i = 88° and scans the node. Parallax corrected by the DR4 `tentative_parallax_bias`. Note: Gaia DataLink now rejects `DATA_STRUCTURE=INDIVIDUAL`; use `DATAMODEL_STANDARD`.
