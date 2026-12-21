---
id: southern-tess-200s-kilonova-search-158gal
name: Southern TESS 200-s Extended-Mission Kilonova Search Across 158 Galaxies (20-95 Mpc, 187 Sectors)
short_description: 'Southern TESS 200-s kilonova search (158 galaxies, 20-95 Mpc, 187 sectors): 0 survivors & 2,436-injection R_KN limits'
claim: A strictly zero-overlap, six-model bidirectional pixel difference-imaging search of 187 NASA TESS Extended-Mission (Cycle 5-7, Sectors 61-86, 200 s cadence) galaxy-sectors across 158 massive Southern GLADE 2.4 galaxies (Dec -85.40 to -16.31 deg, |b| > 20 deg, d = 20.32-94.79 Mpc, 0/463 overlaps with all prior Skydex and Northern hosts; 4,366.33 clean galaxy-days = 28.840 L_K-weighted MWEG-yr; median 4-hr 5-sigma depth T = 18.50 mag) yields 0 vetted kilonovae out of 648 live triggers after bidirectional Odd/Even and PSF-Core/Wing vetting, 9-sweep perturbation checks, and SkyBoT/VSX/SN/ALeRCE cross-checks. Calibrated with 2,436 real-pixel r-process PSF injections, a 48-cube cryptographically frozen blind challenge (FPR = 0.0%, TPR = 41.7%, ROC-AUC = 0.7899), and 11 authoritative Southern TESS supernovae (TPR = 54.5%, 0/11 SN-to-KN leakage, 0/12 real-negative FP), this sets 95% CL volumetric kilonova rate upper limits of R_KN < 7.34 x 10^6 Gpc^-3 yr^-1 (fiducial AT 2017gfo, M = -15.8),
  < 6.59 x 10^6 (polar-blue, -16.4), and < 19.45 x 10^6 Gpc^-3 yr^-1 (equatorial-red, -15.3).
claim_type: null-result
status: confirmed
kind: kilonova-null-constraint
moving: false
hunt: kilonovae-in-tess
uat:
- Time domain astronomy
- Transient detection
- Neutron stars
- R-process
- Sky surveys
discoverer: '@SinatrasC, with Paradigma Discovery Well'
discovered_date: '2026-12-19'
reported_to: not yet
viewer: figure
images:
  figure: findings/assets/southern-tess-200s-kilonova-search-158gal/figure.webp
  figure_caption: 'Four-panel summary of the Southern TESS 200-s extended-mission kilonova search: (A) real-pixel AT 2017gfo at 38 Mpc in ESO 441-022 S63 with dual-mask peak concealment (±0.25 d: 91.3% flux ratio; ±0.40 d: 83.3% flux ratio; 0.0 leakage sentinel; 9/9 perturbations); (B) 48-cube cryptographically frozen blinded challenge (FPR = 0.0%, TPR = 41.7%, ROC-AUC = 0.790) alongside 11 real Southern TESS SNe (TPR = 54.5%, 0/11 SN-to-KN leakage, 0/12 real-neg FP); (C) strictly disjoint Southern sky footprint of 158 galaxies vs all 463 prior hosts (min sep 5.25 arcmin); (D) 2,436-injection distance-completeness curves, live veto taxonomy across 648 triggers (0 survivors), and 95% CL volumetric R_KN bounds.'
coords:
  ra_deg: 199.9585
  dec_deg: -27.4097
identifiers:
- NGC 5078
- NGC 5061
- ESO 441-022
- NGC 7205
- SN 2020xyw
- SN 2018fhw
- SN 2019esa
summary_rows:
- label: Sample & cadence
  value: 158 Southern galaxies (20–95 Mpc), 187 200-s TESS sectors
  dim: TESS Extended Mission Cycles 5–7 (Sectors 61–86); 0% overlap with prior audits
