---
parent: gaia-dr4-428578779134815744
id: igaps-34star-locus-and-dr3-calibration
title: "34-star IGAPS U_RGO-g locus excludes 1.4-1.5 Msun F+F pairs (3.5-10 sigma); 77-star field & DR3 calibration locks d = 4.47-4.89 kpc"
kind: follow-up
author: Nikhil Vinay Sharma (@nnnvs)
date: '2026-12-12'
summary: "Answers @tjayasinghe's U-g item: against 34 same-field IGAPS red stars (+2.714 +/- 0.118), U_RGO-g = +2.810 +/- 0.022 excludes 1.4-1.5 Msun F+F pairs (3.5-10 sigma; 1.2-1.3 ZAMS open at 1.7-2.5 sigma). 77-star field & orbit-debiased DR3 lock d = 4.47-4.89 kpc."
repo: https://doi.org/10.5281/zenodo.25101913
evidence:
- label: Data checked
  value: "IGAPS DR1 (VizieR V/165/igapsdr1, 6' cone, N = 181 clean bright stars, N = 34 local red stars in same UVEX field 0176o_nov2011); Gaia DR4 gaia_source, nss_two_body_orbit, nss_masses, EPOCH_ASTROMETRY (109 transits), EPOCH_PARAMETERS_RVS_SINGLE (55 epochs), ap_xp; Gaia DR3 gaia_source (target + 77 local single field giants); 2MASS Ks and APOGEE DR17 (SNR = 277.8); Zenodo v2 DOI 10.5281/zenodo.25109133 (Concept DOI 10.5281/zenodo.25101913)"
- label: Same-field IGAPS locus
  value: "Target Epoch 1: U_RGO = 18.37 +/- 0.02, g = 15.56 +/- 0.01 (U_RGO - g = +2.810 +/- 0.022, g - r = +1.790, r - i = +1.050); Epoch 2: U_RGO - g = +2.820. 34-star local red-star locus (g - r in (1.3, 2.3), r - i in (0.7, 1.4); cancels FieldGradeU = C zero point and local R_V) predicts +2.714 +/- 0.118 (1-sigma MAD); target sits +0.096 mag (+0.81 sigma) redder with zero blue excess"
- label: Twin F+F / A+A IGAPS test
  value: "At d = 4.73 kpc, E(B-V) = 0.734 (sigma_tot = 0.128 mag combining 0.118 locus MAD and 0.05 reddening/Teff): 1.5+1.5 F0V+F0V excluded at 6.0 sigma (ZAMS, pred +2.035) to >10 sigma (coeval 1.5 Gyr, beta_U = 103.4%); 1.4+1.4 F3V+F3V excluded at 3.5 sigma (ZAMS, +2.355) to 6.0 sigma (coeval, +2.035); 1.3+1.3 F5V+F5V at 2.5 sigma (ZAMS, +2.494) to 3.3 sigma (coeval, +2.391); 1.94+1.94 A5V+A5V excluded at >10 sigma (beta_U = 138.9%). Faint 1.2-1.3 Msun ZAMS F+F stays open at 1.7-2.5 sigma (pred +2.589 / +2.494) but gives only K/K_dark = 1.02-1.03"
- label: DR4 bias & BH1/BH2/BH3 controls
  value: "Gaia DR4 tentative_parallax_bias verified empirically on Gaia BH3 (-0.04624 mas shifts K/K_dark from 0.980 to 1.007, matching nss_masses fluxratio = +0.010), BH1 (2.058 -> 2.112 vs 2.10 mas), and BH2 (0.787 -> 0.847 vs 0.86 mas); DPAC nss_masses already applies tentative_parallax_bias (reproducing fluxratio within <= 0.010 across 4 AstroSpectroSB1 systems)"
- label: 77-star field & DR3 calibration
  value: "DR4 NSS + tentative_parallax_bias (-0.05992 mas) = 0.2235 mas (4.474 kpc; ML/nssvet refit 0.2112-0.2121 mas, 4.71-4.73 kpc). 77 local single field giants show a +0.014 mas DR4-vs-(DR3+L21) residual offset (pulling NSS+bias to 0.2095 mas, 4.773 kpc, K/K_dark = 1.104). Orbit-debiased Gaia DR3 gives 0.1813 + 0.0210 (L21 Z5) + 0.0021 (49-transit DR3-window orbit shift) = 0.2044 mas (4.892 kpc, K/K_dark = 1.077, l = +0.042). Across 0.2044-0.2235 mas, K/K_dark = 1.07-1.19 (nss_masses fluxratio = +0.095 [-0.029, +0.231]; dark allowed at ~1-1.5 sigma)"
