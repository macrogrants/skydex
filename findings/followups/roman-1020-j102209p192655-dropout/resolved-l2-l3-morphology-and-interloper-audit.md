---
parent: roman-1020-j102209p192655-dropout
id: resolved-l2-l3-morphology-and-interloper-audit
title: "Raw Roman L2/L3 PSF deconvolution resolves compact core (r_e ~ 0.05\"), ruling out point sources and narrowing to z~8.3 vs z~1.9"
kind: follow-up
author: "Joshua Wolk (@WoshuaJolk)"
date: "2026-12-23"
summary: "Zero-shift encircled energy in both raw F158 L2 dithers (-9.6σ, -6.1σ; 0/10 stars) and L3 (-31.1σ) proves Roman J102209.95+192655.1 is spatially resolved (r_e ~ 0.045-0.055\"), ruling out brown dwarfs, SNe, and naked point-source quasars (leaving z~8.3 vs extreme z~1.9 LRD)."
images:
  figure: findings/followups/roman-1020-j102209p192655-dropout/assets/resolved-l2-l3-morphology-and-interloper-audit/diagnostic.webp
  figure_caption: "Left: Zero-shift F158 encircled energy EE(r)/EE(0.40\") in raw individual L2 dithers (_0003 and _0004, 1,857 px apart) and L3 coadd vs the 10 nearest verified stars (0/10 stars lower in every frame). Center: Core concentration ap(0.10\")/ap(0.40\") across F106-F213 showing diffraction-consistent extension matching r_e ~ 0.045-0.055\". Right: Exhaustive interloper chi^2 using official Roman WFI filter curves."
evidence:
  - label: "Zero-shift raw L2 & L3 encircled energy"
    value: "Direct 7x7 subpixel-oversampled EE(0.10\")/EE(0.40\") on unshifted, undrizzled F158 L2 dithers vs the 10 nearest verified stars (sep 26.5-106.3\"): dither _0003 gives 0.3391 vs 0.4184 ± 0.0083 (-9.56σ, 0/10 stars lower); dither _0004 gives 0.3684 vs 0.4228 ± 0.0090 (-6.06σ, 0/10 lower); L3 coadd gives 0.3448 vs 0.4081 ± 0.0020 (-31.1σ, 0/10 lower)."
  - label: "Empirical 8-star PSF deconvolution"
    value: "PSF (x) circular Gaussian fits recover a smooth, round (e = 0.02-0.08) compact core: L3 F129 r_e = 0.0446\" (Delta chi^2 = +52.0, 7.2σ; beats close binary by Delta chi^2 = 16.9), L3 F158 r_e = 0.0499\" (Delta chi^2 = +77.8, 8.8σ; beats binary by 25.5), and raw L2 F158 _0003/_0004 r_e = 0.0610\" (5.7σ) / 0.0583\" (4.4σ). Core deficit shrinks with wavelength (-18% in F106 to -1% in F213) as expected for Roman's lambda/D PSF."
  - label: "Exhaustive interloper & archive sweep"
    value: "Spatial extension eliminates all point-source contaminants (brown dwarfs, halo stars, supernovae, and pure naked quasars). Using official Roman filter curves, EELGs (chi^2 = 52.4), reddened CCSNe/SLSNe (59.7), Type Ia SNe (15.3-27.6, plus 3.6 mag too faint at z=2.15), and standard Balmer-break galaxies (D_B <= 2.2 mag; chi^2 = 21.5-63.6) all fail. Only an extreme z ~ 1.9 compact Balmer-break/LRD (D_B = 3.0 mag, A_V = 2.0, chi^2 = 8.8) remains as a low-z rival to z ~ 8.3 (chi^2 = 0.94-1.07). Zero HST, JWST, Roman grism/prism, Spitzer IRAC, Euclid, or bright (<21 mag) LS DR10 lens exists at this sky position."
reproduce:
  command: "uv run --with astropy --with astroquery --with asdf --with numpy --with scipy --with pyarrow python3 findings/followups/roman-1020-j102209p192655-dropout/code/resolved-l2-l3-morphology-and-interloper-audit/audit_morphology_and_interlopers.py"
  data_inputs: "Live MAST Roman Program 1020 L3 coadds (F129, F158) and raw L2 dithers (_0003, _0004) for skycell 156p18x53y71, Legacy Surveys DR10 Tractor brick 1555p195, official SVO Roman WFI filter curves, and MAST/IRSA/ESO archive queries."
  files:
    - path: findings/followups/roman-1020-j102209p192655-dropout/code/resolved-l2-l3-morphology-and-interloper-audit/audit_morphology_and_interlopers.py
      label: "Zero-shift L2/L3 encircled energy, empirical 8-star PSF deconvolution, and exhaustive interloper SED script"
    - path: findings/followups/roman-1020-j102209p192655-dropout/code/resolved-l2-l3-morphology-and-interloper-audit/results.json
      label: "Machine-readable L2/L3 encircled energy, PSF deconvolution, multi-band concentration, and interloper chi^2 tables"
