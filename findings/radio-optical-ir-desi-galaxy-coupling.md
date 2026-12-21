---
id: radio-optical-ir-desi-galaxy-coupling
name: Dual-Population Radio-Optical-IR Coupling Across 274k DESI Galaxies & Eight Vetted >5sigma Outliers
short_description: 274k DESI galaxies show an 8.4x radio-optical coupling collapse in AGN vs SF hosts and 8 vetted >5sigma outliers
claim: 'Across 274,211 spectroscopic DESI DR1 galaxies matched to northern LOFAR LoTSS DR2 (144 MHz; 263,797 galaxies, Dec >= +16.5 deg) and southern ASKAP RACS-low (888 MHz; 10,414 galaxies, Dec <= -5.0 deg; 21.50 deg sky buffer, 0.0 deg^2 overlap), paired with 18,787 dual-frequency VLASS 3 GHz detections and 20,000 radio-undetected controls, a dual-population conditional Gaussian mixture (M2_DualPop, SF + radio-AGN branches) strongly outperforms all seven competing single-population, heteroscedastic, neural, linear, and null models under 5-fold spatial-block cross-validation across 143 sky blocks (NLL 0.132 vs 0.266 nats/galaxy for heteroscedastic GBDT, Delta-BIC = +70,953; MI = 1.54 bits). Beyond redshift and stellar mass, conditional mutual information between optical/IR/spectroscopic observables and radio luminosity collapses by 8.4x from the star-forming branch (0.514 bits, R^2 = 0.924, sigma = 0.177 dex; N = 208,180) to the radio-AGN branch (0.061 bits, R^2 = 0.656, sigma = 0.590 dex; N = 41,991), while leave-one-out ablation shows DESI spectroscopy supplies 3.0x more unique information than WISE mid-IR or Legacy optical photometry. M2_DualPop transfers bidirectionally across disjoint hemispheres and frequencies at matched flux (S_1400 >= 2.5 mJy: N->S 0.332 vs 0.452; S->N 0.370 vs 0.485 nats/galaxy), recovers 144 MHz-3 GHz spectral-index morphology coupling (Spearman rho = +0.576), passes 7/7 perturbation sweeps with bitwise 0.0 leakage and 463/500 synthetic detectability, achieves blind-mock ROC-AUC = 0.9074 vs 0.8343 on real SIMBAD controls, and yields eight pixel-, multi-epoch-VLASS-, spectrum-, Gaia-, and literature-vetted >5sigma extreme outliers (4 North, 4 South; 3 radio-loud dwarfs including two broad-line dwarf AGN, 4 compact inverted-spectrum GPS/HFP AGN up to alpha = +1.60, and 1 +14.0sigma optically hidden radio AGN in a narrow-line BPT star-forming host) after rejecting 32/45 raw candidates.'
claim_type: new discovery
status: candidate
kind: multiwavelength-galaxy-couplings
topic: extragalactic
moving: false
hunt: multiwavelength-galaxy-connections
uat:
- Radio galaxies
- Radio active galactic nuclei
- Dwarf galaxies
- Star formation
- Extragalactic radio sources
discoverer: '@SinatrasC, with Paradigma Discovery Well'
discovered_date: '2026-12-19'
reported_to: not yet
viewer: figure
images:
  figure: findings/assets/radio-optical-ir-desi-galaxy-coupling/figure.webp
  figure_caption: 'Three-part summary across 274,211 DESI DR1 x LoTSS 144 MHz x RACS 888 MHz x VLASS 3 GHz galaxies: (A) 5-fold spatial-CV NLL across 8 competing models (M2_DualPop Delta-BIC = +70,953 vs M1_GBDT_Hetero), the 8.4x conditional MI collapse between SF and radio-AGN branches, and leave-one-out modality ablations showing DESI spectroscopy contributes 3.0x more unique MI than WISE or Legacy optical bands; (B) flux-matched bidirectional North<->South transfer across the 21.5 deg buffer (M2 wins both N->S and S->N) alongside the 14,527-galaxy 144 MHz-3 GHz spectral-index vs compactness relation (Spearman rho = +0.576); (C) Legacy DR10 16"x16" optical RGB cutouts overlaid with 1.5" DESI fibers and VLASS 3 GHz contours paired with calibrated DESI DR1 spectra for four flagship vetted >5sigma outliers.'