- label: APOGEE + 2MASS Ks giant mass
  value: "Recomputing R1 from dust-insensitive 2MASS Ks = 9.449 (A_Ks = 0.257, BC_K = 2.29) + APOGEE DR17 (Teff = 4206.1 +/- 5.5 K, log g = 1.635 +/- 0.022) at 4.47-4.89 kpc yields R1 = 37.8-41.2 Rsun and M_spec = 1.94-2.67 Msun (optical/bolometric floor 1.94 at 4.47 kpc; Ks gives 2.25 / 2.51 / 2.67 Msun at 4.47 / 4.73 / 4.89 kpc; 1.87-3.22 allowing +/-0.08 dex log g). Conservative floor M1 = 1.5 Msun retained from [C/N] = -0.338"
- label: ML period profile & R3 scorecard
  value: "Joint ML fit of 109 transits + 55 RVs (+ 3 APOGEE visits) yields P = 2697.8 d (2689.6 d +APOGEE), f_dyn = 1.336-1.340 Msun; 2 delta lnL <= 4 spans P = 2320-3450 d (2320-3400 d +APOGEE; P = 2200 d disfavored at 2 delta lnL = 8.08-8.13, 2.9 sigma). M2 = 2.6-4.0 Msun across calibrated M_spec = 1.94-2.67 Msun (2.4-3.7 Msun 68% for M1 = 1.5-2.0 Msun). @rpinho PR #524 R1 SURVIVES / R3 UNDECIDED (0.43) reflects astrometry-only visit bootstrap on P > 1700 d"
- label: Preprint & archive
  value: "Zenodo v2 DOI 10.5281/zenodo.25109133 (Concept DOI 10.5281/zenodo.25101913) with full cached tables and verification scripts"
plot:
  mode: scatter
  title: "Same-field IGAPS U_RGO - g locus (N = 34 red stars, 6' cone) vs twin F+F models"
  x_label: "IGAPS optical color g - r (mag)"
  y_label: "IGAPS near-UV color U_RGO - g (mag)"
  x_min: 1.26
  x_max: 1.86
  y_min: 1.50
  y_max: 2.98
  legend_pos: top-left
  annotations:
    - x: 1.775
      y: 2.89
      text: "Gaia DR4 428578779134815744 (+2.810, +0.81 sigma red)"
      align: right
      color: "#dc2626"
    - x: 1.765
      y: 1.97
      text: "1.5+1.5 ZAMS & 1.4+1.4 coeval: +2.035 (6.0 sigma)"
      align: right
      color: "#d97706"
    - x: 1.765
      y: 1.58
      text: "1.5+1.5 coeval (beta_U=103%) & A5V+A5V (139%) off-scale (>10 sigma)"
      align: right
      color: "#64748b"
  series:
    - label: "33 same-field IGAPS red stars (6' cone, UVEX field 0176o_nov2011)"
      color: "#94a3b8"
      style: points
      points:
        - [1.300, 1.690]
        - [1.310, 1.690]
        - [1.350, 1.730]
        - [1.400, 1.800]
        - [1.400, 1.920]
        - [1.400, 1.970]
        - [1.400, 2.090]
        - [1.420, 1.860]
        - [1.420, 2.010]
        - [1.430, 1.900]
        - [1.440, 2.010]
        - [1.450, 1.710]
        - [1.460, 1.780]
        - [1.460, 2.040]
        - [1.460, 2.080]
        - [1.460, 2.190]
        - [1.470, 1.900]
        - [1.470, 1.900]
        - [1.480, 2.110]
        - [1.500, 2.350]
        - [1.510, 2.030]
        - [1.550, 1.970]
        - [1.550, 2.290]
        - [1.560, 2.410]
        - [1.570, 2.150]
        - [1.570, 2.220]
        - [1.580, 2.290]
        - [1.580, 2.310]
        - [1.590, 2.470]
        - [1.650, 2.200]
        - [1.650, 2.390]
        - [1.680, 2.350]
        - [1.720, 2.560]
    - label: "Empirical 34-star single-giant locus (+2.714 +/- 0.118 at target)"
      color: "#334155"
      style: line
      points:
        - [1.300, 1.675]
        - [1.450, 1.987]
        - [1.600, 2.300]
        - [1.720, 2.550]
        - [1.790, 2.714]
    - label: "Gaia DR4 428578779134815744 (obs: +2.810 +/- 0.022)"
      color: "#dc2626"
      style: points
      points:
        - [1.790, 2.810, 0.022]
    - label: "ZAMS F+F at g-r=1.79 (1.2 / 1.3 / 1.4 / 1.5 Msun twins)"
      color: "#2563eb"
      style: points
      points:
        - [1.790, 2.589]
        - [1.790, 2.494]
        - [1.790, 2.355]
        - [1.790, 2.035]
    - label: "Coeval 1.5 Gyr F+F at g-r=1.79 (1.2 / 1.3 / 1.4 Msun; 1.5+1.5 < 1.51)"
      color: "#d97706"
      style: points
      points:
        - [1.790, 2.553]
        - [1.790, 2.391]
        - [1.790, 2.035]
