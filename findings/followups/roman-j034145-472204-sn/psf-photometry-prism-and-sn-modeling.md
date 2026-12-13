---
parent: roman-j034145-472204-sn
id: psf-photometry-prism-and-sn-modeling
title: "PSF-calibrated 7-band SED, Level-1 Prism check, and audited Bayesian SN modeling"
kind: follow-up
author: "gwam (@novagwamrtx-hub)"
date: "2026-12-13"
repo: "https://github.com/novagwamrtx-hub/roman-pid1089-transients"
summary: "Audited PSF-total 7-band SED (T_obs=7960 K), uncalibrated L1 Prism check, native high-res EAZY host photo-z (log M*=8.42), NIR-marginalized sncosmo showing 8 viable classes (only Ib & Ic-BL disfavored), 3-seed physical audit, and Epoch 3 predictions."

reproduce:
  command: "git clone https://github.com/novagwamrtx-hub/roman-pid1089-transients && cd roman-pid1089-transients && python3 verify_audit_all.py"
  files:
    - path: findings/followups/roman-j034145-472204-sn/code/psf-photometry-prism-and-sn-modeling/phase0_photometry.csv
      label: "Empirical Gaia PSF-aperture-corrected 7-band L3 photometry with correlated sky noise + 3–5% systematic floor"
    - path: findings/followups/roman-j034145-472204-sn/code/psf-photometry-prism-and-sn-modeling/phase0_prism_summary.json
      label: "Same-roll PA=169.3 deg Level-1 Prism (P127, 617 s) 2D difference extraction summary (uncalibrated negative check)"
    - path: findings/followups/roman-j034145-472204-sn/code/psf-photometry-prism-and-sn-modeling/phase0_archival_ext.json
      label: "IRSA SFD98/S&F2011 Galactic extinction, LS-DR10 forced limits, and DES/VHS/WISE cross-matches"
    - path: findings/followups/roman-j034145-472204-sn/code/psf-photometry-prism-and-sn-modeling/phase0_intra_summary.json
      label: "Intra-epoch 2.74 h L4 flux stability slopes (|slope| <= 0.84 sigma) and L4 psf_flux cross-check"
    - path: findings/followups/roman-j034145-472204-sn/code/psf-photometry-prism-and-sn-modeling/phase1_host_photoz.csv
      label: "Audited native high-resolution EAZY-FSPS host photo-z posterior p(z_host) grid"
    - path: findings/followups/roman-j034145-472204-sn/code/psf-photometry-prism-and-sn-modeling/phase1_host_summary.json
      label: "Audited host photo-z, exact monochromatic stellar mass (log M*=8.42), and CDF bin summary"
    - path: findings/followups/roman-j034145-472204-sn/code/psf-photometry-prism-and-sn-modeling/phase2_sncosmo_results.json
      label: "Audited sncosmo + dynesty evidences (v19 NIR-marginalized, Tripp Ia, uncapped SLSN/TDE, native-NIR benchmark)"
    - path: findings/followups/roman-j034145-472204-sn/code/psf-photometry-prism-and-sn-modeling/phase2_diagnostics.json
      label: "Redshift-resolved Si II 6150 A and NUV (<3400 A) Fe-peak line-blanketing diagnostic table"
    - path: findings/followups/roman-j034145-472204-sn/code/psf-photometry-prism-and-sn-modeling/phase3_physical_results.json
      label: "3-seed x nlive=350 physical engines (4D Photosphere, Arnett 56Ni, Piro+21, Magnetar) + identifiability audit"
    - path: findings/followups/roman-j034145-472204-sn/code/psf-photometry-prism-and-sn-modeling/phase3_fixed_z_photosphere.json
      label: "Fixed-z conditional photosphere table (A_V=0 and free-A_V nested sampling)"
    - path: findings/followups/roman-j034145-472204-sn/code/psf-photometry-prism-and-sn-modeling/phase4_radiative_transfer.json
      label: "Joint posterior-predictive empirical template predictions (HST-18412 + actionable Epoch 3) & spectral lines"
  data_inputs: "Public MAST Roman PID 1089 L1 Prism (_uncal.asdf), L2/L3 imaging, L4 catalogues, SVO Roman/DECam/HST filter curves, IRSA Dust Map, LS-DR10 FITS, and EAZY-FSPS templates."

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
    - label: "Piro+21 Shock-Cooling (med, χ²=7.0)"
      color: "#059669"
      style: line
      points:
        - [0.6192, 475.7]
        - [0.8650, 433.8]
        - [1.0509, 376.6]
        - [1.2832, 311.4]
        - [1.5664, 246.7]
        - [1.8346, 199.4]
        - [2.1179, 161.8]
    - label: "sncosmo SN IIn (2009ip, z~0.76, χ²=5.0)"
      color: "#d97706"
      style: line
      points:
        - [0.6192, 464.5]
        - [0.8650, 385.7]
        - [1.0509, 382.9]
        - [1.2832, 325.6]
        - [1.5664, 246.7]
        - [1.8346, 195.6]
        - [2.1179, 168.9]
    - label: "sncosmo SN II-L (2013by, z~0.49, χ²=5.9)"
      color: "#2563eb"
      style: line
      points:
        - [0.6192, 485.6]
        - [0.8650, 401.7]
        - [1.0509, 366.8]
        - [1.2832, 313.0]
        - [1.5664, 255.1]
        - [1.8346, 212.0]
        - [2.1179, 178.3]
    - label: "sncosmo SN Ia (SALT3-NIR, z~0.62, χ²=6.4)"
      color: "#dc2626"
      style: line
      points:
        - [0.6192, 454.7]
        - [0.8650, 441.0]
        - [1.0509, 393.5]
        - [1.2832, 309.0]
        - [1.5664, 257.7]
        - [1.8346, 143.5]
        - [2.1179, 112.0]