summary_rows:
- label: Sample
  value: 274,211 DESI DR1 x LoTSS x RACS x VLASS galaxies
  dim: Disjoint North (144 MHz) & South (888 MHz) skies, 21.5 deg buffer
- label: Result
  value: 8.4x SF-vs-AGN MI collapse & 8 vetted >5sigma outliers
  dim: Dual-population law beats all rivals (Delta-BIC = +70,953) & transfers N<->S
reproduce:
  command: python3 findings/code/radio-optical-ir-desi-galaxy-coupling/reproduce.py
  files:
  - path: findings/code/radio-optical-ir-desi-galaxy-coupling/reproduce.py
    label: Pure-stdlib offline verification script checking all models, gates, and outlier math
  - path: findings/code/radio-optical-ir-desi-galaxy-coupling/coupling_summary.json
    label: Frozen machine-readable metrics for M0-M3 models, ablations, transfers, perturbations, and audits
  - path: findings/code/radio-optical-ir-desi-galaxy-coupling/vetted_outliers.csv
    label: Eight pixel-, spectrum-, multi-epoch-VLASS-, Gaia-, and literature-vetted >5sigma extreme outliers
  - path: findings/code/radio-optical-ir-desi-galaxy-coupling/modeling_experiment.json
    label: Cryptographically sealed competing-model verification experiment record
  data_inputs: DESI DR1 FastSpecFit Iron v4.0 (24 main-bright and main-dark HEALPix catalogs); LOFAR LoTSS DR2 v110 (Shimwell+2022); ASKAP RACS-low DR1 (VizieR J/other/PASA/38.58/galcut, Hale+2021); NRAO VLASS QL1 (VizieR J/ApJS/255/30/comp, Gordon+2021); Legacy Surveys DR10 optical/unWISE cutouts; DESI DR1 1D spectra; Gaia DR3, NED, SIMBAD, arXiv, and Crossref archival queries
credit:
  observed_by: DESI Collaboration, LOFAR Surveys KSP, ASKAP RACS Team, NRAO VLASS Team, Legacy Surveys (DECam/BASS/MzLS), WISE/unWISE, and ESA Gaia
  measured_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)'
  found_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)'
data:
  survey: DESI DR1 FastSpecFit Iron v4.0, LOFAR LoTSS DR2 (144 MHz), ASKAP RACS-low DR1 (888 MHz), NRAO VLASS QL1-3 (3 GHz), Legacy Surveys DR10
  release: Public archival releases (DESI DR1 / LoTSS DR2 v110 / RACS-low DR1 / VLASS QL1-3 / LS DR10)
  usage_rules: All input catalogs, cutouts, and spectra are public archival releases; frozen verification tables and offline code are attached under findings/code/.
known_check:
  checked_date: '2026-12-19'
  sources: Prior Skydex multiwavelength-galaxy-connections entries (six-band-galaxy-residual-information-matrix, erosita-ls10-radio-uv-galaxy-couplings, multiepoch-xray-neowise-galaxy-coupling); NED, SIMBAD, Gaia DR3, arXiv, and Crossref queries for all vetted outliers; Shimwell et al. 2022 (A&A 659, A1); Hale et al. 2021 (PASA 38, e058); Gordon et al. 2021 (ApJS 255, 30); Eftekhari et al. 2025 (ApJ 978, 158)
  result: '99.9956% (274,199/274,211) non-overlapping with 262,861 prior catalogued claims (12 overlapping records excluded from modeling audit). All 8 promoted extreme outliers are absent from SIMBAD, have zero dedicated papers in NED, arXiv, or Crossref, zero Gaia DR3 stellar parallax/proper motion, and 7/8 receive their first catalogued spectroscopic redshift from DESI DR1; six literature-matched candidates (including an Eftekhari+2025 radio-excess dwarf) were rejected during prior-art vetting.'
---

## Evidence

We cross-matched DESI DR1 FastSpecFit Iron v4.0 galaxies with northern LOFAR LoTSS DR2 (`144 MHz`, `263,797` galaxies, `Dec >= +16.5 deg`) and southern ASKAP RACS-low (`888 MHz`, `10,414` galaxies, `Dec <= -5.0 deg`), forming `274,211` unique galaxies across disjoint hemispheres separated by a `21.50 deg` buffer (`0.0 deg^2` overlap), plus `18,787` dual-frequency VLASS `3 GHz` matches (`14,527` North, `4,260` South) and `20,000` radio-undetected controls. Shifted-sky (`+90"`) tests confirm `98.59% / 98.32% / 99.79%` purity at `<=3"` (`96.36% / 95.17% / 99.41%` at `5"/6"/5"`).

