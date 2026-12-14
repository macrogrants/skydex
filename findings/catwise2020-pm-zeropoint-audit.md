---
id: catwise2020-pm-zeropoint-audit
name: CatWISE2020 Proper-Motion Zero-Point Drift & False-Positive Audit (NGP & SGP ICRF Quasars)
batch_count: 550
short_description: "5.1% of stationary ICRF quasars (29% at W1 < 14) exceed PM_SNR > 5 in CatWISE2020 due to ±14.8 mas/yr hemispheric drift"
claim: "Across 550 Gaia-AllWISE ICRF extragalactic quasars (exact zero true proper motion) at the North and South Galactic Poles, CatWISE2020 exhibits a coherent hemispheric proper-motion zero-point drift of (-14.79, -12.39) mas/yr at the NGP and (+14.76, -13.82) mas/yr at the SGP—tracking ~60% of the local Solar-apex reflex motion of Milky Way field stars. Because formal uncertainties omit this drift and systematic floor, 28/550 (5.09%) stationary quasars—and 14/48 (29.2%) at W1 < 14—exceed PM_SNR > 5 (unchanged by ab_flags='00', cc_flags='0000', nb=1). Subtracting the local ICRF median and adding a 12 mas/yr quadrature floor restores Rayleigh calibration (0/550 at PM_SNR > 5; 5/550 = 0.91% at > 3 vs 1.11% expected) while retaining 89.8% of clean >150 mas/yr high-PM field movers."
claim_type: catalogue audit
kind: proper-motion-calibration-audit
moving: false
discoverer: "Pedro (@pedrosansons), with Antigravity (AI agent)"
discovered_date: "2026-12-14"
viewer: data-plot
identifiers:
  - "CatWISE2020 (IRSA TAP: catwise_2020)"
  - "Gaia DR2 - AllWISE ICRF AGN Reference Frame (gaia_dr2_allwise_agn_gdr2_xid)"
summary_rows:
  - label: NGP ICRF QSO drift (N=384)
    value: "(-14.79, -12.39) mas/yr"
    dim: "b ~ +80 deg; field W1<15: (-23.84, -16.88)"
  - label: SGP ICRF QSO drift (N=166)
    value: "(+14.76, -13.82) mas/yr"
    dim: "b ~ -85 deg; exact RA sign flip; field: (+24.03, -19.34)"
  - label: raw PM_SNR > 5 (all W1 < 17)
    value: "28 / 550 (5.09%)"
    dim: "Rayleigh expected: 0.00037%; W1<14: 14/48 (29.2%)"
  - label: clean unblended (ab=00, cc=0000, nb=1)
    value: "26 / 459 (5.66%)"
    dim: "standard CatWISE quality flags do not remove bias"
  - label: debiased + 12 mas/yr floor
    value: "0 / 550 at SNR > 5"
    dim: "5/550 (0.91%) at SNR > 3 vs 1.11% Rayleigh"
  - label: real >150 mas/yr mover retention
    value: "1,533 / 1,707 (89.8%)"
    dim: "NGP 90.4% (1,399/1,548); SGP 84.3% (134/159)"
viewer_data:
  plot:
    mode: scatter
    x_label: "CatWISE2020 W1_pm magnitude bin center"
    y_label: "Stationary ICRF Quasar False-Positive Rate (%)"
    series:
      - label: "NGP raw PM_SNR > 3 (%)"
        color: "#f59e0b"
        points:
          - [13.5, 83.78]
          - [14.5, 45.05]
          - [15.5, 14.55]
          - [16.5, 11.63]
      - label: "NGP raw PM_SNR > 5 (%)"
        color: "#ef4444"
        points:
          - [13.5, 24.32]
          - [14.5, 9.89]
          - [15.5, 1.41]
          - [16.5, 0.00]
      - label: "NGP debiased + 12 mas/yr floor: PM_SNR > 3 (%)"
        color: "#22c55e"
        points:
          - [13.5, 0.00]
          - [14.5, 0.00]
          - [15.5, 0.47]
          - [16.5, 4.65]
      - label: "NGP debiased + 12 mas/yr floor: PM_SNR > 5 (%)"
        color: "#38bdf8"
        points:
          - [13.5, 0.00]
          - [14.5, 0.00]
          - [15.5, 0.00]
          - [16.5, 0.00]
