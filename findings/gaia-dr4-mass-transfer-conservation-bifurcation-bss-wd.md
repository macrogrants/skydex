---
id: gaia-dr4-mass-transfer-conservation-bifurcation-bss-wd
name: "The Mass-Transfer Conservation Bifurcation Across the 0.47 Msun Helium-Flash Core-Mass Gap in ESA Gaia DR4"
short_description: "52,929 Gaia DR4 WD binaries show a 36.7-sigma bimodal mass function and accretor-mass cliff across 0.47 Msun"
claim: "Across 52,929 guaranteed-dark white-dwarf binary candidates in ESA Gaia DR4 (plus 24,997 metal-poor and 8,880 luminous controls), circularized dark companions split at 36.7 sigma into stripped-RGB He-WDs (0.382 Msun) and post-AGB CO-WDs (0.565 Msun), with an abrupt +0.361 Msun accretor-mass cliff across the 0.47 Msun helium-flash gap showing conservative Case B mass transfer (beta_B ~ 0.57) versus non-conservative Case C / Wind-RLOF (beta_C ~ 0.05)."
claim_type: discovery
kind: binary-evolution
moving: false
discoverer: "Wilson Ching Wai Fung (@wilsoncwfung)"
discovered_date: "2026-12-22"
viewer: figure
images:
  figure: "findings/assets/gaia-dr4-mass-transfer-conservation-bifurcation-bss-wd/figure.webp"
  figure_caption: "Accretor-mass cliff, bimodal white-dwarf mass function, and conservation-regime inversion across the 0.47 Msun helium-flash core-mass gap in ESA Gaia DR4"
---

![Accretor-mass cliff, bimodal white-dwarf mass function, and conservation-regime inversion across the 0.47 Msun helium-flash core-mass gap in ESA Gaia DR4](assets/gaia-dr4-mass-transfer-conservation-bifurcation-bss-wd/figure.webp)

**Status:** Regular Article submitted to *The European Physical Journal Plus* (Springer Nature / SIF, `EPJP-S-26-10673`, submitted 2026-12-22).

## Summary

Binary mass transfer governs the formation of blue stragglers, barium stars, and degenerate binaries, yet the conservation efficiency $\beta \equiv \Delta M_{\mathrm{acc}} / |\Delta M_{\mathrm{don}}|$ across red-giant-branch (RGB; Case~B) versus asymptotic-giant-branch (AGB; Case~C) evolution has remained weakly constrained by projection-blurred radial-velocity samples. Exploiting ESA Gaia Data Release 4 (DR4), I analyze all **52,929** guaranteed-dark white-dwarf binary candidates (`fluxratio_upper < 0.03`, `27,882` `AstroSpectroSB1` + `25,047` `Orbital`) with **100%** three-dimensional kinematics and GSP-Spec metallicities, complemented by **24,997** zero-flux-cut metal-poor binaries and **8,880** luminous-companion controls.

Five interlocking discoveries emerge:

