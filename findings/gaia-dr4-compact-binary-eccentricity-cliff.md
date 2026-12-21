---
id: gaia-dr4-compact-binary-eccentricity-cliff
name: "A Razor-Sharp 0.85 M_sun Orbital-Eccentricity Phase Transition in ESA Gaia DR4 Dark Compact-Object Binaries"
short_description: "Gaia DR4 dark binaries: 7x eccentricity cliff at 0.85 M_sun (0.085->0.592, p=1.6e-51), verified by 2MASS Ks"
claim: "Across 2,649 inclination-resolved, inverted-mass (M_2 >= M_1, flux-ratio upper limit <= 0.05) ESA Gaia DR4 dark compact-object binaries engineered to forbid unresolved equal-mass inner M+M main-sequence pairs by 4x-13x in optical flux, a metallicity-corrected color-magnitude audit exposes a steep photometric outlier gradient: 46.0% of 1.15-1.35 M_sun and 56.1% of 1.35-1.65 M_sun naive candidates sit -0.89 to -1.28 mag above the main sequence (versus 1.9% at 0.45-0.65 M_sun). Purifying to 1,395 photometrically single main-sequence primaries—and 1,105 zero-infrared-excess systems verified via official 2MASS Ks cross-matches (uncut median Delta(G-Ks) = -0.008 to +0.009 mag, zero K_s overluminosity)—exposes a razor-sharp orbital-eccentricity phase transition at M_cliff = 0.85 (+0.03/-0.01) M_sun (Delta BIC = +1,046.3 vs. flat, +209.8 vs. linear, 2,000-draw bootstrap 68% CI [0.84, 0.88] M_sun). Below 0.85 M_sun, canonical CO white dwarfs remain nearly circular (med e = 0.085, 3.2% with e >= 0.30, zero period trend rho = 0.000, p = 0.991). Above 0.85 M_sun, median eccentricity jumps sevenfold to 0.592 (79.6% with e >= 0.30, two-sided p = 1.64e-51; Zero-IR p = 7.15e-40), rising monotonically with period (rho = +0.304, p = 3.6e-3) and surviving strict 1:1 (M_1, P, d, [M/H]) matched controls (84 pairs, 0.601 vs. 0.096, p = 1.17e-24), ten robustness ablations, and high-SNR Lucy-Sweeney cuts (0.061 vs. 0.608 at sigma_e <= 0.03). Model selection decisively favors absolute companion mass M_2 over mass ratio q (Delta BIC = +355.6), accompanied by a secondary mass resurgence at 1.15-1.35 M_sun, isolating tidally circularized single CO white dwarfs from eccentric inner double-WD or WD+dM triples, heavy/merger white dwarfs, and dormant neutron stars."
claim_type: population-discovery
kind: compact-binary-population
moving: false

discoverer: "@wilsoncwfung"
discovered_date: "2026-12-21"

uat:
  - "White dwarf stars"
  - "Astrometric binary stars"
  - "Compact objects"
  - "Neutron stars"
  - "Orbital eccentricity"

viewer: figure

images:
  figure: "findings/assets/gaia-dr4-compact-binary-eccentricity-cliff/figure.webp"
  figure_caption: "Four-panel discovery of the 0.85 M_sun orbital-eccentricity phase transition in ESA Gaia DR4 dark compact-object binaries: (a) eccentricity vs. true companion mass across N = 1,395 Single-MS and N = 1,105 Zero-IR-Excess binaries; (b) step-function Delta BIC (+1,046.3 vs. flat, +209.8 vs. linear, +355.6 over mass ratio q) and 2,000-draw bootstrap posterior peaking at 0.85 M_sun; (c) cumulative eccentricity distributions below vs. above 0.85 M_sun; (d) companion mass histogram above 0.70 M_sun showing eccentric dominance and the 1.15-1.35 M_sun secondary resurgence."