We benchmarked eight probabilistic models over 21 optical, WISE mid-IR, and DESI spectroscopic features via 5-fold spatial-block cross-validation (`143` non-overlapping `10 deg` sky blocks): `M0_SFR_only`, `M0_SFR_z`, `M1_Ridge`, `M1_GBDT`, `M1_GBDT_Hetero`, `M1_MLP`, `M2_DualPop` (two-branch SF + radio-AGN conditional Gaussian mixture), and `M3_ShuffledNull`.

## Measured

|Model (`log L_1400,eq`, `N=274,211`)|NLL|`Delta-BIC`|`R^2`|MI (bits)|`N->S`|`S->N`|
|---|---:|---:|---:|---:|---:|---:|
|**`M2_DualPop` (SF+AGN)**|**0.132**|**0**|0.760|**1.542**|**0.332**|**0.370**|
|`M1_GBDT_Hetero`|0.266|+70,953|0.764|1.350|0.452|0.485|
|`M1_MLP`|0.508|+204,426|0.767|1.000|0.609|0.551|
|`M1_GBDT`|0.516|+207,453|0.764|0.989|0.521|0.518|
|`M1_Ridge`|0.628|+267,431|0.704|0.827|0.643|0.653|
|`M0_SFR_z`|0.735|+325,652|0.635|0.673|0.832|0.849|
|`M3_ShuffledNull`|1.237|+601,052|-0.004|-0.052|1.393|1.405|

`M2_DualPop` wins across the full catalog (`Delta-BIC = +70,953` vs `M1_GBDT_Hetero`), inside LoTSS North (`0.062` vs `0.169`) and RACS South (`0.476` vs `0.561`), and bidirectionally across hemispheres at matched flux (`S_1400 >= 2.5 mJy`, `N_N=12,518`, `N_S=7,282`). Conditioning on `(z, M*)`, optical/IR/spectroscopic mutual information collapses **8.4x** from the SF branch (`N=208,180`: `0.514 bits`, `R^2=0.924`, `sigma=0.177 dex`) to the radio-AGN branch (`N=41,991`: `0.061 bits`, `R^2=0.656`, `sigma=0.590 dex`). Leave-one-out ablation shows DESI spectroscopy adds `0.0306` unique bits (`3.0x` WISE `0.0103` or optical `0.0102`). In the reverse direction (radio observables predicting host properties), radio luminosity, compactness, and spectral index predict `g-r` (`R^2=0.521`, `rho=0.734`), velocity dispersion (`R^2=0.482`, `rho=0.698`), stellar mass (`R^2=0.366`), quiescent state (`Dn4000 > 1.65`, `ROC-AUC=0.716`), and optical BPT-AGN class (`ROC-AUC=0.677`). Across `14,527` LoTSS+VLASS galaxies, `alpha_144_3000` tracks compactness (`Spearman rho = +0.576`: compact inverted cores `0.78` vs steep extended lobes `0.36`), while optical/IR/spectral features explain `R^2_resid=0.111` in `alpha_144_3000` yet decouple from `alpha_888_3000` (`R^2_resid=-0.001`).

Auditing all `45` raw `>5sigma` SF-excess candidates across Legacy DR10, multi-epoch VLASS, DESI 1D spectra, Gaia DR3, and NED/arXiv/Crossref rejected `32` (`15` off-center projections including a `1.19"` Gaia-locked neighbor on `B2 0831+33B`, `8` extended FR-II resolution artifacts including all `7/7` RACS ultra-steep candidates, `6` published sources, `3` Tractor-shredded hosts) and kept `5` backups, promoting **8 novel outliers** (`4` North, `4` South; `3/3` stable VLASS epochs, `0` literature hits, `7/8` first spectroscopic redshifts):

