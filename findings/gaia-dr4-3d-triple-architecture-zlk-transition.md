---
id: gaia-dr4-3d-triple-architecture-zlk-transition
name: "Direct 3D Mutual-Inclination Architecture & ZLK Transition Across 2,333 Gaia DR4 Triples"
short_description: "2,333 Gaia DR4 dual-orbit triples show 85–92% prograde alignment, two-population disk decay, and ZLK transition"
claim: "Across 1,065 simultaneous 3D dual-orbit astrometric triples, 1,268 spectroscopic dual-orbit triples, and 12,753 accelerating triples in ESA Gaia DR4 (41,404 systems including isolated binary controls), Thiele-Innes handedness establishes 85.2% prograde alignment (rising to 92.2% in Gold Precision systems), a 13.2-sigma two-population prograde disk architecture, and a direct Von Zeipel-Lidov-Kozai eccentricity and apsidal-libration transition."
claim_type: discovery
kind: stellar-multiplicity
moving: false
discoverer: "Wilson Ching Wai Fung (@wilsoncwfung)"
discovered_date: "2026-12-22"
viewer: figure
images:
  figure: "findings/assets/gaia-dr4-3d-triple-architecture-zlk-transition/figure.webp"
  figure_caption: "Direct 3D mutual-inclination deprojection, coplanarity decay, and ZLK eccentricity and apsidal-libration transition in ESA Gaia DR4 hierarchical triples"
---

![Direct 3D mutual-inclination deprojection, coplanarity decay, and ZLK eccentricity and apsidal-libration transition in ESA Gaia DR4 hierarchical triples](assets/gaia-dr4-3d-triple-architecture-zlk-transition/figure.webp)

**Status:** Original Research Article submitted to *Journal of Astrophysics and Astronomy* (Springer Nature / Indian Academy of Sciences, `JOAA-S-26-00730`, submitted 2026-12-22).

## Summary

Until ESA Gaia Data Release 4 (DR4), direct three-dimensional mutual orbital inclinations ($\Phi$) between inner and outer orbits in hierarchical triple stars had been measured in fewer than one hundred systems. Exploiting the newly released Gaia DR4 `nss_multiple_orbits` catalog, I analyze all **1,065** simultaneous 3D dual-orbit astrometric triples (`OrbitalAlternativeMultiple`), **1,268** spectroscopic dual-orbit triples (`SB1SB1` + `SB2SB1`), and **12,753** accelerating astrometric triples (`OrbitalAlternativeAcceleration` + `OrbitalAlternativeJerk`) alongside **25,000** isolated astrometric binary controls (`41,404` systems total).

Four principal discoveries emerge:

1. **Overwhelming Node-Ambiguity-Free Prograde Alignment:** Because the Thiele-Innes determinant $AG - BF = a^2\cos i$ fixes the sign of $\cos i$ without ascending-node degeneracy, sky-projected orbital handedness ($\cos i_{\mathrm{in}}\cos i_{\mathrm{out}} > 0$) establishes prograde alignment in **85.2%** (`828/972`, exact binomial $p = 1.31 \times 10^{-117}$) of dynamically stable astrometric triples, rising to **89.0%** (`356/400`) in Clean and **92.2%** (`189/205`, $p = 5.41 \times 10^{-39}$) in Gold Precision systems.
2. **Two-Population Prograde Disk Architecture ($13.2\sigma$):** Exact 3D forward deprojection modeling the $180^\circ$ ascending-node ambiguity, empirical inclination selection, and per-star formal errors across all 15 physically accessible joint $(\Phi_{\min}, \mathrm{sgn}(\cos i_{\mathrm{in}}\cos i_{\mathrm{out}}))$ cells rejects a single-disk + isotropic model ($\chi^2/\mathrm{dof} = 191.5/11$) and resolves a three-component architecture ($\chi^2/\mathrm{dof} = 10.0/10$, $p = 0.44$, $\Delta\ln\mathcal{L} = +87.1$, $\Delta\mathrm{BIC} = +160.5$, **$+13.2\sigma$**; $+44.6\sigma$ over isotropic):
   - **Ultra-flat cold disk:** $f_{\mathrm{cold}} = 34.5 \pm 3.2\%$, $\sigma_{\mathrm{cold}} = 3.9 \pm 0.9^\circ$
   - **Warm / warped prograde disk:** $f_{\mathrm{warm}} = 57.8 \pm 3.3\%$, $\sigma_{\mathrm{warm}} = 24.4 \pm 1.1^\circ$
   - **Isotropic turbulent/capture tail:** $f_{\mathrm{iso}} = 7.7 \pm 1.9\%$, predicting $15.9$ guaranteed-retrograde triples ($\Phi_{\min} > 90^\circ$) versus **$18$ observed**
   
   The two-disk structure reproduces cleanly in Clean ($+10.3\sigma$), Gold ($+8.7\sigma$, pooled $\chi^2/\mathrm{dof} = 6.83/4$, $p = 0.14$), and $1.5\times$ error-inflation stress tests ($+12.2\sigma$), while blind single-disk synthetic injection yields zero false-positive bimodality ($\Delta\ln\mathcal{L} = 0.00$, $0.0\sigma$, $\Delta\mathrm{BIC} = -13.8$).
