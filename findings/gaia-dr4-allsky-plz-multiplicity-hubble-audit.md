---
id: gaia-dr4-allsky-plz-multiplicity-hubble-audit
name: Whole-Sky Gaia DR4 + 2MASS + AllWISE PLZ Metallicity, Multiplicity & Extinction-Law Audit of the Hubble Tension
short_description: 'All-sky Gaia DR4+2MASS+WISE PLZ audit: 3-candle LMC DEB lock, opposite Pop I/II gamma, and -3.9 km/s/Mpc dust trap'
claim: 'An untruncated parallax-space Astrometry-Based Luminosity (ABL) competing-model audit across 2,001,844 Gaia-CRF4 quasars, 933 Milky Way Classical Cepheids, 5,335 RRab RR Lyrae, and 15,450 O-rich Miras matched to 2MASS and AllWISE establishes: (1) opposite-sign metallicity slopes between Pop I Cepheids (gamma = -0.121 +/- 0.022 mag/dex in NIR W_JK and -0.243 +/- 0.031 in W_G) and Pop II RRab (+0.122 +/- 0.007 in W_G to +0.190 +/- 0.008 in W_W1; 13.5 sigma sign separation); (2) wavelength- and candle-dependent multiplicity bias (+83.0 +/- 28.3 mmag fainter in optical W_G Cepheids from blue companions, vanishing to +1.2 +/- 3.9 mmag population-averaged in MIR W_W1, Delta H0 = +0.04 +/- 0.13 km/s/Mpc, ruling out a 150 mmag binary Hubble-tension shift at 39 sigma; plus an opposite-sign +103.1 vs -30.2 mmag split between true NSS binary and high-RUWE O-rich Miras); (3) simultaneous 0.002-0.025 mag convergence of all three concealed LMC candles onto the geometric Pietrzynski+2019 DEB anchor
  (18.477 +/- 0.026); and (4) a +115.8 mmag (-3.90 km/s/Mpc) NIR extinction-law trap if legacy Cardelli 1989 (R_JK = 0.686) is used instead of Wang & Chen 2019 (0.473).'
claim_type: new discovery
kind: distance-ladder-systematic-audit
topic: cosmology
moving: false
hunt: resolve-hubble-tension
uat:
- Hubble constant
- Cepheid variable stars
- RR Lyrae variable stars
- Mira variable stars
- Metallicity
discoverer: '@SinatrasC, with Paradigma Discovery Well'
discovered_date: '2026-12-19'
reported_to: not yet
viewer: figure
images:
  figure: findings/assets/gaia-dr4-allsky-plz-multiplicity-hubble-audit/figure.webp
  figure_caption: Four-panel whole-sky Gaia DR4 + 2MASS + AllWISE distance-ladder audit. (A) Opposite-sign PLZ metallicity slopes between Pop I Cepheids and Pop II RRab across optical W_G, NIR W_JK, and MIR W_W1. (B) Multiplicity residuals showing optical W_G Cepheid blue-companion faintening (+83.0 mmag), vanishing MIR W_W1 shift (+8.5 mmag), and the +103.1 vs -30.2 mmag split in O-rich Miras. (C) Concealed LMC distance moduli from Milky Way fits locking onto the Pietrzynski+2019 DEB (18.477 +/- 0.026) while exposing the +116 mmag Cardelli-1989 R_JK=0.686 trap. (D) Bidirectional transfer margins and Competing-Model PASS validation scorecard.
identifiers:
- Gaia-CRF4 (N=2,001,844)
- LMC DEB (Pietrzynski+2019)
- SMC DEB (Graczyk+2020)
summary_rows:
- label: 2.00M CRF4 QSO ZP
  value: -0.11 ± 0.15 μas
  dim: Residual after ESA tentative_parallax_bias (raw -48.98 μas)
- label: Pop I vs II PLZ γ
  value: -0.121 vs +0.190 mag/dex
  dim: Cepheid W_JK vs RRab W_W1 (13.5σ sign flip)