images:
  figure: findings/followups/roman-j034145-472204-sn/assets/psf-photometry-prism-and-sn-modeling/sed_rt_predictions.webp
  figure_caption: "Audited posterior-predictive 7-band SED overlays + residuals, empirical sncosmo joint-MAP spectra + 16–84% bands, and joint posterior-predictive HST-18412 & Roman Epoch 3 (+14/+30/+45/+60 d) lightcurve and F062−F158 color predictions."

evidence:
  - label: PSF-corrected F062 diff
    value: "483.5 ± 45.8 nJy (24.69 ± 0.10 AB, +12.5σ stat); 2–5% match to STScI L4 psf_flux across F062–F158"
  - label: Roman Prism (P127) 617 s check
    value: "Uncalibrated negative check: SNR = −2.37σ at Δx=0 (+1.01σ at Δx=−2, max 25-px bin +2.03σ); no bright-star control"
  - label: Archival & MW dust
    value: "E(B−V)_MW = 0.0062 ± 0.0005 (S&F 2011); 0 matches in DES DR2, VHS DR5, AllWISE, CatWISE (<5\")"
  - label: Host photo-z (native EAZY-FSPS)
    value: "Broad flat-z med 1.13 (68%: 0.42–1.80, 90%: 0.13–1.95), log M* = 8.42 [7.43–8.64]; F087→F106 step p = 0.21"
  - label: Audited SN class evidence
    value: "8 classes viable within Δln Z ≤ 1.33 (χ²=5.0–7.1): II-L, TDE, IIn, SLSN-I, Ic, II-P, II-hot, Ia; only Ib & Ic-BL disfavored in v19"
  - label: Constrained physics (3 seeds)
    value: "T_obs = 7,960 +680/−600 K (χ²=7.22/5), log R_ph = 14.62–14.74, A_V ≤ 0.6 mag; M_ej, M_Ni, & engine-free z unconstrained"
---

## Findings

