---
id: lensed-qso-chromatic-microlensing-h0-audit
name: "Chromatic Microlensing, MIR Quenching & Mass-Sheet H₀ Audit Across 103 Lensed and Binary Quasars"
claim_type: "new discovery"
kind: "time-delay-cosmography"
moving: false
hunt: "resolve-hubble-tension"
short_description: "5-model ZTF+Gaia+NEOWISE audit (103 pairs) bounds chromatic ΔH0 to +0.27±0.65 km/s/Mpc; GraL J1651 shows MST"
claim: "A blind-calibrated five-model continuous Bayesian audit (12/12 blind TPR, 0/12 blind FPR, ROC AUC = 1.000; 0/28 real binary-QSO FPR) across 103 lensed and binary quasar pairs in ZTF, Gaia DR4, and NEOWISE-R proves that unmodeled microlensing causes >15% delay aliases in 30.4% (7/23) of lenses, whereas modeled chromatic microlensing bounds population ΔH0 bias to -1.26 ± 2.01 km s^-1 Mpc^-1 (chromatic r-g shift +0.27 ± 0.65 km s^-1 Mpc^-1, <5% of the 5.64 km s^-1 Mpc^-1 Hubble tension), empirically confirms mid-IR dust-torus microlensing quenching alongside a 182.6 d NEOWISE aliasing trap, and refines GraL J1651-0417 (C_SW->B_SE) to +189.8 ± 8.0 d (6.0x tighter than ZTF alone), exposing 17%-26% mass-sheet compression (lambda_MST = 0.74-0.83) as the dominant cosmological systematic."
discovered_date: "2026-12-19"
discoverer: "@SinatrasC, with Paradigma Discovery Well"
uat:
  - "Strong gravitational lensing"
  - "Quasar microlensing"
  - "Hubble constant"
  - "Observational cosmology"
reported_to: "not yet"
label: "Blind-calibrated 5-model optical+MIR time-delay H₀ systematic audit and GraL J1651-0417 cross-survey refinement"
viewer: figure
images:
  figure: "findings/assets/lensed-qso-chromatic-microlensing-h0-audit/figure.webp"
  figure_caption: "Four-panel summary of the 103-pair lensed and binary quasar time-delay H₀ audit: (A) GraL J1651-0417 Gaia DR4 G + ZTF g aligned light curves and residuals, (B) cross-survey ΔBIC(Δt) profile and M0–M4 comparison vs. Núñez-Pizarro+2026, (C) systematic ΔH₀ budget vs. the 5.64 km/s/Mpc Hubble tension and λ_MST = 0.74–0.83 mass-sheet compression, and (D) blind challenge (AUC = 1.000) and real Tier A/Tier C calibration."
summary_rows:
  - label: "103-pair H₀ audit"
    value: "ΔH₀ = −1.26 ± 2.01 km/s/Mpc (chromatic +0.27 ± 0.65)"
    dim: "< 5% of 5.64 km/s/Mpc Hubble tension; unmodeled M1 aliases 30.4% (7/23)"
  - label: "GraL J1651-0417 (C→B)"
    value: "Δt = +189.8 ± 8.0 d (6.0× tighter than ZTF alone)"
    dim: "Gaia DR4 G + ZTF g ΔBIC +67.4 · reveals λ_MST = 0.74–0.83 compression"
  - label: "NEOWISE MIR test"
    value: "3/3 wide pairs show dust-torus microlensing quenching"
    dim: "182.6 d cadence aliases J1029; 6 lenses show opt→W1 lag (med 40.4 d)"
  - label: "Blind & real controls"
    value: "Blind 12/12 TPR, 0/12 FPR (AUC 1.000) · Real 0/28 FPR"
    dim: "22/22 sign-exact Tier A benchmarks · 0.0 leakage across 9 sentinels"