reproduce:
  command: "python3 findings/code/catwise2020-pm-zeropoint-audit/audit_catwise_pm.py --fetch --data-dir ./catwise_audit_cache --out results.json"
  files:
    - path: findings/code/catwise2020-pm-zeropoint-audit/audit_catwise_pm.py
      label: Self-contained IRSA TAP fetch, NGP/SGP cross-match, calibration, and retention script
    - path: findings/code/catwise2020-pm-zeropoint-audit/results.json
      label: Derived summary JSON reproducing every quoted statistic
  repo: null
  data_inputs: "IRSA TAP (irsa.ipac.caltech.edu): catwise_2020 and gaia_dr2_allwise_agn_gdr2_xid in NGP (RA 180-185, Dec 22-27) and SGP (RA 15-18, Dec -25..-22)."
credit:
  observed_by: "NASA WISE / NEOWISE / CatWISE2020 Team (Marocco et al. 2021); ESA Gaia DPAC"
  measured_by: "Pedro (@pedrosansons), with Antigravity (AI agent)"
  found_by: "Pedro (@pedrosansons), with Antigravity (AI agent)"
data:
  survey: "CatWISE2020 & Gaia DR2-AllWISE ICRF AGN"
  release: "CatWISE2020 (Marocco et al. 2021); Gaia DR2 ICRF"
  usage_rules: "Public NASA/IPAC IRSA TAP catalogs."
known_check:
  date: "2026-12-14"
  sources:
    - "Marocco et al. 2021 (ApJS 253, 8, Sect. 3.3: noted ~30 mas position and ~10 mas/yr PM shifts from unadjusted AllWISE-epoch unWISE WCS)"
    - "Skydex llms.txt (1,018 entries checked on 2026-12-14)"
  result: "Marocco et al. (2021) noted ~10 mas/yr systematic proper-motion offsets in CatWISE2020; this audit measures the exact antipodal NGP/SGP Solar-apex sign flip (+/-14.8 mas/yr in RA), quantifies the resulting PM_SNR > 5 false-positive rate vs W1 magnitude on stationary ICRF quasars, and verifies a simple debias + 12 mas/yr quadrature-floor fix."
reported_to: "not yet"
---

## Evidence
- **Zero-proper-motion truth benchmark with empirical null control:** Cross-matching Gaia-AllWISE ICRF quasars (`gaia_dr2_allwise_agn_gdr2_xid`, exact zero true proper motion) against untruncated CatWISE2020 (`w1mpro_pm < 17.0`) within `1.5"` yields **384** matches vs **0** null matches (`+60"` Dec shift, **0.00%** false-match rate) at the North Galactic Pole (`RA 180-185, Dec 22-27, b ~ +80 deg`, `191,572` CatWISE sources), and **166** matches vs **1** null match (**0.60%** false-match rate) at the South Galactic Pole (`RA 15-18, Dec -25..-22, b ~ -85 deg`, `70,795` CatWISE sources).
- **Antipodal Solar-apex sign flip:** Stationary quasars exhibit a coherent median proper-motion drift of **(-14.79, -12.39) mas/yr** at the NGP and **(+14.76, -13.82) mas/yr** at the SGP—an exact sign reversal in `pmra` matching ~60% of the local Solar-apex reflex proper motion of bright (`W1 < 15`) Milky Way field stars (`-23.84, -16.88` at NGP; `+24.03, -19.34` at SGP).
- **Failure of raw `PM_SNR` cuts and standard quality flags:** For calibrated 2D Gaussian errors with zero true motion, `PM_SNR = hypot(pmra/sigpmra, pmdec/sigpmdec)` follows a Rayleigh distribution (`P(>3) = 1.11%`, `P(>4) = 0.034%`, `P(>5) = 0.00037%`). In raw CatWISE2020, **28 / 550 (5.09%)** stationary quasars exceed `PM_SNR > 5` (`21/384` NGP, `7/166` SGP)—rising to **24.32%** (NGP, `9/37`) and **45.45%** (SGP, `5/11`) at `W1 < 14`. Filtering to clean, unblended sources (`ab_flags = '00'`, `cc_flags = '0000'`, `nb = 1`, `na = 0`) does **not** reduce the rate (**26 / 459 = 5.66%** exceed `PM_SNR > 5`).
- **Calibration restoration & blind real-mover retention:** Subtracting the local ICRF median vector alone leaves a residual ~1.24x error underestimate (`MAD_sig = 1.22-1.26`, `4/550` at `SNR > 5`). Adding a **12 mas/yr systematic floor in quadrature** (`sigma_eff = hypot(sigpm, 12 mas/yr)`) restores Rayleigh calibration in both hemispheres (**0 / 550 = 0.00%** at `SNR > 5`; **5 / 550 = 0.91%** at `SNR > 3` vs `1.11%` expected; `MAD_sig = 0.85-0.90`) while retaining **1,533 / 1,707 (89.8%)** of clean high-proper-motion (`> 150 mas/yr`, `raw SNR > 5`) field stars across both patches (`90.4%` NGP, `84.3%` SGP).