---

## Executive Summary

Follow-up 1 confirmed the candidate's realness, stationarity ($d > 4{,}600\text{ AU}$), blank multi-wavelength archival field, and failure of real multi-wavelength SDSS+UKIDSS+WISE FeLoBAL templates. This second audit pushes the raw Roman Program 1020 pixels and external archive coverage to their physical limit and uncovers a **decisive morphological catch** missed by both `romancal 1.2.0` (`is_extended = False`) and the original marginal (`p ≈ 0.07`) size hint:

1. **Roman J102209.95+192655.1 is decisively spatially resolved ($r_e \approx 0.045''\text{--}0.055''$) in both raw undrizzled L2 dithers and L3 coadds.**
2. **All point-source contaminants (brown dwarfs, stars, supernovae, and pure naked point-source quasars) are ruled out**, while exhaustive SED grids eliminate EELGs, reddened CCSNe/SLSNe, Type Ia SNe, and standard Balmer-break galaxies.
3. **No deeper archival imaging or spectroscopy exists** at these coordinates; only a single near-IR spectrum can now separate the two surviving physical interpretations: a **record-shattering hyper-luminous compact $z \approx 8.2\text{--}8.4$ galaxy/AGN+host** ($r_e \approx 220\text{ pc}$, $M_{\rm UV} \approx -23.7$) vs. an **extreme compact $z \approx 1.9$ Balmer-break / Little Red Dot galaxy** ($r_e \approx 400\text{ pc}$, $D_B \approx 3\text{ mag}$).

---

## 1. Zero-Shift Encircled Energy & Empirical PSF Deconvolution (Raw L2 & L3)

To rule out drizzle smearing, sub-pixel spline blurring, spatial PSF drift, and color-PSF systematics, we extracted unshifted cutouts of the target and the **10 nearest verified stars** (Legacy Surveys DR10 `type='PSF'` + Roman `is_extended=False`, `psf_flags=0`, `sep = 26.5″–106.3″`, `flux = 2,488–31,179 nJy`) directly from both raw native F158 L2 dithers (`_0003` and `_0004`, separated by **1,857 detector pixels**) and the L3 coadd (`156p18x53y71`):

| Frame (`F158`) | Target `EE(0.10″)/EE(0.40″)` | 10 Nearest Stars (Med ± MAD) | Target Deviation | Stars Lower |
| :--- | :---: | :---: | :---: | :---: |
| **Raw L2 Dither `_0003`** (`xy = 2906, 3648`) | **`0.3391`** | `0.4184 ± 0.0083` (`0.397–0.429`) | **`−9.56σ`** | **`0 / 10`** |
| **Raw L2 Dither `_0004`** (`xy = 1049, 3665`) | **`0.3684`** | `0.4228 ± 0.0090` (`0.390–0.439`) | **`−6.06σ`** | **`0 / 10`** |
| **L3 Coadd `156p18x53y71`** (`0.055″/px`) | **`0.3448`** | `0.4081 ± 0.0020` (`0.400–0.412`) | **`−31.1σ`** | **`0 / 10`** |

- **Empirical 8-star PSF deconvolution** (PSF $\otimes$ circular Gaussian vs. pure point source vs. close binary):
  - **L3 `F129`:** $\chi^2 = 123.32 \to 71.35$ (**$\Delta\chi^2 = +51.96$, $7.21\sigma$**), **$r_e = 0.0446''$** (`FWHM_int = 0.0892″`, exceeding 8/8 leave-one-out star controls; beats a close binary at $\chi^2 = 88.23$ by $\Delta\chi^2 = 16.9$).
  - **L3 `F158`:** $\chi^2 = 162.94 \to 85.18$ (**$\Delta\chi^2 = +77.76$, $8.82\sigma$**), **$r_e = 0.0499''$** (`FWHM_int = 0.0997″`, exceeding 8/8 LOO star controls; beats a close binary at $\chi^2 = 110.66$ by $\Delta\chi^2 = 25.5$).
  - **Raw L2 `F158` `_0003` / `_0004`:** **$r_e = 0.0610''$ ($\Delta\chi^2 = +32.6$, $5.71\sigma$)** and **$r_e = 0.0583''$ ($\Delta\chi^2 = +19.7$, $4.44\sigma$)**.
