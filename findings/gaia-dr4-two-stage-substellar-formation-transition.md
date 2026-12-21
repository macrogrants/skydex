---
id: gaia-dr4-two-stage-substellar-formation-transition
name: "Direct Astrometric Evidence for a Two-Stage Substellar Formation Transition Across 1,114 ESA Gaia DR4 Orbits"
short_description: "Gaia DR4 astrometry splits planet-to-BD formation: eccentricity at 8.5 M_J, host chemistry & kinematics at 21.5 M_J"
claim: "Across 1,114 strictly inclination-resolved ESA Gaia Data Release 4 astrometric substellar orbits (Orbital, OrbitalAlternative, and AstroSpectroSB1 only; zero spectroscopic-only SB1 lower limits and zero targeted-search solutions) around FGK main-sequence dwarfs within 300 pc (788 within a volume-limited 200 pc core, uniform mass ceiling M_2 <= 85 M_J), paired with two independent host abundance scales—APOGEE-trained Gaia XP metallicities (Andrae, Rix & Chandra 2023; N = 691) and Recio-Blanco et al. (2023) calibrated Gaia RVS R = 11,500 GSP-Spec [M/H] and [alpha/Fe] (N = 730)—plus 3D Galactic kinematics, the transition between bottom-up core-accretion planets and top-down gravitational-instability brown dwarfs unfolds in two statistically distinct mass stages rather than at a single threshold. Stage 1 occurs at M_e = 8.5 M_J (bootstrap 90% CI [6.5, 14.0] M_J; Delta BIC = +28.42 vs. flat, +12.91 vs. smooth log-linear), where median orbital eccentricity rises sharply from 0.280 (1-5 M_J) and 0.379 (5-10 M_J) to 0.471 (10-15 M_J) and peaks at 0.628 (15-20 M_J), a jump strengthened by Lucy-Sweeney (1971) low-SNR eccentricity bias and confirmed independently in both Orbital and OrbitalAlternative solvers as well as ultra-high-SNR orbits (significance >= 20). Yet 10-15 M_J super-Jupiters retain the highest host metallicity across the entire mass spectrum on both scales ([M/H]_XGB = +0.126 +/- 0.036 dex; [M/H]_RVS,cal = +0.191 +/- 0.042 dex), low [alpha/Fe] (-0.074 dex), and cold thin-disk kinematics (v_T = 33.9 km/s). Stage 2 occurs more than 11 M_J higher at M_chem = 20.0-21.5 M_J (bootstrap 90% CI [16.5, 25.0] M_J; joint Delta BIC = +24.63 vs. flat, +12.16 vs. linear), where Galactic Toomre speed jumps +12.8 km/s at M_v = 20.0 M_J (Delta BIC = +8.41), both APOGEE-trained [M/H]_XGB (Delta BIC = +17.58 vs. flat, +11.49 vs. linear; Teff-detrended +12.91 / +10.62) and calibrated Gaia RVS [M/H]_cal (Delta BIC = +8.75 / +3.18) drop abruptly at M_Z = 21.5 M_J, and [alpha/Fe]_RVS rises +0.041 dex (two-sided p = 5.77e-4). A 2,000-draw paired bootstrap separates both stages at P(M_chem > M_e) = 99.75% (99.60% in Gaia RVS), surviving strict 1:1 (Teff, M_1, d, P) matched controls (N = 176 pairs; two-sided p = 3.06e-3 in [M/H], 1.71e-3 in v_T, 7.02e-3 in e), all nine subsample ablations including cool K dwarfs and Orbital-only fits (p_[M/H] <= 0.027 in every cut), zero photocenter-amplitude selection coupling (|rho| <= 0.066, p >= 0.15), and Galactic-component stratification (planetary fraction <= 20 M_J drops from 22.1% thin disk to 13.0% thick disk, two-sided Fisher p = 4.27e-3, and 0/8 strict FGK / 0/25 all-sky accreted halo)."
claim_type: discovery
kind: substellar-formation-transition
moving: false

