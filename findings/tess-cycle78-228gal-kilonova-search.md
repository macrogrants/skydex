---
id: tess-cycle78-228gal-kilonova-search
name: TESS Cycle 7–8 (Sectors 87–109) Kilonova Search Across 228 Unsearched GLADE+ Galaxies
short_description: 'TESS Cycle 7-8 (S87-S109, 200-s) kilonova search across 228 GLADE+ galaxies: 0/147 survivors & calibrated R_KN limits'
claim: A strictly zero-overlap, five-model bidirectional difference-imaging search of 272 NASA TESS Cycle 7–8 (Sectors 87–109, 200-s FFI cadence) galaxy-sectors across 228 massive unsearched GLADE+ galaxies (15.1–119.8 Mpc, K = 7.3–10.0, Sum L_K = 984.6 MWEG on-chip; 0 overlaps with 1,893 coordinate-matched and 1,297 name-only prior hosts, minimum separation 170.6 arcsec; 6,498.8 clean galaxy-days = 17.79 gal-yr = 75.35 raw MWEG-yr; median 4-hr 5-sigma depth 16.47 mag) yields 0 vetted kilonovae out of 147 Stage-1 >5-sigma triggers after competing-model M0–M4 optimization, Odd/Even bidirectional transfer, raw 11x11 stamp forensics, and multi-survey/multi-messenger vetoes. Calibrated via 2,160 real-pixel r-process PSF injections, a 56-case cryptographically sealed blind challenge (11/11 precision, 0/28 FP, ROC-AUC = 0.963), 41 real-sky TESS controls (0/25 impostor FP, 5/16 real SNe recovered with 0/16 SN-to-KN leak), and 27 zero-leakage sentinel folds, this sets end-to-end volumetric upper limits of R_90 < 1.20 x 10^7 Gpc^-3 yr^-1 (R_95 < 1.57 x 10^7) for fiducial AT 2017gfo at M_TESS = -16.0 and R_90 < 7.45 x 10^6 at M_TESS = -16.5, with 84.1% of V_eff originating in 15–50 Mpc.
claim_type: null-result
status: confirmed
kind: kilonova-null-constraint
moving: false
hunt: kilonovae-in-tess
uat:
- Time domain astronomy
- Transient sources
- Neutron stars
- R-process
- Sky surveys
discoverer: '@SinatrasC, with Paradigma Discovery Well'
discovered_date: '2026-12-19'
reported_to: not yet
viewer: figure
images:
  figure: findings/assets/tess-cycle78-228gal-kilonova-search/figure.webp
  figure_caption: 'Four-panel summary of the TESS Cycle 7–8 (Sectors 87–109, 200-s) kilonova search across 228 GLADE+ galaxies: (A) real-pixel recovery efficiency across 20–120 Mpc from 2,160 r-process injections (fiducial AT 2017gfo, blue-fast, red-equatorial, deep >=17 mag hosts, and median-plane perturbation), highlighting the 15–50 Mpc core horizon (84.1% of V_eff); (B) 2-hr PCA difference SNR light curves comparing blind positive BLIND_013 (22.1 Mpc, M3 Odd/Even +151 NLL) against vetoed live triggers G38C_221_S091 (NGC 4360, sector-start dipole with -4.23-sigma NE corner mirror, M1 dBIC = -88.8) and G38C_020_S107 (NGC 1079, 50.3-sigma corner Earthshine); (C) 11x11 raw and 7x7 PCA difference-image stamps contrasting NGC 4360 (zero on-host flux, 66 arcsec southern star dipole) with BLIND_013 (compact stationary on-host PSF); (D) calibrated volumetric R_90 and R_95 upper limits across M_TESS = -16.5 to -14.5 vs LVK GWTC-3/O4a BNS rates and Mo+2023.'
viewer_data:
  figure_image: findings/assets/tess-cycle78-228gal-kilonova-search/figure.webp
  plot:
    title: Calibrated Cycle 7-8 Volumetric Kilonova Rate Upper Limits (M3 End-to-End)
    x_label: Peak Absolute Magnitude M_TESS (mag)
    y_label: Volumetric Rate Upper Limit R_KN (Gpc^-3 yr^-1)
    y_scale: log
    series:
    - label: Fiducial AT 2017gfo R_90 (M3)
      points:
      - [-16.5, 7446410.4]
      - [-16.0, 12035605.3]
      - [-15.5, 19960000.0]
      - [-15.0, 35060000.0]
      - [-14.5, 66650000.0]
    - label: Fiducial AT 2017gfo R_95 (M3)
      points:
      - [-16.5, 9688003.3]
      - [-16.0, 15658683.6]
      - [-15.5, 25970000.0]
      - [-15.0, 45620000.0]
      - [-14.5, 86710000.0]