1. **$36.7\sigma$ Bimodal White-Dwarf Mass Function:** Across all **9,372** circularized ($e < 0.12$) dark companions in $M_2 \in [0.25, 0.72]\,M_\odot$, unbinned maximum likelihood separates stripped-RGB He-WDs (`37.0%` at $0.382 \pm 0.064\,M_\odot$) from post-AGB CO-WDs (`63.0%` at $0.565 \pm 0.059\,M_\odot$; $\Delta\ln\mathcal{L} = +674.4$, $\Delta\mathrm{BIC} = +1{,}321.3$), persisting at $28.7\sigma$ within $d < 400\,$pc ($N = 4{,}681$), $20.3\sigma$ in kinematically old binaries ($v_T > 60\,$km\,s$^{-1}$), $19.4\sigma$ in metal-poor binaries ($[\mathrm{M/H}] < -0.5$), and $17.6\sigma$ in pure `AstroSpectroSB1`.
2. **Abrupt Accretor-Mass Cliff Across the $0.47\,M_\odot$ Helium-Flash Gap:** Across the helium-flash core-mass ceiling, visible accretor masses plunge by **$\Delta M_1 = +0.361 \pm 0.013\,M_\odot$** ($1.149$ vs.\ $0.787\,M_\odot$, $p = 2.29 \times 10^{-93}$), localized by change-point regression at **$M_{\mathrm{cliff}} = 0.500\,[0.470, 0.510]\,M_\odot$** ($\Delta\mathrm{BIC} = +375.8$) and confirmed **model-independently** via raw Gaia photometry ($\Delta M_G = -2.68\,$mag overall, $-3.23\,$mag within $400\,$pc, $p = 1.21 \times 10^{-99}$) and GSP-Spec temperatures ($\Delta T_{\mathrm{eff}} = +1{,}563\,$K). The $2 \times 2$ regime inversion survives all 15 vetoes: volume-limited $d < 400\,$pc ($\mathrm{IntRR} = 8.4\times$, $\mathrm{CircOR} = 8.31$, $p = 3.87 \times 10^{-25}$), $d < 300\,$pc ($\mathrm{IntRR} = 10.0\times$, $\Delta M_1 = +0.423\,M_\odot$), fixed-period $500$--$900\,$d ($\mathrm{CircOR} = 36.90$, $p = 1.10 \times 10^{-52}$), pure `AstroSpectroSB1` ($\mathrm{IntRR} = 11.6\times$), zero-flux-cut ($\mathrm{CircOR} = 4.56$, $p = 5.75 \times 10^{-46}$), and MS-background-subtracted excess ($\mathrm{ExcessOR} = 34.62$, $p = 2.12 \times 10^{-116}$).
3. **3D Kinematic Proof of 10-Gyr Rejuvenation & Field BSS Channel Separation:** Circular metal-poor BSS+He-WD binaries ($N = 273$) share the exact $10\,$Gyr Galactic velocity dispersion of circular Sub-TO+CO-WD binaries ($N = 865$; median $v_T = 52.5$ vs.\ $53.4\,$km\,s$^{-1}$, $p = 0.601$) while more than doubling eccentric metal-poor F-star controls of identical $M_G$ and $T_{\mathrm{eff}}$ ($25.5\,$km\,s$^{-1}$, $p = 7.38 \times 10^{-22}$). Joint `AstroSpectroSB1` orbits separate dark He-WD (`50.0%` circular), dark CO-WD (`24.0%`), and luminous-MS triple-merger (`9.9%`, $p = 2.35 \times 10^{-19}$) BSS channels.
4. **Core-Mass--Period Relation & RGB $\mathrm{H}^-$ Metallicity Expansion:** Across **8,733** circular WDs (Spearman $r = +0.204$, $p = 1.12 \times 10^{-82}$), stripped-RGB He-WD orbits ($N = 2{,}132$) expand monotonically by **$+25.2\%$** across $\sim 1.13\,$dex in bin-median $[\mathrm{M/H}]$ ($624 \to 782\,$d, $p = 1.88 \times 10^{-5}$; $M_2$-controlled regression over $200$--$1{,}500\,$d: $+0.050 \pm 0.011\,$dex/dex, $p = 1.55 \times 10^{-5}$), whereas post-AGB CO-WD orbits ($N = 3{,}848$) remain flat ($p = 0.988$; controlled $p = 0.591$).
5. **Quantitative Conservation Dichotomy & Post-AGB Eccentricity Pumping:** Stripped-RGB Case~B RLOF operates conservatively (**$\beta_{\mathrm{B}} = 0.57^{+0.12}_{-0.10}$**), whereas post-AGB Case~C / Wind-RLOF is strongly non-conservative (**$\beta_{\mathrm{C}} = 0.05^{+0.08}_{-0.05}$, $< 0.19$ at $95\%$ CL**) and imprints a smooth $e \propto P^{1/3}$ eccentricity-pumping ramp ($e = 0.096 \to 0.148$; $\sigma_e < 0.02$: $0.091 \to 0.159$) above the $600$--$1{,}200\,$d circularization valley across **3,991** sub-turnoff CO-WD binaries.

## Bright Halo & Thick-Disk Benchmark Systems (`AstroSpectroSB1`)

| Gaia DR4 `source_id` | Class | $G$ [mag] | $d$ [pc] | $M_1$ [$M_\odot$] | $M_2$ [$M_\odot$] | $P$ [d] | $e$ | $[\mathrm{M/H}]$ | $v_T$ [km/s] |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `1962659011848363776` | He-WD BSS | 8.83 | 191 | 1.27 ± 0.07 | 0.423 ± 0.016 | 743.5 | 0.026 | -0.56 | 109.1 |
| `1743981954557353088` | He-WD BSS | 8.95 | 155 | 1.18 ± 0.08 | 0.429 ± 0.021 | 507.0 | 0.049 | -1.00 | 83.0 |
| `3501202540212450432` | He-WD BSS | 9.15 | 150 | 1.18 ± 0.07 | 0.377 ± 0.034 | 681.2 | 0.022 | -0.69 | 169.2 |
| `533752490867097856` | He-WD BSS | 9.51 | 182 | 1.19 ± 0.07 | 0.403 ± 0.025 | 534.9 | 0.009 | -0.81 | 137.0 |
| `6561016715958915584` | He-WD BSS | 9.58 | 265 | 1.18 ± 0.08 | 0.435 ± 0.023 | 699.8 | 0.019 | -0.90 | 184.2 |
| `2676926401177262848` | He-WD BSS | 9.78 | 282 | 1.46 ± 0.07 | 0.401 ± 0.024 | 257.7 | 0.033 | -0.90 | 70.6 |
| `3867850016937383424` | CO-WD Sub-TO (WRLOF) | 9.91 | 55 | 0.70 ± 0.01 | 0.546 ± 0.035 | 1821.5 | 0.108 | -0.55 | 97.0 |
| `5114629166987500544` | CO-WD Sub-TO (WRLOF) | 11.41 | 328 | 0.92 ± 0.07 | 0.637 ± 0.037 | 517.5 | 0.063 | -0.98 | 207.0 |
| `3570485825895360128` | CO-WD Sub-TO (WRLOF) | 11.64 | 495 | 0.85 ± 0.07 | 0.563 ± 0.041 | 247.5 | 0.039 | -1.66 | 203.9 |
| `3588305851365947648` | CO-WD Sub-TO (WRLOF) | 11.65 | 312 | 0.91 ± 0.07 | 0.562 ± 0.056 | 1621.3 | 0.047 | -0.60 | 123.2 |

## Data Provenance

All orbital solutions, companion masses, spectroscopic metallicities, and 3D kinematics are drawn directly from the public ESA Gaia DR4 Archive (`gaiadr4.nss_masses`, `gaiadr4.nss_two_body_orbit`, `gaiadr4.ap_rvs`, and `gaiadr4.gaia_source`).
