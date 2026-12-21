---
parent: ngc-3621-hsc-44261340-fade
id: vlt-spitzer-jwst-bolometric-collapse
title: "Archival VLT, Spitzer, Gemini, HST and JWST data confirm a 4-8x bolometric collapse of a dusty RSG in a 12-20 Myr OB region"
kind: follow-up
author: "Joshua Wolk (@WoshuaJolk)"
date: "2026-12-18"
summary: "Independent archival reduction of VLT, Spitzer, CTIO, Gemini, HST and JWST data confirms a 4-8x bolometric collapse (~5.1e4 Lsun dusty RSG -> 9.9e3 Lsun at ~300 K) in a ~12-20 Myr OB region, and rules out late-time SN H-alpha or exposed hot cores."
evidence:
  - label: VLT/ISAAC J/H/Ks (1.25-2.15 um)
    value: "2000.2 Ks (+14.0σ, ~31 uJy) & 2004.0 J/H/Ks (+30.9σ J=3.59 uJy, +10.0σ H=8.61 uJy, +14.9σ Ks=9.0±2.9 uJy); completely vanished by 2012.9-2013.0 Ks (central pixel 2013/2004 = +0.02)"
  - label: Spitzer IRAC 3.6/4.5 um (41 epochs)
    value: "2004 SINGS minus 2014-2019 SPIRITS: +9.45±1.41 uJy (+7.0σ vs field peaks, 0.12\" offset) at 3.6 um and +7.82 uJy (+6.8σ) at 4.5 um; 2014-2019 Warm SPIRITS flat after 2016 (no Mira pulsations) with a faint ~2.9σ 2014-15 decaying tail"
  - label: JWST/MIRI core photometry (2024.45)
    value: "F770W = 8.2±1.5 uJy (9.1σ core peak, r=0.052\"); F2100W = 24.2±3.3 uJy (7.3σ at r=0.25\", r=0.16\"); consistent across r=0.25-0.75\" and centered on the vanished star rather than the 0.285\" N neighbor"
  - label: 7-band SED & bolometric collapse
    value: "Pre-fade (2003-2004, 7 bands, d=6.64 Mpc): dusty RSG (T_eff~3510 K, A_V~2.0, 1150 K dust wind, L_tot~5.1e4 Lsun, log L=4.71; Δχ²=-8.3 vs bare BB); Post-fade (2024 MIRI): T_d=296±17 K, L_post=9,850±1,120 Lsun (log L=3.99±0.05, invariant to β=0-1.5)"
  - label: Local OB environment & post-fade UV/H-alpha/2026 NIR nulls
    value: "5 NUV/B OB stars within 50 pc (M_B=-4.86 to -4.67, ~12-20 Myr); 2019 F275W>27.12 & F336W>27.02 AB; 2025 F657N L(H-alpha)<1.67e35 erg/s (-0.09σ); 2026.1 Gemini F2 J/H/Ks nulls (+0.58σ/+0.23σ/+1.00σ, J>20.2, H>19.4, Ks>18.9)"
---

## Summary
An archival multi-observatory audit of **`ngc-3621-hsc-44261340-fade`** (`RA = 169.553735`, `Dec = -32.828286`, NGC 3621, $d = 6.64\text{ Mpc}$, $\mu = 29.11$, MW $E(B-V) = 0.071$) combines **ESO VLT/ISAAC $J, H, K_s$ (`1.25–2.15 μm`)**, **41 epochs of Spitzer SINGS + SPIRITS `IRAC1`/`IRAC2` (`3.6`/`4.5 μm`)**, **2009–2011 VLT/FORS2, Gemini/GMOS-S, and CTIO/NEWFIRM mid-gap checks**, **HST `F435W/F555W/F814W` (2003), `F275W/F336W` (2019), and `F658N/F657N` Hα (2001, 2025)**, **PSF-matched 2024 JWST/MIRI `F770W`/`F2100W` core photometry**, and **2026.10 Gemini South `FLAMINGOS-2` `J/H/Ks`**. Together with the parent entry's 1999 VLT/FORS1 and 2003/2023 HST/ACS measurements, these data establish a **5-observatory disappearance across 0.54–4.5 μm** between **2004.4 and 2012.9** (probably by [April 2011](https://skydex.org/ngc-3621-hsc-44261340-fade#followup-faded-by-april-2011)) of a dusty, mass-losing red supergiant residing in a **~12–20 Myr OB star-forming region**, leaving behind a compact `~300 K` dusty mid-IR remnant at **4–8× lower bolometric luminosity** with zero post-fade UV, Hα, or 2026 NIR recovery — a close analog to `M31-2014-DS1` and `NGC 6946-BH1`, with no prior counterpart in TNS, SPIRITS, CRTS, ASAS-3, or the literature.