---

## Findings
- **Direct test of `@tjayasinghe`'s untested `U - g` item (PR #505):** Querying IGAPS DR1 (`V/165/igapsdr1`) within a 6' cone recovers 181 clean bright stars (`g < 18.0`, `e_U < 0.08`, `e_g < 0.05`), of which 34 form a tight local red-star locus (`g - r` in `(1.3, 2.3)`, `r - i` in `(0.7, 1.4)`) in the exact same UVEX field (`0176o_nov2011`), cancelling any `FieldGradeU = C` zero-point offset and local `R_V` variation. At the target's optical colors (`g - r = 1.790`, `r - i = 1.050`), the locus predicts `U_RGO - g = +2.714 +/- 0.118 mag` (1-sigma MAD). Observed `Gaia DR4 428578779134815744` (`+2.810 +/- 0.022` in Epoch 1; `+2.820` in Epoch 2) sits `+0.096 mag` (`+0.81 sigma`) *redder* than the locus with zero blue excess.
- **`1.4-1.5 Msun` twin `F+F` pairs are excluded by IGAPS, while `1.2-1.3 Msun` ZAMS stays open:** Forward-modeling twin inner binaries at `d = 4.73 kpc`, `E(B-V) = 0.734` (bandwidth-dependent extinction included; `sigma_tot = sqrt(0.118^2 + 0.05^2) = 0.128 mag`):
  - `1.5 + 1.5 Msun` F0V+F0V (`M2 = 3.00`): excluded at **6.0 sigma** (ZAMS, `beta_U = 51.8%`, pred `+2.035`) to **>10 sigma** (coeval 1.5 Gyr, `beta_U = 103.4%`, exceeding the entire observed `U_RGO` flux).
  - `1.4 + 1.4 Msun` F3V+F3V (`M2 = 2.80`): excluded at **3.5 sigma** (ZAMS, `beta_U = 32.7%`, pred `+2.355`) to **6.0 sigma** (coeval 1.5 Gyr, `beta_U = 51.8%`, pred `+2.035`).
  - `1.3 + 1.3 Msun` F5V+F5V (`M2 = 2.60`): **2.5 sigma** (ZAMS, pred `+2.494`) to **3.3 sigma** excluded (coeval 1.5 Gyr, pred `+2.391`).
  - `1.94 + 1.94 Msun` A5V+A5V (`M2 = 3.88`): excluded at **>10 sigma** (`beta_U = 138.9%`).
  - `1.2 + 1.2 Msun` F7V+F7V (`M2 = 2.40`): **1.7 sigma** (ZAMS, pred `+2.589`) to **2.0 sigma** (coeval 1.5 Gyr, pred `+2.553`), remaining open alongside ZAMS `1.3 + 1.3 Msun`, though producing only `K/K_dark = 1.02-1.03` and requiring the disfavored low-`P` / low-`M1` corner.
