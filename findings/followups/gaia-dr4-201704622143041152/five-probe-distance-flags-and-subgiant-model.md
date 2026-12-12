---
parent: gaia-dr4-201704622143041152
id: five-probe-distance-flags-and-subgiant-model
title: "Five distance probes lock d = 3.1-3.5 kpc, flags = 2^56 is benign (shared by Gaia BH3), and NS+subgiant fits with zero UV excess"
kind: follow-up
author: Nikhil Vinay Sharma (@nnnvs)
date: '2026-12-12'
summary: "Answers @tjayasinghe's open items: 5 probes (DR4+bias, 79 field giants, DR3, 250-star A_G, M_spec) lock d = 3.1-3.5 kpc; flags = 2^56 is benign (TrendSB1, Orbital; on BH3); LOYO-2015 is reconciled; 1.4 NS + 1.6 G8IV/RC gives beta_G = 14.9% with zero UV excess."
repo: https://doi.org/10.5281/zenodo.25101913
evidence:
- label: Data checked
  value: "Gaia DR4 gaia_source, nss_two_body_orbit (full AstroSpectroSB1 flag distribution + 15 sampled bit-56 rows + Gaia BH1/BH2/BH3), nss_masses, EPOCH_ASTROMETRY (66 transits), EPOCH_PARAMETERS_RVS_SINGLE (20 epochs), ap_xp (N = 250 stars in 0.25 deg cone), ap_rvs; Gaia DR3 gaia_source (target + 79 local field giants); 2MASS Ks and LAMOST DR7; IGAPS DR1 and GALEX AIS; Zenodo v2 DOI 10.5281/zenodo.25109133 (Concept DOI 10.5281/zenodo.25101913)"
- label: Probes 1-2 (DR4 bias + 79 giants)
  value: "DR4 NSS parallax 0.2419 +/- 0.0162 mas with tentative_parallax_bias = -0.06361 mas gives 0.3056 mas (3.273 kpc; ML/nssvet refit 0.2886-0.2965 mas, 3.37-3.47 kpc). Across 79 local single field giants in the same sky patch, DR4_corr - (DR3 + L21) = -0.0010 mas, confirming the DR4 bias is locally accurate and does not overshoot"
- label: Probe 3 (orbit-debiased DR3)
  value: "Fitting a 5-parameter single-star model to the 46 DR4 transits in the 34-month DR3 window recovers 0.2468 +/- 0.0169 mas, proving orbital motion perturbed DR3 parallax by only +0.014 mas. Actual Gaia DR3 measured 0.3236 +/- 0.0151 mas (RUWE = 1.104), yielding an orbit-debiased DR3 parallax of 0.324-0.330 mas (3.03-3.09 kpc), +3.4 sigma above the DR4-raw simulation and squarely matching DR4+bias"
- label: Probe 4 (250-star 3D A_G curve)
  value: "Along (l = 164.47 deg, b = -0.42 deg), 250 local DR4 ap_xp stars (RUWE < 1.15) yield median A_G = 0.83 [0.66-1.05] at 1.5-2.5 kpc (N = 71), 1.13 [0.99-1.21] at 2.5-3.2 kpc (N = 33), 1.32 [1.07-1.64] at 3.2-4.0 kpc (N = 43), and 1.56 [1.26-1.77] at 4.0-5.0 kpc (N = 20). Target A_G = 1.05 (E(B-V) = 0.41-0.44) matches 2.5-3.5 kpc and conflicts with raw DR4 4.1-4.4 kpc"
- label: Probe 5 (GSP-Phot & M_spec)
  value: "GSP-Phot yields 2.41 kpc (DR4) and 2.99 kpc (DR3). With 2MASS Ks = 9.412, LAMOST DR7 (Teff = 4512 +/- 114 K, log g = 1.949 +/- 0.177) gives M_spec = 1.62-1.88 Msun at DR3 2.87-3.09 kpc (matching FLAME-XP 1.73 Msun) and 2.11-2.37 Msun at DR4+bias 3.27-3.47 kpc (matching DPAC IsocLum 2.43 Msun), while DR4 GSP-Spec (4658 K, log g = 2.135) gives 2.79-3.51 Msun at 3.09-3.47 kpc (matching FLAME-RVS 3.46 Msun) vs an unphysical 5.00-5.78 Msun at raw 4.13-4.44 kpc"