- label: MW Cepheid MIR bin ΔH0
  value: +0.04 ± 0.13 km/s/Mpc
  dim: Rules out 150 mmag binary shift at 39σ
- label: Concealed LMC DEB
  value: 18.479 / 18.464 / 18.453
  dim: Cepheid / RRab / O-Mira vs 18.477 ± 0.026 DEB
- label: Cardelli-1989 dust trap
  value: +115.8 mmag (-3.90 km/s/Mpc)
  dim: H4 dust rival beats H1 when R_JK = 0.686
reproduce:
  command: python3 findings/code/gaia-dr4-allsky-plz-multiplicity-hubble-audit/reproduce.py
  files:
  - path: findings/code/gaia-dr4-allsky-plz-multiplicity-hubble-audit/reproduce.py
    label: Pure-stdlib offline verification script
  - path: findings/code/gaia-dr4-allsky-plz-multiplicity-hubble-audit/results_bundle.json
    label: Frozen verification artifact (results_bundle.json)
  - path: findings/code/gaia-dr4-allsky-plz-multiplicity-hubble-audit/modeling_experiment.json
    label: Sealed modeling-experiment audit bundle
credit:
  observed_by: ESA Gaia DR4 DPAC; 2MASS (UMass/IPAC-Caltech); AllWISE (NASA/JPL-Caltech/UCLA)
  measured_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)'
  found_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)'
