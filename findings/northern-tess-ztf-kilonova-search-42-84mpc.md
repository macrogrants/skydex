---
id: northern-tess-ztf-kilonova-search-42-84mpc
name: Northern TESS x ZTF Kilonova Search Across 49 Galaxies (42-84 Mpc, 244 Sectors)
short_description: 'Northern TESS x ZTF kilonova search (49 galaxies, 42-84 Mpc, 244 sectors): 0 survivors & 2,286-injection R_KN limits'
claim: A zero-overlap, five-model bidirectional difference-imaging search of 244 on-chip NASA TESS FFI galaxy-sectors across 49 massive Northern GLADE galaxies (Dec +12.3 to +83.6 deg, d = 42.2-84.1 Mpc, 0/414 prior host overlaps; 5,372.0 clean galaxy-days = 59.24 L_K-weighted MWEG-yr; median 4-hr 5-sigma depth T = 18.07 mag) yields 0 vetted kilonovae out of 388 live triggers after bidirectional Odd/Even and PSF-Core/Wing vetting, perturbation checks, and ZTF ALeRCE/VSX cross-checks. Calibrated with 2,286 real-pixel r-process PSF injections and a 48-cube blinded challenge (FPR = 0.0%, ROC-AUC = 0.8003, bitwise 0.0 leakage sentinel), this sets 95% CL volumetric kilonova rate upper limits of R_KN < 7.04 x 10^6 Gpc^-3 yr^-1 (fiducial AT 2017gfo, M = -15.8), < 4.81 x 10^6 (polar-blue, -16.4), and < 8.93 x 10^6 Gpc^-3 yr^-1 (equatorial-red, -15.3).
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
  figure: findings/assets/northern-tess-ztf-kilonova-search-42-84mpc/figure.webp
  figure_caption: 'Four-panel summary of the Northern TESS x ZTF kilonova search: (A) real-pixel AT 2017gfo at 45 Mpc with ±0.35 d peak concealment (pred 13.1 vs obs 15.5 e-/s, 15.6% error, 0.0 leakage sentinel); (B) 48-cube blinded independent-generator challenge (FPR = 0.0%, ROC-AUC = 0.800); (C) zero-overlap Northern sky footprint of 49 hosts (42-84 Mpc, Dec > +12 deg) against all 414 prior Skydex hosts (min sep 55.6 arcmin); (D) live veto taxonomy across 388 triggers (0 vetted kilonovae) and 2,286-injection 95% CL volumetric R_KN bounds.'
coords:
  ra_deg: 154.2235
  dec_deg: 73.4
identifiers:
- NGC 3147
- NGC 5982
- NGC 3348
- NGC 2258
- NGC 6482
- SN 2020fqv
- SN 2018fhw
summary_rows:
- label: Sample & exposure
  value: 49 Northern galaxies (42–84 Mpc), 244 TESS sectors
  dim: Joint TESS FFI + ZTF DR24 alert stream; 0% overlap with prior kilonova audits
- label: Verdict
  value: Calibrated null (0 vetted kilonovae)
  dim: SN 2018fhw & SN 2020fqv positive controls recovered; volumetric rate bound derived
reproduce:
  command: python3 findings/code/northern-tess-ztf-kilonova-search-42-84mpc/reproduce.py
  files:
  - path: findings/code/northern-tess-ztf-kilonova-search-42-84mpc/reproduce.py
    label: Pure-stdlib offline verifier recomputing zero-overlap guard, blinded ROC-AUC, exposure, and 90%/95% R_KN limits
  - path: findings/code/northern-tess-ztf-kilonova-search-42-84mpc/survey_sectors.csv
    label: All 244 valid on-chip Northern galaxy-sectors with coordinates, distances, L_K, 4-hr depths, and per-sector efficiencies
  - path: findings/code/northern-tess-ztf-kilonova-search-42-84mpc/stage2_forensic_audits.csv
    label: Stage-2 forensic audit ledger of all 7 preliminary H1_kilonova hits and top triggers with ZTF, VSX, coincidence, and perturbation kills
  - path: findings/code/northern-tess-ztf-kilonova-search-42-84mpc/blinded_challenge_48.csv
    label: Complete 48-cube blinded real-pixel independent-generator challenge table (24 kilonovae + 24 hard impostors)
  - path: findings/code/northern-tess-ztf-kilonova-search-42-84mpc/distance_efficiency.csv
    label: 90-trial full end-to-end distance-completeness curve (40-92 Mpc across three viewing-angle luminosity regimes)
  - path: findings/code/northern-tess-ztf-kilonova-search-42-84mpc/summary_calibration.json
    label: Frozen calibration summary, blinded digest receipt, perturbation matrix, real-sky controls, and final R_KN bounds