coords:
  ra_deg: 186.0904
  dec_deg: 9.2927
identifiers:
- NGC 4360
- NGC 5054
- NGC 1079
- IC 1860
- NGC 7002
- NGC 5306
summary_rows:
- label: Sample & cadence
  value: 228 GLADE+ galaxies (15.1–119.8 Mpc), 272 200-s sectors (S87–S109)
  dim: TESS Cycles 7–8; 0% overlap vs 1,893+ prior hosts (min sep 170.6 arcsec)
- label: Verdict
  value: Calibrated null (0/147 vetted kilonovae)
  dim: 56-case blind AUC 0.963 (0/28 FP); R_90 < 1.20 x 10^7 Gpc^-3 yr^-1 (M = -16.0)
reproduce:
  command: python3 findings/code/tess-cycle78-228gal-kilonova-search/reproduce.py
  files:
  - path: findings/code/tess-cycle78-228gal-kilonova-search/reproduce.py
    label: Pure-stdlib offline verifier checking all 272 sectors, 17 priority vetoes, 90 efficiency cells, R_KN bounds, blind challenge, and audit seal
  - path: findings/code/tess-cycle78-228gal-kilonova-search/survey_sectors_272.csv
    label: All 272 on-chip Cycle 7-8 (S87-S109) galaxy-sectors with coordinates, distances, Kmag, L_K, clean days, 2h/4h depths, and trigger counts
  - path: findings/code/tess-cycle78-228gal-kilonova-search/priority_triggers_17.csv
    label: Forensic 5-model and multi-survey veto table for all 17 median-plane priority or Delta-BIC_M3 > 0 live triggers
  - path: findings/code/tess-cycle78-228gal-kilonova-search/efficiency_grid_90cells.csv
    label: Complete 90-cell real-pixel injection efficiency grid (2,160 injections across 3 morphologies, 6 distances, 5 magnitudes) with P(M3|Stage1)
  - path: findings/code/tess-cycle78-228gal-kilonova-search/volumetric_rates_summary.json
    label: Calibrated volumetric rate upper limits (R_90, R_95, E_eff, V_eff), 15-50 vs 50-120 Mpc split, and M_K* sensitivity check
  - path: findings/code/tess-cycle78-228gal-kilonova-search/blind_and_controls_summary.json
    label: Frozen 56-case blind challenge confusion matrix, subtype breakdown, 41 real-sky controls, sim-vs-real gap, and 27 sentinel leakage audits
  - path: findings/code/tess-cycle78-228gal-kilonova-search/modeling_experiment.json
    label: Cryptographically sealed modeling-experiment/v1 audit bundle (verdict pass, 0 vetoes)
  - path: findings/code/tess-cycle78-228gal-kilonova-search/modeling_audit_receipt.json
    label: Verified modeling-audit receipt (verdict pass, 0 vetoes, max leakage 0.0)
credit:
  observed_by: NASA TESS Mission (MAST TESSCut Cycles 7–8, Sectors 87–109, 200-s FFIs); GLADE+ (Dalya et al. 2022); Gaia DR3; IMCCE SkyBoT; ZTF/ALeRCE; AAVSO VSX; ASAS-SN; Legacy Survey DR10; Pan-STARRS DR2; Fermi GBM; LVK GraceDB
  measured_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)'
  found_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)'
data:
  survey: NASA TESS Cycles 7–8 FFIs (Sectors 87–109, 200-s cadence); GLADE+ (VizieR VII/291/gladep); Gaia DR3 (I/355/gaiadr3); AAVSO VSX (B/vsx/vsx); ASAS-SN (II/366/catv2021); VizieR SN Catalog (B/sn/sncat); NED; ALeRCE ZTF; Legacy Survey DR10; Pan-STARRS DR2; IMCCE SkyBoT; HEASARC Fermi GBM; LVK GraceDB
  release: TESS Cycles 7–8 (S87–S109, 200-s FFIs); GLADE+ (2026-12-19)
  usage_rules: Public archival NASA/MAST TESSCut FFIs and public VizieR/NED/IMCCE/ALeRCE/HEASARC/GraceDB catalogs
