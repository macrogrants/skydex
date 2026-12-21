---
id: gaia-dr4-ms-tidal-circularization-age-kraft-break
name: "Main-Sequence Tidal Circularization, the Kraft-Break Convective Switch, and Direct Measurement of Q'_* Across 17,559 Isolated ESA Gaia DR4 Binaries"
short_description: "Gaia DR4 G/K binaries show 6.1-sigma MS tidal circularization at P=10-20 d, Kraft-break cutoff, and Q'_* = 1.9e7"
claim: "Across 218,303 short-period (1.5 <= P <= 100 d) orbital solutions in ESA Gaia Data Release 4—yielding 23,868 main-sequence binaries with sigma_e <= 0.03, including 17,559 convective G/K dwarfs (0.70 <= BP-RP <= 1.35; 10,380 SB1, 6,233 AstroSpectroSB1, 946 SB2) paired with full 3D Galactic velocities (v_T) and vertical oscillation energies (v_z,eff)—I detect a 6.1-sigma band-limited main-sequence tidal circularization resonance at P = 10-20 d (N = 4,013; Spearman rho(v_T, e) = -0.0960, p = 1.12e-9; rho(v_z,eff, e) = -0.0730, p = 3.62e-6), peaking sharply at P = 14-20 d (N = 2,090; rho(v_T, e) = -0.1299, p = 2.51e-9; rho(v_z,eff, e) = -0.0972, p = 8.48e-6) and vanishing cleanly below P = 7.5 d (already PMS-circularized) and in vertical energy above P = 20 d (p = 0.30-0.45 across P = 20-100 d). Across five Galactic age-velocity bins spanning tau_AVR = 1.0-10.5 Gyr (sigma_W = 7.5-33.5 km/s), the inner circular-to-eccentric onset P_0 remains nearly static (5.03 +/- 0.39 d to 5.77 +/- 0.30 d; +0.73 +/- 0.49 d, 1.5 sigma)—reconciling why Gaia DR3 inner-cutoff analyses (Bashi et al. 2023) missed main-sequence age evolution—whereas Meibom-Mathieu P_circ (6.21 -> 7.66 d), P(e=0.10) (7.33 -> 8.65 d, 4.2 sigma), P(e=0.15) (8.99 -> 10.78 d, 6.1 sigma), 90th-percentile envelope P_cut,90 (9.67 -> 10.93 d, 4.0 sigma), and strictly eccentric-tail horizons P_peri,10 = P(1-e)^(3/2) (5.45 -> 6.37 d, 3.3 sigma) and P_h,05 = P(1-e^2)^(3/2) (8.37 -> 9.23 d, 3.2 sigma) all expand systematically. Across identical Galactic velocity ranges (35 <= v_T < 65 vs. v_T < 20 km/s at P = 8-20 d), eccentricity damping switches off sharply across the Kraft break (T_eff = 6000-6250 K: Delta med(e) = -0.092 +/- 0.027, p = 6.25e-5 at 5200-5600 K and -0.062 +/- 0.028, p = 6.75e-3 at 4500-5200 K, dropping to +0.004 +/- 0.026, p = 0.473 at 6000-6250 K and +0.014 +/- 0.026, p = 0.793 at 6250-6600 K), proving that deep convective envelopes are required. The detection survives an exact 1:1 eight-dimensional matched control (N = 612 pairs matched without replacement on P, BP-RP, M_G, [M/H], G, sigma_e, K_1, and N_RV; paired Wilcoxon p = 1.11e-4, Mann-Whitney p = 1.96e-4, KS p = 3.26e-4) and all 11 targeted control and veto subsamples (p < 0.03 in every cut), including pure double-lined SB2 binaries (0% white dwarfs; N = 220, rho = -0.161, p = 0.017; P_90 drops 0.642 -> 0.301), unevolved K dwarfs (log g >= 4.40), fixed solar and metal-poor slices, small FLAME radii (0.65-0.95 R_sun), low-RUWE systems (<= 1.25), low mass functions (f(M) < 0.04 M_sun), and strictly non-circular tails (e > 0.05; N = 3,156, p = 1.55e-6). Two-sample covariance-weighted Hut (1981) secular forward modeling along constant-angular-momentum phase-plane tracks reproduces all four P_90 bins to chi^2_P90 = 1.01, rules out PMS-only circularization (Delta chi^2 = 34.6, F_1,7 = 10.69, p = 0.014), and measures log10(Q'_*) = 7.28 (+0.24/-0.12 rescaled; Q'_* = 1.9e7) under deblended main-sequence radii (identical 7.28 on e > 0.05; 7.76 +0.20/-0.26 with raw single-star FLAME radii), directly matching convective inertial-wave dissipation (Barker 2020, 2022)."
claim_type: discovery
kind: stellar-tidal-circularization
moving: false

discoverer: "@wilsoncwfung"
discovered_date: "2026-12-21"

uat:
  - "Tidal interaction"
  - "Spectroscopic binary stars"
  - "Orbital evolution"
  - "Stellar convective zones"
  - "Stellar kinematics"

viewer: figure

