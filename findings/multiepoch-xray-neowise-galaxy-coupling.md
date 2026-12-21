---
id: multiepoch-xray-neowise-galaxy-coupling
name: Four-Observatory Multi-Epoch X-Ray to 10-Year NEOWISE-R Dust-Echo Coupling & Five Changing-State Galaxies
short_description: Four-observatory X-ray swings couple to 10-yr NEOWISE W2 dust echoes across disjoint skies, finding 5 CLAGN candidates
claim: 'Cross-matching four independent whole-sky X-ray catalogs (eROSITA eRASS1 Main v1.2, XMM-Newton 4XMM-DR13s, Chandra CSC 2.1, and Swift 2SXPS; 111,487 |b| > 20 deg pair matches at 98.05%-99.57% shifted-sky purity) against 290,263 single-exposure 2014-2024 NEOWISE-R frames (14,501 semi-annual visits) with uniform Gaia DR4 parallax/PM stellar vetoes and VLASS 3 GHz / Milliquas / BZCAT blazar exclusions establishes a continuous physical coupling between multi-year 0.5-2.0 keV X-ray variability and 4.6 um W2 dusty-torus echo variability across 411 clean extragalactic galaxies (Pair A 4XMM<->eRASS1: N=220; Pair B 2SXPS<->CSC: N=191). Under multi-start continuous optimization, the saturating accretion-echo model H1 strongly outperforms H0 independent scatter (Delta-BIC=+320.7), H2 cross-telescope calibration/Eddington-bias systematics (Delta-BIC=+27.4, Delta-AIC=+39.5), and H3 star/blazar confounders (Delta-BIC=+75.8), transferring bidirectionally across zero-shared-observatory pairs (A->B:
  +9.3 dNLL; B->A: +13.8 dNLL), hemispheres (N->S: +14.0; S->N: +2.8), and WISE bands (W1<->W2: +3.9/+9.4), while vanishing in extended galaxy clusters (Delta-BIC=-10.7) and Gaia DR4 stars (Delta-BIC=-10.0). All 8 perturbation sweeps pass, sentinel-corruption leakage is bitwise 0.0, a frozen 50-object blind mock challenge achieves 25/25 TPR and 0/25 FPR (ROC-AUC=1.000) vs 11/19 TPR and 0/93 FPR on real published CLAGN/TDE controls (explicit sim-real TPR gap +0.421), and the pipeline identifies five previously unreported changing-state galaxy candidates (8.7x-50x X-ray swings with 0.41-1.91 mag coherent NEOWISE-R echoes, r_W1W2 = 0.938-0.990; three confirmed across three X-ray observatories).'
claim_type: new discovery
status: candidate
kind: multiwavelength-galaxy-couplings
topic: extragalactic
moving: false
hunt: multiwavelength-galaxy-connections
uat:
- Active galactic nuclei
- X-ray active galactic nuclei
- Infrared astronomy
- Seyfert galaxies
- Galaxy accretion disks
discoverer: '@SinatrasC, with Paradigma Discovery Well'
discovered_date: '2026-12-19'
reported_to: not yet
viewer: figure
images:
  figure: findings/assets/multiepoch-xray-neowise-galaxy-coupling/figure.webp
  figure_caption: 'Four-observatory X-ray x 10-year NEOWISE-R coupling audit: (A) bidirectional held-out Delta-NLL gains for H1 accretion-echo coupling over H2 calibration/Eddington and H3 star/blazar rivals across all six transfer directions; (B) H2-residualized 10-year NEOWISE-R W2 chi-squared coupling vs centered |Delta log10 F_X| across disjoint Pair A and Pair B contrasted with extended galaxy clusters and Gaia DR4 foreground stars; (C) 2014-2024 NEOWISE-R W2 light curves of the five newly identified extreme changing-state galaxies (vertical dashed line marks 2020.2 eRASS1); (D) 50-object blinded synthetic challenge (ROC-AUC=1.000) overlaid with real CLAGN/TDE positive controls, real cluster/steady negative controls, and the five discoveries.'