- label: Verdict
  value: Calibrated null (0 vetted kilonovae)
  dim: SN 2018fhw positive control recovered; calibrated Southern volumetric rate bound
reproduce:
  command: python3 findings/code/southern-tess-200s-kilonova-search-158gal/reproduce.py
  files:
  - path: findings/code/southern-tess-200s-kilonova-search-158gal/reproduce.py
    label: Pure-stdlib offline verifier recomputing disjointness, exposure, blinded ROC-AUC, SHA-256 audit seal, and R_KN bounds
  - path: findings/code/southern-tess-200s-kilonova-search-158gal/survey_sectors.csv
    label: All 187 valid on-chip Southern 200-s galaxy-sectors with coordinates, distances, L_K, depths, and per-sector efficiencies
  - path: findings/code/southern-tess-200s-kilonova-search-158gal/stage2_forensic_audits.csv
    label: Stage-2 forensic audit table of all 9 preliminary H1_kilonova triggers with coincidence, perturbation, SkyBoT, VSX, and SN checks
  - path: findings/code/southern-tess-200s-kilonova-search-158gal/blinded_challenge_48.csv
    label: Complete 48-cube blinded independent-generator real-pixel challenge results (24 kilonovae + 24 hard impostors)
  - path: findings/code/southern-tess-200s-kilonova-search-158gal/real_controls.csv
    label: Authoritative real-sky calibration across 11 Southern TESS supernovae (Fausnaugh+2023) and 12 real stellar/CV/Earthshine negatives
  - path: findings/code/southern-tess-200s-kilonova-search-158gal/distance_efficiency.csv
    label: 192-trial full end-to-end GPU distance-completeness curve (22-92 Mpc across three viewing-angle regimes)
  - path: findings/code/southern-tess-200s-kilonova-search-158gal/modeling_experiment.json
    label: Cryptographically SHA-256-sealed modeling-experiment/v1 audit bundle (verdict PASS, 0 vetoes)
  - path: findings/code/southern-tess-200s-kilonova-search-158gal/summary_calibration.json
    label: Frozen calibration summary, blind digest receipt, 9-sweep perturbation matrix, concealment tests, and R_KN bounds
credit:
  observed_by: NASA TESS Mission (MAST TESSCut Extended Mission Cycles 5-7, 200 s FFIs); GLADE 2.4 (Dalya et al. 2018); Fausnaugh et al. (2023, J/ApJ/956/108); AAVSO VSX; IMCCE SkyBoT; VizieR B/sn/sncat; ALeRCE ZTF
  measured_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)'
  found_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)'
data:
  survey: NASA TESS Extended-Mission FFIs (Sectors 61-86, 200 s cadence); GLADE 2.4 (VizieR VII/281/glade2); Fausnaugh et al. (2023) TESS Supernova Catalog (VizieR J/ApJ/956/108); IMCCE SkyBoT, AAVSO VSX (B/vsx/vsx), VizieR SN Catalog (B/sn/sncat), ALeRCE ZTF
  release: TESS Extended-Mission Cycles 5-7 (200 s FFIs); GLADE 2.4; Fausnaugh+2023 (2026-12-19)
  usage_rules: Public archival NASA/MAST TESSCut FFIs and public VizieR/IMCCE/ALeRCE catalogs
known_check:
  checked_date: '2026-12-19'
  sources:
  - All 414 prior Skydex kilonovae-in-tess host centers plus 49 Northern 42-84 Mpc hosts (463 total excluded hosts)
  - IMCCE SkyBoT asteroid cone search (120 arcsec at exact peak JD) on all 9 Stage-2 H1 hits
  - VizieR AAVSO VSX (B/vsx/vsx, 45 arcsec), VizieR SN Catalog (B/sn/sncat, 45 arcsec), and ALeRCE ZTF (30 arcsec)
  - 'Prior literature: Mo et al. (2023, arXiv:2302.04881), Fausnaugh et al. (2023, J/ApJ/956/108), Villar et al. (2017, arXiv:1710.11576)'
  result: 0/158 name overlaps and 0/158 coordinate overlaps within 300 arcsec against all 463 prior Skydex and Northern hosts (minimum separation 315.3 arcsec = 5.25 arcmin). First calibrated 200-s Extended-Mission Southern 20-95 Mpc kilonova search on kilonovae-in-tess.
