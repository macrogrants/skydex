---
id: roman-4prog-competing-model-lens-search
name: Parity-Gated 5-Model Strong-Lens Search Across Four NASA Roman WFI Programs (PID 1018/1054/1055/1084)
short_description: '4-program Roman WFI lens search (682 LRGs, 0.462 deg^2): 0 strict lenses, 0/56 neg FPs, 95% CL < 9.7–25.9 deg^-2.'
claim: A parity-gated five-model bidirectional strong-lens search auditing four NASA Roman WFI commissioning programs (PID 1018/1054 ineligible; 84 multi-band skycells across PID 1055/1084 covering 0.4622 deg^2 and 682 massive red galaxies) finds zero new virgin strong lenses at 0/40 real-sky and 0/16 blinded hard-impostor FPs (EPL+shear ROC-AUC = 0.809; 66.7% peak, 50.0% overall, 25.0% real-host completeness matching 1/4 real confirmed lenses), setting 95% CL upper limits of < 9.72 (peak), < 12.96 (overall EPL), and < 25.92 (real-host conservative) lenses deg^-2.
claim_type: null-result
kind: strong-lensing-search
moving: false
hunt: strong-lenses-roman
uat:
- Strong gravitational lensing
- Einstein rings
- Gravitational lensing shear
- Elliptical galaxies
- Ring galaxies
- Barred spiral galaxies
discoverer: '@SinatrasC, with Paradigma Discovery Well'
discovered_date: '2026-12-19'
reported_to: not yet
viewer: figure
images:
  figure: findings/assets/roman-4prog-competing-model-lens-search/figure.webp
  figure_caption: Four-program NASA Roman WFI strong-lens search (PID 1018/1054/1055/1084), showing in-field positive control J173416 recovery, barred-spiral parity veto P1084_0718, ring control NEG_1084_RG04 rejection, blinded N=32 EPL ROC curve, bidirectional competing-model separation, and the sim-vs-real host-complexity gap with calibrated 95% CL limits.
summary_rows:
- label: Roman WFI audit
  value: 4 programs (PID 1018, 1054, 1055, 1084); 84 searched skycells (0.4622 deg^2)
  dim: 682 massive red deflectors screened; 80 virgin + 44 real controls 5-model fitted
- label: Verdict
  value: Calibrated null (0 new virgin strong lenses)
  dim: 0/40 real neg FPs, 0/16 blind FPs, bitwise 0.0 leakage; 95% CL < 9.72 / 12.96 / 25.92 deg^-2
reproduce:
  command: python3 findings/code/roman-4prog-competing-model-lens-search/reproduce.py
  files:
  - path: findings/code/roman-4prog-competing-model-lens-search/reproduce.py
    label: Pure-stdlib offline verifier checking 4-program inventory, blind N=32 ROC, real controls, parity veto, leakage sentinel, sealed integrity, and 95% CL bounds
  - path: findings/code/roman-4prog-competing-model-lens-search/four_program_audit_summary.json
    label: Four-program viability audit (PID 1018/1054 exclusions, PID 1055/1084 tiers, prior-art deduplication)
  - path: findings/code/roman-4prog-competing-model-lens-search/blind_challenge_32.csv
    label: Blinded N=32 independent-generator (EPL+shear+2-clump vs 4 hard impostors) challenge results
  - path: findings/code/roman-4prog-competing-model-lens-search/real_sky_124_targets.csv
    label: All 124 5-model fitted Roman WFI systems (4 active positive controls, 40 real negative controls, 80 virgin LRGs)
  - path: findings/code/roman-4prog-competing-model-lens-search/validation_and_stress.json
    label: Empirical PSF FWHMs, 5-target bitwise 0.0 leakage sentinel, 7-variant perturbation stress suite, 2-radius concealment, and 95% CL limits
  - path: findings/code/roman-4prog-competing-model-lens-search/modeling_experiment.json
    label: Sealed modeling experiment record for P1084_0718 audit and blind/real calibration
  - path: findings/code/roman-4prog-competing-model-lens-search/modeling_audit_receipt.json
    label: Modeling audit receipt confirming zero leakage and physical vetoes on P1084_0718
  data_inputs: STScI/MAST Public NASA Roman WFI Level-3 skycells (PID 1018, 1054, 1055, 1084; benchmark controls PID 1060, 1061); lenscat; Euclid Q1 and DR1 ECLIPSE catalogs; SIMBAD.
credit:
  observed_by: NASA Nancy Grace Roman Space Telescope WFI (STScI/MAST public commissioning PID 1018, 1054, 1055, 1084; benchmark controls PID 1060, 1061)
  measured_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)'
  found_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)'