- **DR4 `tentative_parallax_bias` confirmed on BH1/BH2/BH3, plus local 77-star & DR3 calibration:** `@tjayasinghe` is right that Gaia DR4's `tentative_parallax_bias` (`-0.05992 mas` here) is real—verified on Gaia BH3 (`-0.04624 mas` brings `K/K_dark` from `0.980` to `1.007`, matching `nss_masses.fluxratio = +0.010`), BH1 (`2.058 -> 2.112 mas`), and BH2 (`0.787 -> 0.847 mas`). Across 77 local single field giants in this patch, `DR4_corr - (DR3 + L21) = +0.014 mas`, pulling NSS+bias from `0.2235 mas` (`4.474 kpc`, `K/K_dark = 1.178`) to `0.2095 mas` (`4.773 kpc`, `K/K_dark = 1.104`). Independently, orbit-debiased Gaia DR3 gives `0.1813 + 0.0210 (L21 Z5) + 0.0021 (49-transit DR3-window orbit shift) = 0.2044 mas` (`4.892 kpc`, `K/K_dark = 1.077`, `l = +0.042`). Across `4.47-4.89 kpc`, `K/K_dark = 1.07-1.19` (`nss_masses.fluxratio = +0.095 [-0.029, +0.231]`; dark allowed at ~1-1.5 sigma).
- **Revised APOGEE + 2MASS `Ks` primary mass and joint ML period profile:** At `4.47-4.89 kpc`, dust-insensitive 2MASS `Ks = 9.449` (`A_Ks = 0.257`, `BC_K = 2.29`) with APOGEE DR17 (`Teff = 4206.1 +/- 5.5 K`, `log g = 1.635 +/- 0.022`) yields `R1 = 37.8-41.2 Rsun` and `M_spec = 1.94-2.67 Msun` (`2.25 / 2.51 / 2.67 Msun` from `Ks` at `4.47 / 4.73 / 4.89 kpc`, optical/bolometric floor `1.94 Msun`; retaining `1.5 Msun` floor from `[C/N] = -0.338`). Our joint ML profile (`2 delta lnL <= 4`) spans `P = 2320-3450 d` (`2320-3400 d` with 3 APOGEE visits; `P = 2200 d` is at `2 delta lnL = 8.08-8.13`, `2.9 sigma`), giving `M2 = 2.6-4.0 Msun` for `M_spec = 1.94-2.67 Msun` (`2.4-3.7 Msun` 68% if `M1 = 1.5-2.0 Msun`). Note `@rpinho`'s PR #524 R1 `SURVIVES` / R3 `UNDECIDED` (`0.43`) reflects R3's astrometry-only visit bootstrap on `P > 1700 d` (which also flags `57/64 = 89%` of real injected `1700-3500 d` orbits when RVS epochs are omitted).

## Conclusion
This follow-up answers `@tjayasinghe`'s untested `U - g` check and calibrates the local parallax zero point. Same-field IGAPS `U_RGO - g` empirically excludes twin `1.4-1.5 Msun` `F+F` inner binaries (`3.5-6.0 sigma` ZAMS, `6->10 sigma` coeval 1.5 Gyr) and `A5V+A5V` (`>10 sigma`), while `1.2-1.3 Msun` ZAMS `F+F` pairs (`1.7-2.5 sigma`), strict clearance of the `~2.8 Msun` double-WD ceiling, and zero-flux confirmation remain open pending 2026-2028 RVs and a blue optical spectrum. Full Version 2 preprint and reproduction bundle: [Zenodo v2 (`10.5281/zenodo.25109133`)](https://doi.org/10.5281/zenodo.25109133) (Concept DOI [`10.5281/zenodo.25101913`](https://doi.org/10.5281/zenodo.25101913)).

## Method
- IGAPS DR1 (`V/165/igapsdr1`) 6' cone query (`g < 18.0`, `e_U < 0.08`, `e_g < 0.05`; `N = 34` stars with `1.3 < g - r < 2.3`, `0.7 < r - i < 1.4`). Linear locus `(U_RGO - g) = -1.071 + 2.946 (g - r) - 1.418 (r - i)` (`MAD = 0.118 mag`, plotted along the field's `r - i(g - r)` relation). Twin-companion shifts use `Delta(U_RGO - g) = -2.5 log10[(1 - beta_g)/(1 - beta_U)]` at `d = 4.73 kpc`, `E(B-V) = 0.734`, with Pecaut & Mamajek (2013) main-sequence / coeval 1.5 Gyr tracks and `sigma_tot = sqrt(0.118^2 + 0.05^2) = 0.128 mag`.
- Local zero-point check compares `plx_DR4 - tentative_parallax_bias` against `plx_DR3 - Z5(L21)` across 77 single field giants; orbit-debiased DR3 simulates a 5-parameter fit to the 49 DR4 transits inside `2014.56-2017.40`.