> **Audit & Correction Notice (2026-12-13 — supersedes initial version):** An independent math & code review caught critical bugs in the first version of this follow-up (zero-padded `v19-*` templates beyond `10,300 Å`, an artificial `-19 d` SLSN-I phase floor, hard-coded rounded medians with `x1 = 0` in Phase 4, fake `35 mag` pre-template zeros, a host stellar-mass normalization error, and single-seed Phase 3 audit noise). **The earlier claims that `II-P`, `IIn`, `Ic`, and `SLSN-I` were ruled out and that Type II solutions lay exclusively at `z ~ 1.2–1.8` were artifacts of those bugs and are retracted.** All results, tables, and figures below have been completely rebuilt from the audited pipeline at `https://github.com/novagwamrtx-hub/roman-pid1089-transients` (see also the dedicated `independent-audit-correction` entry).

### 1. Empirical Gaia PSF Aperture Corrections, 2.74 h Stability & Uncalibrated Level-1 Prism Check
- **Empirical PSF aperture corrections (`r = 0.1925"` → `0.80"`):** Measured from `N = 5` isolated Gaia DR3 stars (`N = 4` in `F184`) in skycell `056m46x58y28`: `c_ap = 1.275` (`F062`), `1.278` (`F087`), `1.305` (`F106`), `1.365` (`F129`), `1.481` (`F158`), `1.693` (`F184`), and `1.744` (`F213`). Total L3 Epoch 2 fluxes match STScI's official L4 `psf_flux` medians (ice-corrected) within **2.2%–4.8%** across `F062–F158`. Using 24 circular off-source sky apertures on an `r = 18 px` ring (neighboring apertures overlap slightly) to capture drizzled pixel correlation plus a `3–5%` systematic floor (dominating formal small-sample `c_ap` scatter) gives `F062 = 483.5 ± 45.8 nJy` (`24.69 ± 0.10 AB`, `+12.5σ` stat), `F087 = 394.5 ± 46.9`, `F106 = 394.8 ± 25.8` (`+17.4σ`), `F129 = 311.2 ± 27.1`, `F158 = 256.8 ± 20.8`, `F184 = 126.2 ± 35.5`, and `F213 = 219.6 ± 47.1 nJy` — yielding an exact-bandpass observed blackbody temperature of **`T_obs = 7,960 +680/−600 K` (`χ² = 7.22 / 5 dof`)**.
- **MAST full-mission harvest (`479` MAST rows within `10"`):** `423` public Roman PID 1089 rows (`315` exposure-level + `108` L3 skycell mosaics) across only 2 epochs (`2026-11-05` and `2026-11-16/17`, `Δt = 11.07 d`); zero intra-epoch slope over `2.74 h` (`|slope| ≤ 0.84σ`, max `+0.84σ` in `F106`, across `56` clean out of `65` total L4 exposures; `2σ` sensitivity `22–30%` per band). Proprietary `HST PID 18412` (`ACS/WFC F606W`) comprises **7 completed `1047 s` visits spanning 2026-11-09 to 11-14 and 11-18** (`23` MAST rows including duplicate HAP products and two `0 s` rows; metadata only).
- **Direct 2D same-roll Level-1 Prism (`P127`) negative check:** Five matching `PA = 169.3°` L1 pairs (`617 s` total) were CDS-reduced with reference-pixel subtraction and median-stacked, showing no trace at `Δx = 0` (`SNR = −2.37σ` over `240 px`, max 25-px bin `+2.03σ`; overlapping `Δx = −2` reads `+1.01σ`). *Caveat:* No bright-star trace positive control or radiometric expected-SNR calculation was implemented on the uncalibrated L1 ramps, so this is an uncalibrated negative check rather than a formal spectral upper limit.
- **Galactic extinction & archival cross-match:** IRSA `E(B−V)_MW = 0.0062 ± 0.0005` (S&F 2011; `0.0072` SFD98). Zero matches (`< 5"`) in `DES DR2`, `VHS DR5`, `AllWISE`, and `CatWISE`; forced `LS-DR10` `3σ` limits are `g > 26.18`, `r > 25.89`, `i > 25.22`, `z > 24.56 AB`.

