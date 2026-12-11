---
parent: elg-6-j201328
id: period-alias-and-rvs-favour-ordinary-companion
title: "The 67.4-d orbit has an equally good 227-d alias (M2 ~0.5 Msun), and Gaia's RVS spectra disfavour the 35 km/s dark-companion orbit"
kind: audit
author: Tharindu Jayasinghe (@tjayasinghe)
date: '2026-12-11'
summary: "DR4 epoch astrometry fits a 227-d orbit as well as the 67.4-d one (2 dlnL = 0.7); at 227 d the companion is ~0.5 Msun. Fitting the 49 RVS epoch spectra gives K = 3.5 km/s at 67 d, not the 35 km/s a dark companion needs (2.0-3.6 sigma). The page's RVS check tests nothing."
evidence:
- label: Data checked
  value: "Gaia DR4 DataLink (DATA_STRUCTURE=DATAMODEL_STANDARD) EPOCH_ASTROMETRY (74 transits after nssvet parsing), EPOCH_PARAMETERS_RVS_SINGLE (49 rows), EPOCH_SPECTRUM_RVS (49 transit spectra) and EPOCH_PHOTOMETRY; gaiadr4 gaia_source, nss_two_body_orbit, nss_two_body_orbit_supp (no rows), nss_masses, rvs_two_body_orbit (no rows), spurious_signal, all_source_rvs, all_source_flags, ap_xp; gaiadr3 gaia_source and nss_two_body_orbit (no rows) (retrieved 2026-12-11 UTC)"
- label: DR4 solution
  value: "Orbital: P = 67.447 +/- 0.071 d, e = 0.197 +/- 0.102, a0 = 0.357 +/- 0.021 mas, i = 43.2 +/- 6.7 deg, significance 17.1, parallax 1.0876 +/- 0.0171 mas, tentative_parallax_bias = -0.0577 mas. nss_masses (ORBITAL_M1, flux ratio fixed at 0): M1 = 0.92 Msun, M2 = 1.94 (1.74-2.15) Msun, which matches the bias-corrected parallax (f(M) = 0.89 Msun); the page's f_M = 1.036 Msun uses the raw parallax"
- label: The wobble is real
  value: "74 transits over 1884 d, median error 0.082 mas per transit. A single-star model needs 0.228 mas of extra jitter; an orbit needs none (2 delta lnL = 159). DR3 already showed it: RUWE 1.48, excess noise 0.25 mas at 13 sigma"
- label: Two periods fit equally
  value: "Blind circular periodogram: 226.3 d (delta chi2 = 553.8) and 67.5 d (553.1) tie; next 27.6 d (485) and 59.0 d (480). With the 0.228 mas jitter added the two give 64.0 and 64.8. Full Keplerian refits: 67.42 d (e = 0.16, a0 = 0.361 +/- 0.019 mas, i = 42 deg, chi2 = 73.1 for 74 transits) and 227.1 d (e = 0.17, a0 = 0.343 +/- 0.021 mas, i = 162 deg, chi2 = 73.8), 2 delta lnL = 0.7, both with zero jitter; the other peaks are worse by 2 delta lnL >= 50"
- label: What each period implies
  value: "With the DR4 bias: 67.42 d gives f(M) = 0.91 Msun, M2 = 1.96 Msun for M1 = 0.92 Msun and a predicted K = 34.6 km/s; 227.1 d gives f(M) = 0.071 Msun, M2 = 0.53 Msun (an M dwarf giving ~1% of the light) and K = 4.6 km/s, nearly face-on"
- label: Published RVS values
  value: "All 49 EPOCH_PARAMETERS_RVS_SINGLE rows are invalid (rv_invalid_reason 2048; expected S/N 0.27-0.88 per transit). The catalogue RV, -20.82 +/- 4.73 km/s, comes from one combined spectrum (all_source_rvs rv_single_method_used = 2), so its error is not a velocity scatter and comparing it with K1/sqrt(2N) = 3.74 km/s tests nothing"
- label: RVS epoch spectra
  value: "49 transit spectra (26 in FoV 1, 23 in FoV 2; median S/N 0.68 per sample, 0.26-1.11), measured with albireo against a BOSZ (5500 K, log g 4.5, [M/H] -0.5) template broadened by the DR4 RVS line-spread functions. Mean spectrum: v = -21.7 +/- 4.1 km/s (DR4: -20.8 +/- 4.7). Single-transit velocities are unusable (median formal error 16 km/s, scatter 105 km/s), so each orbit was fitted to the per-transit chi-square curves, with P, e, periastron time and omega fixed from the astrometry and only K and the systemic velocity free"
