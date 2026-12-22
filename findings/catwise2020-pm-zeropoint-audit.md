---
id: catwise2020-pm-zeropoint-audit
name: CatWISE2020 Proper-Motion Zero-Point Drift & False-Positive Audit (NGP & SGP ICRF Quasars)
batch_count: 550
short_description: "CatWISE2020 PM audit: Table 1 cuts raw 5.1% QSO SNR>5 to 0.73%, leaving 1.25x residual formal-error underestimate"
claim: "Across 550 Gaia-AllWISE ICRF extragalactic quasars at the North and South Galactic Poles, raw CatWISE2020 proper motions exhibit an antipodal hemispheric drift of (-14.79, -12.39) mas/yr (NGP) and (+14.76, -13.82) mas/yr (SGP), causing 28/550 (5.09%; 14/48 = 29.2% at W1 < 14) stationary quasars to exceed PM_SNR > 5. Applying Marocco et al. (2021) official Table 1 tile corrections (CatWISE2020_Table1_20201012.tbl, which already encodes the antipodal NGP/SGP flip) removes the bulk drift and cuts SNR > 5 to 4/550 (0.73%; 3/48 = 6.25% at W1 < 14), but leaves a ~1.25x formal-error underestimate (MAD_sig = 1.21-1.30; 38/550 = 6.91% at SNR > 3). Adding a 12 mas/yr quadrature floor on top of Table 1 eliminates SNR > 5 (0/550; 6/550 = 1.09% at SNR > 3) while retaining 173/178 (97.2%) Gaia DR3-verified >150 mas/yr movers, though out-of-sample sky patches still retain 2.65-3.08% at SNR > 3."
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
  - label: post-Marocco+2021 Table 1
    value: "4 / 550 (0.73%) at SNR > 5"
    dim: "W1<14: 3/48 (6.25%); MAD_sig = 1.21-1.30 (1.25x floor)"
  - label: Table 1 + 12 mas/yr floor
    value: "0 / 550 at SNR > 5"
    dim: "6/550 (1.09%) at SNR > 3; out-of-sample 2.65-3.08%"
  - label: Gaia-verified >150 mas/yr movers
    value: "173 / 178 (97.2%)"
    dim: "only 178/1,707 raw CatWISE movers match Gaia pm > 50"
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
  date: "2026-12-22"
  sources:
    - "Marocco et al. 2021 (ApJS 253, 8, Sect. 3.3 & Table 1: CatWISE2020_Table1_20201012.tbl on IRSA provides 18,240 tile-by-tile PM offsets)"
    - "Skydex llms.txt (1,018 entries checked on 2026-12-14)"
  result: "Marocco et al. (2021) Table 1 already publishes the 18,240-tile ICRF correction table encoding the antipodal NGP/SGP flip (+16.27 vs -17.95 mas/yr). What remains genuinely new in this audit is quantifying the ~1.25x residual formal-error underestimate after applying Table 1 (6.91% at SNR > 3; 6.25% at SNR > 5 for W1 < 14), verifying Gaia DR3 mover retention, and testing out-of-sample floor behavior."
reported_to: "not yet"
---