images:
  figure: "findings/assets/gaia-dr4-ms-tidal-circularization-age-kraft-break/figure.webp"
  figure_caption: "Two-panel ESA Gaia DR4 evidence for main-sequence tidal circularization across N = 17,559 convective G/K binaries: (a) e-log P median and 90th-percentile upper envelopes comparing young thin-disk (v_T < 22 km/s, N = 3,608) and old thick-disk/halo (v_T >= 70 km/s, N = 2,228) populations across the PMS floor (P < 7.5 d) and active MS damping zone (P = 10-20 d); (b) period-by-period Spearman correlations rho(v_T, e) and vertical-energy rho(v_z,eff, e) showing the razor-sharp band-limited peak at P = 14-20 d (p = 2.5e-9) that vanishes below 7.5 d and above 20 d."

summary_rows:
  - label: Gaia DR4 Sample
    value: "17,559 G/K (23,868 MS)"
    dim: "From 218,303 DR4 orbits (1.5-100 d, sigma_e <= 0.03) · 10,380 SB1, 6,233 AstroSpectroSB1, 946 SB2"
  - label: MS Tidal Peak
    value: "P = 14-20 d (p = 2.5e-9)"
    dim: "P = 10-20 d (N = 4,013): rho(v_T, e) = -0.096 (6.1 sigma) · vertical energy p = 3.6e-6 · flat P > 20 d"
  - label: Two-Regime Cutoff
    value: "P_0 static · P_circ grows"
    dim: "PMS floor P_0 = 5.03 -> 5.77 d (1.5 sigma) · P(e=0.15) = 8.99 -> 10.78 d (6.1 sigma) · P_peri,10 = 5.45 -> 6.37 d"
  - label: Kraft-Break Switch
    value: "Off at 6000-6250 K"
    dim: "Same-v_T Delta med(e) = -0.092 (p = 6.3e-5) at 5200-5600 K -> +0.004 (p = 0.47) at 6000-6250 K"
  - label: Matched & SB2 Vetoes
    value: "612 8D pairs + 11/11 cuts"
    dim: "Wilcoxon p = 1.1e-4 · Pure SB2 (0% WD) p = 0.017 (P_90: 0.642 -> 0.301) · e > 0.05 tail p = 1.5e-6"
  - label: Measured Q'_*
    value: "log10 Q'_* = 7.28 (+0.24/-0.12)"
    dim: "Deblended MS R_1 (7.76 raw FLAME) · Delta chi^2 = 34.6 vs PMS-only (chi^2_P90 = 1.01) · matches Barker (2022)"

reported_to: "Submitted to Celestial Mechanics and Dynamical Astronomy (Springer Nature, Subscription Track, SNAPP-adc5b2c9)"
---

## Summary

For 37 years, tidal-friction theory and binary-star observations have disagreed over whether solar-type binaries circularize exclusively during the ~10 Myr pre-main-sequence (PMS) Hayashi phase (Zahn & Bouchet 1989; Bashi, Mazeh & Faigler 2023) or continue to damp orbital eccentricity over gigayears on the main sequence via dynamical inertial waves in convective envelopes (Meibom & Mathieu 2005; Barker 2020, 2022). Using the complete untruncated ESA Gaia DR4 short-period binary catalog ($218{,}303$ orbits, $1.5 \le P \le 100$\,d), I isolate $23{,}868$ main-sequence binaries with $\sigma_e \le 0.03$, including $17{,}559$ convective G/K dwarfs paired with full 3D Galactic kinematics ($v_T$, vertical oscillation energy $v_{z,\mathrm{eff}} = \sqrt{W^2 + (\nu_z z)^2}$), per-star FLAME parameters, and `nss_masses`.

## Key Findings

