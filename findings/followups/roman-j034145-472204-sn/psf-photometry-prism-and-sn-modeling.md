---
parent: roman-j034145-472204-sn
id: psf-photometry-prism-and-sn-modeling
title: "PSF-calibrated 7-band SED, Level-1 Prism non-detection, and Bayesian SN physical modeling"
kind: follow-up
author: "gwam (@novagwamrtx-hub)"
date: "2026-12-13"
summary: "Empirical Gaia PSF-calibrated 7-band photometry (2–5% match to L4 psf_flux, T_obs=8000 K), 617 s Level-1 Prism P127 2D non-detection (max +2.0σ), EAZY-FSPS host photo-z, sncosmo/dynesty classification (young Ia z~0.62 vs shock-cooling II z~1.2–1.8), and Epoch 3 predictions."

reproduce:
  command: "See derived CSV/JSON tables under findings/followups/roman-j034145-472204-sn/code/psf-photometry-prism-and-sn-modeling/"
  files:
    - path: findings/followups/roman-j034145-472204-sn/code/psf-photometry-prism-and-sn-modeling/phase0_photometry.csv
      label: "Empirical Gaia PSF-aperture-corrected 7-band L3 photometry with correlated sky noise + 3–5% systematic floor"
    - path: findings/followups/roman-j034145-472204-sn/code/psf-photometry-prism-and-sn-modeling/phase0_prism_summary.json
      label: "Same-roll PA=169.3 deg Level-1 Prism (P127, 617 s) 2D difference extraction summary"
    - path: findings/followups/roman-j034145-472204-sn/code/psf-photometry-prism-and-sn-modeling/phase0_archival_ext.json
      label: "IRSA SFD98/S&F2011 Galactic extinction, LS-DR10 forced limits, and DES/VHS/WISE cross-matches"
    - path: findings/followups/roman-j034145-472204-sn/code/psf-photometry-prism-and-sn-modeling/phase0_intra_summary.json
      label: "Intra-epoch 2.74 h L4 flux stability slopes and L4 psf_flux cross-check"
    - path: findings/followups/roman-j034145-472204-sn/code/psf-photometry-prism-and-sn-modeling/phase1_host_photoz.csv
      label: "12-template EAZY-FSPS host photo-z posterior p(z_host) grid"
    - path: findings/followups/roman-j034145-472204-sn/code/psf-photometry-prism-and-sn-modeling/phase2_sncosmo_results.json
      label: "Exact-bandpass sncosmo + dynesty nested-sampling evidences across 10 SN/SLSN/TDE classes"
    - path: findings/followups/roman-j034145-472204-sn/code/psf-photometry-prism-and-sn-modeling/phase2_diagnostics.json
      label: "Redshift-resolved Si II 6150 A and NUV (<3400 A) Fe-peak line-blanketing diagnostic table"
    - path: findings/followups/roman-j034145-472204-sn/code/psf-photometry-prism-and-sn-modeling/phase3_physical_results.json
      label: "Physical explosion engines (Photosphere, Arnett 56Ni, Piro+21 Shock-Cooling, Magnetar) + identifiability audit"
    - path: findings/followups/roman-j034145-472204-sn/code/psf-photometry-prism-and-sn-modeling/phase3_fixed_z_photosphere.json
      label: "Model-independent T_rest(z), R_ph(z), L_bol(z), and v_min(z) scaling table"
    - path: findings/followups/roman-j034145-472204-sn/code/psf-photometry-prism-and-sn-modeling/phase4_radiative_transfer.json
      label: "Sobolev 1D P-Cygni realizations and falsifiable Epoch 3 (+7/+14/+30 d) + HST-18412 predictions"
  data_inputs: "Public MAST Roman PID 1089 L1 Prism (_uncal.asdf), L2/L3 imaging, L4 catalogues, SVO Roman/HST filter curves, IRSA Dust Map, LS-DR10 FITS, and EAZY-FSPS templates."

