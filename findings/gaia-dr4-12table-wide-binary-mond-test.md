---
id: gaia-dr4-12table-wide-binary-mond-test
name: "Decisive 11.8-13.2 sigma Falsification of QUMOND and AQUAL MOND Using 9,526 12-Table Gaia DR4 Wide Binaries"
short_description: "9,526 12-NSS-purified Gaia DR4 wide binaries exclude QUMOND & AQUAL at 11.8-13.2 sigma (alpha_grav=-0.003)"
claim: "Upgrading 57,467 nearby (d <= 250 pc) main-sequence wide binaries (117,314 component stars) to 66-month ESA Gaia Data Release 4 (DR4) astrometry and radial velocities and cross-vetoing every component star across all 12 Gaia DR4 non-single-star and eclipsing-binary tables flags 28,163 unique hidden-binary stars (17,671 nss_multiplicity, 7,334 nss_two_body_orbit, 6,450 nss_resolved_pair, 5,056 nss_acceleration_astro, 643 nss_multiple_orbits, 303 nss_two_body_orbit_supp, 291 vari_eclipsing_binary, 65 nss_non_linear_spectro, 48 nss_multiple_orbits_supp, 40 nss_acceleration_astro_supp, 33 nss_resolved_pair_supp, 2 nss_vim_fl). Applying exact spherical perspective corrections including the tan(dec) proper-motion rotation term, Pecaut & Mamajek / Mann et al. M_G-to-M_* mass calibration, exact Gauss-law sphere-integrated QUMOND and AQUAL external-field-effect (EFE) curves, and a 1,000,000-orbit smooth CubicSpline Ricean-convolved 2D (v_tilde, s) forward-modeled likelihood on N = 9,526 Gold-Broad binaries (N = 2,526 in 4-30 kAU) yields alpha_grav = -0.0025 +/- 0.0746 (0.03 sigma from exact General Relativity), decisively rejecting QUMOND-MLS (g_e = 1.80 a_0, exact asymptote +16.85%) at +12.34 sigma (Delta ln L = +76.16, Wilks 12.34 sigma; global GR goodness-of-fit chi^2/dof = 123.8/132, p = 0.68 vs QUMOND-MLS 257.4/140, p = 5.74e-9), QUMOND-Simple (+19.13%) at +13.16 sigma (Delta ln L = +86.55), and AQUAL-MLS (+16.07%) at +11.82 sigma (Delta ln L = +69.86). All 18 systematic stress tests (+6.42 to +13.49 sigma) — including EFE g_e = 1.6-2.0 a_0 (+13.49/+11.32 sigma), 3D deprojection (+13.21 sigma), Hwang et al. eccentricity slope +0.25 (+11.96 sigma), core-only v_tilde < 1.5 (+10.61 sigma), Gold-Strict (N = 6,986, +10.98 sigma), strictly volume-complete d <= 200 pc (N = 8,605, +11.51 sigma), strictly 3D RV-verified pairs (N = 3,891, +7.31 sigma), and both higher-mass (M_1 >= 0.75 M_sun, +6.42 sigma, alpha_grav = +0.004) and lower-mass (M_1 < 0.75 M_sun, +10.43 sigma) primaries — unanimously confirm Newton/GR, while 4 blind positive-control injections recover synthetic MOND at -9.83 to -14.26 sigma even under mismatched tail widths. Conversely, the 12,343 rejected DR4 hidden-triple pairs exhibit a +20.1% apparent mass/velocity inflation (m_scale = 1.201) and 5-15x higher super-escape tail fraction, directly reproducing earlier DR3 MOND detections as unresolved hierarchical-triple contamination."
claim_type: null-result
kind: wide-binary-gravity-test
moving: false

discoverer: "@wilsoncwfung"
discovered_date: "2026-12-20"

uat:
  - "Wide binary stars"
  - "Modified Newtonian dynamics"
  - "General relativity"
  - "Astrometry"
  - "Trinary stars"

viewer: figure

images:
  figure: "findings/assets/gaia-dr4-12table-wide-binary-mond-test/figure.webp"
  figure_caption: "Four-panel ESA Gaia DR4 12-table wide-binary test of General Relativity vs. MOND (N = 9,526 Gold-Broad pairs): (a) separation profile of normalized sky-plane velocity Gamma = med(v_tilde)/med(v_tilde_Newt) for 12-NSS Gold-Broad (blue circles), Gold-Strict (N = 6,986, teal triangles), and rejected DR4 hidden triples (N = 12,343, gray squares) compared to exact Gauss-law QUMOND-Simple (+19.1%), QUMOND-MLS (+16.8%), and AQUAL-MLS (+16.1%) predictions at g_e = 1.8 a_0; (b) deep-MOND 4-30 kAU (N = 2,522) v_tilde distribution versus forward-modeled Newton/GR (chi^2/nu = 0.94, p = 0.68) and QUMOND-MLS (-12.34 sigma); (c) profile likelihood exclusion curves (-2 Delta ln L vs alpha_grav) rejecting QUMOND-Simple (+13.16 sigma), QUMOND-MLS (+12.34 sigma), and AQUAL-MLS (+11.82 sigma); (d) forest plot of blind positive-control injections and key hostile-referee systematic stress tests."