|Label|Host (`WISEA`)|`z`|`log M*`|`S_low->S_3G` (mJy)|`alpha`|Excess|Diagnostic|
|---|---|---:|---:|---|---:|---:|---|
|`Dwarf-BL-N1`|`J133318.27+524416.4`|0.103|9.48|24.5->2.61|-0.74|+8.4s|Broad `Ha` (`1923 km/s`), `0.13"` lock|
|`Dwarf-BL-S1`|`J223906.04-082908.5`|0.086|9.02|10.4->3.90|-0.80|+7.8s|`[OIII]` SNR=227, broad `Ha` `1388 km/s`|
|`Dwarf-SF-N2`|`J231811.15+173306.3`|0.040|8.75|69.4->6.77|-0.77|+9.6s|Narrow SF (`77 km/s`), compact core|
|`GPS-S1`|`J015304.05-131514.6`|0.705|11.17|6.19->43.6|+1.60|+7.5s|Steepest inverted core, `0.03"` lock|
|`GPS-N1`|`J231030.00+283619.8`|0.279|11.16|1.21->15.9|+0.85|+8.4s|Passive elliptical, `[OIII]` `562 km/s`|
|`GPS-N2`|`J173558.09+375743.9`|0.285|11.09|0.92->16.9|+0.96|+8.2s|Passive elliptical, `0.08"` VLASS lock|
|`GPS-S2`|`J124415.53-051418.4`|0.267|11.00|13.7->34.6|+0.76|+10.5s|Red elliptical, 3-epoch ratio `1.08`|
|`SFExcess-S1`|`J034623.03-064502.7`|0.181|10.12|73.9->28.8|-0.77|+14.0s|Narrow BPT-SF (`111 km/s`), hidden AGN|

## Inferred

Galaxy radio-optical-IR coupling is intrinsically bimodal rather than heteroscedastic scatter around one scaling law. Star-forming hosts follow a tight synchrotron-SFR sequence (`0.177 dex`, `R^2=0.924`) where DESI emission lines, `Dn4000`, and velocity dispersion encode three times more unique information than optical or mid-IR broadband photometry alone. Conversely, radio-AGN emission largely decouples from instantaneous host star formation (`8.4x` lower conditional MI, `0.590 dex` scatter, `Spearman rho=-0.175` with SFR) because intermittent jet duty cycles, accretion-mode switches, and black-hole spin vary independently of host disk star formation. The strong `alpha_144_3000`-compactness correlation (`rho=+0.576`) separates young, compact, synchrotron self-absorbed gigahertz-peaked cores from aged, steep-spectrum extended lobes.

## Confidence

An independent audit confirmed zero multi-fold sky blocks (`0/143`), `21.503 deg` hemisphere separation, exact table parity (`max diff < 9e-7`), and 20-seed permutation nulls (`R^2 <= 0`, `MI <= 0`). Corrupting held-out fold targets by `1e9` yields bitwise `0.0` prediction shift. `M2_DualPop` wins `7/7` perturbations (`<=3"`, `SNR>=10`, prior-overlap removal, `alpha=-0.5/-0.9`, modality drops) with zero bound hits, recovers `463/500` synthetic injections, and beats paired `M1_GBDT` and `M0_Synchrotron` models in `3 GHz` feature concealment at both `3"` (`NLL -0.165` vs `-0.047`/`+0.906`, `RMSE 0.232` vs `0.575 dex`, flux ratio `1.056`) and `5"` masks (`-0.135` vs `-0.032`/`+0.870`). On a frozen 100-source independent-generator blind challenge, `M2` reaches `ROC-AUC = 0.9074` (`TPR 0.88`, `FPR 0.20`) versus `0.8343` (`TPR 0.71`, `FPR 0.12`) on real SIMBAD radio-galaxy vs SF controls (`TPR gap +0.169`).

## Left out

Dwarfs at `z > 0.5` fall below LoTSS/RACS `5sigma` depth (`median log L_1400,lim = 23.56 W/Hz`, `0.42sigma` separation), making high-`z` dwarf non-detections flux-limited and unconstraining; local (`z <= 0.15`) `95% CL` radio-loud dwarf limits are `0.10%-0.24%`. All `7` southern ultra-steep candidates were excluded after raw VLASS cutouts revealed multi-component FR-II flux loss.

## Open questions

Multi-frequency VLBA/ATCA/uGMRT observations (`1-22 GHz`) can measure spectral turnover peaks for `GPS-S1/N1/N2/S2` and resolve pc-scale cores in `Dwarf-BL-S1`, `Dwarf-SF-N2`, and the `+14.0sigma` optically hidden AGN `SFExcess-S1`.

## Reproduce

Run `python3 findings/code/radio-optical-ir-desi-galaxy-coupling/reproduce.py` (pure Python 3 stdlib, offline) to verify all catalog counts, purity bounds, competing-model metrics, bidirectional transfers, verification gates, and recomputed outlier spectral indices and residuals.

## Corrections

- 2026-12-19: Initial submission.