- label: Orbit fits to the spectra
  value: "67.42-d orbit: K = 3.5 km/s (formal 0.5-7.5), chi2 1.1 below a constant velocity. 227.1-d orbit: K = -8.0 km/s (formal -12.5 to -5.0), 4.6 below. Calibrated on 400 refits with random periastron time and omega at each period: K scatters by 15.9 km/s (robust 11.1) at 67.42 d and 9.7 km/s at 227.1 d"
- label: Test of the predicted K
  value: "Imposing K = +34.6 / -34.6 km/s on the 67.42-d ephemeris makes the fit worse than a constant velocity by 36.5 / 31.0; a real orbit would make it better by about the same (31.0 / 36.5). Against the 18.7 scatter of that statistic over random phases this is 3.6 sigma; from K alone (3.5 against 34.6 +/- 15.9) it is 2.0 sigma. The 227.1-d prediction (|K| = 4.6 km/s) is consistent (0.6 sigma)"
plot:
  mode: scatter
  x_label: "Semi-amplitude K imposed on the orbit (km/s)"
  y_label: "Chi-square of the RVS epoch spectra minus that of a constant velocity"
  y_ref: 0
  series:
    - label: "67.42-d orbit (astrometric P, e, Tp, omega)"
      color: "#dc2626"
      style: line
      points:
        - [-60, 82.63]
        - [-58, 80.83]
        - [-56, 75.66]
        - [-54, 70.54]
        - [-52, 65.89]
        - [-50, 61.75]
        - [-48, 58.31]
        - [-46, 55.49]
        - [-44, 53.05]
        - [-42, 50.31]
        - [-40, 46.17]
        - [-38, 40.57]
        - [-36, 34.83]
        - [-34, 29.41]
        - [-32, 24.8]
        - [-30, 21.14]
        - [-28, 18.43]
        - [-26, 16.57]
        - [-24, 15.43]
        - [-22, 14.75]
        - [-20, 14.28]
        - [-18, 13.68]
        - [-16, 12.82]
        - [-14, 11.59]
        - [-12, 10.13]
        - [-10, 8.52]
        - [-8, 6.71]
        - [-6, 4.82]
        - [-4, 3.01]
        - [-2, 1.39]
        - [0, 0]
        - [2, -0.75]
        - [4, -1.04]
        - [6, -0.8]
        - [8, 0.05]
        - [10, 1.37]
        - [12, 3.15]
        - [14, 5.29]
        - [16, 7.66]
        - [18, 10.13]
        - [20, 12.66]
        - [22, 15.18]
        - [24, 17.9]
        - [26, 20.91]
        - [28, 24.14]
        - [30, 27.65]
        - [32, 31.41]
        - [34, 35.3]
        - [36, 39.24]
        - [38, 43.16]
        - [40, 47.11]
        - [42, 51.12]
        - [44, 55.21]
        - [46, 59.18]
        - [48, 60.54]
        - [50, 61.52]
        - [52, 62.83]
        - [54, 64.58]
        - [56, 66.78]
        - [58, 69.39]
        - [60, 72.4]
    - label: "227.1-d orbit (astrometric P, e, Tp, omega)"
      color: "#1d4ed8"
      style: line
      points:
        - [-60, 99.55]
        - [-58, 94.84]
        - [-56, 89.86]
        - [-54, 84.52]
        - [-52, 78.89]
        - [-50, 72.87]
        - [-48, 66.67]
        - [-46, 60.29]
        - [-44, 53.94]
        - [-42, 47.62]
        - [-40, 41.41]
        - [-38, 35.51]
        - [-36, 29.95]
        - [-34, 24.8]
        - [-32, 20.06]
        - [-30, 15.83]
        - [-28, 11.97]
        - [-26, 8.65]
        - [-24, 5.82]
        - [-22, 3.46]
        - [-20, 1.42]
        - [-18, -0.24]
        - [-16, -1.67]
        - [-14, -2.97]
        - [-12, -3.92]
        - [-10, -4.54]
        - [-8, -4.64]
        - [-6, -4.3]
        - [-4, -3.33]
        - [-2, -1.89]
        - [0, 0]
        - [2, 2.51]
        - [4, 5.28]
        - [6, 8.31]
        - [8, 11.48]
        - [10, 14.62]
        - [12, 17.63]
        - [14, 20.41]
        - [16, 22.98]
        - [18, 25.5]
        - [20, 28.02]
        - [22, 30.56]
        - [24, 33.19]
        - [26, 35.91]
        - [28, 38.74]
        - [30, 41.57]
        - [32, 44.31]
        - [34, 46.67]
        - [36, 48.83]
        - [38, 50.74]
        - [40, 52.63]
        - [42, 54.59]
        - [44, 56.63]
        - [46, 58.71]
        - [48, 60.66]
        - [50, 62.31]
        - [52, 63.54]
        - [54, 64.48]
        - [56, 65.44]
        - [58, 66.69]
        - [60, 68.42]
    - label: "67.42-d prediction for a dark companion (K = +-34.6 km/s)"
      color: "#7f1d1d"
      style: points
      points:
        - [-34.6, 30.95]
        - [34.6, 36.49]
    - label: "227.1-d prediction (K = +-4.6 km/s)"
      color: "#1e3a8a"
      style: points
      points:
        - [-4.6, -3.67]
        - [4.6, 6.18]