## 1. VLT/ISAAC $J, H, K_s$ (2000–2013): Bright Dusty Progenitor in 2000–2004, Vanished by 2012.9–2013.0
Sky-subtracted ESO VLT/ISAAC stacks (`2000-03-22` $K_s$, `2004-01-13` $J, H, K_s$ using same-night off-field pointings as pixel-space detector-sky templates, and `2013-01-01` $K_s$, 9–12 frames) were star-registered to 2003 HST/ACS `F814W` via 106+ matched field stars (median astrometric residual `0.02″`) and calibrated via 42 field stars plus 2MASS PSC stars in the ISAAC field (`ZP_Ks(r=3.5 px) = 23.52` in 2004.0, seeing `0.37″`):

- **2000.2 (`ISAAC Ks`):** `+14.0σ` point source at `d = (+0.01″, +0.03″)` (`r = 0.03″`) from the 2003 HST position, `K_s ≈ 18.3 Vega` (`~31 μJy`; `+12.3σ` above 2013 at `r = 0.30″`).
- **2004.0 (`ISAAC J, H, Ks`):** Simultaneously detected across all three near-IR bands:
  - `$J$ (1.25 μm)`: `+30.9σ` peak, `J = 21.62 Vega` (`3.59 μJy`; `3.33 μJy` after subtracting the `0.285″` neighbor's `~0.47 μJy` contribution estimated from its 2003 HST $B/V/I$ SED).
  - `$H$ (1.65 μm)`: `+10.0σ` peak, `H = 20.19 Vega` (`8.61 μJy`; `8.54 μJy` neighbor-subtracted).
  - `$K_s$ (2.15 μm)`: `+14.9σ` peak at `d = (-0.01″, +0.02″)` (`r = 0.02″`), `K_s ≈ 19.67 Vega` (`9.0 ± 2.9 μJy`; `+6.1σ` above 2013 at `r = 0.30″`), giving very red neighbor-subtracted colors `(J - H)_net = +1.50` and `(H - K_s)_net = +0.55`. Note also the `~1.3 mag` $K_s$ decline from 2000.2 to 2004.0 (mirroring the `1.40×` $I$-band decline from 1999.3 to 2003.1).
- **2013.0 (`ISAAC Ks`):** Completely vanished at the progenitor's pixel (`central pixel 2013/2004 = +0.02`, `+0.13 ± 0.69 ADU/s`). The only faint `+2.4σ` residual within `0.5″` sits at `d = (-0.06″, +0.21″)`, matching the constant `0.285″` North neighbor (`[-0.064″, +0.277″]` in `checks.json`).

## 2. Spitzer IRAC 3.6 μm & 4.5 μm (2004–2019): Mid-IR Disappearance & No Mira Pulsations
All 21 `IRAC1` (`3.55 μm`) and 20 `IRAC2` (`4.49 μm`) PBCD `*_maic.fits` mosaics from IRSA SHA (2004 SINGS + 19 epochs of 2014–2019 SPIRITS) were resampled onto a common `0.6″/px` tangent grid, sub-pixel registered and gain-matched to the 2014–2019 median reference, and measured with forced `r = 1.5″` aperture photometry against field peaks and 12–35 empirical control apertures:

- **`IRAC1` (`3.55 μm`, 2004 SINGS minus 2014–2019 SPIRITS):** Symmetric, dipole-free point source centered `0.12″` from the HST target (`+5.04σ` single-pixel peak) with **`ΔF = +9.45 ± 1.41 μJy`** (`+7.03σ` vs. all 5 bright field knots in the `30″ × 30″` stamp, which average `-0.49 ± 1.41 μJy`; a `+36.9 μJy` knot cancels to `-1.7%`). Present in both independent 2004 epochs (`MJD 53152.5`: `+8.53 μJy`; `MJD 53166.1`: `+11.29 μJy`), and survives Gaussian PSF-blurring tests up to `σ = 1.0 px` (`+4.6σ` to `+6.9σ`).
- **`IRAC2` (`4.49 μm`, 2004 SINGS minus 2014–2019 SPIRITS):** Clean point source centered `0.42″` from the target (`+4.12σ` single-pixel peak) with **`ΔF = +7.82 μJy`** (`+6.79σ` vs. control apertures).
- **Warm-only SPIRITS (2014.2–2019.8, zero Cryo-vs-Warm systematics):** Completely flat after 2016 (`RMS ~ 1 μJy`), ruling out periodic Mira/AGB pulsations. Comparing 2014–2015 (7 epochs) against 2016–2019 (12 epochs) shows a faint residual fading tail in both bands (`+1.64 ± 0.64 μJy` at `3.6 μm`, `Z = +2.61σ`; `+1.30 ± 1.04 μJy` at `4.5 μm`, `Z = +1.26σ`; combined `~2.9σ`).

## 3. JWST/MIRI `F770W` & `F2100W` (2024.45) & 2026.10 Gemini `FLAMINGOS-2` Non-Recovery
- **JWST/MIRI (`2024-06-13`, `jw03707`):** Re-measuring the calibrated `i2d` mosaics with PSF-matched encircled-energy aperture curves (`r = 0.25″–0.75″`) upgrades both mid-IR detections from tentative to firm unresolved point sources centered directly on the vanished star (native WCS offsets `0.010″` in `F770W` and `0.061″` in `F2100W`, excluding the `0.285″` North neighbor):
  - **`F770W` (`7.7 μm`):** Compact **`9.1σ` core peak** at `r = 0.052″`; aperture-corrected **`8.2 ± 1.5 μJy`** (`8.2, 8.2, 8.1, 8.2 μJy` across `r = 0.25″–0.75″`).
  - **`F2100W` (`21 μm`):** Compact **`7.3σ` core detection** at `r = 0.25″` (`+5.80 ± 0.80 μJy` raw, peak at `r = 0.16″`); aperture-corrected **`24.2 ± 3.3 μJy`** (`24.2, 23.7, 24.5, 24.3 μJy` across `r = 0.25″–0.75″`).
  - **JWST footprint audit (`2024–2027`):** No other existing or scheduled Cycle 3–5 JWST visit (including `SN 2024ggi` DDT/GO PIDs `6677, 6678, 6716, 5398, 7827, 7881, 12572`, closest edge `46.9″`) overlaps our coordinates; the June 2024 `jw03707` NIRCam footprint also misses by `5.1″–7.2″`.
- **2026.10 Gemini South `FLAMINGOS-2` `J / H / Ks` (`2026-02-06/07`, `GS-2025B-FT-111`, 8.1 m):**
  - 2MASS-calibrated, star-matched (`50–115` stars) reductions of `J` (`360 s`, `FWHM = 1.05″`, `corr = +0.61`), `H` (`216 s`, `FWHM = 0.83″`, `corr = +0.40`), and clean-sky `Ks` (`168 s` sequence, `FWHM = 0.64″`, clean `y = 336` dithers free of galaxy-arm self-subtraction) are **all clean nulls**: `J` (`+0.58σ`, `3σ` limit `> 20.2 Vega` / `< 13.7 μJy`), `H` (`+0.23σ`, `> 19.4 Vega` / `< 17.7 μJy`), and `Ks` (`+1.00σ` at `r = 0.30″`, `+0.54σ` at `r = 0.60″`, `> 18.9 Vega` / `< 18.2 μJy`). This extends NIR non-recovery monitoring into **February 2026 (`13.2+ yr` after `2012.9`)**, ruling out a bright NIR recovery or return to the `2000.2` (`Ks ≈ 18.3`, `~31 μJy`) bright state.

## 4. Local OB-Association Age, Post-Fade UV / Hα Nulls, & Mid-Gap Archive Exhaustion
- **Birth environment (`2003 HST F435W/F555W/F814W` + `2019 HST F275W/F336W`):** Within `50 pc` (`1.5″`) sit **5 NUV-detected blue OB stars** (`M_B = -4.86, -4.68, -4.67`, `(B-V)_0 = -0.10 to -0.03`, `M_U = -3.95`, `M_NUV = -3.71`) and **19 NUV OB stars within `100 pc`**; our vanished star is the single most luminous red star (`M_I = -6.46`) within `100 pc`. Even the `0.285″` (`10 pc`) neighbor is a young `T ~ 5000 K`, `~3,200 L☉` (`M_V = -3.51`) supergiant. The brightest neighboring OB stars match B1–B2 giants/supergiants with turnoff age **`~12–20 Myr` (`~12–16 M☉`)**, disfavoring an old (`>50–100 Myr`) AGB population.
- **Post-fade UV (`2019-12-13` HST WFC3/UVIS `F275W` & `F336W`):** Complete nulls (`SNR = -0.27σ` and `+0.40σ`), yielding `3σ` limits **`> 27.12 AB` (`M_NUV,0 > -2.43`)** and **`> 27.02 AB` (`M_U,0 > -2.45`)** — ruling out an exposed hot post-AGB central star (`T > 15,000 K`) or unreddened O/early-B binary companion (`> 8–10 M☉`).
- **Multi-epoch Hα (`2001`, `2010`, `2025`):** Pre-fade `2001` WFPC2 `F658N` (`+1.1σ`), mid-gap `2010.19` FORS2 `H_Alpha` (`+0.6σ`), and post-fade **`2025-01-26` HST WFC3/UVIS `F657N`** (`2228 s`, registered to `0.025″`, `SNR = -0.09σ`) are all completely quiet. The 2025 `3σ` limit **`F(Hα) < 3.16 × 10^-17 erg/s/cm²` → `L(Hα) < 1.67 × 10^35 erg/s` (`< 44 L☉`)** is 6–600× fainter than typical 12–20 yr core-collapse SN remnants (`10^36–10^38 erg/s`) and photoionized post-AGB nebulae. No cataloged Chandra/XMM X-ray source lies at this position (`4XMM J111816.0-324910` is `~50″` away).
- **Mid-gap (`2004.4–2012.9`) global public-archive sweep:**
  - `2009-04-25` VLT/FORS2 `FILT_691_55` (`4000 s`, color-calibrated against 20 field stars, `r = 0.955`): mild `-2.27σ` deficit (`obs/pred = 0.58`), ruling out any `< 23 mag` outburst.
  - `2009-11-22` Gemini South `GMOS-S g` (`GS-2009B-Q-29`, reduced stack `mrgS20091122S0067_add.fits.bz2`): clean null (`SNR = -0.32σ`).
  - `2011-04-13..15` CTIO 4 m `NEWFIRM Ks` (`2011A-0139`, 7 `skysub` frames = `420 s`, `1.6″` seeing): null (`+0.5σ`), `3σ` limit `Ks > 18.4` (`< 29 μJy`), ruling out an outburst or `2000.2`-level state (too coarse in seeing for `Ks = 19.7`). A [deeper stack of 70 frames from the same run](https://skydex.org/ngc-3621-hsc-44261340-fade#followup-faded-by-april-2011) indicates that the star had probably faded by then.
  - **Exhaustion checks:** **0** overlapping science frames in `2004–2013` HST (MAST), Gemini red/NIR, Data Central/AAT (all dates, including `IRIS2`), and Subaru JVO (`Suprime-Cam`, `MOIRCS`); **0** transient detections in **CRTS** (`2005–2013`, `< 9″`) and **ASAS-3** (`2000–2009`, `< 30″`). Private/PI Magellan `PANIC`/`FourStar` holdings remain unsearched.

## 5. Pre-Fade 7-Band SED vs. Post-Fade Bolometric Luminosity
At $d = 6.64\text{ Mpc}$ (MW $E(B-V) = 0.071$ dereddened, neighbor-subtracted in $J/H$):

| Epoch / State | Wavelengths (μm) | Observed $F_\nu$ (μJy) | Model Fit | $L_{\text{bol}}$ ($L_\odot$) | $\log(L/L_\odot)$ |
|---|---|---|---|---|---|
| **Pre-fade (2003–2004)** | `0.54, 0.81, 1.25, 1.65, 2.15, 3.55, 4.49` | `0.20, 2.22, 3.33, 8.54, 9.22, 9.56, 7.89` | Single bare BB ($T = 2508\text{ K}$, $\chi^2/\text{dof} = 14.1/5$ — poor fit at $J$ & IRAC) | $3.2 \times 10^4$ | `4.51` |
| **Pre-fade (2003–2004)** | same 7 bands | same | **Dusty RSG + warm wind** ($T_{\text{eff}} \approx 3510\text{ K}$, $A_{V,\text{loc}} \approx 2.0$, $T_d \approx 1150\text{ K}$, $\chi^2 = 5.85/2$, $\Delta\chi^2 = -8.3$) | **$5.1 \times 10^4$** | **`4.71`** |
| **Pre-fade (2003–2004)** | `0.54–4.49` only | same | Model-independent 7-band trapezoidal lower bound | $\ge 2.7 \times 10^4$ | $\ge 4.44$ |
| **Post-fade (2024 MIRI)** | `7.7, 21.0` (+ 3.6/4.5 limits) | `8.2 ± 1.5, 24.2 ± 3.3` | Dust BB ($T_d = 296 \pm 17\text{ K}$, $R_{\text{BB}} \approx 175\text{ AU}$) | **$9,850 \pm 1,120$** | **`3.99 ± 0.05`** |

- The post-fade luminosity $L_{\text{post}} = 9,850 \pm 1,120\,L_\odot$ is **invariant** across dust emissivity indices $\beta = 0, 1.0, 1.5$ ($9,855, 9,802, 9,903\,L_\odot$ for $T_d = 297, 235, 213\text{ K}$) and predicts `F(3.6 μm) = 0.05 μJy`, `F(4.5 μm) = 0.46 μJy`, matching the Spitzer disappearance.
- **Physical verdict:** The data rule out a missed ordinary SN II (via 2025 `L(Hα) < 1.67 × 10^35 erg/s`), a spherical constant-$L$ dust shell (4–8× bolometric drop), Mira pulsations (flat 2016–2019 Spitzer), an exposed post-AGB core (2019 UV > 27.1 AB and 12–20 Myr OB birth region), and bright NIR recovery through February 2026 (`13.2+ yr` post-disappearance). The two remaining viable hypotheses are (1) a **failed supernova / direct collapse to a black hole** of a dusty `~12–16 M☉` red supergiant (a close twin of `M31-2014-DS1`), or (2) an **unobserved massive-star binary merger / LRN** during `2004.4–2012.9` that formed a UV- and Hα-quiet edge-on `~300 K` dusty torus beaming emission out of the line of sight. A dedicated second-epoch JWST MIRI + NIRCam observation testing whether the `~300 K` remnant continues fading monotonically will cleanly separate the two.