credit:
  observed_by: NASA TESS Mission (MAST TESSCut Cycles 2, 4, 6, 7); Zwicky Transient Facility (ALeRCE Broker); GLADE 2.4 (Dalya et al. 2018); AAVSO VSX (VizieR); prior Skydex kilonovae-in-tess catalogs
  measured_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)'
  found_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)'
data:
  survey: NASA TESS FFIs (Cycles 2, 4, 6, 7; Sectors 14-86); ZTF Public Alert Stream via ALeRCE; GLADE 2.4 (VizieR VII/281/glade2); AAVSO VSX (VizieR B/vsx/vsx)
  release: TESS Cycles 2-7 FFIs; GLADE 2.4; ZTF ALeRCE (2026-12-19)
  usage_rules: Public archival NASA/MAST TESSCut FFIs and public ZTF/VizieR catalogs
known_check:
  checked_date: '2026-12-19'
  sources:
  - Skydex kilonovae-in-tess prior catalogs (all 414 distinct prior host centers across 3 existing submissions)
  - ZTF ALeRCE Broker API (25 arcsec cone cross-checks on all audited triggers and SN controls)
  - CfA VizieR AAVSO VSX (B/vsx/vsx, 30 arcsec cone)
  - 'Prior literature: Mo et al. (2023, arXiv:2302.04881), Villar et al. (2017, arXiv:1710.11576), Metzger (2019, arXiv:1910.1617)'
  result: 0/49 name overlaps and 0/49 coordinate overlaps within 120 arcsec against all 414 prior Skydex kilonovae-in-tess host centers (closest prior center is 3,336.7 arcsec = 55.61 arcmin away). First calibrated Northern-hemisphere 42-84 Mpc TESS x ZTF kilonova search on kilonovae-in-tess.
---

## Evidence

Prior `kilonovae-in-tess` surveys searched galaxies within 41 Mpc and Southern hosts below Dec -18 deg (414 distinct centers). We target a strictly disjoint Northern shell: 49 massive GLADE 2.4 galaxies (`Dec +12.3` to `+83.6 deg`, `d = 42.2–84.1 Mpc`, `|b| > 18 deg`, `M_B < -19.5`, `M_K < -23.2`, mean `L_K = 4.16 MWEG`) in TESS Cycles 2–7 (Sectors 14–86), entirely inside ZTF coverage. Cross-checks confirm 0 name overlaps and 0 coordinate matches within 120 arcsec of all 414 prior centers (minimum separation 55.61 arcmin).

From 254 queued `11x11` pixel MAST `TESSCut` cutouts, an on-chip guard retained **244 valid galaxy-sectors** (`5,372.01` clean galaxy-days = `14.708 gal-yr`, **`59.24 L_K-weighted MWEG-yr`** raw exposure; median 4-hr `5-sigma` depth **`T = 18.07 mag`**). Cubes were binned to 1-hr and 4-hr frames (`QUALITY == 0`, momentum dumps masked within `±0.25 d`) and detrended strictly inside each fold using 72-pixel outer-border PCA (`k = 3`) plus fold-isolated `3x3` PSF recentering.

All `388` live triggers (`SNR >= 5.0`) were scored by five continuously optimized competing models (`H1_kilonova`, `H2_sn_ia_ii`, `H3_mdwarf_flare`, out-of-sample 2D moving-PSF `H4_asteroid_sso`, and dump-anchored `H5_scattered_light_dump` plus pointing-dipole geometry) using **bidirectional held-out transfer** (`Odd <-> Even` cadences and `PSF-Core <-> PSF-Wing` pixels). Stage 1 rejected `381/388` (`98.2%`: 204 scattered light/dumps, 116 dipoles, 21 asteroids, 18 slow SNe/AGN, 13 noise/gap bumps, 9 flares). Stage 2 refuted all `7/7` preliminary `H1_kilonova` hits (`NGC 2258 S19`, `NGC 3147 S60`, `NGC 5820 S76`, `NGC 5982 S22`, `NGC 6411 S78`, `NGC 6701 S22`, `NGC 6701 S86`): all 7 coincided within `1.0 d` with 1–9 same-sector galaxies and recurred across 4–6 sectors, 6/7 failed PCA/dump-buffer perturbations, and ZTF ALeRCE confirmed `0` kilonovae (`0/388` final survivors).

## Measured