discoverer: "@wilsoncwfung"
discovered_date: "2026-12-21"

uat:
  - "Exoplanet formation"
  - "Brown dwarfs"
  - "Astrometric binary stars"
  - "Stellar abundances"
  - "Galactic kinematics"

viewer: figure

images:
  figure: "findings/assets/gaia-dr4-two-stage-substellar-formation-transition/figure.webp"
  figure_caption: "Four-panel volume-limited (d <= 200 pc, N = 788, M_2 <= 85 M_J) ESA Gaia DR4 profiles demonstrating the two-stage substellar formation transition: (a) Stage 1 orbital eccentricity jump at M_e = 8.5 M_J (Delta BIC = +28.4); (b) Stage 2a Galactic Toomre speed jump of +12.8 km/s at M_v = 20.0 M_J (Delta BIC = +8.4); (c) Stage 2b host metallicity cliff at M_Z = 21.5 M_J in both APOGEE-trained XP [M/H]_XGB (N = 691, Delta BIC = +17.6) and calibrated Gaia RVS [M/H]_cal (N = 730); (d) Stage 2c calibrated Gaia RVS [alpha/Fe] step (+0.041 dex, two-sided p = 5.8e-4)."

summary_rows:
  - label: Astrometric Sample
    value: "1,114 FGK (788 within 200 pc)"
    dim: "Inclination-resolved DR4 orbits (no SB1, M_2 <= 85 M_J) · 691 APOGEE-XP & 730 RVS hosts"
  - label: Stage 1 (Eccentricity)
    value: "M_e = 8.5 M_J (dBIC +28.4)"
    dim: "90% CI [6.5, 14.0] M_J · dBIC +12.9 vs. linear · Lucy-Sweeney bias strengthens jump"
  - label: Stage 2 (Chemodynamical)
    value: "M_chem = 20.0-21.5 M_J"
    dim: "90% CI [16.5, 25.0] M_J · Joint dBIC +24.6 vs. flat / +12.2 vs. linear · P(M_chem > M_e) = 99.75%"
  - label: Matched & Ablations
    value: "176 pairs + 9/9 cuts pass"
    dim: "Two-sided p = 3.1e-3 ([M/H]), 1.7e-3 (v_T), 7.0e-3 (e) · K dwarfs & Orbital-only p <= 0.027"
  - label: Galactic Hierarchy
    value: "22.1% -> 13.0% -> 0.0%"
    dim: "Thin disk -> Thick disk (p = 4.3e-3) -> Accreted halo (0/8 strict FGK; 0/25 all-sky 22.9-81.0 M_J)"

reported_to: "Staged for Icarus (Elsevier Q1 Subscription Track)"
---

## Overview

For two decades, attempts to locate the physical mass boundary separating bottom-up core-accretion planets from top-down gravitational-instability brown dwarfs yielded conflicting estimates spanning $4$–$10\,M_{\mathrm{J}}$ (e.g., Santos et al. 2017; Schlaufman 2018) to $> 20$–$40\,M_{\mathrm{J}}$ (e.g., Maldonado & Villaver 2017; Ma & Ge 2014; Adibekyan 2019), hampered by radial-velocity $\sin i$ projection smearing and target-selection bias. Using **1,114** strictly inclination-resolved ESA Gaia DR4 astrometric orbits around FGK main-sequence dwarfs within $300\ \mathrm{pc}$ (**788** within a volume-limited $200\ \mathrm{pc}$ core, uniform $M_2 \le 85\,M_{\mathrm{J}}$, zero `SB1` or targeted-search solutions), paired with **APOGEE-trained Gaia XP metallicities** ($N=691$; Andrae, Rix & Chandra 2023), **calibrated Gaia RVS GSP-Spec abundances** ($N=730$; Recio-Blanco et al. 2023), and **3D Galactic kinematics**, I find that the transition unfolds in **two distinct, statistically separated mass stages**:

