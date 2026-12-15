---
parent: gaia-mond-wide-binaries
id: dr4-200pc-aqual-flame-eccentricity-audit
title: "Independent d < 200 pc Gaia DR4 Pipeline (2,973 Gold vs 6,308 Non-Gold), Conservative AQUAL Rejection & FLAME/Eccentricity Audits"
kind: follow-up
author: Farouk Elghamry (@pharaouk)
date: 2026-12-15
summary: "Independent d < 200 pc Gaia DR4 pipeline (2,973 Gold, 1.9x larger; overlapping Wolk's 200 pc sky) lands on Newton (alpha_grav = +0.020 +/- 0.130), rejecting QUMOND by 5.51-6.65s and AQUAL by 4.15-4.98s across FLAME masses, 6D RVs, and unclipped Hwang+22 tests."
repo: https://github.com/pharaouk/elg-discoveries/tree/main/FollowUp_GaiaDR4_MOND_WideBinaries_200pc
reproduce:
  command: python3 -I findings/followups/gaia-mond-wide-binaries/code/dr4-200pc-aqual-flame-eccentricity-audit/verify_mond_followup.py
  files:
    - path: findings/followups/gaia-mond-wide-binaries/code/dr4-200pc-aqual-flame-eccentricity-audit/verify_mond_followup.py
      label: 100% offline pure-numpy (stdlib + numpy only) cut ladder, unbiased Silverman-KDE Banik+2024 alpha_grav likelihood (QUMOND & AQUAL), FLAME mass, and p(a)^(-1.56) Hwang+2022 eccentricity-shift verifier
    - path: findings/followups/gaia-mond-wide-binaries/code/dr4-200pc-aqual-flame-eccentricity-audit/dr4_200pc_9305_pairs.csv
      label: Frozen Gaia DR4 d < 200 pc catalog (9,305 isolated DR3-envelope pairs = 2,973 Gold + 6,308 excised triple/non-gold pairs) with empirical & ESA ap_xp.mass_flame kinematics, gamma_vr angles, and DR4 NSS/JerkColour/RV/SB2 flags
    - path: findings/followups/gaia-mond-wide-binaries/code/dr4-200pc-aqual-flame-eccentricity-audit/results.json
      label: Machine-readable verification ledger reproducing every statistic in this follow-up
  data_inputs: "ESA Gaia DR4 public archive (875,153 stars within d < 200 pc, plx/err >= 25, G = 4-16.5, BP-RP = 0.45-3.20; cross-matched against gaiadr4.ap_xp, vari_rad_vel_statistics, nss_two_body_orbit, nss_acceleration_astro, nss_multiple_orbits, nss_non_linear_spectro, and rv_constrained_multiple_systems)"
plot:
  mode: scatter
  x_label: Projected Separation s (kAU, log scale)
  y_label: Median v_tilde / v_tilde(Newton)
  x_log: true
  x_min: 1.2
  x_max: 25.0
  y_min: 0.78
  y_max: 1.32
  y_ref: 1.0
  series:
    - label: DR4 Gold (N=2,973, vt<1.5)
      color: "#1d4ed8"
      style: line+points
      points:
        - [1.589, 1.0087, 0.0333]
        - [2.838, 1.012, 0.0367]
        - [4.731, 1.0917, 0.0488]
        - [7.12, 0.9643, 0.0646]
        - [10.229, 0.9463, 0.0781]
        - [14.337, 0.8827, 0.0745]
        - [20.012, 1.0608, 0.076]
    - label: Excised Triple/Non-Gold (N=6,308)
      color: "#d97706"
      style: points
      points:
        - [1.433, 0.9881, 0.0236]
        - [2.602, 1.021, 0.0172]
        - [4.292, 1.0233, 0.0397]
        - [6.547, 1.0317, 0.0412]
        - [9.32, 1.1462, 0.0457]
        - [12.887, 1.2428, 0.0547]
        - [18.826, 1.1344, 0.1065]
images:
  figure: findings/followups/gaia-mond-wide-binaries/assets/dr4-200pc-aqual-flame-eccentricity-audit/figure.webp
  figure_caption: "3-panel d < 200 pc Gaia DR4 verification: (A) separation profile for 2,973 Gold binaries vs 6,308 excised triple/non-gold pairs against QUMOND/AQUAL EFE curves; (B) cut-by-cut collapse of the apparent MOND boost; (C) unbiased Silverman-KDE Banik+2024 alpha_grav stress tests."