summary_rows:
  - label: Purified Catalog
    value: "1,395 Single-MS / 1,105 Zero-IR"
    dim: "From 2,649 inverted-mass Gaia DR4 dark binaries (M_2 >= M_1, fr_upper <= 0.05, inner-M+M forbidden >= 4-13x)"
  - label: Eccentricity Cliff
    value: "M_cliff = 0.85 (+0.03/-0.01) M_sun"
    dim: "Med e: 0.085 -> 0.592 (7x jump, p = 1.64e-51) | Delta BIC = +1,046.3 vs flat, +209.8 vs linear"
  - label: Mechanism Test
    value: "Delta BIC(M_2 - q) = +355.6"
    dim: "Absolute compact mass M_2 decisively outperforms mass ratio q; P-e flat below (p=0.99), rising above (p=0.0036)"
  - label: Matched Control & SNR
    value: "84 pairs: 0.601 vs 0.096"
    dim: "1:1 (M_1, P, d, [M/H]) p = 1.17e-24 | Zero-IR 64 pairs p = 1.70e-18 | sigma_e<=0.03: 0.608 vs 0.061 (10x)"
  - label: CMD & 2MASS Veto
    value: "46-56% outliers / 0.00 mag IR"
    dim: "46.0% (1.15-1.35) & 56.1% (1.35-1.65) overluminous CMD outliers purged; uncut 2MASS d(G-Ks) = -0.008 to +0.009 mag"

reported_to: "Submitted to Advances in Space Research (Elsevier Q1, Subscription Track, 2026-12-21)"
---

## Overview

Exploiting inclination-resolved astrometric orbits from **ESA Gaia Data Release 4** (`gaiadr4.nss_masses` joined to `gaiadr4.nss_two_body_orbit`, `external.xgboost_table1`, and official 2MASS $K_s$ cross-matches), this discovery identifies a razor-sharp orbital-eccentricity phase transition at **$M_{\mathrm{cliff}} = 0.85^{+0.03}_{-0.01}\,M_\odot$** separating tidally circularized single carbon--oxygen white dwarfs from eccentric high-mass dark compact remnants across $P = 30$--$3{,}000$\,d.

## Key Verified Results

- **Strict Inner-M+M & Photometric Purification:** Requiring $M_2 \ge M_1$, $f_{r,\mathrm{upper}} \le 0.05$, and predicted equal-mass inner-M+M optical flux ratio $f_{r,\mathrm{MM}} \ge 0.20$ yields $2{,}649$ alias-free binaries ($1{,}897$ with APOGEE-trained $[\mathrm{M/H}]_{\mathrm{XGB}}$). A metallicity-corrected CMD audit reveals $46.0\%$ ($1.15$--$1.35\,M_\odot$) and $56.1\%$ ($1.35$--$1.65\,M_\odot$) overluminous photometric outliers ($\Delta M_{G,[\mathrm{M/H}]} < -0.40$\,mag) versus $1.9\%$ at $0.45$--$0.65\,M_\odot$. Purifying to $1{,}395$ Single-MS primaries (and $1{,}105$ Zero-IR-Excess 2MASS systems, uncut median $\Delta(G-K_s) = -0.008$ to $+0.009$\,mag) removes both triple-primary/subgiant outliers and hidden inner M+M pairs.
- **Sevenfold Eccentricity Cliff:** Below $0.85\,M_\odot$, canonical CO WDs stay nearly circular ($\mathrm{med}\,e = 0.085$, only $3.2\%$ with $e \ge 0.30$, zero period trend $\rho = 0.000, p = 0.991$). Above $0.85\,M_\odot$, median eccentricity jumps to $0.592$ ($79.6\%$ with $e \ge 0.30$, two-sided $p = 1.64 \times 10^{-51}$; Zero-IR $p = 7.15 \times 10^{-40}$), with $\Delta\mathrm{BIC} = +1{,}046.3$ over flat and $+209.8$ over linear.
- **Absolute Mass Governance & Controls:** Step model selection favors absolute mass $M_2$ over mass ratio $q$ by $\Delta\mathrm{BIC}(M_2 - q) = +355.6$. Strict 1:1 $(M_1, P, d, [\mathrm{M/H}])$ matching yields $0.601$ vs. $0.096$ across $84$ pairs ($p = 1.17 \times 10^{-24}$), and ultra-precise $\sigma_e \le 0.03, \mathrm{sig} \ge 40$ orbits sharpen the ratio to $10.0\times$ ($0.608$ vs. $0.061$, $p = 1.07 \times 10^{-17}$).
- **Physical Interpretation:** Combined with a secondary mass resurgence at $1.15$--$1.35\,M_\odot$ ($27$ Single-MS / $24$ Zero-IR systems) and a positive $P$--$e$ slope above $0.88\,M_\odot$ ($\rho = +0.304, p = 3.6 \times 10^{-3}$), the $0.85\,M_\odot$ cliff marks the transition from tidally circularized single CO WDs to non-circularized inner double-WD ($\mathrm{WD+WD}$) or $\mathrm{WD+dM}$ triples, merger/ultra-massive WDs, and dormant neutron stars ($>1.35\,M_\odot$).