## Measured
- **NGP (`RA 180-185, Dec 22-27`, `N = 384` ICRF QSOs):**
  - Raw by W1: `[10,14)` (`N=37`): `SNR>3` 83.78%, `>4` 48.65%, `>5` 24.32%; `[14,15)` (`N=91`): `>3` 45.05%, `>4` 21.98%, `>5` 9.89%; `[15,16)` (`N=213`): `>3` 14.55%, `>4` 5.16%, `>5` 1.41%; `[16,17)` (`N=43`): `>3` 11.63%, `>4` 2.33%, `>5` 0.00%.
  - Debiased + `12 mas/yr` floor: `MAD_sig = (0.85, 0.88)`, `SNR>3` = `3/384` (0.78%), `SNR>4` = `1/384` (0.26%), `SNR>5` = `0/384` (0.00%).
- **SGP (`RA 15-18, Dec -25..-22`, `N = 166` ICRF QSOs):**
  - Raw by W1: `[10,14)` (`N=11`): `SNR>3` 81.82%, `>4` 63.64%, `>5` 45.45%; `[14,15)` (`N=41`): `>3` 34.15%, `>4` 14.63%, `>5` 0.00%; `[15,16)` (`N=88`): `>3` 20.45%, `>4` 9.09%, `>5` 2.27%; `[16,17)` (`N=26`): `>3` 3.85%, `>4` 3.85%, `>5` 0.00%.
  - Debiased + `12 mas/yr` floor: `MAD_sig = (0.90, 0.89)`, `SNR>3` = `2/166` (1.20%), `SNR>4` = `0/166` (0.00%), `SNR>5` = `0/166` (0.00%).

## Inferred
- The antipodal sign reversal (`-14.79` vs `+14.76 mas/yr` in RA) confirms that CatWISE2020's unadjusted AllWISE-epoch WCS inherits a substantial fraction of the local Galactic field-star reflex motion, turning stationary extragalactic objects into apparent `5-9 sigma` movers whenever formal `sigpmra/sigpmdec` drop below `~10 mas/yr` (`W1 < 15.5`).
- Searches for nearby ultracool dwarfs, white dwarfs, or dark movers in CatWISE2020 that rely on raw `PM_SNR > 5` without local zero-point debiasing and a `~10-12 mas/yr` systematic floor will be heavily contaminated by stationary AGN/galaxies at `W1 < 15.5`.

## Confidence
High (directly measured on `550` zero-PM ICRF quasars across two opposite Galactic poles with `0.00%` and `0.60%` empirical cross-match false-positive rates).

## Left out
- Sources fainter than `w1mpro_pm = 17.0` were excluded from the CatWISE2020 downloads to avoid TAP truncation while capturing all Gaia-AllWISE ICRF quasars in both footprints (`384/386` matched in NGP; `166/168` in SGP).

## Open questions
- Mapping the full-sky CatWISE2020 ICRF zero-point vector field per unWISE tile (across all ~555,934 Gaia-AllWISE ICRF AGN) would provide a drop-in tile-by-tile astrometric correction table for all CatWISE2020 proper-motion searches.

## Reproduce
Run `python3 findings/code/catwise2020-pm-zeropoint-audit/audit_catwise_pm.py --fetch --data-dir ./catwise_audit_cache --out results.json` (requires Python 3 and `requests`). All quoted numbers match `findings/code/catwise2020-pm-zeropoint-audit/results.json`.

## Corrections
- 2026-12-14: Initial audit entry created.