| Kilonova Regime (`M_T,peak`) | Raw (`MWEG-yr`) | `E_eff` (`MWEG-yr`) | Eff. | `R_90` (`MWEG^-1 yr^-1`) | `R_95` (`MWEG^-1 yr^-1`) | `R_95` (`Gpc^-3 yr^-1`) |
|---|---:|---:|---:|---:|---:|---:|
| **Polar-Blue (`-16.40`)** | 59.24 | **7.22** | 12.2% | `< 0.319` | **`< 0.415`** | **`< 4.81 x 10^6`** |
| **Fiducial AT 2017gfo (`-15.80`)** | 59.24 | **4.93** | 8.3% | `< 0.467` | **`< 0.607`** | **`< 7.04 x 10^6`** |
| **Equatorial-Red (`-15.30`)** | 59.24 | **3.89** | 6.6% | `< 0.592` | **`< 0.770`** | **`< 8.93 x 10^6`** |

Calibrated via **2,286 real-pixel injections** using an independent two-component Metzger/Villar r-process heating model and 2D Moffat PSF (90 full-pipeline 40–92 Mpc runs plus 3 trials per sector per model across all 244 sectors), with `n_MWEG = 1.16 x 10^7 Gpc^-3` (`M_K* = -23.4`).

## Inferred

No `AT 2017gfo`-like kilonova peaked above our calibrated sensitivity across `4.93` effective `MWEG-yr` in this Northern `42–84 Mpc` volume. While ~3 orders of magnitude above the LIGO/Virgo O3 BNS rate (`10–1,700 Gpc^-3 yr^-1`), our `R_95 < 7.04 x 10^6 Gpc^-3 yr^-1` limit tightens prior `>41 Mpc` TESS bounds by `~7.5x` and directly measures Earthshine completeness losses (`8.3%` weighted efficiency).

## Confidence

In a **48-cube blinded real-pixel challenge** (24 independent-generator r-process kilonovae + 24 hard impostors: 6 asteroids, 6 Davenport flares, 6 slow SNe, 6 real systematic sectors; predictions cryptographically frozen before unblinding), the pipeline achieved **`FP = 0/24` (`FPR = 0.0%`), `TP = 7/24` (`TPR = 29.2%`), and `ROC-AUC = 0.8003`**. Perturbation survival on 6 recovered kilonovae was `6/6` for aperture, `±0.50 d` dump mask, tighter bounds, and wider bounds, and `5/6` for `k_pca = 5` (`2/6` at under-detrended `k_pca = 2`). Corrupting all hidden even cadences with `+10^5 e-/s` before detrending gave bitwise identical odd-fold parameters (`max_param_diff = 0.0`). Concealing `±0.35 d` over peak on a 45 Mpc real-pixel `AT 2017gfo` injection (`SNR = 24.8`, `H1_kilonova`) predicted peak flux within `15.6%` (`13.1` vs `15.5 e-/s`, `Delta chi^2 = +2,065`).

Real-sky controls confirmed clean rejection on `SN 2018fhw` (`S01`, `SNR = 33.1`, `H2_sn_ia_ii`), `SN 2020fqv` (`S23`, `SNR = 16.2`, bidirectional `TESS <-> ZTF20aatzhhl` `Delta chi^2 = +85.2 / +35.8`), and `EV Lac` (`S16`, `SNR = 13.5`). Capturing a real-vs-synthetic gap, faint `T = 18.57` Type IIP `SN 2020cxd` (`S22`, `SNR = 7.5`) passed TESS-only Stage 1 before ZTF (`ZTF20aapchqy`, 132 detections over >150 d) refuted it.

## Left out

Nine off-chip strips, one short sector (`< 30` bins), hosts below `Dec +10 deg` or `< 41.5 Mpc`, Galactic-plane fields (`|b| <= 18 deg`), two `L_K > 12 MWEG` outliers (`NGC 1060`, `GLADE_J14.454+30.352`), and raw FITS cubes are omitted.

## Open questions

TESS Earthshine drove ~60% of missed 42–62 Mpc injections. Scaling to `~1,500` Northern hosts with joint ZTF forced-photometry priors and PSF-matched image subtraction is the clearest path toward `R_KN < 10^5 Gpc^-3 yr^-1` and clean separation of faint (`T > 18`) shock-cooling supernovae.

## Reproduce

Run `python3 findings/code/northern-tess-ztf-kilonova-search-42-84mpc/reproduce.py` (pure Python 3 stdlib, offline, `< 0.5 s`) to verify all 244 sectors, the 0/414 zero-overlap guard, 48-cube ROC-AUC, 0.0 leakage sentinel, peak concealment, 0/388 survivors, and all 90%/95% `R_KN` bounds.

## Corrections

- **2026-12-19:** Initial calibrated Northern-hemisphere (`42–84 Mpc`) TESS x ZTF submission to `kilonovae-in-tess`.