![Phase 0 Gaia PSF aperture corrections, 2.74 h stability, and 617 s Level-1 Prism 2D/1D check](findings/followups/roman-j034145-472204-sn/assets/psf-photometry-prism-and-sn-modeling/phase0_psf_prism.webp)

### 2. Native High-Res Host Photo-$z$ & Audited NIR-Marginalized `sncosmo + dynesty` Classification
- **Host SED (`phase1_host_sed.py`, 12 EAZY-FSPS templates on native `4,912`-point `~0.9 Å` grid + Calzetti dust + Madau IGM):** Faint sub-$L_*$ host (`log10(M*/Msun) = 8.42 [7.43–8.64]` via exact monochromatic solar normalization `nu*L_nu_sun(5500 Å) = 2.821e33 erg/s`, `A_V = 0.30 [0.00–0.80]`) with a broad flat-$z$ photo-$z$ posterior (`z_MAP = 1.73`, `χ² = 4.75 / 11`, **`z_med = 1.13`, 68% CI `0.42–1.80`, 90% CI `0.13–1.95`**; volume prior `1.62 [0.92–1.86]`). Exact CDF-difference bin probabilities sum to `1.000`: `P(<0.6) = 22.5%`, `P(0.6–1.2) = 29.2%`, `P(1.2–1.8) = 32.8%`, `P(>1.8) = 15.6%`. The `F087 → F106` step is **not significant** (`Δχ² = 1.58`, `p = 0.208`). Uncorrected `r = 0.35"` host fluxes lack independent `r = 0.35"` errors and are excluded from `p(z)`.
- **Audited Bayesian classification (`phase2_sncosmo.py` — `v19` truncated at valid `10,100 Å` edge + marginalized $\alpha_{\rm NIR} \sim U(2,4)$, Tripp `SALT3-NIR`, uncapped `SLSN-I`/`TDE`, smooth `5 d` pre-template rise, verified non-zero 7-band flux, LUT error audited on all classes incl. `SN Ia` `0.27%`):**
  - **Eight classes fit equally well (`Δln Z ≤ 1.33`, `χ² = 5.0–7.1`, equal class priors):** `SN II-L` (`21.2%`, `z = 0.49 [0.14–1.03]`, `χ² = 5.89`), `TDE` (`17.5%`, `z = 0.19 [0.10–0.35]`, disfavored by `~200×` lower volumetric rate + dwarf host), **`SN IIn`** (`17.3%`, **`z = 0.76 [0.56–0.91]`**, lowest `χ² = 5.01`), `SLSN-I` (`15.6%`, `χ² = 7.05`, viable pre-peak from `z ~ 0.3–0.8`), `SN Ic` (`8.6%`, `z = 0.17`), `SN II-P` (`7.2%`, `z = 0.16`, and `z = 0.56, χ² = 3.84` in native-NIR `snana-2004hx`), `SN II-hot` (`7.0%`, `z = 0.54 [0.07–1.08]`), and **`SN Ia`** (`5.6%`, `χ² = 6.36`, **`z = 0.62 [0.53–0.76]`**, `-12.9 d` pre-peak, zero NIR extrapolation).
  - **Consistently disfavored in `v19`:** Only `SN Ib` (`Δln Z = −6.04`, `χ² = 13.2`) and `SN Ic-BL` (`v19-1998bw`, `Δln Z = −19.4`, `χ² = 33.1`; note native-NIR `nugent-hyper` fits at `z = 0.29`, `χ² = 6.50`).
  - **Sensitivity & diagnostics:** Redshifts of `v19` Type II/Ic templates depend strongly on the assumed NIR tail slope (`α = 2 → 4` shifts `II-L` from `z = 1.01` to `0.45`), whereas `SN IIn` (`z = 0.70–0.82`) and native-NIR `SN Ia` (`z = 0.62–0.67`) are stable. Rest-frame NUV (`< 3400 Å`) Fe-peak line blanketing **decisively rules out normal `SN Ia` at `z ≥ 1.0`** (`F062/F087 = 0.17–0.74`, `χ² = 24.6–88.6`). At `z = 0.40–0.45`, `SALT3-NIR` is disfavored by combined 7-band shape (`χ² = 11.2–12.3`) + sub-luminous `M_B = −17.1 to −17.6` (with only a `1.6σ` single-color `F062/F087` tension).

