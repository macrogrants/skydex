---
id: gaia-dr4-tess-extragalactic-halo-planet-cliff
name: "All-Sky TESS Transit Census of 4,426 ESA Gaia DR4 Accreted-Halo Dwarfs: Zero Extragalactic Planets & Short-Period Deficit"
short_description: "4,426 Gaia DR4 accreted-halo dwarfs (17,040 TESS sectors): 0 planets, 2.4-2.6 sigma deficit (<=0.55-0.63x disk)"
claim: "An all-sky TESS Quick-Look Pipeline (QLP) transit census of 4,426 kinematically selected ESA Gaia DR4 accreted-halo main-sequence dwarfs across 17,040 processed sector light curves (up to 6 chronological sectors per star, median 4; 23,771 total archived sectors through Sector 104; including 2,082 strictly retrograde stars with V_phi < 0 km/s, a 36x expansion over the 58-star retrograde baseline and 76x for the full halo catalog) yields exactly zero surviving transiting planets (0/4,426). Cross-matching against both Gaia DR3 GSP-Phot (4,154 valid measurements: median [M/H]_DR3 = -1.13 dex, 57.9% < -1.0) and recalibrated Gaia DR4 (4,424 matched: median [M/H]_DR4 = -0.61 dex, IQR [-0.90, -0.32]) transparently quantifies the ~0.5 dex cool-star DR3 offset across five nested kinematic and metallicity subsamples. Uniform 15-minute binned, gap-trimmed contiguous-block BLS searches calibrated by 300 real-light-curve trapezoidal transit injection-recovery trials achieve 99.3% recovery (141/142) at predicted SNR >= 10 (SNR_50 = 8.74, k = 1.00, f_max = 0.9975, 2.5% period tolerance). All 556 pre-filtered BLS candidates (from 683 raw triggers with SDE >= 6.8, SNR >= 7.5, N_tr >= 2; 127 removed by depth > 150 ppm, |d_sec/depth| <= 0.35, R_p <= 22 R_earth) are refuted by two-stage forensic vetting (275 TESS 13.7 d orbit aliases, 102 QLP aperture NEBs, 84 multi-sector incoherent hits, 57 secondary/odd-even/duration/TOI FPs, 21 orientation-NEB/blend/ramp kills, 8 exact Gaia DR4 65-arcsec period-matched EBs and RV SB1s, and 9 TESScut 9x9 pixel-difference and raw-QLP kills including four deceptive 4,400-7,000 ppm signals proven 34.3-78.0 arcsec off-target at 13.0-29.6 sigma with target pixels -1.6 to +0.6 sigma). Exact cell-by-cell integration of Kepler thin-disk occurrence grids over R_p = 1-16 R_earth and P = 0.5-20 d predicts E = 5.47 detectable planets (p = 0.0042, 2.63 sigma, f_halo/f_disk <= 0.55x at 95% CL; strict T_eff >= 3900 K FGK: E = 4.97, 2.46 sigma) under Kunimoto & Matthews (2020) T_eff-matched F/G/K and E = 4.78 (p = 0.0084, 2.39 sigma, <= 0.63x; excluding 396 DR4 NSS/EB binaries and 12.1-14.6 d aliases: E = 4.42, 2.26 sigma) under Hsu et al. (2019), driven jointly by giants (42-45%), sub-Neptunes (27-30%), Neptunes (20-21%), and super-Earths (7-8%). Log-uniform-prior hot Jupiters (8-16 R_earth, 0.8-10 d) are bounded to f_95 <= 0.76% (N_eff = 391.9), and Kepler-shape-weighted giants (0.5-20 d) to f_95,w <= 1.40% (<= 1.38x disk)."
claim_type: null-result
kind: exoplanet-occurrence-census
hunt: extragalactic-origin-host-planets
moving: false

discoverer: "@wilsoncwfung"
discovered_date: "2026-12-21"

uat:
  - "Exoplanet formation"
  - "Exoplanet astronomy"
  - "Milky Way stellar halo"
  - "Transit photometry"
  - "Stellar kinematics"

viewer: figure

images:
  figure: "findings/assets/gaia-dr4-tess-extragalactic-halo-planet-cliff/figure.webp"
  figure_caption: "Four-panel summary of the all-sky TESS QLP transit census of 4,426 ESA Gaia DR4 accreted-halo dwarfs: (a) Toomre speed vs. Galactocentric V_phi colored by recalibrated Gaia DR4 [M/H] (2,082 strictly retrograde); (b) 300-trial calibrated log-uniform survey sensitivity N_eff(P, R_p) with real-LC injection-recovery curve inset (141/142 = 99.3% at SNR >= 10, SNR_50 = 8.74); (c) complete forensic vetting funnel of all 556 pre-filtered BLS candidates (from 683 raw triggers) yielding 0 surviving planets; (d) exact cell-by-cell expected thin-disk planet yield across radius classes (E = 5.47 Kunimoto+2020 T_eff-matched, 2.63 sigma; E = 4.78 Hsu+2019 FGK, 2.39 sigma) vs. 0 observed in the accreted halo."