## Evidence
- **Zero-proper-motion truth benchmark with empirical null control:** Cross-matching Gaia-AllWISE ICRF quasars (`gaia_dr2_allwise_agn_gdr2_xid`, exact zero true proper motion) against untruncated CatWISE2020 (`w1mpro_pm < 17.0`) within `1.5"` yields **384** matches vs **0** null matches (`+60"` Dec shift, **0.00%** false-match rate) at the North Galactic Pole (`RA 180-185, Dec 22-27, b ~ +80 deg`, `191,572` CatWISE sources), and **166** matches vs **1** null match (**0.60%** false-match rate) at the South Galactic Pole (`RA 15-18, Dec -25..-22, b ~ -85 deg`, `70,795` CatWISE sources).
- **Antipodal Solar-apex sign flip:** Stationary quasars exhibit a coherent median proper-motion drift of **(-14.79, -12.39) mas/yr** at the NGP and **(+14.76, -13.82) mas/yr** at the SGP—an exact sign reversal in `pmra` matching ~60% of the local Solar-apex reflex proper motion of bright (`W1 < 15`) Milky Way field stars (`-23.84, -16.88` at NGP; `+24.03, -19.34` at SGP).
- **Failure of raw `PM_SNR` cuts and standard quality flags:** For calibrated 2D Gaussian errors with zero true motion, `PM_SNR = hypot(pmra/sigpmra, pmdec/sigpmdec)` follows a Rayleigh distribution (`P(>3) = 1.11%`, `P(>4) = 0.034%`, `P(>5) = 0.00037%`). In raw CatWISE2020, **28 / 550 (5.09%)** stationary quasars exceed `PM_SNR > 5` (`21/384` NGP, `7/166` SGP)—rising to **24.32%** (NGP, `9/37`) and **45.45%** (SGP, `5/11`) at `W1 < 14`. Filtering to clean, unblended sources (`ab_flags = '00'`, `cc_flags = '0000'`, `nb = 1`, `na = 0`) does **not** reduce the rate (**26 / 459 = 5.66%** exceed `PM_SNR > 5`).
- **Official Marocco et al. (2021) Table 1 benchmark & residual ~1.25x error underestimate:** Applying the published 18,240-tile correction table (`CatWISE2020_Table1_20201012.tbl` on IRSA, median offset `(+16.27, +10.48) mas/yr` in NGP and `(-17.95, +14.81) mas/yr` in SGP) removes the bulk antipodal drift (`post-Table 1` QSO medians `(+2.51, -2.56)` NGP and `(-1.08, +1.22)` SGP) and cuts `PM_SNR > 5` from `28/550 (5.09%)` to **`4 / 550 (0.73%)`** (`W1 < 14`: `14/48 = 29.2%` -> **`3 / 48 = 6.25%`**). However, formal CatWISE2020 uncertainties still underestimate true dispersion by **~1.25x** (`MAD_sig = 1.21–1.30`, leaving `38/550 = 6.91%` at `SNR > 3`). Adding a `12 mas/yr` quadrature floor on top of Table 1 eliminates `SNR > 5` (`0/550`; `6/550 = 1.09%` at `SNR > 3`), though it over-inflates bright `W1 < 14` NGP errors (`MAD_sig = 0.41, 0.61`), and out-of-sample tests across 3 independent `gaiadr3.agn_cross_id` patches (`Eq_field`, `MidLat_N`, `MidLat_S`) still show `2.65–3.08%` at `SNR > 3` (`MidLat_N`: `2/189 = 1.06%` at `SNR > 5`).
- **Gaia DR3-verified mover retention (correcting the unvetted 1,707-mover benchmark):** Cross-matching the 1,707 raw CatWISE `>150 mas/yr` movers against Gaia DR3 (`pm > 50 mas/yr` within `3"`) shows that only **178 / 1,707 (10.4%)** (`130/1,548` NGP, `48/159` SGP) are verified Gaia high-PM stars; ~90% are faint or spurious CatWISE artifacts. On the 178 genuinely verified Gaia movers, the `12 mas/yr` floor retains **173 / 178 (97.2%)** (`125/130` NGP, `48/48` SGP).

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
- Deriving a magnitude-dependent post-Table-1 error inflation model (e.g., multiplicative ~1.25x scaling plus a smaller additive floor) rather than a single flat `12 mas/yr` floor would avoid over-inflating bright `W1 < 14` uncertainties while controlling the `2.65–3.08%` out-of-sample `SNR > 3` tail (and flagging tiles such as NEP `2709p666` with literal `0.00000` PM artifacts).

## Reproduce
Run `python3 findings/code/catwise2020-pm-zeropoint-audit/audit_catwise_pm.py --fetch --data-dir ./catwise_audit_cache --out results.json` (requires Python 3 and `requests`). All raw NGP/SGP statistics match `findings/code/catwise2020-pm-zeropoint-audit/results.json`; Table 1 tile offsets are fetched from IRSA `CatWISE2020_Table1_20201012.tbl`.

## Corrections
- 2026-12-14: Initial audit entry created.
- 2026-12-22: Major correction following independent adversarial self-audit. Credited Marocco et al. (2021) Table 1 (`CatWISE2020_Table1_20201012.tbl`, which already published the 18,240-tile ICRF correction table and antipodal NGP/SGP flip), reframed the finding around the ~1.25x residual formal-error underestimate post-Table 1 (`4/550 = 0.73%` at `SNR > 5`, `38/550 = 6.91%` at `SNR > 3`), replaced the unvetted 1,707 CatWISE mover benchmark with the 178 Gaia DR3-verified movers (`173/178 = 97.2%` retention), noted out-of-sample `SNR > 3` tail residuals (`2.65–3.08%`), and removed the obsolete Table 1 proposal from Open questions.