summary_rows:
  - label: Gaia DR4 12-NSS Gold
    value: "N = 9,526 (2,526 in 4-30 kAU)"
    dim: "57,467 upgraded pairs · 28,163 stars flagged across all 12 DR4 NSS tables"
  - label: Gravity strength
    value: "alpha_grav = -0.0025 +/- 0.0746"
    dim: "0.03 sigma from exact GR · global GR GOF chi^2/dof = 123.8/132 (p = 0.68)"
  - label: MOND falsification
    value: "+12.34s MLS · +13.16s Simple · +11.82s AQUAL"
    dim: "Exact Gauss-law EFE (g_e = 1.8 a_0) · 18/18 stress tests +6.42 to +13.49 sigma"
  - label: Blind controls
    value: "Synth MOND: -9.83 to -14.26 sigma"
    dim: "Unbiased recovery including mismatched tail widths (sigma_t = 0.9, 1.5)"
  - label: Hidden-triple control
    value: "N = 12,343 · m_scale = 1.201 (+20.1%)"
    dim: "5-15x higher super-escape tail directly reproducing DR3 MOND claims"
  - label: Zenodo archive
    value: "10.5281/zenodo.25464274"
    dim: "7-page flagship manuscript, frozen results_summary.json & reproduce.py"
---

## Overview

Wide solar-neighborhood binary stars at projected separations $s = 4$--$30\,$kAU probe internal gravitational accelerations $a_N \lesssim a_0 = 1.2 \times 10^{-10}\,\mathrm{m\,s}^{-2}$ with negligible dark matter, providing a direct test of General Relativity (GR) against Modified Newtonian Dynamics (MOND). Conflicting Gaia DR3 claims arose primarily from unresolved close inner hierarchical triples inflating relative sky-plane velocities at wide separations.

Upgrading $57{,}467$ nearby ($d \le 250\,$pc) El-Badry et al. (2021) MSMS wide binaries ($117{,}314$ component stars) to 66-month ESA Gaia DR4 astrometry and radial velocities and cross-vetoing every component star across **all 12 Gaia DR4 non-single-star and eclipsing-binary tables** flags $28{,}163$ unique hidden-binary component stars ($24.0\%$), yielding $N = 9{,}526$ triple-purified Gold-Broad binaries ($N = 2{,}526$ in $4$--$30\,$kAU) and $N = 6{,}986$ Gold-Strict binaries.

## Exact Physics & Forward-Modeled Likelihood

1. **Exact Spherical Perspective Correction & Mass Calibration:** Full Shaya & Olling (2011) perspective corrections including the $\tan\delta$ proper-motion rotation term use Gaia DR4 systemic radial velocities (available for $92.7\%$ of $4$--$30\,$kAU pairs). Component masses use the accurate Pecaut & Mamajek / Mann et al. (2019) $M_G \to M_\star$ calibration, removing M-dwarf mass tilt and achieving a textbook Newtonian global goodness-of-fit ($\chi^2/\mathrm{dof} = 123.8/132$, $p = 0.68$).
2. **Exact Gauss-Law QUMOND & AQUAL Curves:** 64-point Gauss--Legendre sphere integration at $g_{\mathrm{tot},e} = 1.80\,a_0$ gives exact asymptotic boosts of $+16.85\%$ (QUMOND-MLS), $+19.13\%$ (QUMOND-Simple), and $+16.07\%$ (AQUAL-MLS), bracketed by $g_e = 1.60\,a_0$ ($+19.27\%$) and $2.00\,a_0$ ($+14.88\%$).
3. **1,000,000-Orbit Smooth Ricean Likelihood:** A $1{,}000{,}000$-orbit \texttt{CubicSpline} Keplerian PDF table convolved with the exact Ricean Gaia DR4 velocity-noise kernel profiles out $(m_{\mathrm{scale}}, \alpha_e, f_{\mathrm{tr},0}, f_{\mathrm{tr},\mathrm{sl}})$ across 11 separation bins.

## Key Results & Verification

- **Primary Gold-Broad ($N = 9{,}526$):** $\alpha_{\mathrm{grav}} = -0.0025 \pm 0.0746$ ($0.03\sigma$ from GR), excluding QUMOND-MLS at **$+12.34\sigma$** ($\Delta\ln\mathcal{L} = +76.16$; MOND GOF $p = 5.74 \times 10^{-9}$), QUMOND-Simple at **$+13.16\sigma$**, and AQUAL-MLS at **$+11.82\sigma$**.
- **18/18 Systematic Stress Tests Confirm GR ($+6.42\sigma$ to $+13.49\sigma$):** Including core-only $\tilde{v} < 1.5$ ($+10.61\sigma$), Hwang et al. (2022) eccentricity slope $+0.25$ ($+11.96\sigma$), Gold-Strict ($N = 6{,}986$, $+10.98\sigma$), strictly volume-complete $d \le 200\,$pc ($N = 8{,}605$, $+11.51\sigma$), strictly 3D RV-verified ($N = 3{,}891$, $+7.31\sigma$), higher-mass primaries $M_1 \ge 0.75\,M_\odot$ ($+6.42\sigma$, $\alpha_{\mathrm{grav}} = +0.004$), and lower-mass primaries $M_1 < 0.75\,M_\odot$ ($+10.43\sigma$).
- **Blind Positive Controls:** Synthetic QUMOND-MLS injections are decisively recovered in favor of MOND at $-9.83\sigma$, and at $-14.26\sigma$ / $-10.86\sigma$ even under mismatched tail widths ($\sigma_t = 0.9, 1.5$).
- **Rejected Hidden-Triple Control ($N = 12{,}343$):** Exhibits $m_{\mathrm{scale}} = 1.201$ ($+20.1\%$ inflation) and $5$--$15\times$ elevated super-escape tail fraction, directly explaining earlier DR3 MOND claims.

## Archival Manuscript & Code

Archived openly on Zenodo (DOI: [10.5281/zenodo.25464274](https://doi.org/10.5281/zenodo.25464274)), including the full 7-page manuscript (`main_journal.pdf`), frozen `results_summary.json`, and offline verification script (`reproduce.py`).
