---
parent: gaia-dr4-paper17-mass-gap-bh-pair
id: rvs-spectra-exclude-predicted-orbits
title: "Gaia's own RVS spectra show constant velocities for both stars, excluding the predicted 56 and 84 km/s orbits: no mass-gap companions"
kind: refutation
author: Tharindu Jayasinghe (@tjayasinghe)
date: '2026-12-11'
summary: "albireo detects both stars in their Gaia DR4 RVS epoch spectra, but K at the astrometric orbits is -2 (-14 to +9) and -5 (-10 to 0) km/s, against 56.5 and 84 km/s predicted, so any companion is < 0.3 Msun. The DR4 orbits themselves are weak and likely spurious."
evidence:
- label: Data checked
  value: "For Gaia DR4 65932871892708480 and 5270815309109405696: DataLink (DATA_STRUCTURE=DATAMODEL_STANDARD) EPOCH_ASTROMETRY (58 and 77 transits after nssvet parsing), EPOCH_PARAMETERS_RVS_SINGLE (32 and 50 rows) and EPOCH_SPECTRUM_RVS (32 and 50 transit spectra); gaiadr4 gaia_source (and 20-arcsec cones), nss_two_body_orbit, nss_two_body_orbit_supp, nss_masses, bh_two_body_orbit, rvs_two_body_orbit, nss_acceleration_astro, all_source_rvs, all_source_flags, spurious_signal, ap_xp; gaiadr3 gaia_source and nss_two_body_orbit (retrieved 2026-12-11 UTC)"
- label: DR4 solutions
  value: "65932871892708480: Orbital, P = 74.45 +/- 0.09 d, e = 0.28 +/- 0.27, a0 = 0.830 +/- 0.141 mas, i = 87.8 deg, significance 5.9, gof 1.82, jitter 0.073 mas, parallax 1.909 +/- 0.047 mas (bias -0.064); nss_masses M1 = 0.732, M2 = 2.839 (2.201-4.099) Msun. 5270815309109405696: Orbital, P = 48.33 +/- 0.05 d, e = 0.32 +/- 0.16, a0 = 0.338 +/- 0.031 mas, i = 64.9 deg, significance 11.0, gof 2.43, jitter 0.059 mas, parallax 1.011 +/- 0.018 mas (bias -0.063); nss_masses M1 = 1.047, M2 = 3.164 (2.644-3.797) Msun. Neither is in bh_two_body_orbit, nss_two_body_orbit_supp, rvs_two_body_orbit or DR3 NSS"
- label: RVS detects both stars
  value: "Both have valid catalogue RVs: 19.7 +/- 4.3 km/s (32 transits) and 55.5 +/- 3.3 km/s (50 transits). Their RVS epoch spectra have median S/N 0.51 and 0.69 per sample. In the mean spectrum albireo finds the star at 20 km/s (BOSZ 4750 K, log g 4.5, [M/H] 0) and 54 km/s (BOSZ 5500 K, log g 4.5, [M/H] 0), each at delta chi2 = -197 at v sin i = 4 km/s; the next-deepest dips are -72 and -77"
- label: K for 65932871892708480
  value: "Per-transit albireo chi2 curves summed at gamma + K x the refitted 74.41-d orbit shape: K = -2 km/s (-7 to +4 at delta chi2 <= 1, -14 to +9 at <= 4). A dark companion on this orbit predicts |K| = 56.5 km/s, worse by delta chi2 = 88 (+56.5) and 35 (-56.5). Had that orbit been real, these spectra would have preferred it over K = 0 by delta chi2 ~71"
- label: K for 5270815309109405696
  value: "At the refitted 48.34-d orbit: K = -5 km/s (-8 to -3 at delta chi2 <= 1, -10 to 0 at <= 4); the predicted |K| = 84.4 km/s is worse by delta chi2 = 177 and 120, and these spectra would have preferred it over K = 0 by ~189. At the equally good 90.27-d alias: K = -5 km/s (-9 to 0); the predicted |K| = 32.4 km/s is worse by 77 and 82"
- label: No orbital smearing
  value: "The mean spectrum of 5270815309109405696 is best fitted with v sin i = 0, and 100 km/s, roughly the line smearing an 84 km/s orbit would cause across these transits (rms 53 km/s), is worse by delta chi2 = 41. For 65932871892708480 the best is 20 km/s, and 70 km/s is worse by 21"