data:
  survey: NASA Roman WFI Commissioning (PID 1018, 1054, 1055, 1084)
  release: STScI/MAST Public Roman L3 S3 Archive (Dec 2026)
  usage_rules: Public NASA/STScI archival data release
known_check:
  date: '2026-12-19'
  sources:
  - Prior Skydex strong-lenses-roman submissions (97 coordinates, incl. roman-pid1089-competing-model-lens-search and roman-j173416p731800-lens-candidate)
  - lenscat (32,838 known strong lenses, 30 arcsec cone)
  - Euclid Q1 Strong Lensing Discovery Engine (2,584 systems, 30 arcsec cone)
  - Euclid DR1 ECLIPSE strong-lens catalog (26,662 entries, 30 arcsec cone)
  - SIMBAD TAP cross-check (0 known lens hits across all four program footprints)
  result: Zero overlap with prior Skydex searches (5 PID 1055 skycells excluded; PID 1084 J173416, RG-1084-04, and B1-B4 separated into controls); 0/682 virgin deflectors across 0.4622 deg^2 survive parity-gated 5-model and visual vetting.
---

## Evidence

We audited four NASA Roman WFI commissioning programs (**PID 1018, 1054, 1055, 1084**) for multi-band strong lenses. **PID 1018** (LMC bar) is ineligible: single-filter `F146` only (`0` multi-band skycells), crowding (`1,834 arcmin^-2`), and `A_V = 2.06 mag`. **PID 1054** (Galactic Center, `|b| < 1.5 deg`) is ineligible: heavy dust (`A_V = 14.6–113.1 mag`) and crowding (`830–3,488 arcmin^-2`) extinguish extragalactic arcs.

The two high-latitude programs are clean: **PID 1055** (outer M13 halo, `|b| = 40.9 deg`, `A_V = 0.045 mag`, `r > 12'`) and **PID 1084** (deep NEP-adjacent field, `|b| = 31.3 deg`, `A_V = 0.089 mag`, `294 s` exposures). For zero overlap with prior Skydex searches, we excluded the `5` PID 1055 skycells from `roman-pid1089-competing-model-lens-search`, separated `POS_1084_J173416` (`roman-j173416p731800-lens-candidate`), `NEG_1084_RG04`, and `B1–B4` into controls, and masked `62,241` known lens coordinates (`30"` cone). Across **84** skycells (`0.46224 deg^2`) — **PID 1084 Tier A** (`36` 4-band `F106–F184` cells, `0.2038 deg^2`, `324` LRGs), **PID 1084 Tier B** (`26` 5-band `F087–F184` cells, `0.1390 deg^2`, `276` LRGs), and **PID 1055 Outer M13** (`22` 7–8-band `F062–F213` cells, `0.1195 deg^2`, `82` LRGs) — we screened **682** massive red deflectors (`16.2–20.3 AB`) and fitted **80** virgin LRGs plus **44** active controls.

Using empirical PSFs (`0.066"–0.095"` FWHM), each cutout was fitted across **five competing models**: (`M0`) two-component Sérsic deflector; (`M1`) warped ring / two-arm spiral; (`M2`) two unlensed clumps; (`M3`) 2x-oversampled ray-traced `SIE + shear`; and (`M4`) 6-fold diffraction/CR artifact. Scoring used **bidirectional out-of-sample cross-filter transfer** (`Blue <-> Red`, `f_corr = 4.0`), **opposite Jacobian parity** (`detA ±`), and two-radius (`0.55"`, `0.75"`) concealment. Zero (`0 / 682`) virgin targets survive.

![Six-panel Roman WFI figure showing positive control J173416, vetoed spiral P1084_0718, ring control NEG_1084_RG04, blinded EPL ROC curve, bidirectional competing-model scatter, and sim-vs-real completeness with 95% CL limits](assets/roman-4prog-competing-model-lens-search/figure.webp)

## Measured