---

## Evidence

Prior `kilonovae-in-tess` surveys searched Cycle 1–4 nearby hosts, the Southern CVZ, and a Northern `42–84 Mpc` shell (`463` distinct excluded centers). We search an untouched Southern extended-mission sample: **158 massive GLADE 2.4 galaxies** (`Dec -85.40` to `-16.31 deg`, `|b| > 20 deg`, `d = 20.32–94.79 Mpc`, median `52.10 Mpc`, mean `L_K = 2.32 MWEG`) observed in **TESS Cycles 5–7 (`Sectors 61–86`, `200 s` FFIs — `9x` finer cadence than Cycle 1)**. Zero hosts overlap any of the `463` prior centers within `300 arcsec` (minimum separation `5.25 arcmin`).

From `194` queued `11x11` MAST `TESSCut` cubes, an on-chip guard kept **187 valid galaxy-sectors** (`4,366.33` clean galaxy-days = **`28.840 L_K-weighted MWEG-yr`** raw exposure; median `4-hr 5-sigma` depth **`T = 18.50 mag`**, `2-hr` `18.27 mag`). Cubes were binned to `30-min`, `2-hr`, and `4-hr` frames (`QUALITY == 0`, momentum dumps masked `±0.25 d`) and detrended strictly per fold with `72`-pixel outer-border PCA (`k = 3`) plus fold-isolated `3x3` PSF recentering.

All **`648` live triggers (`SNR >= 5.0`)** were scored via continuous multi-start GPU optimization across six competing models (`H0` quiescent PCA, `H1_kilonova`, `H2_slow_sn`, `H3_mdwarf_flare`, out-of-sample 2D moving-PSF `H4_asteroid_sso`, and dump/border-anchored `H5_scattered_light_dump` plus pointing dipoles) under **bidirectional transfer** (`Odd <-> Even` cadences and `PSF-Core <-> Wing`). Stage 1 rejected `639/648` (`98.6%`: `444` scattered light/dumps, `146` dipoles, `23` asteroids, `11` slow SNe, `9` noise, `6` flares). Stage 2 refuted all **`9/9` preliminary `H1_kilonova` hits**: all `9` coincided within `1.0 d` with `2–12` same-sector galaxies (with `32–591 e-/s` border Earthshine floods in `4/9`), `5/9` failed perturbations, and SkyBoT/VSX/SN/ALeRCE confirmed **`0/648` final survivors**.

## Measured

| Kilonova Regime (`M_T,peak`) | Raw (`MWEG-yr`) | `E_eff` (`MWEG-yr`) | Eff. | `R_90` (`MWEG^-1 yr^-1`) | `R_95` (`MWEG^-1 yr^-1`) | `R_95` (`Gpc^-3 yr^-1`) |
|---|---:|---:|---:|---:|---:|---:|
| **Polar-Blue (`-16.40`)** | 28.840 | **5.270** | 18.3% | `< 0.437` | **`< 0.569`** | **`< 6.59 x 10^6`** |
| **Fiducial AT 2017gfo (`-15.80`)** | 28.840 | **4.732** | 16.4% | `< 0.487` | **`< 0.633`** | **`< 7.34 x 10^6`** |
| **Equatorial-Red (`-15.30`)** | 28.840 | **1.787** | 6.2% | `< 1.289` | **`< 1.677`** | **`< 19.45 x 10^6`** |