- label: Companion-mass limits
  value: "|K| < 14 km/s at 74.41 d (e 0.17, i 87.5 deg, M1 0.73) gives f(M) < 0.020 Msun and M2 < 0.27 Msun. |K| < 10 km/s at 48.34 d (e 0.48, i 67.6 deg, M1 1.05) gives M2 < 0.19 Msun, and |K| < 9 km/s at 90.27 d gives M2 < 0.24 Msun. Companions this light could not produce the catalogued photocentre orbits"
- label: 65932871892708480 astrometry
  value: "The catalogue significance is 5.9 (a0/sigma), not the 13.1 sigma the preprint quotes. DR3 saw no wobble (RUWE 1.03, excess noise 0.03 mas at 0.2 sigma), and the 40 DR4 transits from DR3's time span fit a single star with zero extra jitter, which a real 0.8-mas, 74-d orbit could not do. In a blind periodogram 74.4 d (delta chi2 = 44.7) barely beats ~3000 d (40.7). My refit gives P = 74.41 d, e = 0.17 +/- 0.17, a0 = 0.757 +/- 0.063 mas"
- label: 5270815309109405696 astrometry
  value: "The period is ambiguous: Keplerian refits at 48.34 d and 90.27 d fit the epoch astrometry equally well (2 delta lnL = 0.2) and give M2 = 4.0 and 1.4 Msun for M1 = 1.05; a 1534-d peak is nearly as strong in the periodogram. The catalogue solution has gof 2.43 and 0.059 mas of jitter, and spurious_signal shows a strong scan-angle-dependent signal (astro_scanangle_sig35 = 13.7, ampl35 = 0.27 mas)"
- label: Other page issues
  value: "The 524 and 989 pc distances are 1/parallax with no bias correction; with the DR4 bias they are 507 and 931 pc. The page quotes the nss_masses M2 values without uncertainties; the preprint gives 2.84 (+1.26/-0.64) and 3.16 (+0.63/-0.52) Msun"
plot:
  mode: scatter
  x_label: "RV semi-amplitude K at the astrometric orbit (km/s)"
  y_label: "Delta chi2 from Gaia RVS epoch spectra (gamma refitted)"
  y_ref: 4
  series:
    - label: "65932871892708480, 74.4-d orbit"
      color: "#1d4ed8"
      style: line
      points:
        - [-100, 52.4]
        - [-95, 53.0]
        - [-90, 53.4]
        - [-85, 51.4]
        - [-80, 47.7]
        - [-75, 44.1]
        - [-70, 41.0]
        - [-65, 38.5]
        - [-60, 36.7]
        - [-55, 34.7]
        - [-50, 31.4]
        - [-45, 25.9]
        - [-40, 19.5]
        - [-35, 13.9]
        - [-30, 10.5]
        - [-25, 9.2]
        - [-20, 8.3]
        - [-15, 4.6]
        - [-10, 1.8]
        - [-5, 0.3]
        - [0, 0.1]
        - [5, 1.3]
        - [10, 4.3]
        - [15, 9.5]
        - [20, 17.1]
        - [25, 26.3]
        - [30, 35.6]
        - [35, 44.9]
        - [40, 54.7]
        - [45, 65.3]
        - [50, 75.9]
        - [55, 85.2]
        - [60, 93.2]
        - [65, 100.4]
        - [70, 107.4]
        - [75, 114.2]
        - [80, 120.8]
        - [85, 127.4]
        - [90, 133.7]
        - [95, 139.0]
        - [100, 142.8]
    - label: "5270815309109405696, 48.3-d orbit"
      color: "#dc2626"
      style: line
      points:
        - [-100, 144.5]
        - [-95, 133.6]
        - [-90, 124.9]
        - [-85, 120.3]
        - [-80, 121.1]
        - [-75, 126.7]
        - [-70, 131.5]
        - [-65, 134.5]
        - [-60, 128.4]
        - [-55, 117.4]
        - [-50, 110.0]
        - [-45, 105.0]
        - [-40, 91.3]
        - [-35, 75.5]
        - [-30, 61.4]
        - [-25, 45.3]
        - [-20, 27.7]
        - [-15, 12.7]
        - [-10, 2.9]
        - [-5, 0.0]
        - [0, 4.0]
        - [5, 14.5]
        - [10, 27.7]
        - [15, 37.0]
        - [20, 43.6]
        - [25, 52.5]
        - [30, 63.4]
        - [35, 74.7]
        - [40, 86.3]
        - [45, 95.6]
        - [50, 105.0]
        - [55, 117.6]
        - [60, 133.5]
        - [65, 142.9]
        - [70, 146.4]
        - [75, 153.2]
        - [80, 164.4]
        - [85, 179.1]
        - [90, 194.9]
        - [95, 201.4]
        - [100, 210.7]
    - label: "5270815309109405696, 90.3-d alias"
      color: "#d97706"
      style: line
      points:
        - [-100, 144.1]
        - [-95, 130.4]
        - [-90, 115.7]
        - [-85, 104.0]
        - [-80, 99.7]
        - [-75, 104.3]
        - [-70, 113.5]
        - [-65, 120.3]
        - [-60, 120.0]
        - [-55, 115.6]
        - [-50, 113.3]
        - [-45, 108.2]
        - [-40, 101.1]
        - [-35, 90.1]
        - [-30, 73.9]
        - [-25, 54.9]
        - [-20, 35.3]
        - [-15, 17.6]
        - [-10, 4.8]
        - [-5, 0.0]
        - [0, 3.9]
        - [5, 15.6]
        - [10, 30.9]
        - [15, 40.4]
        - [20, 48.6]
        - [25, 59.3]
        - [30, 71.4]
        - [35, 82.1]
        - [40, 91.6]
        - [45, 101.2]
        - [50, 112.1]
        - [55, 123.2]
        - [60, 131.0]
        - [65, 139.9]
        - [70, 148.5]
        - [75, 157.9]
        - [80, 169.3]
        - [85, 182.3]
        - [90, 196.2]
        - [95, 209.4]
        - [100, 221.0]
    - label: "Predicted K for a dark companion (both signs)"
      color: "#111827"
      style: points
      points:
        - [56.5, 87.7]
        - [-56.5, 35.4]
        - [84.4, 177.1]
        - [-84.4, 120.1]
        - [32.4, 76.9]
        - [-32.4, 82.0]