known_check:
  date: '2026-12-19'
  sources:
  - Unified exclusion catalog of 1,893 coordinate-matched and 1,297 name-only previously searched hosts across all 6 prior Skydex kilonovae-in-tess submissions
  - Gaia DR3, IMCCE SkyBoT, ZTF/ALeRCE, AAVSO VSX, ASAS-SN, Legacy Survey DR10, Pan-STARRS DR2, NED, and VizieR SN/AGN catalogs
  - Multi-messenger coincidence checks against HEASARC Fermi GBM GRBs, Swift BAT, and LVK GraceDB O4b public superevents
  - 'Prior literature: Mo et al. (2023, arXiv:2302.04881), Villar et al. (2017, arXiv:1710.11576), Fausnaugh et al. (2023, J/ApJ/956/108)'
  result: 0 name overlaps and 0 coordinate overlaps within 120 arcsec against all 1,893 coordinate-matched and 1,297 name-only excluded hosts (minimum separation 170.6 arcsec). First calibrated TESS Cycle 7–8 (Sectors 87–109) kilonova search on kilonovae-in-tess.
---

## Evidence

Previous `kilonovae-in-tess` surveys stopped at TESS Sector 86. We extend the search into brand-new **Cycle 7–8 data (`Sectors 87–109`, `200 s` FFIs)** across an untouched GLADE+ sample. From `240` selected massive hosts (`Sum L_K = 1,035.5 MWEG`, `288` queued sectors), on-chip validation retained **228 unique galaxies** (`d = 15.1–119.8 Mpc`, `K = 7.3–10.0`, `Sum L_K = 984.6 MWEG` on-chip) spanning **272 galaxy-sectors** (`23` sectors, `6,498.8` clean galaxy-days = `17.79` gal-yr = **`75.35` raw `L_K`-weighted MWEG-yr**; median `5-sigma` depth `T = 16.43 mag` at `2 hr` and `16.47 mag` at `4 hr`). Zero hosts overlap the `1,893` coordinate-matched and `1,297` name-only excluded prior hosts (minimum separation `170.6 arcsec`).

Each `11x11` cutout was binned to `30-min`, `2-hr`, and `4-hr` cadences (`QUALITY == 0`, momentum dumps masked `±0.25 d`) and detrended with outer-border PCA/CBV (`k = 4`, plus median-plane perturbation). Stage 1 flagged **`147` live triggers (`SNR > 5`)**. Every trigger was fit jointly in flux and centroid across five competing physical models (`M0` background/Earthshine, `M1` moving asteroid, `M2` M-dwarf flare, `M3` rapid kilonova, `M4` slow supernova) under **bidirectional `Odd <-> Even` transfer**. Winners split `80 M1`, `33 M0`, `15 M4`, `11 M3`, and `8 M2`, leaving **`0 / 147` kilonova survivors**.

Adversarial vetting inspected all `17` unique triggers that either survived median-plane detrending (`7`) or had `Delta-BIC_M3 > 0` (`11`), checking raw `11x11` and PCA `7x7` stamps alongside Gaia DR3, SkyBoT, ZTF/ALeRCE, VSX, ASAS-SN, Legacy DR10, Pan-STARRS DR2, Fermi GBM, and GraceDB O4b. Top priority trigger `G38C_221_S091_T01` (`NGC 4360`, `109 Mpc`) occurred `0.04 d` from sector start (`0` pre-event frames), showed zero flux on the galaxy with a `66 arcsec` southern field-star dipole mirrored at `-4.23 sigma` in the NE corner, and favored `M1` (`Delta-BIC = -88.8`, unphysical `M_TESS = -18.60`). Likewise, `G38C_020_S107_T01` (`NGC 1079`) had `50.3 sigma` corner Earthshine (`-0.8 sigma` under median-plane), `G38C_201_S106_T01` (`IC 1860`) matched a known AGN (`M_TESS = -19.78`), and `G38C_220_S095_T01` (`NGC 7002`) had `95.2 sigma` corner background (`M_TESS = -19.58`).

## Measured

