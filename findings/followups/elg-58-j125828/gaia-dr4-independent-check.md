---
parent: elg-58-j125828
id: gaia-dr4-independent-check
title: "Independent Gaia DR4, MAST TESScut & SDSS DR18 check: 4th-spacecraft 2f confirmation at 2.9 ppm"
kind: follow-up
author: Ricardo Pinho (@rpinho)
date: '2026-12-15'
summary: "Live Gaia DR4 flags ELG-58 VARIABLE at 6.764084 c/d (84 epochs, SDE=11.34), matching 2/P_orb to 2.9 ppm, and sharpens parallax to 7.351±0.077 mas (95.3σ, 136.0 pc). Independent MAST TESScut (+4.31σ 3x3, +3.76σ 1x1) and SDSS DR18 confirm."
reproduce:
  command: python3 findings/followups/elg-58-j125828/code/gaia-dr4-independent-check/verify_elg58_dr4.py --tess
  files:
    - path: findings/followups/elg-58-j125828/code/gaia-dr4-independent-check/verify_elg58_dr4.py
      label: Live ESA Gaia DR4 TAP, SDSS DR18 SkyServer, mass-function, and MAST TESScut FFI verifier
  data_inputs: "Live public ESA Gaia DR4 TAP (gaiadr4.gaia_source, spurious_signal, vari_classifier_result, nss_two_body_orbit, vari_compact_companion), NASA MAST TESScut FFI (S23, S49), and SDSS DR18 SkyServer"
plot:
  mode: timeseries
  x_label: Orbital Phase (fixed P_orb = 0.29567850 d, T0 = 59344.987526 MJD)
  y_label: Detrended TESS Δmag (mmag)
  series:
    - label: TESScut S23+S49 1x1 binned (N=3,620)
      color: "#1d4ed8"
      style: points
      points:
        - [0.0312, 8.16]
        - [0.0938, 2.05]
        - [0.1562, 9.84]
        - [0.2188, 0.94]
        - [0.2812, 6.87]
        - [0.3438, 21.08]
        - [0.4062, 16.22]
        - [0.4688, 17.75]
        - [0.5312, 19.99]
        - [0.5938, 5.05]
        - [0.6562, -4.63]
        - [0.7188, -7.33]
        - [0.7812, -15.07]
        - [0.8438, -20.54]
        - [0.9062, 2.93]
        - [0.9688, -4.16]
    - label: Fixed-phase 1f+2f harmonic fit (1x1)
      color: "#0f172a"
      style: line
      points:
        - [0.0, -0.34]
        - [0.025, 0.71]
        - [0.05, 1.22]
        - [0.075, 1.28]
        - [0.1, 1.02]
        - [0.125, 0.62]
        - [0.15, 0.26]
        - [0.175, 0.13]
        - [0.2, 0.37]
        - [0.225, 1.1]
        - [0.25, 2.36]
        - [0.275, 4.13]
        - [0.3, 6.31]
        - [0.325, 8.76]
        - [0.35, 11.28]
        - [0.375, 13.64]
        - [0.4, 15.61]
        - [0.425, 16.96]
        - [0.45, 17.51]
        - [0.475, 17.14]
        - [0.5, 15.79]
        - [0.525, 13.48]
        - [0.55, 10.32]
        - [0.575, 6.49]
        - [0.6, 2.21]
        - [0.625, -2.24]
        - [0.65, -6.58]
        - [0.675, -10.53]
        - [0.7, -13.83]
        - [0.725, -16.3]
        - [0.75, -17.81]
        - [0.775, -18.32]
        - [0.8, -17.86]
        - [0.825, -16.53]
        - [0.85, -14.51]
        - [0.875, -12.02]
        - [0.9, -9.29]
        - [0.925, -6.56]
        - [0.95, -4.06]
        - [0.975, -1.94]
        - [1.0, -0.34]
    - label: In-phase 2f ellipsoidal term (+3.76σ, a2_cos=+7.73 mmag)
      color: "#dc2626"
      style: line
      points:
        - [0.0, 7.73]
        - [0.05, 6.25]
        - [0.1, 2.39]
        - [0.125, 0.0]
        - [0.15, -2.39]
        - [0.2, -6.25]
        - [0.25, -7.73]
        - [0.3, -6.25]
        - [0.35, -2.39]
        - [0.375, 0.0]
        - [0.4, 2.39]
        - [0.45, 6.25]
        - [0.5, 7.73]
        - [0.55, 6.25]
        - [0.6, 2.39]
        - [0.625, 0.0]
        - [0.65, -2.39]
        - [0.7, -6.25]
        - [0.75, -7.73]
        - [0.8, -6.25]
        - [0.85, -2.39]
        - [0.875, 0.0]
        - [0.9, 2.39]
        - [0.95, 6.25]
        - [1.0, 7.73]