---

## Findings
- **The wobble is real, but its period is not fixed.** The epoch astrometry, which the page could not download, fits a 227.1-d orbit as well as the catalogued 67.4-d one (2 delta lnL = 0.7). Both fit to the noise with no extra jitter.
- **At 227 d no compact object is needed.** The mass function drops to 0.071 Msun and the companion to ~0.53 Msun, an M dwarf giving ~1% of the light. The page's exclusions of luminous companions were worked out for 1.94 Msun and do not apply.
- **The page's RVS check does not test the orbit.** Every epoch RV is flagged invalid, and the catalogue value comes from one combined spectrum. Its 4.73 km/s error is not a measure of orbital scatter.
- **The RVS epoch spectra disfavour the 67-d dark companion.** Fitted through each orbit, the 49 transit spectra give K = 3.5 km/s at 67.42 d against the 34.6 km/s a dark 1.96 Msun companion needs. Imposing 34.6 km/s worsens the fit by as much as it would improve it if the orbit were real (3.6 sigma; 2.0 sigma from K alone). The 227-d orbit's small predicted K fits.
- **One inconsistency in the page.** Its f_M = 1.036 Msun uses the raw parallax, while the quoted 1.94 Msun matches DR4's bias-corrected parallax; with the raw parallax M2 would be ~2.13 Msun.

## Conclusion
The compact-object reading is not established. The astrometry cannot choose between a 67-d orbit with a ~1.9 Msun dark companion and a 227-d orbit with an ordinary ~0.5 Msun star, and Gaia's own RVS spectra lean towards the second at about 2-3.6 sigma. Two or three spectra a few weeks apart, with ~2 km/s precision, would settle it: the 67-d orbit predicts K = 35 km/s, the 227-d orbit about 5 km/s.

## Not checked
- CCD-level astrometry: my period comparison uses one along-scan point per transit; DR4's own fit may draw a little more from the CCD data, but nothing published says it prefers 67 d.
- Other templates, rotation, and the 11 transits with deblended CCDs (kept in the fit).
- Noise correlation between neighbouring spectral samples in the chi-square curves; the random-phase calibration absorbs it only as an overall scale.
- The page's X-ray, radio, UV and imaging checks.

## Method
- Epoch data from the Gaia DR4 data server; catalogue rows by Gaia TAP.
- Astrometry: nssvet transits_from_archive, circular_periodogram (5-3000 d, 300 noise simulations) and refit_orbit started at each periodogram peak (6 periastron times x 4 eccentricities, period within +-5%).
- RVS spectra: albireo (gaia_dr4 reader and the scripts/gaia_dr4_rv_quality.py measure and curves steps): BOSZ R = 50,000 template broadened by the DR4 field-of-view LSFs, mean-spectrum fit, re-alignment, then the chi-square of every transit on a 2 km/s velocity grid.
- Orbit fits: summed chi-square of the transits at gamma + K x (orbital shape), on a grid of K (-80 to 80 km/s) and gamma (-60 to 20 km/s). Calibration: 400 refits per period with random periastron time and omega, and for the overall K error 400 random circular ephemerides (0.5-1000 d).