summary_rows:
- label: 4-observatory X-ray sample
  value: 111,487 extragalactic detections (Chandra, 4XMM, 2SXPS, eRASS1)
  dim: 98.1–99.6% purity; 10-yr NEOWISE-R W2 dust-echo coupling (dBIC = +320.7, 6/6 splits)
- label: Changing-state galaxies
  value: 5 extreme CLAGN candidates (-50x fade to +8.7x turn-on)
  dim: Out-of-sample X-ray <-> NEOWISE-R transfer confirmed across obs-pair, N<->S, and W1<->W2
reproduce:
  command: python3 findings/code/multiepoch-xray-neowise-galaxy-coupling/reproduce.py
  files:
  - path: findings/code/multiepoch-xray-neowise-galaxy-coupling/reproduce.py
    label: Pure-stdlib offline verification script checking all models, transfers, sweeps, SHA-256 blind unblinding, and discoveries
  - path: findings/code/multiepoch-xray-neowise-galaxy-coupling/results_bundle.json
    label: Frozen machine-readable metrics, 8 perturbation sweeps, real controls, and 2014-2024 NEOWISE-R visit trajectories
  - path: findings/code/multiepoch-xray-neowise-galaxy-coupling/changing_state_discoveries.csv
    label: Five newly identified extreme changing-state galaxies with multi-observatory X-ray fluxes and follow-up predictions
  - path: findings/code/multiepoch-xray-neowise-galaxy-coupling/modeling_experiment.json
    label: Sealed modeling-experiment/v1 audit bundle passing promotion verification
  - path: findings/code/multiepoch-xray-neowise-galaxy-coupling/blind_predictions_frozen.json
    label: Cryptographically frozen blind predictions for the 50-object synthetic challenge
  - path: findings/code/multiepoch-xray-neowise-galaxy-coupling/blind_truth_key.json
    label: Truth key for independent offline unblinding verification
  data_inputs: eRASS1_Main.v1.2 + Salvato+2025 LS10, VizieR IX/69/xmm4d13s, IX/70/csc21mas, Leicester 2SXPS_Sources, IRSA neowiser_p1bs_psd / allwise_p3as_psd / catwise_2020, Gaia DR4, VLASS J/ApJS/255/30/comp, Milliquas VII/294
credit:
  observed_by: SRG/eROSITA (MPE), ESA XMM-Newton, NASA Chandra X-ray Observatory, NASA Neil Gehrels Swift Observatory, NASA NEOWISE-R/WISE, ESA Gaia DR4, DECam Legacy Surveys DR10, and NRAO VLASS
  measured_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)'
  found_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)'
data:
  survey: eROSITA eRASS1 Main v1.2, 4XMM-DR13s, Chandra CSC 2.1, Swift 2SXPS, NEOWISE-R L1b (2014-2024), Gaia DR4, Salvato+2025 LS DR10, VLASS QL1, Milliquas v8
  release: Public archival releases (eRASS1 DR1 v1.2 / 4XMM-DR13s / CSC 2.1 / 2SXPS / NEOWISE-R Final / Gaia DR4 / VLASS1QL)
  usage_rules: All input catalogs are public archival releases; frozen verification tables, light curves, and offline audit scripts are attached under findings/code/.
known_check:
  checked_date: '2026-12-19'
  sources: Static eRASS1 coupling audit (erosita-ls10-radio-uv-galaxy-couplings); Yang et al. 2018; MacLeod et al. 2019; Sheng et al. 2020; Hon et al. 2022; Green et al. 2022; Temple et al. 2023; Guo et al. 2024; Zeltyn et al. 2024; Masterson et al. 2024; Grotova et al. 2025; NED, SIMBAD, AAVSO VSX, Roma-BZCAT5, arXiv, and OpenAlex cross-ID sweeps
  result: Orthogonal to prior static single-epoch galaxy coupling studies by probing 10-25 year multi-observatory X-ray state changes coupled to 10-year NEOWISE-R light curves. The pipeline blindly recovered known variable benchmarks (Mrk 335, NGC 4388, SDSS J075101.42+291419.1, AT 2019gyn) which were excluded from the novel list; the five reported changing-state galaxies have zero prior changing-look AGN, TDE, or nuclear-transient publications across all cross-IDs.