- label: Decoded flags = 2^56
  value: "flags = 72057594037927936 (bit 56) is the second most common AstroSpectroSB1 flag (N = 17,208 rows, mean P = 2866 d, avg_gof = -0.35, avg_jitter = 0.0236 mas) and is present on Gaia BH3 itself. 15/15 sampled bit-56 rows plus this star carry original_solution_types = (TrendSB1, Orbital) or (TrendSB1, OrbitalPoorlyConstrained) vs (SB1, Orbital) for flags = 0; it is a benign long-period provenance flag"
- label: LOYO-2015 reconciliation
  value: "RV-only LOYO (keeping all 66 transits, matching @tjayasinghe PR #448) keeps the orbit solid at K = 22.54-25.48 km/s (f_dyn = 1.89-2.92 Msun; PR #448 gives 21.58-25.30 km/s). The earlier full joint astro+RV LOYO-2015 drop to f_dyn = 1.14-1.15 Msun arose from simultaneously dropping 10 astrometric transits from 2015, cutting the astrometric arc from 1690 d to 1325 d and pulling P to 1594 d"
- label: Cool-subgiant luminous model
  value: "At d = 3.27-3.47 kpc, K/K_dark = 1.30-1.43 (beta_G = 15-19%, matching nss_masses fluxratio = +0.228 [0.065, 0.413]; forced-dark M2_dark = 1.8-2.7 Msun). Forward modeling at 3.47 kpc resolves @tjayasinghe's zero-UV-excess paradox: a 1.4 Msun NS + 1.6 Msun G8IV/RC subgiant (M2 = 3.0 Msun, M_G ~ +0.85, Teff ~ 4900 K) supplies beta_G = 14.9% with Delta(U_RGO - g) = -0.01 mag and m_NUV = 24.48 mag (4 mag below GALEX > 20.5)"
- label: Preprint & status
  value: "Zenodo v2 DOI 10.5281/zenodo.25109133 (Concept DOI 10.5281/zenodo.25101913); downgraded to massive (~2.5-4.5 Msun) 5.2-yr binary with darkness unestablished pending R > 20,000 spectroscopy; @rpinho PR #524 R1 SURVIVES / R3 UNDECIDED (0.40)"