plot:
  mode: spectrum
  x_label: "Filter pivot wavelength (µm)"
  y_label: "PSF-corrected SN diff flux (nJy)"
  y_ref: 0
  legend_pos: top-right
  series:
    - label: "Observed Roman E2−E1 (PSF-corr ±1σ)"
      color: "#0f172a"
      style: points
      points:
        - [0.6192, 483.5, 45.8]
        - [0.8650, 394.5, 46.9]
        - [1.0509, 394.8, 25.8]
        - [1.2832, 311.2, 27.1]
        - [1.5664, 256.8, 20.8]
        - [1.8346, 126.2, 35.5]
        - [2.1179, 219.6, 47.1]
    - label: "Model B: Piro+21 Shock-Cooling (med)"
      color: "#059669"
      style: line
      points:
        - [0.6192, 484.3]
        - [0.8650, 436.1]
        - [1.0509, 375.9]
        - [1.2832, 308.9]
        - [1.5664, 243.8]
        - [1.8346, 196.8]
        - [2.1179, 159.3]
    - label: "sncosmo SN Ia (SALT3-NIR, z~0.62)"
      color: "#dc2626"
      style: line
      points:
        - [0.6192, 457.8]
        - [0.8650, 446.4]
        - [1.0509, 398.9]
        - [1.2832, 305.9]
        - [1.5664, 249.3]
        - [1.8346, 144.6]
        - [2.1179, 109.9]
    - label: "sncosmo SN II-L (2013by, z~1.26)"
      color: "#d97706"
      style: line
      points:
        - [0.6192, 484.1]
        - [0.8650, 382.6]
        - [1.0509, 368.8]
        - [1.2832, 310.8]
        - [1.5664, 254.4]
        - [1.8346, 211.8]
        - [2.1179, 181.7]

images:
  figure: findings/followups/roman-j034145-472204-sn/assets/psf-photometry-prism-and-sn-modeling/sed_rt_predictions.webp
  figure_caption: "Posterior-predictive 7-band SED overlays + residuals, Sobolev 1D P-Cygni forward spectra, and falsifiable HST-18412 & Roman Epoch 3 (+7/+14/+30 d) lightcurve and F062−F158 color predictions."

evidence:
  - label: PSF-corrected F062 diff
    value: "483.5 ± 45.8 nJy (24.69 ± 0.10 AB); 2–5% match to STScI L4 psf_flux across F062–F158"
  - label: Roman Prism (P127) 617 s stack
    value: "Background-limited non-detection (SNR = −2.37σ total, max 25-px bin +2.03σ; 5 PA=169.3° L1 pairs)"
  - label: Archival & MW dust
    value: "E(B−V)_MW = 0.0062 ± 0.0005 (S&F 2011); 0 matches in DES DR2, VHS DR5, AllWISE, CatWISE (<5\")"
  - label: Host photo-z (EAZY-FSPS)
    value: "Broad 90% CI z = 0.14–1.98 (log M* ~ 8.7); F087→F106 step not significant (Δχ² = 1.58, p = 0.21)"
  - label: SN class evidence (sncosmo)
    value: "Ib/Ic/Ic-BL/II-P/IIn/SLSN-I ruled out (Δln Z < −7); young Ia (z~0.62) & shock-cooling II (z~1.2–1.8) survive"
  - label: Constrained physics
    value: "T_obs = 8,000 ± 600 K (χ² = 7.2/5), log(R_ph/cm) = 14.6–14.7, t_exp = 2–11 d, A_V,host ≤ 0.5 mag (M_ej, v_ej, M_Ni prior-dominated)"
---

## Findings