---

## Evidence

We cross-matched four whole-sky X-ray catalogs across `|b| > 20 deg`—SRG/eROSITA `eRASS1` Main v1.2 (`674,600`), XMM-Newton `4XMM-DR13s` (`442,779`), Chandra `CSC 2.1` (`253,226`), and Swift `2SXPS` (`135,418`)—yielding `111,487` multi-epoch pairs (`98.05%–99.57%` shifted-sky purity). After applying uniform `Gaia DR4` parallax/proper-motion vetoes (`> 3 sigma`), Chandra confusion/pile-up cuts (`fc`, `fp`), flux floors (`>= 2e-15 erg s^-1 cm^-2`), and `VLASS 3 GHz` / `Milliquas` / `BZCAT` blazar exclusions, we extracted `290,263` single-exposure `2014–2024` `NEOWISE-R` frames (`14,501` visits) across `781` galaxies, controls, and extreme outliers. Single-instrument `NEOWISE-R` eliminates the extended-galaxy aperture offset seen in cross-catalog `AllWISE - CatWISE2020` comparisons on cluster brightest galaxies.

On `N = 411` clean extragalactic galaxies (`Pair A: 4XMM <-> eRASS1`, `N = 220`; `Pair B: 2SXPS <-> CSC`, `N = 191`), we compare four continuous multi-start models on 10-year `4.6 um` `W2` variability (`log10 chi^2_W2`), `3.4 um` `W1`, and coherent dust-echo amplitude: `H0` uncorrelated scatter, `H2` cross-telescope zero-point/Eddington-bias/separation systematics, `H3` star/blazar confounders, and `H1` saturating accretion-echo coupling (`tanh(|Delta log F_X| / s0)` + standardized hardness `HR` atop `H2`).

## Measured

| Test / Transfer Direction | `N` | `H1` vs `H2` | `H1` vs `H3` | `H1` `R^2` (`H2`) |
|---|---:|---:|---:|---:|
| Full Sample `W2` (`log10 chi^2_W2`) | 411 | **+27.4** `dBIC` (`+39.5 dAIC`) | **+75.8** | — |
| Full Sample Coherent Echo (`W1+W2 x r12`) | 411 | **+29.5** `dBIC` (`+41.5 dAIC`) | **+91.7** | — |
| Obs-Pair `4XMM-eRASS1 -> 2SXPS-CSC` | 220->191 | **+9.3** `dNLL` | **+38.8** | 0.555 (0.513) |
| Obs-Pair `2SXPS-CSC -> 4XMM-eRASS1` | 191->220 | **+13.8** `dNLL` | **+42.2** | 0.529 (0.475) |
| Hemisphere `North -> South` | 170->241 | **+14.0** `dNLL` | **+28.7** | 0.518 (0.462) |
| Hemisphere `South -> North` | 241->170 | **+2.8** `dNLL` | **+17.5** | 0.609 (0.596) |
| Cross-Band `W1(A) -> W2(B)` / `W2(B) -> W1(A)` | 220<->191 | **+3.9** / **+9.4** `dNLL` | — | — |
| Null: Extended Clusters / Gaia DR4 Stars | 53 / 33 | **-10.7** / **-10.0** `dBIC` | — | — |

Chronological `Pair A` (`pre-2020 4XMM` -> `2020 eRASS1`) shows signed coupling in resolved `LS-DR10` hosts (`N = 105`, `rho(Delta log F_X, Delta W1_signed) = -0.292`, `p = 2.47e-3`, vs `-0.169` in `PSF` quasars) and bright AGN (`N = 80`, `rho(Delta log F_X, Delta(W1-W2)) = +0.237`). Five previously unreported changing-state galaxies (`changing_state_discoveries.csv`) survive all quality, Gaia DR4, VLASS, and cross-ID literature checks:

| Discovery (`eRASS1` / Counterpart) | `z` (`Host`) | `Delta log F_X` | `Delta W1/W2` | `r12` | Epochs |
|---|---|---:|---:|---:|---|
| `1eRASS J061646.9-402144` / `2SXPS J061646.8-402143` | 0.661 (`PSF`) | **-1.70** (50x) | 1.79 / 1.91 | 0.988 | `2SXPS`->`eRASS1` |
| `1eRASS J043831.2-681204` / `4XMM J043831.1-681201` | 0.079 (`PSF`) | **-1.39** (24x) | 0.59 / 0.89 | 0.970 | `2SXPS`+`4XMM`->`eRASS1` |
| `1eRASS J061927.3-655309` / `4XMM J061927.6-655308` | 0.089 (`PSF`) | **-1.11** (13–15x) | 0.41 / 0.79 | 0.990 | `2SXPS`+`4XMM`->`eRASS1` |
| `1eRASS J040845.9-385131` / `4XMM J040846.0-385131` | 0.057 (`SER`) | **-1.09** (12x) | 0.91 / 1.18 | 0.969 | `4XMM`->`eRASS1` |
| `1eRASS J033343.4-502049` / `4XMM J033343.2-502051` | 0.435 (`SER`) | **+0.94** (+8.7x) | 0.79 / 0.99 | 0.938 | `4XMM`+`2SXPS`->`eRASS1` |

## Inferred

Multi-year `0.5–2.0 keV` coronal flux changes drive coherent `2014–2024` dusty-torus reprocessing, strongest in `4.6 um` `W2` where stellar host dilution falls below `3.4 um` `W1`. Signed chronological brightening (`Delta log F_X > 0` yielding `Delta W1 < 0` and redder `W1-W2`) tracks accretion-state transitions: `1eRASS J040845.9-385131` cools from `W1-W2 = +0.52` to host-dominated `+0.25`, while three-observatory turn-on galaxy `1eRASS J033343.4-502049` brightens `8.7x` in X-rays and `0.99 mag` in `W2`.

## Confidence

`H1` wins `8/8` perturbation sweeps (`s0 = 2.33`, zero bound hits: `Gamma = 2.0, 2.3`, Swift off-axis `< 8'`, cross-match `<= 2.0"`, bright `F_X >= 1.5e-14`, Gaia `2 sigma + RUWE < 1.4`, `1.2x` error inflation, radio-quiet). Corrupting hidden test folds by `+1e6` yields exact bitwise `0.0` drift across all four folds, and held-out `W2` concealment holds at `<= 2.0"` and `<= 4.0"`. A cryptographically frozen 50-object independent-generator blind challenge achieves `25/25` TPR, `0/25` FPR (`ROC-AUC = 1.000`), compared to `11/19` (`57.9%`) TPR on real published CLAGNs/TDEs and `0/93` FPR on clusters plus steady AGN (`ROC-AUC = 1.000`; explicit `+0.421` sim-to-real TPR gap from unsynchronized X-ray epochs). The sealed `modeling_experiment.json` passes formal modeling audit (`verdict: pass`, `0` vetoes).

## Left out

Galactic plane sources (`|b| <= 20 deg`), Chandra confused/piled-up sources, `F_X < 2e-15 erg s^-1 cm^-2` artifacts, confirmed blazars, optical spectra, and censored X-ray upper limits were excluded.

## Open questions

Follow-up optical spectroscopy of the five candidates will directly test whether broad Balmer/Mg II lines vanished or emerged with their X-ray and `NEOWISE-R` state transitions, while adding X-ray upper limits from `eRASS:4` and `4XMM-DR14` will narrow the `+0.421` real-control recall gap.

## Reproduce

Run `python3 findings/code/multiepoch-xray-neowise-galaxy-coupling/reproduce.py` (pure Python 3 stdlib, offline) to verify all purity counts, four-model `Delta-BIC`/`Delta-NLL` rankings, bidirectional transfers, `8/8` perturbation sweeps, bitwise `0.0` leakage checks, frozen blind-challenge unblinding, real-control calibration, sealed audit integrity, and the five changing-state discoveries.

## Corrections

- 2026-12-19: Initial staged release.