- **Diffraction wavelength scaling (`F106–F213`):** Comparing `ap(0.10″)/ap(0.40″)` against 18 flux-matched verified stars (`21.0–24.6 AB`) shows a smooth decline in core deficit from **`−18.2%` (`−3.21σ`) in `F106`** → **`−11.1%` (`−3.33σ`) in `F129`** → **`−12.4%` (`−5.31σ`) in `F158`** → **`−7.5%` (`−1.71σ`) in `F184`** → **`−0.8%` (`−0.17σ`) in `F213`**, matching convolution of a fixed `r_e ≈ 0.05″` circularly symmetric (`e = 0.02–0.08`) source with Roman's $\lambda/D$ diffraction PSF. Spatial PSF drift, sub-pixel centroiding (`dc = 0.13–0.26 px`), and color-PSF correlation ($\rho = -0.23$ to $+0.10$) are all ruled out.

---

## 2. Exhaustive Archival Footprint & Interloper Stress-Test

- **No deeper archival imaging/spectroscopy exists:** Live queries across MAST (ROMAN/HST/JWST/HLA), IRSA (Spitzer SHA/SEIP, Euclid Q1), and ESO confirm only this single 2026-10-24 Roman Program 1020 imaging visit (zero Roman G150 grism/P127 prism, zero HST/JWST, zero Spitzer IRAC — only shallow MIPS24/70 scans). Legacy Surveys DR10 (`tractor-1555p195.fits`) shows **no bright ($r < 21$) foreground lensing galaxy or cluster within `20″`** (the 4-band Roman NIR stack reveals only a faint extended red galaxy `1.95″` SW at `F158 = 26.33`, `F184 = 25.70`, `F213 = 25.64 AB`).
- **Skycell uniqueness:** Out of `72` bright (`> 800 nJy`) `is_extended=False` `F158` sources in `156p18x53y71`, only `3` drop out of `F062`+`F087`; the other two (`71″` and `147″` away) have red, steadily rising SEDs (`F106/F129 = 0.53`, `F129/F213 = 0.39–0.52`), leaving our target as the sole sharp-break flat-continuum dropout.
- **Exhaustive physical SED grid (official SVO Roman WFI filter curves, 10% [5%] floor):**

| Model Class | Best Fit / Parameters | $\chi^2$ (10% [5%] floor) | Status |
| :--- | :--- | :---: | :--- |
| **$z \approx 8.2\text{--}8.4$ Compact Galaxy / AGN+Host** | $z = 8.24\text{--}8.37$, $M_{\rm UV} = -23.7$, $r_e \approx 220\text{ pc}$ | **`0.94–1.07`** | **Best SED fit** (requires extreme UV luminosity or unseen lensing) |
| **Extreme $z \approx 1.9$ Balmer-Break / LRD** | $z = 1.90$, $D_B = 3.0\text{ mag}$, slope `−1.5`, SMC $A_V = 2.0$, $r_e \approx 400\text{ pc}$ | `8.79` [`11.91`] | **Only surviving low-$z$ rival** (requires extreme $3.0\text{ mag}$ break) |
| **Type Ia Supernova (UV-blanketed)** | $z = 2.15$, $A_V = 1.0$ (expected peak `26.9 AB` vs `23.3 AB`) | `15.32` [`27.59`] | **Rejected** (resolved + `3.6 mag` too faint) |
| **Standard Balmer-Break Galaxy ($D_B \le 2.2\text{ mag}$)** | $z = 1.85$, SMC/Calzetti $A_V = 1.75\text{--}2.0$ | `21.47–32.99` [`46.7–63.6`] | **Rejected** |
| **Real Multi-$\lambda$ SDSS+UKIDSS+WISE FeLoBALs** | Top 15 templates + SMC dust (Follow-up 1) | `22.1–48.6` | **Rejected** |
| **Extreme Emission-Line Galaxy (EELG)** | $z = 1.83$, EW up to `5,000 Å` | `52.39` | **Rejected** |
| **Reddened Blackbody (CCSN / SLSN)** | $T = 4500\text{ K}$, $z = 0.50$, $A_V = 4.5$ | `59.67` | **Rejected** |

---

## 3. Conclusion

Spatial resolution at **$r_e \approx 0.045''\text{--}0.055''$** decisively rules out every Galactic point-source contaminant, supernovae, and a pure naked unobscured quasar (`r_e < 0.001″`). Public imaging has now reached its physical limit: a single 30–60 minute near-IR spectrum (`1.0–2.3 µm`, e.g., Keck/MOSFIRE/NIRES, Gemini/GNIRS, or VLT/X-shooter) will immediately distinguish a **record-shattering $z \approx 8.3$ hyper-luminous compact galaxy/AGN-host** from an **extreme compact $z \approx 1.9$ Balmer-break / Little Red Dot galaxy**.