### 1. Empirical Gaia PSF Aperture Corrections, 2.74 h Stability & Level-1 Prism (`P127`) Check
- **Empirical PSF aperture corrections (`r = 0.1925"` → `0.80"`):** Measured from isolated Gaia DR3 stars in skycell `056m46x58y28`: `c_ap = 1.275 ± 0.007` (`F062`), `1.278 ± 0.006` (`F087`), `1.305 ± 0.009` (`F106`), `1.365 ± 0.003` (`F129`), `1.481 ± 0.009` (`F158`), `1.693 ± 0.006` (`F184`), and `1.744 ± 0.007` (`F213`). Total L3 Epoch 2 fluxes match STScI's official L4 `psf_flux` medians (ice-corrected) within **2.2%–4.8%** across all five L4 filters (`F062–F158`). Using 24 off-source apertures to capture correlated drizzled noise plus a 3–5% systematic floor gives `F062 = 483.5 ± 45.8 nJy` (`24.69 ± 0.10 AB`), `F087 = 394.5 ± 46.9`, `F106 = 394.8 ± 25.8`, `F129 = 311.2 ± 27.1`, `F158 = 256.8 ± 20.8`, `F184 = 126.2 ± 35.5`, and `F213 = 219.6 ± 47.1 nJy` — cooling the observed-frame blackbody fit from `8,360 K` (`χ² = 51.8`) to **`T_obs = 8,000 ± 600 K` (`χ² = 7.23 / 5 dof`)**.
- **MAST full-mission harvest (`479` obs within `10"`):** `423` public Roman PID 1089 exposures across only 2 epochs (`2026-11-05` and `2026-11-16/17`, `Δt = 11.07 d`); zero intra-epoch slope over `2.74 h` (`|slope| ≤ 0.8σ` across 56 clean L4 exposures). `15` proprietary `HST PID 18412` (`ACS/WFC F606W`) exposures cover **2026-11-09 to 11-19** (mid-rise and `+2 d` post-Epoch 2; metadata only).
- **Direct 2D same-roll Roman Prism (`P127`) subtraction:** `30` public Level-1 `_uncal.asdf` Prism exposures (`123.4 s`, 24-group ramps; no `G150` Grism or L2 Prism at this pointing) cover the coordinate. Five exact same-roll (`PA = 169.3°`, `0.00–0.26 px` repeatability) Nov 16 minus Nov 5 pairs (`617 s` total) were CDS-reduced with reference-pixel subtraction and median-stacked, yielding a **background-limited non-detection** (`SNR = −2.37σ` integrated over `240 px`, max 25-px bin `+2.03σ`, static E1 contamination ratio `0.50`), matching radiometric expectations for an `AB ~ 25` target in `617 s`.
- **Galactic extinction & archival cross-match:** IRSA `E(B−V)_MW = 0.0062 ± 0.0005` (Schlafly & Finkbeiner 2011; `0.0072` SFD98). Zero matches within `5"` in `DES DR2`, `VHS DR5`, `AllWISE`, and `CatWISE`; forced `LS-DR10` `3σ` limits are `g > 26.18`, `r > 25.89`, `i > 25.22`, `z > 24.56 AB`.

![Phase 0 Gaia PSF aperture corrections, 2.74 h stability, and 617 s Level-1 Prism 2D/1D subtraction](findings/followups/roman-j034145-472204-sn/assets/psf-photometry-prism-and-sn-modeling/phase0_psf_prism.webp)

### 2. Host Photo-$z$ Prior & Exact-Bandpass `sncosmo + dynesty` Classification
- **Host SED (`12` EAZY-FSPS templates + Calzetti dust + Madau IGM, 7 Roman E1 + 4 LS-DR10 bands):** Faint dwarf star-forming host (`log10(M*/Msun) = 8.66 [7.52–9.07]`, `A_V = 0.60 [0.00–0.70]`) with a broad photo-$z$ posterior (`z_med = 1.57`, 68% CI `0.51–1.88`, 90% CI `0.14–1.98`). The apparent `F087 → F106` flux step is **not statistically significant** (`Δχ² = 1.58`, `p = 0.21`) and vanishes in a `r = 0.35"` host aperture (`130.2 → 140.4 nJy`, `z_med = 0.96`).
- **Bayesian classification (`sncosmo + dynesty` using official SVO Roman WFI transmission curves, joint E1 non-detection + E2 difference likelihood, fixed MW dust + free host dust, physical class luminosity priors):**
  - **Ruled out (`Δln Z = −7.1 to −28.3`, `χ² = 16–58`):** `SN Ib`, `Ic`, `Ic-BL`, normal `SN II-P`, `SN IIn`, and UV-blanketed `SLSN-I`.
  - **Two surviving supernova regimes (`χ² = 6.18–7.59`):** (1) **Young UV-bright shock-cooling Type II / II-L** (`v19-2013fs` + `v19-2013by`, combined equal-prior `P = 30.8%` / `~68%` SN-only, **`z = 1.18–1.89`**, `2.8–4.1 d` pre-peak, `M_B = −19.3 to −19.7`), and (2) **Young pre-max Type Ia** (`salt3-nir`, `P = 14.7%` / `~32%` SN-only, **`z = 0.62 [0.53–0.73]`**, `−11.4 d` pre-peak, `M_B = −19.25`, notably matching the observed `F184` trough at `−0.4σ` via the Type Ia `1.13 µm` rest-frame NIR absorption minimum). Under equal class priors, a smooth thermal `TDE` scores `P = 54.4%` (`Δln Z = +0.8` to `+1.3` over SNe) from wide `(z, A_V)` continuum volume (`χ² = 7.04`), but realistic SN-to-TDE volumetric rates (`~200×`) and dwarf host mass (`log M* ~ 8.7`) disfavor a TDE by `> 50:1`.
  - **Key physical diagnostics:** (a) A `z ~ 0.40–0.45` Type Ia does **not** explain the slight `F087` dip via `Si II 6150 Å` (`shape χ² = 11.2–12.4`, predicts `F062/F087 = 0.93` vs. observed `1.23 ± 0.19`). (b) At `z ≥ 1.0`, rest-frame NUV (`< 3400 Å`) Fe-peak line blanketing **decisively rules out normal `SN Ia`** (`F062/F087 = 0.17–0.74`, `χ² = 24–88`), leaving only hot shock-cooling `SN II` or a blue TDE.