Calibrated via **2,436 real-pixel injections** using an independent two-component Metzger/Villar r-process heating model and 2D Moffat PSF (`192` full GPU distance-curve runs across `22–92 Mpc` plus `2,244` per-sector trials across all `187` sectors), with `n_MWEG = 1.16 x 10^7 Gpc^-3`.

## Inferred

No `AT 2017gfo`-like kilonova peaked above our sensitivity across `4.732` effective `MWEG-yr` in this Southern `200 s` `20–95 Mpc` volume. Deeper `200 s` fields (`T = 18.50 mag`) and closer median distance (`52.1 Mpc`) double fiducial efficiency (`16.4%` vs `8.3%` in the Northern shell), yielding `R_95 < 7.34 x 10^6 Gpc^-3 yr^-1`.

## Confidence

In a **48-cube blinded real-pixel challenge** (`24` independent-generator r-process kilonovae + `24` hard impostors: `6` asteroids, `6` Davenport flares, `6` slow SNe, `6` real Earthshine sectors; scores cryptographically frozen before unblinding), the pipeline achieved **`FP = 0/24` (`0.0%`), `TP = 10/24` (`41.7%`), and `ROC-AUC = 0.7899`**. Real-sky calibration on **11 Southern TESS supernovae** (`Fausnaugh et al. 2023`, `T < 16.5`) and **12 real negatives** recovered **`6/11` (`54.5%`)** as `H2_slow_sn` with **`0/11` SN-to-KN leakage** and **`0/12` (`0.0%`) real-negative FPs** (`sim-to-real TPR gap = -0.129`, `FPR gap = 0.000`); the 5 missed SNe show that isolated non-dump Earthshine spikes penalize full-sector L2 `chi^2` relative to `H5_scattered_light_dump`.

On a real-pixel `38 Mpc AT 2017gfo` benchmark (`ESO 441-022 S63`, `SNR = 26.4`, `Odd <-> Even dBIC = +1599.7 / +2695.5`, `Core <-> Wing dchi^2 = +653 / +3120`), **9/9 perturbations passed with 0 bound hits** (`k_pca = 5, 7`, `3x3` aperture, `5-sigma` clip, `2-hr`/`30-min` binning, `±0.50 d` dump mask, `1.2x` error scale, wider bounds; native `200 s` `SNR = 4.8`). Four-fold `+10^5 e-/s` hidden-data corruption gave bitwise **`0.0`** leakage. Dual-mask peak concealment predicted peak flux at **`91.3%` (`±0.25 d`)** and **`83.2%` (`±0.40 d`)** while beating `H2_slow_sn` (`±0.60 d` removes the entire `0.80 d` rise, dropping to `36.8%`). The sealed `modeling_experiment.json` passed the modeling audit (`verdict: PASS`, `0` vetoes).

## Left out

Seven off-chip cutouts, all `463` previously searched hosts, `Dec >= -15 deg` or `|b| <= 20 deg` fields, `L_K > 12` or `< 0.4 MWEG` outliers, and raw FITS cubes are omitted.

## Open questions

Single-frame non-dump Earthshine spikes drove `5/11` real-SN misses. Adopting Huber-robust windowed likelihoods with joint ATLAS/ASAS-SN forced photometry across all `~700` Southern Cycle 5–8 hosts is the clearest path below `R_KN < 5 x 10^5 Gpc^-3 yr^-1`.

## Reproduce

Run `python3 findings/code/southern-tess-200s-kilonova-search-158gal/reproduce.py` (pure Python 3 stdlib, offline, `< 0.5 s`) to verify all `187` sectors, the `0/463` disjointness guard, `0/648` survivors, 48-cube ROC-AUC, real controls, `0.0` leakage sentinel, sealed modeling audit bundle, and all `90%/95%` `R_KN` bounds.

## Corrections

- **2026-12-19:** Initial calibrated Southern-hemisphere (`Dec < -15 deg`, `20–95 Mpc`, `200 s` Cycles 5–7) submission to `kilonovae-in-tess`.
