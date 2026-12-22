---
id: gaia-dr4-inverted-dynamo-jao-gap
name: "Universal Inverted Convective Dynamo Cycles and the Multi-Observable Magnetic Discontinuity Across the Fully-Convective Jao Gap (0.35 Msun) in ESA Gaia DR4"
short_description: "10,455 Gaia DR4 single dwarfs show a -10.1-sigma inverted dynamo without a tachocline and Jao Gap break"
claim: "Across 4,961 aliasing-vetoed, triple-purified single MS dwarfs in ESA Gaia DR4 (10,455 total, RUWE <= 1.25, empirical MS ridge, 926 hidden NSS binaries vetoed), magnetic cycle period decreases monotonically with rotation period as P_cyc ~ P_rot^(-0.077 +/- 0.008) (-10.1 sigma, Spearman p = 4.2e-22; five-control OLS t = -8.48 sigma; un-notched [400, 960] d -6.8 sigma), continuing unbroken strictly below the Jao Gap in 261 tachocline-free fully-convective M dwarfs (M_G > 10.4, BP-RP >= 2.55: beta = -0.093 +/- 0.027, p = 1.4e-4). Simultaneously, across 10,854 d < 65 pc single M dwarfs, crossing the M_G in [10.10, 10.40] Jao Gap dip (-14.6%, -3.80 sigma) triggers a local magnetic-activity break peaking at M_G0 = 10.20 (+7.65 sigma; 1:1 (G, v_T)-matched p = 6.5e-7), a -41.5% drop in detected median rotation period (p = 5.0e-17), and a 14.7x fractional flare-contrast jump (Delta F/F >= 5%, p = 8.8e-5) while fixed-luminosity flare rates remain consistent with no step (OR = 1.18, 95% CI [0.34, 5.16], p = 1.00)."
claim_type: discovery
kind: stellar-activity
moving: false
discoverer: "Wilson Ching Wai Fung (@wilsoncwfung)"
discovered_date: "2026-12-22"
viewer: figure
images:
  figure: "findings/assets/gaia-dr4-inverted-dynamo-jao-gap/figure.webp"
  figure_caption: "Inverted convective magnetic dynamo scaling (N = 4,961) and volume-limited Jao Gap flare contrast-bias decomposition (N = 10,854) in ESA Gaia DR4"
---

![Inverted convective magnetic dynamo scaling (N = 4,961) and volume-limited Jao Gap flare contrast-bias decomposition (N = 10,854) in ESA Gaia DR4](assets/gaia-dr4-inverted-dynamo-jao-gap/figure.webp)

**Status:** Regular Article submitted to *Astronomy & Astrophysics* (A&A, `aa65086-26`, submitted 2026-12-22).

## Summary

Whether cyclic stellar magnetic dynamos require a radiative--convective tachocline and whether rapid-to-moderate rotators follow a positive Böhm-Vitense slope ($P_{\mathrm{cyc}} \propto P_{\mathrm{rot}}^{+1}$) or the inverted negative scaling predicted by 3D global MHD convective dynamo models have remained contested because prior catalogs contained fewer than $\sim 150$ stars and fewer than $\sim 15$ fully-convective M dwarfs. Exploiting ESA Gaia Data Release 4 (DR4), I analyze **10,455** triple-purified single main-sequence (MS) FGKM dwarfs within $400\,$pc carrying simultaneous rotation and activity-cycle periods (`ruwe <= 1.25`, empirical single-star MS ridge, and explicit cross-veto removing **926** hidden Gaia DR4 NSS orbital/accelerating binaries), alongside a volume-limited $d < 65\,$pc census of **10,854** triple-purified single M dwarfs bracketing the fully-convective Jao Gap ($M_G \approx 10.20$, $0.35\,M_\odot$).

Four interlocking discoveries emerge:

1. **Universal Inverted Convective Dynamo Scaling ($-10.1\sigma$):** Across **4,961** aliasing-vetoed single MS dwarfs ($P_{\mathrm{rot}} = 0.57$--$22.4\,$d, $P_{\mathrm{cyc}} = 265$--$979\,$d; excising scanning-law bands $[170, 265]$, $[340, 390]$, $[520, 580]$, and $\ge 980\,$d), magnetic cycle period decreases monotonically with rotation period:
   $$P_{\mathrm{cyc}} \propto P_{\mathrm{rot}}^{-0.0770 \pm 0.0076} \quad (Z = -10.11\sigma,\ p_{\mathrm{OLS}} = 8.3 \times 10^{-24};\ \rho_{\mathrm{S}} = -0.137,\ p_{\mathrm{S}} = 4.2 \times 10^{-22}),$$
   ruling out a positive $+1.0$ slope and corroborating the negative sign predicted by 3D global MHD convective dynamo simulations. The inverted scaling survives exact integer segment-count stratification inside every single stratum ($N_{\mathrm{seg}} = 4$--$9$, strengthening to $\beta = -0.171 \pm 0.039$, $\rho_{\mathrm{S}} = -0.411$ at $N_{\mathrm{seg}} = 8$), five-control multivariate OLS ($\log N_{\mathrm{seg}}, G, G_{\mathrm{BP}}-G_{\mathrm{RP}}, \log \mathrm{activity}, \log v_T$: $t = -8.48\sigma$), the un-notched continuous window $[400, 960]\,$d ($N = 4{,}243$, $\beta = -0.0358 \pm 0.0053$, $-6.79\sigma$, smoothly unimodal), non-parametric Theil--Sen ($-0.0649$), $5{,}000$-trial permutation ($Z = -9.66\sigma$), and metallicity invariance ($[\mathrm{M/H}] < -0.15$ vs.\ $\ge +0.10$), while flattening among kinematically hot stars ($v_T \ge 45\,$km\,s$^{-1}$) in both FGK and M dwarfs.
2. **Tachocline-Free Cyclic Dynamos Strictly Below the Jao Gap:** Mapping $\beta$ across five spectral classes separated cleanly at the $M_G = 10.20$ ($G_{\mathrm{BP}} - G_{\mathrm{RP}} \approx 2.55$) boundary shows unbroken continuity from solar-type G dwarfs ($-0.096 \pm 0.024$, $N = 877$), Early K ($-0.055$, $N = 1{,}384$), Late K ($-0.070$, $N = 1{,}056$), and Early/Mid M strictly above the gap ($M_G < 10.2$: $-0.100 \pm 0.014$, $N = 1{,}087$) straight into **261 strictly sub-Jao-Gap tachocline-free fully-convective M dwarfs** ($M_G > 10.4$ and $G_{\mathrm{BP}} - G_{\mathrm{RP}} \ge 2.55$: $\beta = -0.0925 \pm 0.0267$, $Z = -3.46\sigma$, $\rho_{\mathrm{S}} = -0.234$, $p_{\mathrm{S}} = 1.4 \times 10^{-4}$; all $G_{\mathrm{BP}}-G_{\mathrm{RP}} \ge 2.55$: $N = 462$, $-4.45\sigma$, $p_{\mathrm{S}} = 3.0 \times 10^{-6}$; all pure $M_G > 10.4$: $N = 590$, $-5.81\sigma$). Within fixed colour bins, $\gamma \equiv d\log_{10}(\omega_{\mathrm{cyc}}/\Omega)/d\log_{10}\mathrm{Ro} \approx 1 - \beta > 1$ ($+1.031 \pm 0.029$ below the gap), while median cycle periods show no statistically significant discontinuity across $M_G = 10.20$ ($652$ vs.\ $598\,$d, $p = 0.066$ aliasing-vetoed; $573$ vs.\ $526\,$d, $p = 0.99$ unvetoed).
3. **Multi-Observable Magnetic Discontinuity Pinned to $M_{G,0} = 10.20$:** Across **10,854** volume-limited ($d < 65\,$pc) triple-purified single M dwarfs ($3{,}987$ modulated, $3{,}723$ with $P_{\mathrm{rot}} > 0$, $114$ flaring), the Gaia DR4 luminosity function recovers the $-14.6\%$ ($Z = -3.80\sigma$) Jao Gap density dip across $[10.10, 10.40]$ ($576$ vs.\ $674.8$ expected). A local $\pm 0.6\,$mag sliding change-point scan on a $0.10\,$mag grid localizes the global peak of the surface magnetic-activity break to **exact $M_{G,0} = 10.20$** ($Z = +7.65\sigma$, Bonferroni-corrected $p_{\mathrm{corr}} < 10^{-12}$). Across $[9.2, 10.0]$ vs.\ $[10.4, 11.4]$, median activity jumps **$+41.3\%$** ($0.00951 \to 0.01343$, $p = 3.14 \times 10^{-35}$) and detected median $P_{\mathrm{rot}}$ drops **$-41.5\%$** ($9.16 \to 5.36\,$d, $p = 4.97 \times 10^{-17}$), both confirmed inside **460 exact 1:1 $(G, v_T)$-matched pairs** ($+30.1\%$ activity, $p = 6.46 \times 10^{-7}$; $7.30 \to 6.17\,$d, $p = 4.78 \times 10^{-3}$).
4. **Honest Flare Contrast-Bias Decomposition:** Raw volume-limited Gaia DR4 flares surge $6.33\times$ ($95\%$ CI $[2.03, 31.9]$, $p = 1.04 \times 10^{-4}$), fixed-brightness $G \in [12.5, 14.5]$ flares surge $18.49\times$ ($[3.06, 755]$, $p = 1.44 \times 10^{-5}$), and fixed relative-contrast flares ($\Delta F/F \ge 5\%$) surge **$14.73\times$** ($[2.45, 601]$, $p = 8.77 \times 10^{-5}$). Conversely, at fixed instantaneous $G$-band flare excess luminosity ($L_{\mathrm{fl}} \ge 3 \times 10^{-4}\,L_{\odot,G}$), above- and below-gap rates are statistically consistent with no step ($\mathrm{OR} = 1.18$, $95\%$ CI $[0.34, 5.16]$, $p = 1.00$), demonstrating that declining quiescent luminosity dominates the apparent flare surge while exposing habitable-zone planets around fully-convective M dwarfs to $> 14\times$ more frequent large fractional irradiance spikes.

