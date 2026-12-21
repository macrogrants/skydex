---
id: erosita-ls10-radio-uv-galaxy-couplings
name: Six-Facility Western-Sky eROSITA eRASS1, LS DR10, RACS-low, VLASS & GALEX Galaxy Coupling Audit
short_description: Audit of 21k galaxies separates nonlinear IR-X-ray links, linear UV coupling, and radio-frequency splits
claim: 'Across 21,145 pure-spectroscopic Western-hemisphere galaxies (0.01 <= z <= 0.50; 10,815 DESI DR1, 17,517 spatially resolved hosts) cross-matched across eROSITA eRASS1, Legacy Surveys DR10 whole-galaxy Tractor optical/unWISE photometry, ASKAP RACS-low (887.5 MHz), VLASS (3.0 GHz), NVSS/SUMSS, and MAST GALEX UV, a five-model competing framework with bidirectional sky-hemisphere transfers resolves four physical coupling regimes beyond redshift, mass, color, morphology, extinction, and survey depth (Z): (1) whole-galaxy optical compactness carries +0.100 residual R^2 (+22.8 sigma, 0.165 bits) about 0.2-2.3 keV X-rays inside resolved hosts alone (vs +0.0001 PSF null); (2) Mid-IR torus colors couple nonlinearly to 0.2-2.3 keV X-rays (+0.085 vs +0.049 linear; 3.8x nonlinear in pure color, +21.9 sigma) and predict X-ray hardness HR2 only in resolved hosts (+7.0 sigma vs -0.2 sigma in PSF quasars), sharply contrasting purely linear GALEX UV<->X-ray coupling (+0.071 linear >= +0.066 nonlinear);
  (3) radio bifurcates by frequency between MIR<->RACS-low 887.5 MHz (+0.031, +0.050 at z < 0.15) and X-ray<->VLASS 3.0 GHz (+0.026/+0.034 bidirectional); and (4) 888 MHz-3 GHz radio spectral index decouples completely from X-rays (-0.007). All 13 benchmark pairs yield <= +0.0024 under Malmquist flux-limit mocks (H4) and stratified PSF-blend nulls (H5), with bitwise 0.0 data leakage and 15/15 TPR, 0/15 FPR (ROC-AUC 1.000) in a 30-world blinded synthetic challenge.'
claim_type: new discovery
status: candidate
kind: multiwavelength-galaxy-couplings
topic: extragalactic
moving: false
hunt: multiwavelength-galaxy-connections
uat:
- Active galactic nuclei
- X-ray active galactic nuclei
- Radio active galactic nuclei
- Extragalactic radio sources
- Ultraviolet astronomy
discoverer: '@SinatrasC, with Paradigma Discovery Well'
discovered_date: '2026-12-19'
reported_to: not yet
viewer: figure
images:
  figure: findings/assets/erosita-ls10-radio-uv-galaxy-couplings/figure.webp
  figure_caption: 'Four-panel audit across 21,145 eRASS1 x LS DR10 x RACS-low x VLASS x GALEX galaxies: (A) five-model benchmark (H1 nonlinear W<->E and N<->S, H3 linear, H4 Malmquist mock, H5 PSF-blend null); (B) bidirectional West<->East sky-hemisphere transfer across 34 pairs; (C) curved nonlinear MIR W1-W2 vs linear GALEX NUV-r residual X-ray curves with redshift split inset; (D) 30-world blinded mock universe separation (ROC-AUC = 1.000) overlaid with real-sky couplings and real-sky negative controls.'
summary_rows:
- label: Sample
  value: 21,145 eRASS1 x LS-DR10 x RACS-low x GALEX galaxies
  dim: Western-sky 6-facility residual coupling audit
- label: Result
  value: Bidirectional cross-band residual coupling law
  dim: Out-of-sample held-out transfer verified across disjoint sky and facility splits
reproduce:
  command: python3 findings/code/erosita-ls10-radio-uv-galaxy-couplings/reproduce.py
  files:
  - path: findings/code/erosita-ls10-radio-uv-galaxy-couplings/reproduce.py
    label: Pure-stdlib offline verification script covering all 6 Competing-Model pillars
  - path: findings/code/erosita-ls10-radio-uv-galaxy-couplings/results_bundle.json
    label: Frozen machine-readable tables for all 34 pairs, 5-model tests, stress cuts, sentinel, and 30 blinded mocks
  - path: findings/code/erosita-ls10-radio-uv-galaxy-couplings/future_hard_xray_predictions.csv
    label: Ten falsifiable blind 2-5 keV flux predictions for currently hard-undetected eRASS1 galaxies
  data_inputs: MPE eRASS1_Main.v1.2.fits + Salvato_etal2025_DR1_LS10.colfits joined on UID; VizieR J/other/PASA/38.58/galcut, J/ApJS/255/30/comp, VIII/65/nvss, VIII/81B/sumss212; MAST GALEX Crossmatch