evidence:
  - label: Data checked
    value: "Live ESA Gaia DR4 TAP (gaia_source, spurious_signal, vari_classifier_result, nss_two_body_orbit, vari_compact_companion), NASA MAST TESScut FFI (S23, S49), SDSS DR18 SkyServer, OpenAlex"
  - label: Gaia DR4 2f confirmation
    value: "phot_variable_flag = VARIABLE; G-band periodogram (84 epochs, SDE = 11.34) peaks at 6.764084 c/d vs 2/P_orb = 6.764104 c/d (2.9 ppm match; phot_g_corr_ipd = 0.059, scanangle_ampl24 = 0.0098)"
  - label: Gaia DR4 astrometry
    value: "plx_corr = 7.3513 ± 0.0771 mas (95.3σ; plx_raw = 7.2937, bias = -0.0576), d = 136.03 ± 1.43 pc (vs DR3 139.09 pc), RUWE = 0.980, vis = 31, ipd_frac_multi_peak = 0, 0 neighbors within 15 arcsec"
  - label: Gaia DR4 catalog novelty
    value: "0 hits in nss_two_body_orbit and vari_compact_companion; vari_classifier_result assigns only prob_solarlike = 0.189, prob_ell = 0.00077 (missed by automated pipelines)"
  - label: MAST TESScut FFI (S23+S49)
    value: "In-phase 2f a2_cos = +12.87 ± 2.98 mmag (+4.31σ, 3x3, N=3,558; a2_sin = +0.13σ) and +7.73 ± 2.05 mmag (+3.76σ, 1x1, N=3,620; a2_sin = -0.39σ); background null +0.21σ (S23) / -0.16σ (S49)"
  - label: SDSS DR18 & mass function
    value: "u - g = +1.491 ± 0.096, specObjID = 0; f(M) = 0.3881 M_sun, M2_min = 0.6405 M_sun (for M1 = 0.1823 M_sun; ~0.635 M_sun at 136.0 pc)"
  - label: Verdict
    value: "HOLDS_UP (upgraded from triple-proof to quadruple-proof: DESI + ZTF + TESS + Gaia DR4)"
---

## Findings
- **4th-Spacecraft Independent Confirmation in Gaia DR4:** Querying live ESA Gaia DR4 TAP for `Gaia DR4 3956885891574234240` (`TIC 359122543`) shows it is independently flagged `phot_variable_flag = VARIABLE` in `gaiadr4.gaia_source`. In `gaiadr4.spurious_signal` (`84` G-band epochs), Gaia's own periodogram peaks at **`phot_g_freq = 6.764084 c/d`** (`SDE = 11.34`), matching `2 / P_orb = 6.764104 c/d` from Far El's DESI + ZTF ephemeris to **2.9 ppm** (`2.89 ppm`). Low scan-angle and IPD correlation (`phot_g_corr_ipd = 0.059`, `phot_g_scanangle_ampl24 = 0.0098`) confirms the periodic signal is astrophysical rather than a scanning-law artifact.
- **Missed by Automated Gaia DR4 Binary Pipelines:** ELG-58 has `0` entries in `gaiadr4.nss_two_body_orbit`, `gaiadr4.nss_acceleration_astro`, `gaiadr4.nss_multiplicity`, `gaiadr4.vari_compact_companion`, `gaiadr4.vari_short_timescale`, and `gaiadr4.vari_eclipsing_binary`, while `gaiadr4.vari_classifier_result` assigns only `prob_solarlike = 0.189` and `prob_ell = 0.00077` (no `best_class_name`). This reinforces that the object remained uncataloged as a compact-object binary even in DR4.
- **Sharpened Gaia DR4 Astrometry:** Bias-corrected DR4 parallax improves to `7.3513 ± 0.0771 mas` (`95.31σ`; `plx_raw = 7.2937 mas`, `tentative_parallax_bias = -0.0576 mas`), tightening the distance from DR3's `139.09 ± 2.35 pc` to **`136.03 ± 1.43 pc`** with `RUWE = 0.980`, `visibility_periods_used = 31`, `ipd_frac_multi_peak = 0`, `astrometric_excess_noise = 0.0`, and `0` Gaia DR4 neighbors within `15"`.
- **Independent MAST TESScut FFI Re-Extraction (`S23`, `S49`):** Downloading fresh `11×11` FFI cutouts directly from NASA MAST and fitting the fixed `(P_orb, T_0)` harmonics with zero free phase independently recovers the in-phase `2f` ellipsoidal modulation across both sectors and apertures:
  - `S23`: `a2_cos = +9.63 ± 3.64 mmag (+2.64σ)` in `3×3` (`N = 888`) and `+6.81 ± 2.25 mmag (+3.03σ)` in `1×1` (`N = 902`); background null `+0.21σ`.
  - `S49`: `a2_cos = +19.62 ± 5.20 mmag (+3.77σ)` in `3×3` (`N = 2,670`) and `+12.43 ± 5.07 mmag (+2.45σ)` in `1×1` (`N = 2,718`); background null `-0.16σ`.
  - **Joint S23+S49:** **`+4.31σ`** in `3×3` (`a2_cos = +12.87 ± 2.98 mmag`, `N = 3,558`, `a2_sin = +0.13σ`) and **`+3.76σ`** in `1×1` (`a2_cos = +7.73 ± 2.05 mmag`, `N = 3,620`, `a2_sin = -0.39σ`).
- **SDSS DR18 & Dynamical Mass Floor:** Live SDSS DR18 SkyServer confirms `u - g = +1.491 ± 0.096` and `specObjID = 0`. Recomputing the binary mass function from `P_orb = 0.29567850 d` and `K_1 = 233.12 km/s` yields `f(M) = 0.3881 M_sun` and `M_2,min = 0.6405 M_sun` for `M_1 = 0.1823 M_sun` (`~0.635 M_sun` scaling slightly to the `136.0 pc` DR4 distance). OpenAlex full-text search across all five target identifiers returns `0` prior publications.
- **Credit & Disclosure:** Original discovery and full DESI/ZTF/TESS analysis by Far El (`@pharaouk`) in `elg-58-j125828`. This independent verification was carried out with AI agents under my direction using public live archives. Not peer-reviewed.