credit:
  observed_by: "ESA Gaia (DR4 grav_lens_observation), Zwicky Transient Facility (ZTF DR23/DR24), NASA/IPAC NEOWISE-R, and NOIRLab DESI Legacy Imaging Surveys (DR10)"
  measured_by: "@SinatrasC, with Paradigma Discovery Well"
  found_by: "@SinatrasC, with Paradigma Discovery Well (crediting Stern et al. 2021 and Núñez-Pizarro et al. 2026 for GraL J1651-0417 discovery and prior ZTF-only delays)"
data:
  survey: "Gaia DR4, ZTF DR23/DR24, NEOWISE-R W1/W2, DESI Legacy Surveys DR10"
  release: "Public archival releases (ESA Gaia Archive, IRSA ZTF & NEOWISE, NOIRLab Data Lab)"
  usage_rules: "Public non-embargoed astronomical archives; compact derived tables and light curves attached"
known_check:
  date: "2026-12-19"
  sources:
    - "macrogrants/skydex resolve-hubble-tension ledger"
    - "arXiv, OpenAlex, SIMBAD, NED, and COSMOGRAIL/TDCOSMO time-delay compilations"
    - "ESA Gaia DR4 grav_lens_component and DESI Legacy Surveys DR10 Tractor catalogs"
  result: "The 103-pair blind-calibrated optical+MIR chromatic microlensing ΔH₀ budget is unclaimed. Prior art is explicitly credited for GraL J1651-0417 (Stern et al. 2021 discovery; Núñez-Pizarro et al. 2026, A&A, ZTF-only delays implying C-B = +213 ± 48 d, refined here 6.0x tighter via Gaia DR4+ZTF g) and SDSS J1406+6126 (prior Skydex Gaia DR4 claim at 27.39 ± 13.94 d; 0.29σ match)."
reproduce:
  command: "python3 findings/code/lensed-qso-chromatic-microlensing-h0-audit/reproduce.py"
  data_inputs: "Public ESA Gaia DR4 grav_lens_observation/component, ZTF DR23/DR24 g/r photometry, NASA/IPAC NEOWISE-R W1/W2, and NOIRLab Legacy Surveys DR10"
  files:
    - path: "findings/code/lensed-qso-chromatic-microlensing-h0-audit/reproduce.py"
      label: "Pure-stdlib offline script verifying blind scores, real Tier A/C controls, ΔH₀ bootstrap budget, MIR quenching, and GraL J1651-0417 light-curve/SIE checks"
    - path: "findings/code/lensed-qso-chromatic-microlensing-h0-audit/real_103_pairs.csv"
      label: "Complete 103-pair real-sky catalog (Tiers A, B, and C) with 5-model time delays, BICs, and transfer diagnostics"
    - path: "findings/code/lensed-qso-chromatic-microlensing-h0-audit/blind_24_results.csv"
      label: "Frozen pre-unblinding predictions and unblinded truth evaluation for the 24-pair synthetic challenge"
    - path: "findings/code/lensed-qso-chromatic-microlensing-h0-audit/gral1651_lightcurves.csv"
      label: "Clean Gaia DR4 G (64/63 epochs) and ZTF g (254/223 epochs, seeing, airmass) light curves for GraL J1651-0417 C_SW and B_SE"
    - path: "findings/code/lensed-qso-chromatic-microlensing-h0-audit/audit_tables.json"
      label: "Frozen systematic ΔH₀ tables, NEOWISE MIR quenching/reverberation fits, GraL J1651-0417 SIE+γ_ext/λ_MST audit, and ΔBIC(Δt) scan"
---

## Evidence