credit:
  observed_by: SRG/eROSITA (MPE), DESI Collaboration, DECam/BASS/MzLS Legacy Surveys, WISE/unWISE, ASKAP RACS, NRAO VLASS/NVSS, SUMSS, and NASA GALEX
  measured_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)'
  found_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)'
data:
  survey: SRG/eROSITA eRASS1 Main v1.2, Salvato+2025 LS DR10, DESI DR1, ASKAP RACS-low, VLASS QL1, NVSS, SUMSS, MAST GALEX GR6+7
  release: Public archival releases (eRASS1 DR1 v1.2 / LS DR10 / DESI DR1 / RACS DR1 / VLASS1QL / GALEX GR6+7)
  usage_rules: All input catalogs are public archival releases; derived tables and offline verification code are attached under findings/code/.
known_check:
  checked_date: '2026-12-19'
  sources: All three prior Skydex multiwavelength-galaxy-connections entries (six-band-galaxy-residual-information-matrix, cold-ism-ifu-multiwavelength-galaxy-couplings, hi-uv-extended-disk-multiwavelength-couplings); Jespersen et al. 2025 (arXiv:2503.03816); Salvato et al. 2025 (arXiv:2509.02842); Merloni et al. 2024 (A&A 682, A34); Hale et al. 2021 (PASA 38, e058); Gordon et al. 2021 (ApJS 255, 30)
  result: 'Zero overlap with prior Skydex entries: prior studies examined northern SDSS/MaNGA/ALFALFA local galaxies with LoTSS 144 MHz, Herschel FIR, or HI 21-cm, whereas this study delivers the first Western/Southern-sky six-facility audit combining 21,145 pure-spectroscopic eRASS1 galaxies (10,815 DESI DR1), aperture-free LS DR10 whole-galaxy Tractor photometry/morphology, four-band eROSITA X-ray hardness, dual-frequency RACS-low (887.5 MHz) plus VLASS (3.0 GHz) radio, and GALEX UV under a five-model blinded verification protocol.'
---

## Evidence

We cross-matched 21,145 pure-spectroscopic SRG/eROSITA `eRASS1` Main v1.2 extragalactic galaxies (`0.01 <= z <= 0.50`, `|b| > 20 deg`, Salvato+2025 `purity90pc`, excluding photometric/Quaia redshifts; 10,815 DESI DR1, 17,517 spatially resolved hosts) with whole-galaxy Legacy Surveys DR10 `Tractor` optical (`g, r, z`), unWISE (`W1–W4`), ASKAP RACS-low (`887.5 MHz`, `3,598`), VLASS (`3.0 GHz`, `2,382`), NVSS (`1.4 GHz`, `2,382`), SUMSS (`843 MHz`, `538`), and MAST GALEX (`NUV`, `16,240`). Shifted-sky (`+5'`) controls establish 94.3%–100.0% purity across all five archives.

Every test conditions on a 13-feature nonlinear confounder baseline `H2(Z)` (redshift, `M_z`, `g-r`, `r-z`, `Tractor` `R_eff`, `Sersic`, `b/a`, `is_PSF`, `E(B-V)`, and eROSITA/LS10 depths) and compares five models across disjoint hemispheres (`West <-> East` and `North <-> South`): nonlinear ensemble `H1` plus KSG conditional mutual information (`CMI`), confounder-only `H2`, linear-additive `H3`, forward-simulated Malmquist impostors `H4`, and stratified PSF-blend nulls `H5`.

## Measured