evidence:
  - label: Independent d < 200 pc pipeline
    value: "875,153 DR4 stars -> 28,874 pairs -> 2,973 Gold (N=273 a<a0, N=131 a<0.4 a0; 3,522 without erv<2) vs 6,308 excised triple/non-gold pairs"
  - label: QUMOND (1.193x EFE)
    value: "alpha_grav = +0.020 +/- 0.130 (-5.51s at a<a0, dLogL=+15.19; -6.65s at a<2 a0, dLogL=+22.02)"
  - label: Conservative AQUAL (1.140x)
    value: "alpha_grav = +0.020 +/- 0.190 (-4.15s at a<a0, dLogL=+8.61; -4.98s at a<2 a0, dLogL=+12.34)"
  - label: FLAME, No-erv<2 & 6D RV
    value: "ESA FLAME: -5.55s Q / -4.16s A; No erv<2 (N=341): -5.96s Q / -4.42s A; 6D Both-RV (N=202): -4.47s Q / -3.26s A"
  - label: Eccentricity & chance control
    value: "Unclipped p(a)^(-1.56) Hwang+22 0.8->1.3: QUMOND -4.55s (direct +4.44s, dLogL=+9.85), AQUAL -3.24s (direct +3.09s, dLogL=+4.76); obs gamma_vr=39.1->49.1 deg; shifted-sky = 0.19%"
  - label: Excised triple/non-gold pairs
    value: "6,308 removed pairs alone yield M/N = 1.1741 +/- 0.0664, alpha_grav = +0.66 (Q) / +0.91 (A) (+4.88s above Newton)"
---