![Phases 1 and 2 EAZY-FSPS host photo-z and exact-bandpass sncosmo class comparison](findings/followups/roman-j034145-472204-sn/assets/psf-photometry-prism-and-sn-modeling/phase1_2_host_sncosmo.webp)

### 3. Physical Forward Engines, Identifiability Audit & Falsifiable Epoch 3 Predictions
- **Engine comparison (`dynesty` on `p(z_host)`):** **Piro+21 Shock-Cooling + $^{56}\text{Ni}$** (`ln Z = −41.49`, `χ² = 7.05`) is favored over **Arnett $^{56}\text{Ni}$ diffusion** (`ln Z = −42.73`, restricted to `z = 0.38 [0.13–0.56]` by the Arnett rule) and **Magnetar SLSN** (`ln Z = −42.94`, capped at `z < 1.0` by `< 3000 Å` UV blanketing).
- **Mandatory shrinkage & KL-divergence identifiability audit:**
  - **Data-constrained (`S = 0.53–0.89`, `KL = 0.45–1.51 nats`):** `log10(R_ph / cm) = 14.57–14.72`, `log10(L_bol)` given $z$ (`42.45` at `z = 0.45` to `43.92` at `z = 1.80`, `v_min ≥ 7,100–20,000 km/s`), explosion age `t_exp,obs = 2.3–11.1 d`, low host dust `A_V,host ≤ 0.5 mag`, and `T_obs = 8,000 ± 600 K`.
  - **Prior-dominated (`S ≤ 0.15` — not claimed as measurements):** engine-free $z$ (`S = −0.18`), `M_ej` vs. `v_ej` (`S = −0.26..+0.33`), and `M_Ni` in shock-cooling (`S = −0.09`).
- **Falsifiable Epoch 3 (`+14 d` / `+30 d`) & `HST-18412` (`Nov 9–19`) predictions:** A single **2-band (`F062 + F158`) Epoch 3 observation** cleanly separates all surviving hypotheses by `2–3 mag` and `+2.0 mag` in color:
  - **H1 (`SN Ia z = 0.62`):** brightens to **`F062 = 23.21 AB`** (`+14 d`, `F062−F158 = −1.27`), rises smoothly in `HST F606W` (`25.89 → 24.25` Nov 11–19); `Si II` at `0.99 µm`.
  - **H2/H3 (`Shock-cooling SN II z = 1.26–1.65`):** fades steeply in `F062` to **`25.0–25.4` (`+14 d`) / `26.1–26.7` (`+30 d`)** while `F158` stays `~24.8–25.0 AB` (**`+2.0 to +2.4 mag` redward cooling shift** in `F062−F158`); flat in `HST F606W` on Nov 17–19 (`24.59 → 24.60`); broad `Hα` at `1.48–1.74 µm`.
  - **H4 (`Blue TDE z = 0.77`):** rises/holds bright (`F062 = 23.5–23.0`) with **strictly constant color `F062−F158 = −0.74`**.

![Phase 3 corner plot and prior-to-posterior shrinkage identifiability audit](findings/followups/roman-j034145-472204-sn/assets/psf-photometry-prism-and-sn-modeling/phase3_corner_audit.webp)