3. **Monotonic Coplanarity Decay with Period Ratio & Luminosity Invariance:** Across $P_{\mathrm{out}}/P_{\mathrm{in}}$ bins from compact ($[5,15)$) to ultra-wide ($\ge 80$), the deprojected intrinsic median $\Phi$ more than triples from **$9.3^\circ$** ($f_{\mathrm{cold}} = 41.6\%$) to **$32.8^\circ$** ($f_{\mathrm{cold}} = 14.5\%$; Spearman $r = +0.3705$, $p = 5.38 \times 10^{-33}$ in MA-Stable; $r = +0.3901$, $p = 7.35 \times 10^{-9}$ in Gold), while showing zero dependence on absolute Gaia magnitude $M_G$ ($r = +0.0063$, $p = 0.845$, $N = 972$).
4. **Causal Detection of the Von Zeipel-Lidov-Kozai (ZLK) Eccentricity Transition & Mutual-Plane Apsidal Libration ($7.4\sigma$):**
   - **Controlled Multivariable OLS (valid-error $N = 926$, fixing $e_{\mathrm{out}}, P_{\mathrm{in}}, P_{\mathrm{out}}/P_{\mathrm{in}}, \sigma_{e_{\mathrm{in}}}, \mathrm{sig}$):** Guaranteed-ZLK systems (both node roots inside $[39.23^\circ, 140.77^\circ]$) show an independent elevation of $\Delta e_{\mathrm{in}} = +0.088 \pm 0.014$ ($t = +6.16$, $p = 1.07 \times 10^{-9}$; profile peak at $\Phi_0 = 41^\circ$, $t = +6.21$; Gold $+0.153 \pm 0.026$, $p = 2.78 \times 10^{-8}$), robust to adding $|\cos i_{1,2}|$ and $\log a_{1,2}$ ($p = 7.97 \times 10^{-9}$) and excluding $e_{\mathrm{in}}=0$ fits ($p = 1.44 \times 10^{-10}$).
   - **Strict 1:1 4D-Matched Pairs & Cold Outer Orbits:** At identical $e_{\mathrm{out}}$ and $\sigma_{e_{\mathrm{in}}}$, Guaranteed-ZLK triples exceed coplanar twins across 170 MA-Stable pairs ($0.342$ vs $0.238$, Wilcoxon $p = 1.43 \times 10^{-7}$) and 26 Gold pairs ($0.337$ vs $0.142$, $2.4\times$, $p = 6.13 \times 10^{-5}$), and persist in circular outer orbits ($e_{\mathrm{out}} < 0.25$: $0.337$ vs $0.180$, $p = 6.77 \times 10^{-8}$; Gold $0.359$ vs $0.093$, $3.9\times$).
   - **Direct 3D Mutual-Plane Apsidal Libration ($\omega_{\mathrm{in}}^{\mathrm{mut}}$):** For eccentric inner orbits ($e_{\mathrm{in}} > 0.25$), Guaranteed-ZLK triples cluster sharply around $\omega_{\mathrm{in}}^{\mathrm{mut}} = 90^\circ/270^\circ$: $\langle\sin^2\omega_{\mathrm{in}}^{\mathrm{mut}}\rangle = 0.5845 \pm 0.0221$ ($N=139$, $p = 9.72 \times 10^{-5}$), surging to **$0.7472 \pm 0.0332$** in Clean ($N=37$, **$p = 4.26 \times 10^{-9}$, $+7.4\sigma$**) and **$0.7713 \pm 0.0410$** in Gold ($N=20$, **$p = 1.22 \times 10^{-6}$, $+6.6\sigma$**, with 19/20 systems exceeding 0.87 on one root) and peaking specifically in $[39.23^\circ, 55^\circ)$ as predicted by the quadrupole ZLK separatrix $\sin^2\omega > 2/(5\sin^2\Phi)$. Four negative controls remain flat near $0.50$: coplanar eccentric controls ($0.458$--$0.514$), outer-orbit $\omega_{\mathrm{out}}^{\mathrm{mut}}$ ($0.499$--$0.550$), low-$e_{\mathrm{in}}$ ZLK triples ($0.474$--$0.520$), and 500 fixed-geometry empirical-$\omega_{\mathrm{in}}$ permutations ($0.498 \pm 0.022$, $0/500$ exceed observed).
