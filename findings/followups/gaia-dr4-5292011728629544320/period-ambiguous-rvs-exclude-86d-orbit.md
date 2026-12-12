---
parent: gaia-dr4-5292011728629544320
id: period-ambiguous-rvs-exclude-86d-orbit
title: "The 86-d period ties with an 843-d alias (M2 = 0.26 Msun), and Gaia's RVS spectra exclude the 24 km/s swing the 86-d orbit needs"
kind: refutation
author: Tharindu Jayasinghe (@tjayasinghe)
date: '2026-12-11'
summary: "DR4 epoch astrometry fits 86 d and 843 d almost equally (2 delta lnL = 4.3). albireo detects the star in 33 RVS spectra, and K at the 86-d orbit is 3.5 (-5 to +13) km/s against 23.7 predicted. No mass-gap companion is supported."
evidence:
- label: Data checked
  value: "Gaia DR4 DataLink (DATA_STRUCTURE=DATAMODEL_STANDARD) EPOCH_ASTROMETRY (81 rows, 68 transits after nssvet parsing), EPOCH_PARAMETERS_RVS_SINGLE (33 rows) and EPOCH_SPECTRUM_RVS (33 transit spectra); gaiadr4 gaia_source (and a 20-arcsec cone), nss_two_body_orbit, nss_two_body_orbit_supp, nss_masses, bh_two_body_orbit, rvs_two_body_orbit, nss_acceleration_astro, all_source_rvs, all_source_flags, spurious_signal, ap_xp; gaiadr3 gaia_source and nss_two_body_orbit (retrieved 2026-12-11 UTC)"
- label: DR4 solution
  value: "Orbital: P = 86.12 +/- 0.13 d, e = 0.23 +/- 0.14, a0 = 0.228 +/- 0.018 mas (significance 12.4), i = 146 +/- 10 deg, gof -0.43, jitter 0, nonzero flags; parallax 0.512 +/- 0.011 mas, tentative_parallax_bias = -0.063 mas. nss_masses (ORBITAL_M1, flag M): M1 = 1.06 (1.01-1.11), M2 = 2.357 (2.034-2.727) Msun. Not in bh_two_body_orbit, nss_two_body_orbit_supp, rvs_two_body_orbit or DR3 NSS. The host is a subgiant (GSP-Phot Teff 5909 K, log g 3.88; FLAME R = 1.98 Rsun, M = 1.15 Msun)"
- label: The period is not unique
  value: "68 transits over 1851 d, median error 0.061 mas. A single-star model needs 0.129 mas of extra jitter; the DR4 orbit needs none (2 delta lnL = 136). A blind periodogram (5-3000 d) gives two equal peaks, 86.0 d (delta chi2 = 58.2) and 835 d (57.5). Keplerian refits give 86.19 d (e 0.28, a0 0.221 mas, M2 = 2.18 Msun for M1 = 1.06) and 843.1 d (e 0.33, a0 0.213 mas, M2 = 0.26 Msun), only 2 delta lnL = 4.3 apart; the next peaks (30, 50 d) are worse by >= 34. This agrees with the existing scorecard follow-up (best 847.1 d)"
- label: DR3
  value: "RUWE 1.10 and astrometric excess noise 0.07 mas (1.7 sigma): DR3 barely saw a wobble. The DR4 transits from DR3's time span need 0.086 mas of single-star jitter, the later ones 0.117 mas"
- label: RVS detects the star
  value: "all_source_rvs gives a valid 60.4 +/- 4.1 km/s from 28 transits. The 33 RVS epoch spectra have median S/N 0.91 per sample. With albireo (BOSZ 6000 K, log g 4.0, [M/H] 0) the mean spectrum shows the star at 56 km/s (delta chi2 = -130; next dip -51), best fitted with v sin i = 0, so its lines are not smeared. The published epoch RVs are all flagged invalid and range from -852 to +980 km/s, which explains the catalogue's rv_amplitude_robust of 583 km/s"
- label: K at the 86-d orbit
  value: "Per-transit albireo chi2 curves summed at gamma + K x the refitted 86.19-d orbit shape give K = 3.5 km/s (-1 to +8 at delta chi2 <= 1, -5 to +13 at <= 4). A dark companion on this orbit predicts |K| = 23.7 km/s, worse by delta chi2 = 13.2 (+K) and 27.9 (-K); had the orbit been real, these spectra would have preferred it over K = 0 by delta chi2 ~19. K well below K_dark means the photocentre would move more than the star, which no real orbit of this star can do"
- label: K at the 843-d orbit and blind search
  value: "At the 843-d alias the predicted |K| is only 2.1 km/s, consistent with the data (K = 2.5 km/s) but beyond their reach. A blind search over circular orbits of 5-1500 d finds no RV signal (best delta chi2 = 5.8 at 44 d over 600 periods)"