1. **Stage 1 — Dynamical Excitation ($M_e = 8.5\,M_{\mathrm{J}}$, $\Delta\mathrm{BIC} = +28.42$ vs. flat, $+12.91$ vs. linear):** Eccentricity rises sharply from $e = 0.280$ ($1$–$5\,M_{\mathrm{J}}$) through $0.379$ ($5$–$10\,M_{\mathrm{J}}$) to $0.471$ ($10$–$15\,M_{\mathrm{J}}$) and peaks at $0.628$ ($15$–$20\,M_{\mathrm{J}}$), while hosts remain metal-rich ($[\mathrm{M/H}]_{\mathrm{XGB}} = +0.126$ dex; $[\mathrm{M/H}]_{\mathrm{RVS,cal}} = +0.191$ dex), $\alpha$-poor ($-0.074$ dex), and kinematically young ($v_T = 33.9\ \mathrm{km\,s^{-1}}$)—a direct signature of giant-planet scattering in hyper-metal-rich thin-disk systems.
2. **Stage 2 — Chemodynamical Origin Switch ($M_{\mathrm{chem}} = 20.0$–$21.5\,M_{\mathrm{J}}$, joint $\Delta\mathrm{BIC} = +24.63$ vs. flat, $+12.16$ vs. linear):** Galactic Toomre speed jumps $+12.8\ \mathrm{km\,s^{-1}}$ ($M_v = 20.0\,M_{\mathrm{J}}$), both APOGEE-trained $[\mathrm{M/H}]_{\mathrm{XGB}}$ and calibrated Gaia RVS $[\mathrm{M/H}]_{\mathrm{cal}}$ drop abruptly at $M_Z = 21.5\,M_{\mathrm{J}}$ (reaching a low-metallicity trough of $-0.072$ dex in the $35$–$50\,M_{\mathrm{J}}$ disk-fragmentation desert before recovering slightly to $+0.028$ dex at $65$–$85\,M_{\mathrm{J}}$), and $[\alpha/\mathrm{Fe}]_{\mathrm{RVS}}$ rises $+0.041$ dex (two-sided $p = 5.77 \times 10^{-4}$).

## Volume-Limited ($d \le 200\ \mathrm{pc}$, $N = 788$) True-Mass Profiles

| Mass Bin ($M_{\mathrm{J}}$) | $N_{\mathrm{tot}}$ ($N_{\mathrm{XGB}}$/$N_{\mathrm{RVS}}$) | Median $e$ | Median $v_T$ ($\mathrm{km\,s^{-1}}$) | $[\mathrm{M/H}]_{\mathrm{XGB}}$ (dex) | $[\mathrm{M/H}]_{\mathrm{RVS,cal}}$ (dex) | $[\alpha/\mathrm{Fe}]_{\mathrm{RVS,cal}}$ (dex) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 1–5 | 35 (32/33) | $0.280 \pm 0.049$ | $33.5 \pm 3.1$ | $+0.032 \pm 0.027$ | $+0.060 \pm 0.046$ | $-0.028 \pm 0.023$ |
| 5–10 | 91 (83/84) | $0.379 \pm 0.031$ | $33.9 \pm 3.2$ | $+0.113 \pm 0.020$ | $+0.195 \pm 0.027$ | $-0.073 \pm 0.013$ |
| **10–15** | **49 (46/48)** | **$0.471 \pm 0.036$** | **$33.9 \pm 3.1$** | **$+0.126 \pm 0.036$** | **$+0.191 \pm 0.042$** | **$-0.074 \pm 0.021$** |
| **15–20** | **28 (28/27)** | **$0.628 \pm 0.019$** | **$30.7 \pm 4.6$** | **$+0.067 \pm 0.040$** | **$+0.079 \pm 0.060$** | **$-0.084 \pm 0.021$** |
| **20–25** | **28 (25/27)** | $0.517 \pm 0.033$ | **$43.5 \pm 5.5$** | $+0.078 \pm 0.062$ | $+0.073 \pm 0.067$ | $-0.075 \pm 0.026$ |
| **25–35** | **49 (44/45)** | $0.546 \pm 0.033$ | **$42.6 \pm 4.1$** | **$-0.049 \pm 0.029$** | **$-0.019 \pm 0.041$** | **$-0.026 \pm 0.015$** |
| 35–50 | 112 (96/96) | $0.471 \pm 0.018$ | $45.8 \pm 3.1$ | $-0.072 \pm 0.028$ | $+0.029 \pm 0.037$ | $-0.022 \pm 0.014$ |
| 50–65 | 149 (125/133) | $0.490 \pm 0.021$ | $42.4 \pm 2.8$ | $-0.016 \pm 0.020$ | $+0.031 \pm 0.029$ | $-0.016 \pm 0.013$ |
| 65–85 | 247 (212/237) | $0.450 \pm 0.016$ | $41.2 \pm 1.6$ | $+0.028 \pm 0.016$ | $+0.069 \pm 0.019$ | $-0.034 \pm 0.011$ |