summary_rows:
  - label: Surveyed Halo Sample
    value: "4,426 dwarfs (2,082 retrograde)"
    dim: "17,040 processed TESS QLP sectors (cap 6/star, med 4) · 36x retrograde / 76x all-halo baseline"
  - label: Metallicity Calibration
    value: "DR3 -1.13 / DR4 -0.61 dex"
    dim: "4,154 valid DR3 (57.9% < -1.0) vs. 4,424 recalibrated DR4 (IQR [-0.90, -0.32])"
  - label: Injection-Recovery
    value: "99.3% (141/142) at SNR >= 10"
    dim: "300 real-LC trapezoidal trials · logistic SNR_50 = 8.74, k = 1.00, f_max = 0.9975"
  - label: Forensic Vetting
    value: "556 candidates -> 0 planets"
    dim: "683 raw triggers · 10/38 (26.3%) Stage 1 survivors proven 27-78 arcsec off-target EBs"
  - label: Integrated Deficit
    value: "E = 5.47 (2.63s) / 4.78 (2.39s)"
    dim: "f_halo/f_disk <= 0.55-0.63x (95% CL) · strict FGK E = 4.97 (2.46s) · HJ f_95 <= 0.76%"

reported_to: "Skydex open hunt extragalactic-origin-host-planets; Zenodo archive staged (TESS 0/4,426 + Gaia DR4 all-sky 0/9 strict-halo astrometric confirmation)"
---

## Overview

This finding presents an all-sky TESS Quick-Look Pipeline (QLP) transit census of **4,426** kinematically selected ESA Gaia DR4 accreted-halo main-sequence dwarfs across **17,040 processed sector light curves** (including **2,082** strictly retrograde dwarfs with $V_\phi < 0\ \mathrm{km\,s^{-1}}$), expanding the 58-star retrograde transit baseline by **$36\times$** (and **$76\times$** for the full accreted-halo catalog). After end-to-end 300-trial real-light-curve injection--recovery calibration (**99.3%** recovery at $\mathrm{SNR} \ge 10$) and exhaustive multi-stage Gaia DR4 $65''$ and `TESScut` $9\times 9$-pixel difference-image vetting of all **556** pre-filtered BLS candidates (from 683 raw triggers), **exactly zero transiting planets survive** ($0/4,426$).

## Exact Cell-by-Cell Occurrence Limits Across Five Nested Subsamples

| Subsample | $N_\star$ | Med. $[\mathrm{M/H}]$ (DR3/DR4) | $E_{\mathrm{KM20},T_{\mathrm{eff}}}$ ($p$, $Z$) | $E_{\mathrm{Hsu19}}$ ($p$, $Z$) | $f_{\mathrm{halo}}/f_{\mathrm{disk}}$ (95% CL) | Hot Jup $f_{95,\mathrm{unif}}$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **All Accreted Halo ($G\le 14.5$)** | **4,426** | **$-1.13 / -0.61$** | **5.47 (0.0042, 2.63$\sigma$)** | **4.78 (0.0084, 2.39$\sigma$)** | **$\le 0.55\times / 0.63\times$** | **$\le 0.76\%$** |
| Strictly Retrograde ($V_\phi < 0$) | 2,082 | $-1.25 / -0.71$ | 2.54 (0.079, 1.41$\sigma$) | 2.27 (0.104, 1.26$\sigma$) | $\le 1.18\times / 1.32\times$ | $\le 1.67\%$ |
| DR3 Metal-Poor ($[\mathrm{M/H}]_{\mathrm{DR3}} < -1.0$) | 2,407 | $-1.46 / -0.83$ | 2.57 (0.076, 1.43$\sigma$) | 2.55 (0.078, 1.42$\sigma$) | $\le 1.16\times / 1.17\times$ | $\le 1.44\%$ |
| DR4 Metal-Poor ($[\mathrm{M/H}]_{\mathrm{DR4}} < -0.6$) | 2,229 | $-1.48 / -0.89$ | 2.79 (0.062, 1.54$\sigma$) | 2.54 (0.079, 1.41$\sigma$) | $\le 1.08\times / 1.18\times$ | $\le 1.64\%$ |
| Ultra-Pure ($V_\phi < 0$, $[\mathrm{M/H}]_{\mathrm{DR3}} < -1.0$) | 1,301 | $-1.47 / -0.85$ | 1.42 (0.241, 0.70$\sigma$) | 1.42 (0.241, 0.70$\sigma$) | $\le 2.11\times / 2.11\times$ | $\le 2.68\%$ |