| Kilonova Regime (`M_TESS`) | `E_eff` (`MWEG-yr`) | `V_eff` (`Gpc^3 yr`) | `R_90` (`Gpc^-3 yr^-1`) | `R_95` (`Gpc^-3 yr^-1`) |
|---|---:|---:|---:|---:|
| **Fiducial AT 2017gfo (`-16.0`)** | **2.219** | `1.913 x 10^-7` | **`< 1.20 x 10^7`** | **`< 1.57 x 10^7`** |
| **Fiducial AT 2017gfo (`-16.5`)** | **3.587** | `3.092 x 10^-7` | **`< 7.45 x 10^6`** | **`< 9.69 x 10^6`** |
| **Blue-Fast (`-16.0`)** | **1.988** | `1.714 x 10^-7` | **`< 1.34 x 10^7`** | **`< 1.75 x 10^7`** |
| **Red-Equatorial (`-16.0`)** | **1.602** | `1.381 x 10^-7` | **`< 1.67 x 10^7`** | **`< 2.17 x 10^7`** |

Depth-conditioned end-to-end `M3` limits use **2,160 real-pixel r-process PSF injections** (`90` cells across `3` morphologies, `20–120 Mpc`, `M_TESS = -14.5` to `-16.5`), calibrated for `P(M3 | Stage 1)` on `180` representative cubes (`0.667` fiducial/red, `0.500` blue-fast) with `n_MWEG = 1.16 x 10^7 Gpc^-3` and `M_K,MW = -23.40` (adopting `M_K* = -23.55` scales `R_KN` by `1.148x`).

## Inferred

No `AT 2017gfo`-like kilonova occurred above threshold in this Cycle 7–8 volume. Crucially, **`84.1%` of `V_eff` originates inside `15–50 Mpc`**, whereas `50–120 Mpc` contributes only `15.9%` and is unconstraining at `16.47 mag` median 4-hr depth. Our `R_90 < 1.20 x 10^7 Gpc^-3 yr^-1` remains `~7,080x` above the LVK GWTC-3 BNS upper bound (`1,700 Gpc^-3 yr^-1`) and `~48,140x` above O4a (`~250 Gpc^-3 yr^-1`).

## Confidence

A **56-case cryptographically sealed blind challenge** (`28` real-pixel r-process kilonovae + `28` hard impostors: asteroids, M-dwarf flares, SNe, real Earthshine) achieved **`TP = 11, FP = 0, TN = 28, FN = 17` (`100%` precision, `0.0%` FPR, `ROC-AUC = 0.963`)**. Across **41 real-sky TESS controls**, `0/25` real impostors triggered `M3` (`0.0%` FPR) and `5/16` real TESS supernovae were bidirectionally recovered as `M4` with `0/16` SN-to-KN leakage (`sim-to-real gap = +8.04 pp` TPR, `0.00 pp` FPR).

On benchmark positive `BLIND_013` (`22.1 Mpc`, `M = -16.47`), `M3` won bidirectional `Odd <-> Even` transfer (`+206.5` forward, `+151.0` reverse NLL), passed **9/9 perturbations with 0 bound hits**, and predicted concealed post-peak flux at **`95.4%` (`0.3–1.5 d`)** and **`96.3%` (`0.2–2.0 d`)** while beating all rivals. Across **`27` sentinel leakage folds** (`17` live, `6` controls, `4` blind), corrupting hidden cadences by `+10^9` produced bitwise **`0.0`** prediction drift. The sealed modeling audit returned `verdict: pass` (`0` vetoes).

## Left out

Sixteen off-chip cutouts (`12` galaxies), all `1,893+` previously searched hosts, fields with `|b| <= 15 deg`, and raw FITS cubes are omitted.

## Open questions

Near-ecliptic scattered light lowered our median Cycle 7–8 depth (`16.47 mag`) relative to high-latitude Southern fields. Stacking Cycle 7–9 `200 s` sectors for `d < 50 Mpc` galaxies with joint ground forced photometry is the most efficient route to push blind TESS limits below `10^6 Gpc^-3 yr^-1`.

## Reproduce

Run `python3 findings/code/tess-cycle78-228gal-kilonova-search/reproduce.py` (pure Python 3 stdlib, offline, `< 0.5 s`) to verify all `272` sectors, `17` priority vetoes, `90` efficiency cells, `90%/95%` `R_KN` bounds, `56`-case blind challenge, `41` real controls, `27` leakage folds, and the sealed modeling audit bundle.

## Corrections

- **2026-12-19:** Initial calibrated TESS Cycle 7–8 (`Sectors 87–109`, `200 s`) 228-galaxy submission to `kilonovae-in-tess`.