1. **Band-Limited Main-Sequence Circularization Resonance ($P = 10$–$20$\,d):** Across $N = 4{,}013$ convective G/K binaries in $P = 10$–$20$\,d, orbital eccentricity declines strongly with Galactic kinematic age ($\rho(v_T, e) = -0.0960$, $p = 1.12 \times 10^{-9}$, $6.1\sigma$; $\rho(v_{z,\mathrm{eff}}, e) = -0.0730$, $p = 3.62 \times 10^{-6}$), peaking at $P = 14$–$20$\,d ($\rho(v_T, e) = -0.1299$, $p = 2.51 \times 10^{-9}$; $\rho(v_{z,\mathrm{eff}}, e) = -0.0972$, $p = 8.48 \times 10^{-6}$) and vanishing cleanly below $7.5$\,d (already PMS-circularized) and in vertical energy above $20$\,d ($p = 0.30$–$0.45$).
2. **Unified Two-Regime Reconciliation of Bashi et al. (2023) and Meibom & Mathieu (2005):** Across five Galactic AVR age bins ($\tau_{\mathrm{AVR}} = 1.0 \to 10.5$\,Gyr), the inner onset $P_0$ remains nearly static ($5.03 \pm 0.39 \to 5.77 \pm 0.30$\,d; $+0.73 \pm 0.49$\,d, $1.5\sigma$), explaining why Gaia DR3 inner-cutoff analyses detected no age trend. By contrast, $P_{\mathrm{circ}}^{\mathrm{MM05}}$ ($6.21 \to 7.66$\,d), $P(e=0.10)$ ($7.33 \to 8.65$\,d, $4.2\sigma$), $P(e=0.15)$ ($8.99 \to 10.78$\,d, $6.1\sigma$), $P_{\mathrm{cut},90}$ ($9.67 \to 10.93$\,d, $4.0\sigma$), and the strictly eccentric-tail horizons $P_{\mathrm{peri},10} = P(1-e)^{3/2}$ ($5.45 \to 6.37$\,d, $3.3\sigma$) and $P_{h,05} = P(1-e^2)^{3/2}$ ($8.37 \to 9.23$\,d, $3.2\sigma$) all expand systematically.
3. **Sharp Kraft-Break Convective Switch ($T_{\mathrm{eff}} = 6000$–$6250$\,K):** Comparing identical Galactic velocity windows ($35 \le v_T < 65$ vs. $v_T < 20\,\mathrm{km\,s^{-1}}$ at $P = 8$–$20$\,d), eccentricity damping is strongest in deep-convective G/K dwarfs ($\Delta\mathrm{med}(e) = -0.092 \pm 0.027$, $p = 6.25 \times 10^{-5}$ at $5200$–$5600$\,K; $-0.062 \pm 0.028$, $p = 6.75 \times 10^{-3}$ at $4500$–$5200$\,K), weakens across $5600$–$6000$\,K ($-0.021 \pm 0.026$, $p = 0.039$), and drops to strictly zero across the Kraft break ($6000$–$6250$\,K: $+0.004 \pm 0.026$, $p = 0.473$; $6250$–$6600$\,K: $+0.014 \pm 0.026$, $p = 0.793$).
4. **Confounder Elimination (8D Matched Control & 11/11 Subsamples):** Matching $N = 612$ Old ($v_T \ge 60$) and Young ($v_T < 28\,\mathrm{km\,s^{-1}}$) pairs 1:1 without replacement on $(\log_{10} P, G_{\mathrm{BP}}-G_{\mathrm{RP}}, M_G, [\mathrm{M/H}], G, \sigma_e, \log_{10} K_1, N_{\mathrm{RV}})$ preserves the damping cleanly ($\mathrm{med}(e) = 0.2036$ vs. $0.2373$, $P_{90} = 0.430$ vs. $0.480$; Wilcoxon $p = 1.11 \times 10^{-4}$, MW $p = 1.96 \times 10^{-4}$, KS $p = 3.26 \times 10^{-4}$). All 11 targeted control and veto subsamples pass at $p < 0.03$, including pure double-lined `SB2` binaries ($0\%$ white dwarfs; $N = 220$, $\rho = -0.161$, $p = 0.017$; $P_{90}: 0.642 \to 0.301$), non-circular $e > 0.05$ tails ($N = 3{,}156$, $p = 1.55 \times 10^{-6}$), low mass functions ($f(M) < 0.04\,M_\odot$, $p = 1.41 \times 10^{-4}$), unevolved K dwarfs ($\log g \ge 4.40$), fixed solar and metal-poor slices, small FLAME radii ($0.65$–$0.95\,R_\odot$), and low-`RUWE` ($\le 1.25$) binaries.
5. **Direct Field Measurement of $Q'_*$:** Two-sample covariance-weighted Hut (1981) secular forward modeling along constant-$h$ phase-plane tracks reproduces all four $P_{90}$ upper-envelope bins across $7.5$–$30$\,d to $\chi^2_{P90} = 1.01$, rules out PMS-only circularization ($\Delta\chi^2 = 34.6$, $F_{1,7} = 10.69$, $p = 0.014$), and yields $\log_{10} Q'_* = 7.28^{+0.24}_{-0.12}$ (rescaled $1\sigma$; $Q'_* = 1.9^{+1.4}_{-0.5} \times 10^7$) under deblended main-sequence radii $R_1 = (M_1/M_\odot)^{0.85}\,R_\odot$ (identical $7.28$ on $e > 0.05$; $7.76^{+0.20}_{-0.26}$ with raw single-star FLAME radii), directly matching convective inertial-wave dissipation (Barker 2020, 2022).

## Caveats & Methodological Notes

- Galactic kinematics provide a statistical population age clock rather than individual-star ages; an explicit audit of `gaiadr4.ap_rvs` confirms that single-star Gaia RVS $[\alpha/\mathrm{Fe}]$ ($\rho([\alpha/\mathrm{Fe}], v_T) = +0.049$) and mass-controlled FLAME isochrone ages ($\rho = -0.038$) are degraded by composite binary light and rotational broadening in close binaries, so future independent chemical-clock confirmation will rely on high-resolution ground-based spectroscopy (APOGEE, GALAH DR4, SDSS-V, 4MOST).
- Full-sample 1-parameter secular forward fits exhibit moderate residual dispersion ($\chi^2/\mathrm{dof} = 3.23$, dropping to $2.15$ on $e > 0.05$) driven by median damping at $P = 10$–$20$\,d from unmodeled stellar spin-down dispersion, kinematic bin age spread, and $\sim 3\%$–$5\%$ post-CE circular binaries.