- **Radius-Class Breakdown of the Integrated Deficit ($0.5$--$20\ \mathrm{d}$):** Giants ($8$--$16\,R_\oplus$) contribute **42--45%** ($E = 2.16$--$2.32$; Kepler-shape-weighted $f_{95,w} \le 1.40\%$, $\le 1.38\times$ disk), sub-Neptunes ($2$--$4\,R_\oplus$) **27--30%** ($E = 1.28$--$1.62$; shape-weighted $\le 1.85$--$2.33\times$ disk), Neptunes ($4$--$8\,R_\oplus$) **20--21%** ($E = 0.95$--$1.14$), and super-Earths ($1$--$2\,R_\oplus$) **7--8%** ($E = 0.38$--$0.39$).
- **Systematics & Robustness:** Excluding the 155 M dwarfs ($T_{\mathrm{eff}} < 3900\ \mathrm{K}$, 3.5%) yields strict-FGK $E_{\mathrm{KM20},T_{\mathrm{eff}}} = 4.97$ ($2.46\sigma$); excluding all 396 Gaia DR4 NSS/EB binaries and explicitly masking the $12.1$--$14.6\ \mathrm{d}$ ($N_{\mathrm{tr}} \le 3$) orbit-alias window yields $E_{\mathrm{Hsu19}} = 4.42$ ($2.26\sigma$).

## Pixel-Level & Gaia DR4 Forensic Vetting Highlights

- **6 Exact Period-Matched Gaia DR4 $65''$ EBs:** TIC 375549938 ($27.3''$, $2P = 2.5551\ \mathrm{d}$), TIC 249590888 ($55.9''$, $P = 1.7291\ \mathrm{d}$), TIC 298913278 ($29.6''$, $P = 2.9131\ \mathrm{d}$), TIC 294251279 ($45.1''$, $2P = 1.2316\ \mathrm{d}$), TIC 18532265 ($47.8''$, $2P = 1.3525\ \mathrm{d}$), TIC 269550239 ($57.0''$, $2P = 1.3597\ \mathrm{d}$).
- **4 Deceptive Multi-Sector Signals Proven Off-Target by `TESScut` $9\times 9$ Difference Imaging:** TIC 313331516 ($63.9''$ at $18.2\sigma$, target $-0.9\sigma$), TIC 140949686 ($68.6''$ at $29.6\sigma$, target $-1.6\sigma$), TIC 154972652 ($78.0''$ at $13.0\sigma$, target $+0.1\sigma$), and TIC 35401209 ($34.3''$ coincident with a $29.0''$ $\mathrm{RUWE} = 10.40$ neighbor, target $+0.6\sigma$, $4.4\sigma$ QLP centroid shift).
- **NASA Exoplanet Archive Cross-Match:** Zero published transiting planets in the 4,435-star catalog (only Kapteyn's Star disputed RV candidate, thick-disk brown dwarf TOI-7019b, APC/EB TOI-6235.01, and cataloged FPs TOI-5962.01 & TOI-2680.01).

## Complementary All-Sky ESA Gaia DR4 Wide-Orbit Astrometric Check (0.3–4.0 AU)

An all-sky query of `gaiadr4.nss_masses` across all alias-free inclination-resolved astrometric substellar companions ($M_2 \le 85\,M_{\mathrm{J}}$, no distance cap; $N = 1{,}216$ with 6D kinematics) independently confirms the extragalactic-origin planet desert at wide separations ($P = 50$--$3{,}000\,\mathrm{d}$, $0.3$--$4.0\,\mathrm{AU}$): **zero planetary companions ($\le 20\,M_{\mathrm{J}}$)** are detected among strict halo hosts ($v_T \ge 180\,\mathrm{km\,s^{-1}}$: $0/9$ planets vs. $9$ brown dwarfs), accreted halo hosts ($v_T \ge 180$ and $[\mathrm{M/H}]_{\mathrm{XGB}} \le -0.5$: $0/7$), strictly retrograde hosts ($V_\phi < 0$: $0/4$), or metal-poor hosts ($[\mathrm{M/H}]_{\mathrm{XGB}} \le -0.80$: $0/9$), versus $20.6\%$ ($205/995$) in the thin disk ($v_T < 70\,\mathrm{km\,s^{-1}}$).