data:
  survey: ESA Gaia DR4 GaiaSource, VariCepheid, VariRrlyrae, VariLongPeriodVariable, ApRvs, ApChem, Non-single_stars/*, SpuriousSignal, QsoCandidates, and LmcSmcMembers; 2MASS All-Sky Point Source Catalog (fp_psc), proper-motion propagated to J2000; AllWISE Source Catalog (allwise_p3as_psd), proper-motion propagated to J2010.5
  release: ESA Gaia DR4 whole-sky variability, ApRvs/ApChem, NSS, QsoCandidates, and LmcSmcMembers; 2MASS PSC; AllWISE
  usage_rules: All underlying catalogs are public archival releases (ESA Gaia DR4, IPAC/IRSA 2MASS and AllWISE).
known_check:
  date: '2026-12-19'
  sources:
  - All 6 prior Skydex resolve-hubble-tension entries (j1931-1653, snia-host-models-hubble-tension-audit, gaia-dr4-hst-cepheid-ccd-chromaticity, gaia-dr4-grav-lens-nine-new-quasar-time-delays, gaia-dr4-cepheid-mira-crowding-hubble-audit, gaia-dr4-bright-zp-shoes-cepheid-h0)
  - Pietrzynski et al. (2019, Nature 567, 200); Graczyk et al. (2020, ApJ 904, 13); Wang & Chen (2019, ApJ 877, 116); Breuval et al. (2022, ApJ 939, 89)
  result: 'Strictly orthogonal to all 6 prior Hubble-tension entries: first whole-sky joint Gaia DR4 ApRvs/Vari metallicity + 2MASS/AllWISE multi-band untruncated ABL competing-model audit separating Gaia DR4 NSS Pulsation rows from true orbital binaries, quantifying the +116 mmag Cardelli-1989 R_JK trap, and passing a sealed Competing-Model audit receipt.'
---

## Evidence

We test whether whole-sky Milky Way (MW) metallicity, multiplicity, parallax zero-point (ZP), or near-infrared (NIR) extinction systematics in Gaia DR4 can explain the ~5σ (~150 mmag) Hubble constant ($H_0$) tension. Combining whole-sky Gaia DR4 variability, Radial Velocity Spectrometer (`ApRvs`/`ApChem`), Non-Single-Star (`NSS`), and quasar (`QsoCandidates`) catalogs with proper-motion-propagated 2MASS (`J, H, Ks`) and AllWISE (`W1, W2`), we assemble parallax-untruncated samples selected solely on apparent magnitude, parallax error, and sky position: `2,001,844` clean Gaia-CRF4 quasars, `933` fundamental Classical Cepheids (`ApRvs` `[M/H]`; `828` with Fourier `vari_met`), `5,335` high-latitude (`|b|>15°`) RRab RR Lyrae, and `15,450` O-rich Miras (`110–380 d`).

Two archive pitfalls emerge immediately. First, `518/608` MW Cepheids, `245/420` O-rich Miras, and `481/526` RRab in `NssTwoBodyOrbit` carry `solution_type = Pulsation`, not binary orbits; naive table cuts drop single pulsators. Second, cutting on `parallax_over_error > 5` injects Eddington truncation bias (+15 to +80 μas), whereas fitting untruncated parallaxes directly in Student-$t$ ($\nu=5$) Astrometry-Based Luminosity (ABL) space eliminates both $1/\varpi$ Lutz-Kelker bias and contaminant hijack.

We fit five continuously optimized competing models via multi-start L-BFGS-B: `H1` (joint Period-Luminosity-Metallicity `PLZ` + binary shift $\Delta M_{\rm bin}$ + 2.00M-QSO-verified ESA ZP), `H2` ($\gamma_{[\rm Fe/H]}\equiv 0$), `H3` ($\Delta M_{\rm bin}\equiv 0$), `H4` ($\gamma\equiv 0$ with continuous $E(BP-RP)$ extinction-slope and $C^*$ crowding confounders), and `H5` (fixed Lindegren+2021 ZP `-17 μas`).

## Measured

| Test / Candle | Sample | Measurement | Comparison / Significance |
|---|---:|---:|---|
| CRF4 QSO ZP residual (`G=12–21`) | `2,001,844` | `-0.11 ± 0.15 μas` | Raw `-48.98 ± 0.15 μas`; flat over 7 `G` bins |
| Cepheid $\gamma$ (`ApRvs`, $W_G/W_{JK}/W_{W1}$) | `576/933/930` | `-0.243/-0.121/-0.126` | `±0.031/0.022/0.023`; `ΔBIC(H2−H1)=+51.5/+24.0/+21.9` |
| RRab $\gamma$ (`vari_met`, $W_G/W_{JK}/W_{W1}$) | `5,335` | `+0.122/+0.169/+0.190` | `±0.007/0.010/0.008`; `13.5σ` sign flip vs Cepheid $W_{JK}$ |
| Cepheid $\Delta M_{\rm bin}$ ($W_G/W_{JK}/W_{W1}$) | `90/136/136` | `+83.0/+23.2/+8.5 mmag` | Pop-avg $W_{W1}$: `+1.2±3.9 mmag` (`+0.04±0.13 km/s/Mpc`) |
| O-Mira $\Delta M_{\rm bin}$ ($W_{W1}$, NSS vs RUWE) | `432 / 6,869` | `+103.1±22.4` / `-30.2±8.6` | Opposite signs (`+4.6σ` vs `-3.5σ`, $N=15,450$) |
| Concealed LMC DEB (`18.477±0.026`) | `811/8,073/218` | `18.479 / 18.464 / 18.453` | Cep / RRab / Mira within `2–24 mmag`; `H2=18.537` |
| Concealed SMC DEB (`18.977±0.032`) | `470 / 262` | `18.936 / 18.914` | Beats `H2=19.120` and `H5=19.686` at both radii |
| Cardelli 1989 trap ($R_{JK}=0.686$) | `933` / `811` | `μ_LMC = 18.593` (`+115.8 mmag`) | `H4` dust rival beats `H1`; `ΔH0 = -3.90 km/s/Mpc` |

## Inferred

1. **Rung-1 metallicity and multiplicity do not resolve the Hubble tension.** Pop I Cepheids brighten with metallicity ($\gamma < 0$) while Pop II RRab fainten ($\gamma > 0$) at $13.5\sigma$, and all three candles independently lock onto the concealed Pietrzyński+2019 LMC Detached Eclipsing Binary (DEB) anchor within `2–24 mmag`.
2. **Binary bias depends on wavelength and candle.** Blue companions shift optical Wesenheit $W_G=G-1.90(BP-RP)$ faintward (`+83.0±28.3 mmag`), yet vanish in MIR $W_{W1}$ (`+0.04±0.13 km/s/Mpc` pop-avg), ruling out a `150 mmag` binary shift at `39.0σ`. O-rich Miras split sharply between true NSS binaries (`+103.1 mmag`) and high-RUWE convective/photocentric giants (`-30.2 mmag`).
3. **NIR extinction-law choice is a major Rung-1 lever.** Replacing Wang & Chen (2019, $R_{JK}=0.473$) with Cardelli (1989, $R_{JK}=0.686$) over-subtracts Galactic-plane reddening, flips the winner to `H4` (`ΔNLL=+0.0134`), and biases $\mu_{\rm LMC}$ by `+115.8 mmag` (`ΔH0=-3.90 km/s/Mpc`).

## Confidence

All nine Competing-Model gates pass with zero vetoes (`verdict = pass`):
- **Bidirectional transfer:** Cross-band transfer (`W_G ↔ W_JK`, `N=576`) favors `H1` over all four rivals (`H2–H5`) in both directions (`-3.0800` vs `-3.0744..-2.7548`; `-3.0402` vs `-3.0331..-2.7739`). Galactic Hemisphere transfer (`East ↔ West`) beats `H2`, `H4`, and `H5` bidirectionally while `H3` ties `H1` on NIR/MIR (`-2.4145` vs `-2.4082`), confirming vanishing NIR/MIR binarity.
- **Stress tests & leakage:** `7/7` perturbations (`σ_ϖ<0.03`, `RUWE 1.15`, low dust, `P>4 d`, $R_{JK}\in\{0.428,0.528\}$, `vari_met` + `2×` bounds) pass with zero bound hits. Corrupting hidden targets to `+999` across 4 folds gives `max_abs_prediction_delta = 0.0`.
- **Controls & blind mocks:** Real controls (20 slices vs 20 dust-stratified shuffled nulls) yield `13/20` TPR, `0/20` FPR (`rank_fraction=0.860`). An independent blinded 3D disk+dust challenge (`N=32`, frozen before unblinding) yields `12/16` TPR, `0/16` FPR, `ROC-AUC=0.992`, and $\gamma$ RMS `0.036 mag/dex` (sim-vs-real TPR gap `+0.10`, FPR gap `0.00`). Forward `+120 mmag` $W_{W1}$ binary injections recover `18/20`.

## Left out

- Saturated stars (`G<6.5` or 2MASS `K_s<4.5`) and non-`AAA` 2MASS rows in Cepheid $W_{JK}$.
- `518` Cepheid, `245` Mira, and `481` RRab `NssTwoBodyOrbit` `Pulsation` rows excluded from the binary flag.
- Cool O-rich Mira `ApRvs` `[M/H]` excluded due to TiO saturation near `-3 dex`; LMC Mira transfer uses pure $W_{W1}$ PL.

## Open questions

- High-resolution spectroscopy of faint LMC/SMC Cepheids (`N>200` per cloud) is needed to pin down the zero-point offset between Gaia DR4 `ApRvs` (`-0.11/-0.64/-1.09` MW/LMC/SMC) and external `[Fe/H]` scales.
- Bright-end (`G<13`) Gaia DR4 parallax residuals (`+2.7 to +11.4 μas` when floated freely) merit joint cluster and wide-binary calibration.

## Reproduce

```bash
python3 findings/code/gaia-dr4-allsky-plz-multiplicity-hubble-audit/reproduce.py
```

## Corrections

None yet (initial staged release, 2026-12-19).