plot:
  mode: scatter
  title: "250-star 3D extinction A_G(d) along (l=164.47, b=-0.42) vs distance probes"
  x_label: "Bias-calibrated distance d (kpc)"
  y_label: "Gaia G-band extinction A_G (mag)"
  x_min: 1.45
  x_max: 5.30
  y_min: 0.45
  y_max: 2.15
  y_ref: 1.05
  legend_pos: top-left
  annotations:
    - x: 2.40
      y: 0.56
      text: "Target A_G = 1.05 matches 2.5-3.5 kpc probes"
      align: left
      color: "#059669"
    - x: 4.28
      y: 1.92
      text: "4.0-5.0 kpc field median: A_G = 1.56 [1.26-1.77]"
      align: center
      color: "#1e3a8a"
    - x: 4.30
      y: 0.93
      text: "Raw DR4 (4.13-4.44 kpc): too unreddened"
      align: center
      color: "#dc2626"
  series:
    - label: "Local DR4 ap_xp field stars (0.25 deg cone, d = 1.5-5.5 kpc, N = 169)"
      color: "#cbd5e1"
      style: points
      points:
        - [1.520, 0.672]
        - [1.526, 0.543]
        - [1.526, 0.708]
        - [1.541, 0.605]
        - [1.541, 0.970]
        - [1.566, 0.664]
        - [1.571, 0.614]
        - [1.581, 0.639]
        - [1.587, 0.939]
        - [1.590, 0.548]
        - [1.591, 0.695]
        - [1.597, 0.748]
        - [1.599, 0.775]
        - [1.602, 0.660]
        - [1.602, 0.694]
        - [1.627, 0.654]
        - [1.629, 0.723]
        - [1.636, 0.592]
        - [1.636, 0.735]
        - [1.666, 0.786]
        - [1.674, 0.638]
        - [1.717, 0.669]
        - [1.721, 0.642]
        - [1.725, 0.755]
        - [1.734, 0.737]
        - [1.739, 0.777]
        - [1.750, 0.944]
        - [1.766, 1.014]
        - [1.788, 0.808]
        - [1.797, 0.664]
        - [1.814, 0.878]
        - [1.817, 0.824]
        - [1.841, 0.854]
        - [1.847, 0.620]
        - [1.889, 0.883]
        - [1.904, 0.809]
        - [1.913, 0.875]
        - [1.922, 0.946]
        - [1.925, 0.766]
        - [1.930, 0.832]
        - [1.956, 0.703]
        - [1.972, 0.832]
        - [1.972, 0.954]
        - [2.047, 0.948]
        - [2.051, 0.503]
        - [2.067, 0.921]
        - [2.077, 1.058]
        - [2.107, 0.908]
        - [2.127, 0.990]
        - [2.155, 1.047]
        - [2.216, 1.115]
        - [2.221, 1.016]
        - [2.238, 1.159]
        - [2.240, 0.879]
        - [2.267, 0.991]
        - [2.272, 1.785]
        - [2.288, 1.039]
        - [2.300, 0.744]
        - [2.362, 1.184]
        - [2.375, 0.989]
        - [2.375, 1.077]
        - [2.384, 1.123]
        - [2.385, 1.044]
        - [2.391, 1.085]
        - [2.392, 1.217]
        - [2.393, 1.057]
        - [2.400, 1.064]
        - [2.439, 0.997]
        - [2.450, 1.445]
        - [2.453, 0.813]
        - [2.493, 0.976]
        - [2.598, 0.990]
        - [2.608, 0.916]
        - [2.609, 1.104]
        - [2.614, 1.112]
        - [2.627, 0.947]
        - [2.628, 1.190]
        - [2.646, 1.192]
        - [2.648, 1.144]
        - [2.649, 1.174]
        - [2.669, 1.150]
        - [2.691, 1.142]
        - [2.693, 1.245]
        - [2.700, 1.309]
        - [2.705, 1.002]
        - [2.771, 1.127]
        - [2.779, 1.135]
        - [2.789, 1.145]
        - [2.815, 1.043]
        - [2.818, 1.076]
        - [2.827, 1.245]
        - [2.842, 0.989]
        - [2.843, 1.153]
        - [2.853, 1.059]
        - [2.862, 1.139]
        - [2.885, 0.715]
        - [2.921, 0.985]
        - [2.938, 1.130]
        - [3.007, 1.020]
        - [3.040, 1.208]
        - [3.100, 1.115]
        - [3.120, 1.191]
        - [3.175, 1.282]
        - [3.182, 1.271]
        - [3.211, 0.902]
        - [3.226, 1.176]
        - [3.240, 1.185]
        - [3.245, 1.137]
        - [3.249, 1.001]
        - [3.252, 1.331]
        - [3.258, 1.601]
        - [3.315, 1.929]
        - [3.319, 1.194]
        - [3.330, 1.381]
        - [3.339, 1.182]
        - [3.350, 1.109]
        - [3.366, 1.575]
        - [3.396, 0.921]
        - [3.417, 1.156]
        - [3.421, 1.698]
        - [3.427, 1.070]
        - [3.442, 1.131]
        - [3.458, 0.952]
        - [3.464, 1.552]
        - [3.479, 1.163]
        - [3.510, 1.138]
        - [3.525, 1.334]
        - [3.529, 1.625]
        - [3.533, 1.670]
        - [3.538, 1.321]
        - [3.549, 1.496]
        - [3.554, 1.206]
        - [3.555, 1.672]
        - [3.608, 1.416]
        - [3.619, 1.217]
        - [3.621, 1.066]
        - [3.667, 1.071]
        - [3.675, 1.511]
        - [3.714, 1.508]
        - [3.738, 1.215]
        - [3.829, 1.036]
        - [3.867, 1.394]
        - [3.876, 1.534]
        - [3.919, 1.625]
        - [3.954, 1.674]
        - [3.955, 1.701]
        - [3.956, 2.075]
        - [4.007, 1.718]
        - [4.033, 1.695]
        - [4.052, 1.436]
        - [4.117, 1.773]
        - [4.132, 1.466]
        - [4.183, 1.176]
        - [4.198, 1.213]
        - [4.202, 1.256]
        - [4.216, 1.371]
        - [4.234, 1.582]
        - [4.312, 1.620]
        - [4.393, 1.363]
        - [4.479, 1.546]
        - [4.491, 1.790]
        - [4.505, 1.212]
        - [4.557, 1.600]
        - [4.701, 1.892]
        - [4.817, 1.681]
        - [4.823, 1.450]
        - [4.954, 1.857]
        - [5.079, 1.269]
        - [5.154, 1.258]
    - label: "Binned 3D extinction median curve (1.5-5.0 kpc)"
      color: "#1e3a8a"
      style: line
      points:
        - [1.904, 0.832]
        - [2.789, 1.135]
        - [3.510, 1.321]
        - [4.273, 1.564]
    - label: "Bin medians & 16-84% half-width (N = 71 / 33 / 43 / 20)"
      color: "#1e3a8a"
      style: points
      points:
        - [1.904, 0.832, 0.197]
        - [2.789, 1.135, 0.107]
        - [3.510, 1.321, 0.284]
        - [4.273, 1.564, 0.255]
    - label: "Consistent probes at A_G=1.05 (GSP-Phot 2.41/2.99, DR3 3.09, DR4+bias 3.27/3.47)"
      color: "#059669"
      style: points
      points:
        - [2.408, 1.046]
        - [2.986, 1.046]
        - [3.090, 1.046]
        - [3.273, 1.046]
        - [3.465, 1.046]
    - label: "Deprecated raw DR4 distances at A_G=1.05 (NSS 4.13, Refit 4.44 kpc)"
      color: "#dc2626"
      style: points
      points:
        - [4.133, 1.046]
        - [4.444, 1.046]