## Findings
- **Independent All-Sky `d < 200 pc` Pipeline (`1.9x` Larger Gold Sample, Overlapping Wolk's Footprint Inside `200 pc`):** Starting from an independent all-sky query of `875,153` nearby `Gaia DR4` stars (`parallax >= 5.0 mas`, `plx/err >= 25`, `G = 4.0–16.5`, `BP - RP = 0.45–3.20`) and a 2D sky-projected pair search with exact 3D ICRS perspective cancellation and full `2x2` `pmra_pmdec_corr` velocity covariance (`28,874` pairs; `9,305` isolated DR3-envelope pairs), applying `Gaia DR4` inner-triple and astrometric/spectroscopic quality cuts (`nss_two_body_orbit`, `JerkColour` `nss_acceleration_astro`, `nss_multiple_orbits`, `nss_non_linear_spectro`, `rv_constrained_multiple_systems`, `RUWE < 1.06`, tight main-sequence ridge `[-0.20, +0.35]`, `rv_renormalised_gof < 3`, `rv_assumed_sb2 = 0`, `std_dev_over_rms_err_rv < 3`, `|dRV| <= 2.5 km/s`, and `rv_error < 2.0 km/s`) yields **`2,973` Gold binaries** (`N = 273` at `a_N < a_0`, `N = 131` at `a_N < 0.4 a_0`) — independently replicating Joshua Wolk's Dec 2 Gaia DR4 Newtonian/GR result (`N = 1,554`).
- **Cut-by-Cut Collapse & Transparent Attribution:** The deep-MOND (`a_N < 0.4 a_0`) to Newtonian (`a_N >= 3 a_0`) median `v_tilde` ratio collapses from **`1.1222 +/- 0.0515` (`+2.37s`)** in the DR3-like baseline (`N = 9,305`) down to **`0.9990 +/- 0.0677` (`-0.01s`)** in DR4 Gold (`N = 2,973`), while the **`6,308` excised triple/non-gold pairs alone** produce **`1.1741 +/- 0.0664`** (`+2.62s` above Newton; binary-by-binary `alpha_grav = +0.660` QUMOND / `+0.910` AQUAL, **`+4.88s`** above Newton, high-velocity tail `f(v_tilde > 1.0) = 10.4%` vs `4.4%` in Gold). Importantly, dissecting Stage 3 (`5,147`) to Stage 4 (`2,997`) shows that removing the `rv_error < 2.0 km/s` precision filter yields `N = 3,522` Gold pairs (`N = 341` at `a_N < a_0`) and actually **strengthens** the Newtonian verdict (`-5.96s` vs QUMOND, `dLogL = +17.71`; `-4.42s` vs AQUAL, `dLogL = +9.73`), confirming that the collapse is NOT an artifact of the RV-error cut.
- **Unbiased Silverman-KDE Binary-by-Binary `a_i`-Dependent Likelihood Lands Dead-Center on Newton (`alpha_grav = +0.020`):** Using an unreflected Silverman bandwidth (`1.06 * std(v_cal) * N^(-0.2)`, eliminating reflected-KDE oversmoothing bias) calibrated on `a_N >= 5 a_0`, DR4 Gold yields **`alpha_grav = +0.020 +/- 0.130`** (`+0.11s` vs Newton, **`-5.51s` vs QUMOND `1.193x`**, `dLogL = +15.19`) across `a_N < a_0` (`N = 273`), tightening to **`alpha_grav = +0.040 +/- 0.110`** (**`-6.65s`**, `dLogL = +22.02`) across `a_N < 2 a_0` (`N = 433`). Against the conservative **AQUAL (`1.140x` asymptotic EFE boost)** model, DR4 Gold yields **`alpha_grav = +0.020 +/- 0.190`**, rejecting AQUAL at **`-4.15s`** (`dLogL = +8.61` at `a_N < a_0`) and **`-4.98s`** (`dLogL = +12.34` at `a_N < 2 a_0`).
- **Four Systematics & Loophole Stress Tests:**
  1. **Independent ESA `ap_xp.mass_flame` Stellar Masses (`N = 2,948` both-FLAME Gold):** Replacing empirical `M(M_G0)` with ESA's independent evolutionary masses gives `alpha_grav = +0.020 +/- 0.155` (**`-5.55s` vs QUMOND**, `dLogL = +15.42`; **`-4.16s` vs AQUAL**, `dLogL = +8.63`).
  2. **No Anti-Flyby Cut (`v_tilde < 2.2`, `N = 280`), 6D Both-RV (`N = 202`), & `sep >= 4"`:** Dropping the `v_tilde < 1.5` cap still yields `alpha_grav = +0.120 +/- 0.095` (**`-5.51s` vs QUMOND**); `6D` both-RV pairs give **`-4.47s` QUMOND / `-3.26s` AQUAL**; and `sep >= 4.0"` gives **`-5.89s` vs QUMOND**.
  3. **Empirical Shifted-Sky Null Control (`+/-1.5 deg` RA):** Averages `1.0` chance pair per sky vs `519` real Gold binaries at `s >= 5,000 AU` (**`0.19%` contamination**).
  4. **Unclipped `p(a) ~ a^(-1.56)` `Hwang+2022` Eccentricity-Evolution Stress Test (`alpha_e: 0.8 -> 1.3`):** Weighting 120,000 3D Keplerian orbits by the exact fixed-`s` separation Jacobian `s_proj^0.56` (`med(0.8) = 0.5401 -> med(1.3) = 0.5170`) and applying the smooth bulk importance-reweighting ratio `p_1.3 / p_0.8` directly to the empirical Newtonian calibration (preserving the exact `sqrt(2)` escape boundary without artificial clipping) shifts `alpha_grav` by only `+0.13` to `+0.19`, still rejecting **QUMOND** at **`-4.55s` (`+4.44s` direct Newton-vs-QUMOND, `dLogL = +9.85`, `alpha_grav = +0.150 +/- 0.160`, `+0.99s` vs Newton)** and **conservative AQUAL** at **`-3.24s` (`+3.09s` direct Newton-vs-AQUAL, `dLogL = +4.76`, `alpha_grav = +0.210 +/- 0.220`)** (a pure parametric `alpha_e = 1.3` template similarly gives `dLogL = +11.50` QUMOND / `+4.33` AQUAL). Moreover, our own Gold sample's observed velocity-separation angle `gamma_vr` shows **no radial super-thermal steepening** (`median gamma_vr = 39.1 deg` at `a_N >= 5 a_0` vs `49.1 deg` at `a_N < a_0`).