- label: Parallax note
  value: "The page's m2 = 2.36 Msun is nss_masses' bias-corrected value (catalogue f(M) = 1.11 Msun); with the raw parallax f(M) would be 1.58 Msun and M2 = 2.93 Msun"
- label: What remains
  value: "Either the 86-d astrometric solution is spurious, or the star's orbit is the ~843-d one with a ~0.26 Msun companion, an ordinary M dwarf. Neither supports a mass-gap or heavy neutron-star companion"
plot:
  mode: scatter
  x_label: "RV semi-amplitude K at the astrometric orbit (km/s)"
  y_label: "Delta chi2 from 33 Gaia RVS epoch spectra (gamma refitted)"
  y_ref: 4
  series:
    - label: "86.2-d orbit (catalogue period)"
      color: "#dc2626"
      style: line
      points:
        - [-60, 69.5]
        - [-55, 62.4]
        - [-50, 55.6]
        - [-45, 49.5]
        - [-40, 44.9]
        - [-35, 41.7]
        - [-30, 38.7]
        - [-25, 30.3]
        - [-20, 22.2]
        - [-15, 15.9]
        - [-10, 9.9]
        - [-5, 3.9]
        - [0, 0.5]
        - [5, 0.1]
        - [10, 2.0]
        - [15, 5.3]
        - [20, 9.5]
        - [25, 14.7]
        - [30, 21.0]
        - [35, 27.5]
        - [40, 29.2]
        - [45, 30.3]
        - [50, 32.4]
        - [55, 33.1]
        - [60, 32.3]
    - label: "843-d alias"
      color: "#1d4ed8"
      style: line
      points:
        - [-60, 61.7]
        - [-55, 56.2]
        - [-50, 51.7]
        - [-45, 48.3]
        - [-40, 44.9]
        - [-35, 38.4]
        - [-30, 33.5]
        - [-25, 30.5]
        - [-20, 26.5]
        - [-15, 17.9]
        - [-10, 9.6]
        - [-5, 3.5]
        - [0, 0.4]
        - [5, 0.2]
        - [10, 1.6]
        - [15, 2.9]
        - [20, 3.2]
        - [25, 4.2]
        - [30, 6.7]
        - [35, 10.6]
        - [40, 15.3]
        - [45, 19.8]
        - [50, 23.5]
        - [55, 26.9]
        - [60, 30.9]
    - label: "Predicted K for a dark companion (both signs)"
      color: "#111827"
      style: points
      points:
        - [23.7, 13.2]
        - [-23.7, 27.9]
        - [2.1, 0.0]
        - [-2.1, 1.4]
---

## Findings
- **The 86-d period is not unique.** The DR4 epoch astrometry fits an 843-d orbit almost as well (2 delta lnL = 4.3), and at that period the companion is a ~0.26 Msun star rather than a 2.36 Msun compact object.
- **Gaia's RVS spectra exclude the 86-d dark companion.** The star is clearly detected in its mean RVS spectrum at its catalogue velocity, with unsmeared lines. Along the 86-d orbit its velocity amplitude is 3.5 (-5 to +13) km/s, while a 2.36 Msun dark companion needs 23.7 km/s, excluded at delta chi2 = 13-28.
- **The velocity is constant at every period tested.** A blind search finds no periodic RV signal between 5 and 1500 d.
- **The page reports no light or RV tests.** Its epoch-astrometry check (chi2 427.5 to 63.3) shows that an orbit helps, not that the period is unique.

## Conclusion
No mass-gap companion is supported. The 86-d solution that implies 2.36 Msun is contradicted by Gaia's own RVS spectra, and the astrometry allows an 843-d orbit with an ordinary M-dwarf companion instead. A few ground-based RVs spanning a year would confirm the ~2 km/s, 843-d orbit or show the astrometric signal to be spurious.

## Not checked
- The page's archive and literature searches.
- CCD-level astrometry: my fits use one along-scan point per transit.
- The meaning of the nonzero DR4 orbit flags.

## Method
- Epoch data from the Gaia DR4 data server; catalogue rows by Gaia TAP.
- Astrometry: nssvet transits_from_archive, circular_periodogram (5-3000 d, 300 noise simulations), refit_orbit at each periodogram peak and at the catalogue period, and single-star fits before and after 2017-05-28.
- RVS spectra: albireo's Gaia DR4 reader and the scripts/gaia_dr4_rv_quality.py stack, measure and transit_curves steps (BOSZ templates from the albireo cache, v sin i fixed at 4 km/s for the curves). The K profile sums the per-transit chi2 curves at gamma + K times each orbit shape, with gamma refitted at each K; 300 random periastron times and arguments calibrate the improvement over K = 0; the blind search repeats this for circular orbits over 600 log-spaced periods and 8 phases.