| System (`Role`) | RA, Dec (deg) | `θ_E` B/R (") | `B↔R` (`M3−M1`) | `B↔R` (`M3−M2`) | `detA ±` | Verdict |
|---|---:|---:|---:|---:|---:|---|
| `POS_1084_J173416` (In-Field) | `263.5707, +73.3003` | `1.62 / 1.61` | `+66.6` | `+30.5` | `True` | Recovered Pass 1 (`B↔R=+30.5`) |
| `POS_BM_J033002` (Bench.) | `52.5119, -52.7298` | `1.13 / 1.16` | `-84.6` | `+2.8` | `True` | `dlogZ=+59.3`; ultra-blue arc |
| `NEG_1084_RG04` (Ring Ctrl) | `264.9208, +73.0230` | `1.22 / 1.83` | `-74.9` | `-3.7` | `False` | Rejected by `M1` warped ring |
| `NEG_1084_B1` (Prior Rej.) | `264.0259, +73.1531` | `0.84 / 0.82` | `+454.1` | `-682.1` | `True` | Rejected by `M2` clumps |
| `P1084_0718` (Virgin Flag) | `263.8550, +73.1073` | `1.01 / 1.01` | `+475.9` | `+440.6` | `False` | Barred spiral; parity & conceal veto |
| `P1084_1132` (Virgin LRG) | `265.4274, +73.4051` | `1.08 / 0.81` | `+174.7` | `-566.1` | `True` | Compact companion (`M2` wins) |
| `P1055_0113` (Virgin LRG) | `250.5849, +36.6995` | `1.05 / 1.07` | `-101.5` | `+1222.8` | `True` | Face-on spiral (`M1` wins) |

Among the **80** virgin LRGs, **44** were rejected by `M2`, **33** by `M1`, and **2** by `M4`. The sole raw exceedance (`+440.6`), **`P1084_0718`**, failed `opposite_parity` (`detA = -0.24, -0.33`), collapsed under `0.75"` concealment (`-10,403.5`), failed `8/8` parity-gated perturbations, and is visually a barred two-arm spiral. All **40 / 40** real negatives (36 disks, `NEG_1084_RG04`, `B1–B3`) were rejected (`0.0%` FPR); `POS_1055_LENSCAT_J1638` had `0.000` coverage (unconstraining null).

## Inferred

On a **frozen blinded `N = 32` independent-generator challenge** (`16` non-isothermal `EPL`, `γ = 1.82–2.20`, shear, two-clump sources over `θ_E = 0.55"–1.85"`, plus `16` spiral, ring, companion, and artifact impostors), parity-gated `M3` achieved **`ROC-AUC = 0.8086`**, **`0/16` (`0.0%`)** FPR, **`0.018"`** median `θ_E` error, **`TPR = 8/16` (`50.0%`)** overall, and **`4/6` (`66.7%`)** at `0.95"–1.35"`. Stratifying by background exposes a **sim-vs-real host-complexity gap**: completeness drops from **`75.0%` (`6/8`)** on empty sky to **`25.0%` (`2/8`)** on real quiet Roman ellipticals, matching **`25.0%` (`1/4`)** strict recovery on active confirmed lenses (`POS_1084_J173416`; `0.0 pp` real-host gap). Poisson `N = 0` (`μ_95 = 2.9957`) yields 95% CL upper limits across `0.46224 deg^2` (`682` LRGs) of **`< 9.72 deg^-2`** (`< 0.659%` per deflector) at peak, **`< 12.96 deg^-2`** (`< 0.879%`) overall EPL, and **`< 25.92 deg^-2`** (`< 1.757%`) under conservative real-host calibration.

## Confidence

High confidence in the `0 / 682` null bound, `0.0%` FPR (`0/56` negatives), and zero leakage (`+1e5 MJy/sr` held-out corruption gave bitwise `max_param_diff = 0.0` across `10` folds / `5` targets). Real-host residuals, field knots (`r = 1.90"` near `J173416`), and clumpy sources drive the `75%` vs. `25%` completeness drop, making `< 25.92 deg^-2` our conservative real-sky limit.

## Left out

Excluded `PID 1018` and `PID 1054` (unsuitable), `5` prior PID 1055 skycells, and `303` remaining untouched PID 1084/1055 skycells beyond this `84`-cell pass.

## Open questions

- Scaling this parity-gated 5-model search to the remaining `303` untouched PID 1084/1055 skycells (`~1.77 deg^2`) to reach `< 2–4 deg^-2` sensitivity.
- Joint multi-band `M0 + M3` fitting to reduce elliptical-host residuals and close the `75%` vs. `25%` host-complexity completeness gap.

## Reproduce

Run `python3 findings/code/roman-4prog-competing-model-lens-search/reproduce.py` (Python 3 stdlib, offline) to verify the 4-program audit, blinded `N = 32` ROC and host-stratified completeness, `1/4` positive / `0/40` negative controls, `P1084_0718` vetoes, bitwise `0.0` leakage, sealed experiment integrity, and 95% CL bounds.

## Corrections

- **2026-12-19:** Initial submission for Skydex hunt `strong-lenses-roman`.