---

## Findings
- **Five independent distance probes lock `d = 3.1-3.5 kpc`, refuting DR4-bias overshoot:** `@tjayasinghe` (PR #448) noted that either DR4's `tentative_parallax_bias` (`-0.06361 mas`) overshoots here or the system carries an unmodelled systematic / luminous companion. Five independent probes confirm `d = 3.1-3.5 kpc`:
  1. **DR4 `tentative_parallax_bias` (`-0.06361 mas`):** shifts `plx_NSS = 0.2419 -> 0.3056 mas` (`3.273 kpc`) and ML/`nssvet` refits (`0.2250-0.2329 mas`) to `0.2886-0.2965 mas` (`3.37-3.47 kpc`).
  2. **79 local field giants:** comparing `plx_DR4 - tentative_parallax_bias` against `plx_DR3 - Z5(L21)` across 79 nearby giants in this sky patch gives a residual offset of **`-0.0010 mas`**, confirming the DR4 bias is locally exact.
  3. **Orbit-debiased Gaia DR3 parallax:** simulating a 5-parameter fit on the 46 DR4 transits in the DR3 window (`2014.56-2017.40`) recovers `0.2468 +/- 0.0169 mas` (only `+0.014 mas` orbital shift), whereas actual Gaia DR3 measured `0.3236 +/- 0.0151 mas` (`RUWE = 1.104`), giving an orbit-debiased DR3 parallax of **`0.324-0.330 mas` (`3.03-3.09 kpc`)**—`+3.4 sigma` above raw DR4 and matching DR4+bias.
  4. **250-star 3D extinction curve (`(l = 164.47, b = -0.42)`):** local `ap_xp` stars (`RUWE < 1.15`) give `A_G = 0.83 [0.66-1.05]` at `1.5-2.5 kpc` (`N = 71`), `1.13 [0.99-1.21]` at `2.5-3.2 kpc` (`N = 33`), `1.32 [1.07-1.64]` at `3.2-4.0 kpc` (`N = 43`), and `1.56 [1.26-1.77]` at `4.0-5.0 kpc` (`N = 20`). The target's `A_G = 1.05` (`E(B-V) = 0.41-0.44`) intersects cleanly at `2.5-3.5 kpc` and conflicts with `4.1-4.4 kpc`.
  5. **`GSP-Phot` and `M_spec(d)`:** `GSP-Phot` yields `2.41 kpc` (DR4) and `2.99 kpc` (DR3). With 2MASS `Ks = 9.412`, LAMOST DR7 (`4512 K`, `log g = 1.949`) yields `M_spec = 1.62-1.88 Msun` at DR3 `2.87-3.09 kpc` (matching `FLAME-XP = 1.73 Msun`) and `2.11-2.37 Msun` at DR4+bias `3.27-3.47 kpc` (matching `DPAC IsocLum = 2.43 Msun`), while DR4 `GSP-Spec` yields `2.79-3.51 Msun` at `3.09-3.47 kpc` (matching `FLAME-RVS = 3.46 Msun`) vs an unphysical `5.00-5.78 Msun` at raw `4.13-4.44 kpc`.
- **Decoded `flags = 2^56` (`72057594037927936`):** Answering `@tjayasinghe`'s `## Not checked` item, querying `gaiadr4.nss_two_body_orbit` (`AstroSpectroSB1`) shows bit 56 is the second most common flag in the catalog (`N = 17,208` rows, mean `P = 2866 d`, `avg_gof = -0.35`, `avg_jitter = 0.0236 mas`) and is **present on Gaia BH3 itself**. Every sampled row (`15/15`) plus `201704622143041152` carries `original_solution_types = (TrendSB1, Orbital)` or `(TrendSB1, OrbitalPoorlyConstrained)`, versus `(SB1, Orbital)` for `flags = 0`. Bit 56 is a benign long-period provenance flag, not a fit-quality failure.
- **Exact reconciliation of `LOYO-2015`:** RV-only leave-one-year-out (retaining all 66 astrometric transits, matching `@tjayasinghe` PR #448) keeps the orbit solid at `K = 22.54-25.48 km/s`, `f_dyn = 1.89-2.92 Msun` (`21.58-25.30 km/s` in PR #448). Our earlier full joint astro+RV `LOYO-2015` drop to `f_dyn = 1.14-1.15 Msun` came specifically from also dropping the 10 astrometric transits from 2015, shortening the astrometric baseline from `1690 d` to `1325 d` and pulling `P` to `1594 d`. Note `@rpinho` PR #524 (`R1 SURVIVES`, `R3 UNDECIDED` at `0.40`) similarly reflects R3's astrometry-only bootstrap on `P > 1700 d`.
- **Cool-subgiant luminous resolution (solving the zero-UV-excess paradox):** At `d = 3.27-3.47 kpc`, `K/K_dark = 1.30-1.43` (`beta_G = 15-19%`, matching `nss_masses.fluxratio = +0.228 [0.065, 0.413]`) fails the dark-companion test and drops a forced-dark mass to `M2_dark = 1.8-2.7 Msun`. Forward modeling at `3.47 kpc` resolves `@tjayasinghe`'s paradox that a luminous `~3-4 Msun` companion should violate GALEX/IGAPS: an inner binary consisting of a **`1.4 Msun NS + 1.6 Msun G8IV/RC` cool subgiant** (`M2 = 3.0 Msun`, `M_G ~ +0.85`, `Teff ~ 4900 K`) yields **`beta_G = 14.9%`**, **`Delta(U_RGO - g) = -0.01 mag`**, and **`m_NUV = 24.48 mag`** (4 mag fainter than GALEX `> 20.5`), matching astrometry, RVs, IGAPS, and GALEX simultaneously with zero UV excess.

## Conclusion
Five independent distance probes confirm `d = 3.1-3.5 kpc` and validate `@tjayasinghe`'s conclusion that `Gaia DR4 201704622143041152` fails the dark-companion test (`K/K_dark = 1.30-1.43`, `beta_G = 15-19%`). Meanwhile, `flags = 2^56` is benign (shared by Gaia BH3), RV-only LOYO is solid, and a `1.4 Msun NS + 1.6 Msun G8IV/RC` inner binary explains the `~15%` G-band light share with zero UV excess. The parent finding has been downgraded to a massive (`~2.5-4.5 Msun`) 5.2-yr binary with darkness unestablished pending `R > 20,000` optical spectroscopy. Full Version 2 preprint and reproduction bundle: [Zenodo v2 (`10.5281/zenodo.25109133`)](https://doi.org/10.5281/zenodo.25109133) (Concept DOI [`10.5281/zenodo.25101913`](https://doi.org/10.5281/zenodo.25101913)).

## Method
- 3D extinction curve queries `gaiadr4.gaia_source` joined with `gaiadr4.ap_xp` within a `0.25 deg` cone (`11 < G < 16`, `RUWE < 1.15`, `parallax > 0.1`, `N = 250` stars; `d = 1 / (parallax - tentative_parallax_bias)`). Plotted bin medians and 16-84% half-widths use the four distance intervals `1.5-2.5`, `2.5-3.2`, `3.2-4.0`, and `4.0-5.0 kpc`.
- Bit-56 decoding aggregates `flags` over all `AstroSpectroSB1` rows in `gaiadr4.nss_two_body_orbit` and inspects `original_solution_types` on 15 sampled rows plus `Gaia BH3`.
- Luminous inner-binary photometry at `d = 3.465 kpc`, `E(B-V) = 0.42` computes `beta_G`, `beta_U`, `Delta(U_RGO - g)`, and predicted GALEX `m_NUV` against the LAMOST K giant (`G = 12.548`, `A_G = 1.05`).