## Bright Benchmark Follow-Up Targets (Triple-Purified Single MS)

| Gaia DR4 `source_id` | Regime | $G$ [mag] | $d$ [pc] | $M_G$ [mag] | $G_{\mathrm{BP}}-G_{\mathrm{RP}}$ | $P_{\mathrm{rot}}$ [d] | $P_{\mathrm{cyc}}$ [d] | $\mathrm{Ro}$ |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `4524317420039164544` | G dwarf | 7.38 | 35.4 | 4.63 | 0.83 | 1.35 ± 0.02 | 272.0 ± 0.7 | 0.102 |
| `2960755977743598720` | G dwarf | 9.52 | 92.8 | 4.68 | 0.80 | 3.53 ± 0.04 | 867.3 ± 19.7 | 0.289 |
| `5631074692000763264` | G dwarf | 9.59 | 98.9 | 4.62 | 0.76 | 6.13 ± 0.12 | 813.2 ± 16.9 | 0.556 |
| `1948709198586896384` | K dwarf | 9.28 | 43.7 | 6.08 | 1.13 | 8.20 ± 1.13 | 285.1 ± 0.6 | 0.410 |
| `3178069026432500992` | K dwarf | 9.58 | 68.8 | 5.39 | 1.02 | 2.81 ± 0.18 | 282.5 ± 0.7 | 0.158 |
| `4984303053017591040` | K dwarf | 10.61 | 78.4 | 6.13 | 1.16 | 12.59 ± 1.78 | 632.0 ± 7.2 | 0.613 |
| `1851787179879007232` | Early/Mid M | 10.96 | 37.4 | 8.10 | 1.99 | 7.86 ± 0.45 | 954.4 ± 27.3 | 0.189 |
| `1865066394129330944` | Early/Mid M | 11.10 | 44.6 | 7.85 | 1.91 | 3.20 ± 0.13 | 293.7 ± 0.8 | 0.084 |
| `5442124610898498816` | Early/Mid M | 12.04 | 62.6 | 8.06 | 1.85 | 8.41 ± 0.73 | 413.7 ± 2.0 | 0.234 |
| `161252970877957632` | Full-Conv. M | 13.70 | 44.8 | 10.44 | 2.68 | 6.48 ± 0.19 | 265.5 ± 0.7 | 0.075 |
| `838065015575963008` | Full-Conv. M | 14.13 | 52.5 | 10.53 | 2.79 | 3.07 ± 0.38 | 950.7 ± 25.5 | 0.032 |
| `357436975196070144` | Full-Conv. M | 14.94 | 40.7 | 11.89 | 3.15 | 2.77 ± 0.22 | 723.7 ± 10.9 | 0.022 |
| `1836020354952587264` | Full-Conv. M | 15.00 | 75.4 | 10.61 | 2.71 | 8.90 ± 1.27 | 780.3 ± 14.6 | 0.100 |
| `4556127081705821568` | Full-Conv. M | 15.14 | 66.9 | 11.01 | 2.83 | 2.86 ± 0.03 | 819.9 ± 16.6 | 0.029 |
| `2981074063570511488` | Full-Conv. M | 15.22 | 72.6 | 10.91 | 2.90 | 0.550 ± 0.003 | 846.0 ± 17.6 | 0.005 |
| `6500253374081009280` | Full-Conv. M | 15.23 | 71.3 | 10.96 | 2.87 | 1.53 ± 0.08 | 331.6 ± 1.1 | 0.015 |

## Data Provenance

All rotation periods, activity cycles, flares, spectroscopic metallicities, and non-single-star binary vetoes are retrieved directly from the public ESA Gaia DR4 Archive (`gaiadr4.vari_rotation_modulation`, `gaiadr4.vari_flaring_star`, `gaiadr4.gaia_source`, `gaiadr4.ap_rvs`, `gaiadr4.nss_two_body_orbit`, and `gaiadr4.nss_acceleration_astro`).