---

## Findings
- **Both stars are clearly seen in their Gaia RVS spectra.** Unlike fainter dark-companion candidates, these two have valid catalogue RVs, and albireo detects their lines strongly in the mean epoch spectra (delta chi2 = -197 each) at the catalogue velocities.
- **Their velocities do not follow the astrometric orbits.** Fitting the per-transit spectra along each orbit gives K = -2 km/s (74.4-d orbit) and K = -5 km/s (48.3-d orbit and its 90.3-d alias). The 56.5 and 84 km/s swings that 2.84 and 3.16 Msun dark companions would cause are excluded at delta chi2 = 35-177, and the spectra had the power to see them.
- **Any companion on these orbits is below ~0.3 Msun.** That is far too light to move the photocentres by the catalogued 0.83 and 0.34 mas.
- **The astrometric orbits are weak.** 65932871892708480 is a 5.9-sigma solution that DR3 and the early DR4 transits do not show. 5270815309109405696 has a 48-d/90-d period ambiguity, gof 2.4 and a 13-sigma scan-angle-dependent signal in spurious_signal.

## Conclusion
Neither star hosts a mass-gap dark companion. Gaia's own RVS epoch spectra show velocities that stay constant within ~10-15 km/s across the DR4 baseline, ruling out the reflex motion that 2.8-3.2 Msun companions on the catalogued orbits would produce. The DR4 astrometric orbits are most likely spurious. A few ground-based spectra would confirm the constant velocities directly.

## Not checked
- The page's AllWISE, TESS and archive checks.
- CCD-level astrometry: my fits use one along-scan point per transit.
- RV variability on periods unrelated to the astrometric orbits, beyond the absence of line smearing in the mean spectra.

## Method
- Epoch data from the Gaia DR4 data server; catalogue rows by Gaia TAP.
- Astrometry: nssvet transits_from_archive, circular_periodogram (5-3000 d, 300 noise simulations) and refit_orbit at each periodogram peak and at the catalogue period; single-star fits restricted to the DR3 time span (before 2017-05-28).
- RVS spectra: albireo's Gaia DR4 reader and the scripts/gaia_dr4_rv_quality.py stack, measure and transit_curves steps, with BOSZ templates nearest the RVS pipeline's (4750 K and 5500 K, log g 4.5, [M/H] 0) and v sin i fixed at 4 km/s for the curves. The K profile sums the per-transit chi2 curves at gamma + K times the orbit shape, with gamma refitted at each K; 300 random periastron times and arguments calibrate the improvement over K = 0, and the expected improvement for the predicted K comes from the summed constant-velocity curve.
- Mass limits: f(M) = 1.0361e-7 (1 - e^2)^1.5 K^3 P, solved for M2 at the astrometric inclination.