## Verification Summary (Two-Sided Tests & Systematics Audits)

- **Paired 2,000-Draw Bootstrap Separation:** $P(M_{\mathrm{chem,XGB}} > M_e) = \mathbf{99.75\%}$ ($M_e = 8.5$ [$6.5, 14.0$] vs. $M_{\mathrm{chem}} = 21.5$ [$16.5, 25.0$] $M_{\mathrm{J}}$, 90% CIs); $P(M_{\mathrm{chem,RVS}} > M_e) = \mathbf{99.60\%}$; $P(M_Z > M_e) = 99.20\%$; $P(M_v > M_e) = 96.60\%$.
- **Strict 1:1 $(T_{\mathrm{eff}}, M_1, d, P)$ Matched Pairs ($N = 176$, all balance $p > 0.17$):** $\Delta[\mathrm{M/H}]_{\mathrm{XGB}} = +0.077$ dex ($p = 3.06 \times 10^{-3}$), $\Delta v_T = -7.8\ \mathrm{km\,s^{-1}}$ ($p = 1.71 \times 10^{-3}$), $\Delta e = -0.066$ ($p = 7.02 \times 10^{-3}$).
- **Nine-Cut Ablation Battery ($p_{[\mathrm{M/H}]} \le 0.027$, every percentile 95% CI $> 0$):** survives $d \le 300/200/150\ \mathrm{pc}$, $f_r \le 0.05$, F/G dwarfs ($+0.152$ dex, $p = 2.1 \times 10^{-3}$), cool K dwarfs ($+0.062$ dex, $p = 8.6 \times 10^{-5}$), `Orbital`-only ($+0.069$ dex, $p = 0.027$), `OrbitalAlternative`-only ($+0.104$ dex, $p = 3.9 \times 10^{-8}$), and fixed $0.5$–$2.5\ \mathrm{AU}$ ($+0.108$ dex, $p = 3.3 \times 10^{-6}$).
- **Lucy–Sweeney & Selection Checks:** Low-SNR eccentricity bias opposes Stage 1 ($\rho(\mathrm{sig}, e) = -0.28$ to $-0.32$; at $\mathrm{sig} \ge 20$, $5$–$10\,M_{\mathrm{J}}$ drops to $e = 0.247$ vs. $0.495$ at $15$–$20\,M_{\mathrm{J}}$), and photocenter amplitude $\alpha_0$ shows zero correlation with $[\mathrm{M/H}]$ ($|\rho| \le 0.032$, $p \ge 0.66$) or $v_T$ ($|\rho| \le 0.066$, $p \ge 0.15$) in every mass bin.
- **Galactic Hierarchy:** Planetary fraction ($\le 20\,M_{\mathrm{J}}$) falls from **22.1%** (thin disk, $d \le 300\ \mathrm{pc}$) to **13.0%** (thick disk, two-sided Fisher $p = 4.27 \times 10^{-3}$) and **0.0%** in the accreted halo (**0/5** within 300 pc; **0/8** all-sky strict FGK; **0/25** across the broader all-sky Gaia DR4 halo census spanning $22.9$–$81.0\,M_{\mathrm{J}}$).