![Phases 1 and 2 audited host photo-z and NIR-marginalized sncosmo classification](findings/followups/roman-j034145-472204-sn/assets/psf-photometry-prism-and-sn-modeling/phase1_2_host_sncosmo.webp)

### 3. 3-Seed Physical Forward Models, Identifiability Audit & Posterior-Predictive Follow-Up
- **Engine evidences (`phase3_physical_models.py`, `3` seeds × `nlive = 350`, `walks = 25`):** 4D Thermal Photosphere (`ln Z = −41.58 ± 0.18`, `χ² = 7.01`), Piro+21 Shock-Cooling (`−41.66 ± 0.19`, `χ² = 7.04`), Magnetar (`−42.57 ± 0.27`, `χ² = 7.00`), and Arnett $^{56}\text{Ni}$ (`−42.76 ± 0.23`, `χ² = 7.08`). Bayes factors across engines are `|Δln Z| ≤ 1.1` (mild/inconclusive preference).
- **3-Seed Identifiability Audit (mean ± seed SD, verbatim from `phase3_physical_results.json`):**
  - **Data-constrained:** `log10(R_ph/cm) = 14.62–14.74` (`S = +0.72±0.04` to `+0.93±0.01`, `KL = 0.61–1.48`; `S = 0.98–1.00` at fixed $z$), low host dust `A_V,host ≤ 0.37–0.60 mag` (`S = +0.66` to `+0.81`, `KL = 0.12–0.28`), engine-specific `t_exp,obs` (`Piro+21: 3.8–9.4 d`, `Arnett: 3.3–13.3 d`, `Magnetar: 3.9–13.1 d`; `S = +0.63` to `+0.79`), and engine-conditional `z` (`Arnett: 0.16–0.63`, `Magnetar < 1.0`).
  - **Partially constrained / Prior-dominated (not claimed as measurements):** free-engine `z` (`M0: S = +0.19±0.10, KL = 0.07`), `M_env / R_env / v_t / P_0 / B_14 / v_ej` (`S = +0.17` to `+0.42`), Arnett `log10(M_ej)` (`S = −0.04±0.05, KL = 0.03`), and shock-cooling `log10(M_Ni)` (`S = +0.03±0.03, KL = 0.01`).
- **Joint Posterior-Predictive Follow-Up (`phase4_forward_predictions.py`, 160 draws + verified MAP `χ²` match `≤ 0.10`, native template coverage gated `≥ 50%`):**
  - **Actionable `+30 d` (`2026-12-17`) / `+45 d` (`2027-01-01`) `F062` & `(F062 − F158)` 16–84% bands:** Early-rise `SLSN-I` / `TDE` toy models brighten to `20.2–21.6 AB` (`−0.5 to −0.7`, testable from small 1–2 m telescopes!); `SN Ia` (`z = 0.62`) peaks bright at `23.25 [22.74–23.81]` (`−1.32`) then fades to `24.32` (`−0.32`); `SN IIn` (`z = 0.76`) declines `24.74 [24.31–25.02]` (`−0.25`) → `25.62` (`+0.21`); `SN II-L` / `II-hot` medians cool and fade to `25.5–25.6` → `26.2–26.6 AB` (`+0.8 to +1.8`), though their lower-$z$ tails still overlap `SN Ia`/`IIn` in 16–84% brightness bands — so spectroscopy (or multi-epoch color decline + host photo-$z$) is required for definitive classification.

![Phase 3 audited corner plot (full L_sc + L_ni) and 3-seed identifiability audit](findings/followups/roman-j034145-472204-sn/assets/psf-photometry-prism-and-sn-modeling/phase3_corner_audit.webp)