5. **Global Mardling-Aarseth Stability Cliff & Two-Regime KCTF Unification:** Across all **2,333** dual-orbit triples, **91.3%** (astrometric, $r=+0.413$, $p=2.6 \times 10^{-41}$) and **89.2%** (spectroscopic, $r=+0.310$, $p=1.5 \times 10^{-26}$) obey the analytical Mardling & Aarseth (2001) stability cliff. Short-period `SB2SB1` triples ($P_{\mathrm{in}} < 5\,$d) display the circularized KCTF end-state (`79.7%` with $e_{\mathrm{in}} < 0.05$, $\mathrm{med}\,e_{\mathrm{in}} = 0.012$), whereas uncircularized `OrbitalAlternativeMultiple` triples ($P_{\mathrm{in}} = 50$--$350\,$d) bifurcate into a cold coplanar floor ($\mathrm{med}\,e_{\mathrm{in}} = 0.118$, $N=162$) and a ZLK upper branch ($0.412$, $N=21$) bracketing isolated field binaries ($0.325$, $N=451$).

## Top Benchmark Retrograde & Gold ZLK Targets for RV Follow-Up

| Gaia DR4 `source_id` | Class | RA [deg] | Dec [deg] | $G$ [mag] | Sig. | $P_{\mathrm{in}}$ [d] | $e_{\mathrm{in}}$ | $P_{\mathrm{out}}$ [d] | $[\Phi_{\min}, \Phi_{\max}]$ [deg] | $\sigma_\Phi$ [deg] |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---:|
| `2040301369041928192` | Retrograde | 284.804 | +28.466 | 11.30 | 41.1 | 77.3 | 0.356 ± 0.033 | 2503.7 | [128.5, 132.3] | 4.0 |
| `5631957531114701056` | Retrograde | 144.590 | -31.188 | 12.89 | 24.4 | 149.1 | 0.337 ± 0.051 | 1077.7 | [114.3, 174.0] | 5.3 |
| `5422718024510879616` | Retrograde | 139.841 | -46.375 | 11.91 | 16.6 | 39.5 | 0.027 ± 0.119 | 1716.0 | [129.3, 146.5] | 6.7 |
| `6678351271116310528` | Retrograde | 311.705 | -41.216 | 13.69 | 16.1 | 80.1 | 0.477 ± 0.040 | 3091.2 | [118.7, 138.2] | 5.8 |
| `5115189780477670656` | Retrograde | 55.374 | -12.013 | 10.78 | 14.3 | 10.1 | 0.428 ± 0.093 | 696.4 | [131.1, 149.4] | 8.0 |
| `1629472560168891520` | Retrograde | 241.312 | +63.078 | 9.94 | 10.9 | 5.7 | 0.282 ± 0.137 | 107.9 | [129.3, 160.7] | 11.4 |
| `5274398651866651264` | Gold ZLK | 120.974 | -66.778 | 11.13 | 47.5 | 48.2 | 0.109 ± 0.015 | 1799.7 | [42.5, 94.6] | 0.9 |
| `5407740790666066816` | Gold ZLK | 150.160 | -48.977 | 9.68 | 46.6 | 40.4 | 0.165 ± 0.037 | 847.0 | [44.4, 132.0] | 1.2 |
| `2007620000826008320` | Gold ZLK | 337.432 | +57.345 | 13.25 | 35.5 | 42.6 | 0.308 ± 0.057 | 1784.0 | [50.8, 125.6] | 1.9 |
| `4635089196440668544` | Gold ZLK | 14.378 | -78.488 | 12.83 | 34.8 | 33.5 | 0.291 ± 0.051 | 856.0 | [55.0, 103.5] | 1.6 |
| `572320030170942848` | Gold ZLK | 22.255 | +82.609 | 13.19 | 33.0 | 23.0 | 0.456 ± 0.040 | 965.0 | [56.6, 92.0] | 3.5 |
| `2219268670534944512` | Gold ZLK | 328.923 | +66.054 | 10.59 | 30.2 | 15.2 | 0.409 ± 0.053 | 944.6 | [50.0, 104.5] | 3.1 |

## Data Provenance

All orbital solutions are drawn directly from the public ESA Gaia DR4 Archive (`gaiadr4.nss_multiple_orbits`, `gaiadr4.nss_two_body_orbit`, and `gaiadr4.gaia_source`).