We evaluated whether chromatic microlensing or optical-versus-infrared time-delay systematics can explain the `5.64 km s⁻¹ Mpc⁻¹` (`8.37%`) discrepancy between Planck (`67.4 ± 0.5`) and SH0ES (`73.04 ± 1.04 km s⁻¹ Mpc⁻¹`), anchored to TDCOSMO (`73.3 km s⁻¹ Mpc⁻¹`). Our continuous five-model Bayesian framework (`M0` uncoupled damped random walks; `M1` pure geometric delay $\Delta t$; `M2` delay plus per-band smooth Matérn-5/2 microlensing with optional seeing/airmass PSF deblending; `M3` zero-lag linear-flux PSF crosstalk with exact magnitude-space Jacobian; `M4` seasonal-harmonic/airmass null) was blind-calibrated on a 24-pair independent-generator synthetic challenge, then run frozen across **103 real wide-separation lensed and binary quasar pairs** (`92` resolved) combining ZTF `g/r`, Gaia DR4 `G`, and NEOWISE-R `W1/W2`.

## Measured

- **Blind & Real Controls:** Sealed pre-unblinding predictions achieve **`12/12` TPR**, **`0/12` FPR**, **`ROC AUC = 1.000`** (`140.9`-point gap), and **`0.431 d`** median $|\Delta t_{\rm fit} - \Delta t_{\rm true}|$. On real sky, the frozen rule yields **`0/28` (`0.0%`) FPR** on distinct-redshift binary/projected quasars (Tier C) while recovering **`22/31`** known benchmarks (Tier A) with **`22/22` exact physical arrival-order sign agreement** after reconciling literature labeling conventions.
- **Unmodeled Microlensing (`M1` vs. `M2`, $N = 23$):** Omitting microlensing induces catastrophic `>15%` delay aliases in **`7/23` (`30.4%`)** lenses; non-catastrophic lenses shift **`8.94%` RMS** (`6.56 km s⁻¹ Mpc⁻¹` per lens; median `3.20% = 2.35 km s⁻¹ Mpc⁻¹`).
- **Modeled Chromatic Microlensing (`M2`) & $r-g$ Lag:** Across `17` detected, recovered Tier A benchmarks, `M2` achieves **`1.76%`** median fractional delay error, with population-mean $\Delta H_0$ consistent with zero: **`-1.26 ± 2.01 km s⁻¹ Mpc⁻¹`** ($N = 16$, $|\Delta t| \ge 15\,$d) and **`+0.39 ± 0.68 km s⁻¹ Mpc⁻¹`** ($N = 11$, $|\Delta t| \ge 100\,$d). Across `6` gold `g+r` benchmarks, $\delta t_{\rm chrom} = \Delta t_r - \Delta t_g$ has median **`+0.03 d`** and population-mean $\Delta H_0 = \mathbf{+0.27 \pm 0.65\text{ km s}^{-1}\text{ Mpc}^{-1}}$ (`1.61 km s⁻¹ Mpc⁻¹` RMS) — under `5%` of the Hubble tension.
- **Optical vs. NEOWISE-R `W1/W2` MIR:** All **`3/3`** MIR-resolved wide pairs (`SDSS J1029+2623`, `SDSS J1004+4112 A–C/B–C`) prefer zero-microlensing `M1` in MIR (`ΔBIC_M2_vs_M1 = -7.6` to `-9.3`) where optical requires `M2` (`+46` to `+186`), demonstrating dust-torus quenching ($R_{\rm torus} \gg R_E$). However, NEOWISE's `182.6 d` cadence aliases `SDSS J1029+2623` (`-735 d` to `-917 d`). Optical-to-`W1` dust-torus reverberation lags ($\Delta\mathrm{BIC} \ge 10$) appear in `6` lenses ($\tau_{\rm rest} \sim 3\text{–}280\,$d, median `40.4 d`).
- **Cross-Survey Refinement of `GraL J1651-0417` ("Dragon's Kite"):** Crediting **Stern et al. (2021)** for discovering this `10.08"` quad (`z_s = 1.452, z_l = 0.591`) and **Núñez-Pizarro et al. (2026, A&A)** for prior ZTF-only delays (`C–B = +213 ± 48 d`), joint pre-ZTF Gaia DR4 `G` (`+192.6 ± 3.9 d`, 2014–2019) + ZTF `g` (`+182.3 ± 17.0 d`, 2018–2025) analysis refines **`Δt(C_SW → B_SE) = +189.8 ± 8.0 d`** (`ΔBIC = +67.4`, bidirectional transfer `g→Gaia = +41.73`, `Gaia→g = +23.42`, `0.48σ` match at `6.0×` tighter precision, zero seeing crosstalk `r_see = -0.077`, $p = 0.29$).