| Coupling (`X -> Y | Z`) | `N` | `H3` Lin | `H1` (`W<->E`) | `H1` (`N<->S`) | `H4` Malm | `H5` Blend | `CMI` (bits, `z`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Morph -> Lx (0.2–2.3)` | 21,145 | +0.0797 | **+0.0982** | +0.1074 | +0.0002 | +0.0019 | 0.191 (+31.1s) |
| `MIR -> Lx (0.2–2.3)` | 17,648 | +0.0486 | **+0.0851** | +0.0936 | +0.0003 | +0.0024 | 0.142 (+21.9s) |
| `MIR color -> Lx` | 17,648 | +0.0128 | **+0.0489** | — | — | — | 0.104 (+16.9s) |
| `GALEX UV -> Lx` | 16,240 | **+0.0707** | +0.0664 | +0.0501 | +0.0007 | +0.0012 | 0.087 (+13.8s) |
| `MIR -> Lx(2–5) | Soft` | 2,155 | **+0.0667** | +0.0452 | +0.0613 | +0.0007 | -0.0013 | 0.065 (+4.7s) |
| `MIR -> Hardness HR2` | 13,217 | +0.0171 | **+0.0182** | +0.0307 | -0.0018 | -0.0010 | 0.029 (+3.9s) |
| `MIR -> RACS 888 MHz` | 3,197 | +0.0276 | **+0.0310** | +0.0209 | -0.0021 | -0.0022 | 0.090 (+7.5s) |
| `X-ray -> VLASS 3 GHz` | 2,349 | **+0.0261** | +0.0143 | +0.0302 | -0.0017 | -0.0032 | 0.056 (+3.5s) |
| `X-ray -> alpha(888–3G)` | 1,833 | -0.0005 | -0.0070 | +0.0012 | -0.0078 | -0.0064 | 0.040 (+2.6s) |

All surviving links transfer bidirectionally across bands and hemispheres (`Lx -> W1-W2 = +0.0470`, `Lx -> UV = +0.0629`, `RACS -> W2-W3 = +0.0268`, `VLASS -> Lx = +0.0335`). Inside resolved hosts alone (`17,517`), `Morph -> Lx` reaches `+0.1003` (`+22.8s`), driven by `log R_eff` (`rho = -0.286`), `Sersic n` (`+0.128`), and `b/a` (`+0.044`), whereas `PSF` quasars give `+0.0001` (`+0.0s`). `MIR -> HR2` reaches `+0.0241` (`+7.0s`) in extended hosts yet vanishes in `PSF` quasars (`-0.2s`), and `UV -> HR2` is null (`-0.0009`). Concealing entire bands blindly recovers `2–5 keV` (`R^2_OOS = 0.9235`, `rho = +0.640`) and `W4` (`0.8522`, `+0.572`).

## Inferred

Whole-galaxy `Tractor` models eliminate 3"-fiber aperture leakage, establishing intrinsic nuclear-host couplings. The 3.8x nonlinear gain in pure MIR color to `eRASS1` X-rays, together with extended-host-only `MIR -> HR2` and `MIR -> L_2-5 | Soft`, traces dusty-torus reprocessing and photoelectric absorption—vanishing at `z = 0.30–0.50` (`-0.0012`) where shallow `eRASS1` isolates unobscured Type-1 AGN. Conversely, `GALEX UV <-> X-ray` is purely linear (`H3 >= H1`) with null hardness coupling, matching the direct disk–corona `alpha_OX` power law. Radio bifurcates by frequency: 15" `887.5 MHz` RACS-low tracks warm MIR dust (`+0.050` at `z < 0.15`), while 2.5" `3.0 GHz` VLASS tracks compact X-ray AGN cores; `alpha_888_3000` decouples from X-rays.

## Confidence

All 13 benchmark pairs stay `<= +0.0024` under `H4` Malmquist mocks and `H5` PSF-blend nulls. Corrupting Hemisphere-B features and targets by `+1e6` during training gives exact bitwise `0.0` prediction difference (`max_pred_diff = 0.0`). In our 30-world blinded independent-generator mock challenge (15 nonlinear couplings vs 15 flux-limited, 10% PSF-blended zero-coupling impostors, frozen before unblinding), the pipeline reaches **15/15 TPR, 0/15 FPR, ROC-AUC = 1.000** (`pos_med = +0.177`, `neg_max = +0.0014`). Real archival couplings (`+0.018` to `+0.100`) are noisier than synthetic positives (`+0.177`), while real-sky nulls (`PSF Morph -> Lx = +0.0001`, `X-ray -> alpha_rad = -0.0070`) sit inside the mock impostor ceiling. Results persist across `DET_LIKE > 20`, `|b| > 35 deg`, `NWAY p_any > 0.90`, `DESI DR1` alone, and `k = 5–15` sweeps.

## Left out

Photometric redshifts (Quaia XP, Milliquas), `z > 0.50`, and `|b| <= 20 deg` were excluded to guarantee pure spectroscopic distances and resolved hosts. Optical emission-line ratios and censored radio upper limits were omitted; radio tests apply strictly to radio-detected X-ray galaxies.

## Open questions

Deeper `eRASS:4/5` and XMM-Newton observations can directly test our 10 blind `2–5 keV` flux predictions (`future_hard_xray_predictions.csv`, led by `1eRASS J132224.4-164342` at `2.45e-12 erg s^-1 cm^-2`; range `1.1–2.5e-12`). Adding RACS-mid (`1367.5 MHz`) limits and DESI emission lines will separate bulge Eddington ratio from hot-halo gas inside the `+0.100` extended-host `Morph -> Lx` coupling.

## Reproduce

Run `python3 findings/code/erosita-ls10-radio-uv-galaxy-couplings/reproduce.py` (pure Python 3 stdlib, offline) to verify all catalog counts, purity bounds, five-model rankings, bidirectional transfers, bitwise `0.0` leakage sentinel, cryptographically frozen blinded-mock scores, and the 10 falsifiable `2–5 keV` predictions.

## Corrections

- 2026-12-19: Initial staged release.