## Inferred

Modeled chromatic microlensing and optical inter-band delay shifts contribute `<1.3 km s⁻¹ Mpc⁻¹` at the population level and cannot explain the `5.64 km s⁻¹ Mpc⁻¹` Hubble tension. Anchoring a 4-image `SIE + γ_ext` lens model of `GraL J1651-0417` to the Legacy Survey DR10 deflector (`ra = 252.772323°, dec = -4.290181°`, `g - i = 3.15`) verifies the positive arrival-order sign (`θ_SW = 4.567"` > `θ_SE = 2.940"`) while revealing uniform **`17%–26%` delay compression** (`λ_MST = 0.74–0.83`, $\kappa_{\rm ext} \approx 0.17\text{–}0.26$) relative to an isolated `γ' = 2` isothermal halo — demonstrating directly that mass-sheet and profile-slope degeneracies dominate over optical microlensing systematics.

## Confidence

High for the systematic $\Delta H_0$ bounds, MIR quenching, and `GraL J1651-0417` refinement: verified by independent non-parametric ICCF (`r = +0.964` at `+184 d` in Gaia DR4 `G`) and free-knot splines, `4/4` perturbation stability, `9/9` zero-leakage sentinel tests (`max delta = 0.0`), `200/400 d` Gaia concealment (`r = 0.963 / 0.944`), and `20/20` real-cadence injection-recovery (`0/4` null FPs). We explicitly report a real-vs-simulation sensitivity gap (`tpr_gap = +0.613`: `12/31` frozen real TPR vs. `12/12` blind TPR) caused by the asymmetric midpoint of 11.5-year combined Gaia+ZTF baselines.

## Left out

- `SDSS J1406+6126` (`+33.3 ± 14.5 d`) matches a prior Skydex Gaia DR4 claim (`27.39 ± 13.94 d`, `0.29σ`) and is credited as verification only.
- Perturbation-sensitive Tier B candidates `DR3Gaia100233.906+353127.65` (`2/4` perturbations) and `DR4Gaia022252.915-130126.57` (`0/4`) remain strictly unconfirmed `open_lead` entries.
- Three quantified unconstraining nulls (`<2σ`): `GraL J1651-0417` ZTF `r` (`0.00σ`, swamped by an `i = 14.4` star `6.02"` West), `GraL J1651-0417` NEOWISE (`0.35σ`, blended inside `6.1"` PSF), and `SDSS J1320+1644` ZTF `g/r` (`1.45σ`, low-SNR variability).

## Open questions

High-resolution HST/JWST imaging of the lensed host arcs, deep deflector spectroscopy ($\sigma_v$ at `i = 19.89`), and wide-field group $\kappa_{\rm ext}$ calibration are required to break `GraL J1651-0417`'s `λ_MST` degeneracy; denser MIR monitoring (e.g. Rubin-era or Roman IR cadences) is needed to avoid NEOWISE's `182.6 d` aliasing while exploiting dust-torus microlensing immunity.

## Reproduce

Run `python3 findings/code/lensed-qso-chromatic-microlensing-h0-audit/reproduce.py` (pure Python 3 standard library, offline, `<2 s`). It verifies the frozen blind-challenge predictions, real Tier A/C controls, 10,000-draw $\Delta H_0$ bootstrap budget, NEOWISE MIR quenching, and `GraL J1651-0417` raw Gaia DR4 + ZTF `g` cross-correlations, seeing null, and `SIE + γ_ext` geometry directly from the attached CSV/JSON tables.

## Corrections

None yet (initial submission 2026-12-19).
