---
id: gaia-dr4-desi-sylgr-6d-stream-bend
name: "Sylgr 6D Candidate Eastern Bend (-2.782 deg) and +8.2 deg Southern Continuation in Gaia DR4 x DESI DR1"
short_description: "Sylgr halo stream -2.782 deg eastern bend across 6 DESI refits & 7 potentials + 105-star DR4 ledger (A/E1)"
subtitle: "Primary A/E1 [OBJ] | Subhalo Hypothesis S+/E1 [PHYS] | Overall A/E1 [OBJ] (11 Prior Works Credited)"
claim: "Building on 11 prior Sylgr works (incl. Ibata+2019/2021/2024, Roederer & Gnedin 2019, Malhan+2022, Martin+2022, Koposov+2025, Mohammed 2025, Calderon Linares 2025, and Wolk 2026), we assemble a 105/105 Gaia DR4 x DESI DR1 6D ledger (recovering changed ID DR3 3785746215220816640 -> DR4 3785746219517008000, flagging RRc 3593637585110591360, high-mu2 3687840172261115648, and 6 [alpha/Fe] >= 1.15 stars with 105/105 DESI MJD epochs) and audit Sylgr's eastern morphology, completeness, model comparison, and dynamical rivals. Across [+7.5, +10) to [+10, +24], the median latitude residual drops by -2.782 deg (MWU p = 3.01e-4), preserving its sign across all 6 pure DESI programme refits (-2.567 to -2.932 deg) and all 7 smooth Custom_BulgeDiskNFW potentials (-2.524 to -2.899 deg, incl. Moving LMC + reflex; oblate q=0.70 reverses RV contrast to -1.28 km/s), with 6 stars extending to phi1 = +23.106 deg (+8.186 deg east of I24). Strict fold-internal LOO-CV favors a continuous fixed-+10 bend (BIC 205.83, LOO 1.486 deg) over a discrete step (BIC 214.11, LOO 1.623 deg), while 128 strictly non-DESI Gaia DR4 stars yield -0.18 sigma (so Gaia alone does not independently confirm the bend). Integrating 165 Baumgardt GCs + 24 satellites over 1 Gyr yields max GC dv_abs = 0.0291 km/s (NGC 5139), closest GC NGC 5634 (1.66 kpc), bar shifts -0.00220/-0.02086/-0.02646 deg, and disk crossings 20.395/21.249 kpc; exact-anchor sprays (+2.0013, +10.0005 deg) confirm sign dependence on progenitor anchor (-0.569, -0.039 LMC, +1.843 deg) and a 64-pt Hernquist flyby (-0.681 deg, +3.206 km/s) matches signs at partial amplitude while leaving luminous/stripping alternatives open. Graded Primary A / E1 / [OBJ], Subhalo Hypothesis S+ / E1 / [PHYS], Overall A / E1 / [OBJ], with frozen branch-specific 2027 coordinates."
claim_type: characterization
status: candidate
known_host: true
kind: tidal-stream-bend
hunt: tidal-stream-kinks
uat:
- Stellar streams
- Milky Way dark matter halo
- Galactic halo
- Globular star clusters
- Astrometry
moving: false
discoverer: David Jimenez Alba (@Belzedar94)
discovered_date: '2026-12-19'
viewer: figure
reproduce:
  repo: https://github.com/Belzedar94/gaia-dr4-desi-sylgr-6d-stream-bend
  command: python -B -W error::RuntimeWarning reproduce_all.py --check-manifest
coords:
  ra_deg: 184.616507
  dec_deg: 0.024779
identifiers:
- Sylgr stream
- Gaia DR4 3686446468258423552
- Gaia DR4 3785746219517008000
- Gaia DR4 3593637585110591360
images:
  figure: findings/assets/gaia-dr4-desi-sylgr-6d-stream-bend/fig1_sylgr_6d_discovery_and_cliff.webp
---

## Summary

Building on 11 prior Sylgr works -- `Ibata+2019` (sec. 5.2 three-star mean `-2.7 dex`), `Ibata+2021` (`165` candidates / `19` RVs, `65 / 8` matched), `Ibata+2024` (`256` candidates / `33` RVs ending at `+14.92 deg`, `81 / 27` matched, all `11` excluded post-`+10` stars audited), `Roederer & Gnedin 2019` (`-2.92 +/- 0.06 dex`), `Malhan+2022`, `Martin+2022` (`MNRAS 516, 5331 sec. 3.2.13`, `-2.17 +/- 0.10 dex` & contamination), `Koposov+2025` (`105` DESI DR1 candidates), `Mohammed 2025` (`97` stars), `Calderon Linares 2025` (`EXPLORE 132096`), the `2026` RR Lyrae catalog, and `Wolk 2026` -- we present a reconciled `105/105` Gaia DR4 x DESI DR1 6D ledger and evaluate Sylgr's candidate eastern bend and `+8.2 deg` southern continuation for Josh Bloom's `/hunt: tidal-stream-kinks`.

| Component | Key Verified Quantitative Result | Certified Grade |
|---|---|---|
| **Primary Observational** (`Sylgr` Eastern Bend & `105/105` Ledger) | Median `delta_phi2 = -2.782 deg` across `[+7.5, +10)` to `[+10, +24]` (`MWU p = 3.01e-4`), surviving all `6` pure DESI refits (`-2.567` to `-2.932 deg`) and all `7` smooth potentials (`-2.524` to `-2.899 deg`); `6` stars reach `+23.106 deg` (`+8.186 deg` past I24); DR3->DR4 ID change `3785746215220816640 -> 3785746219517008000` recovered; `105/105` DESI MJD epochs & flags archived | **`A / E1 / [OBJ]`** |
| **Subhalo Hypothesis** (Separated Dynamical Attribution) | `165` Baumgardt GCs + `24` MW satellites over `1 Gyr` give max GC `dv_abs = 0.0291 km/s` (`NGC 5139`), closest GC `NGC 5634` (`1.66 kpc`), bar shifts `-0.00220 / -0.02086 / -0.02646 deg`, disk crossings `20.395 / 21.249 kpc`; exact-anchor sprays (`+2.0013`, `+10.0005 deg`, seed `123`) give `-0.569`, `-0.039` (LMC), `+1.843 deg`; `64`-pt Hernquist flyby (`-0.681 deg`, `+3.206 km/s`) matches signs at partial amplitude; luminous/stripping alternatives remain open | **`S+ / E1 / [PHYS]`** |
| **Overall** | Follows primary observational tier pending matched-depth spectroscopic confirmation | **`A / E1 / [OBJ]`** |

## Selection, Fold-Internal LOO-CV, and Independent R3 Disclosures

1. **Unified Mask & Strict Non-DESI Gaia Control:** All `18` fitted-orbit cells reproduce from `938` DESI `tiles-iron.csv` rows and `33,313` comparison stars: northern `+10 to +16 deg` `main_bright` coverage is `83.91%` (`772/920`, `1,332` comparison stars), `+10 to +16 deg` south bright has `2,857`, `+16 to +24 deg` north bright has `3,253`, and `+16 to +24 deg` north dark has `1,004` (measuring sky coverage only; frozen `REPORT.md` L93 & `RED_TEAM_AUDIT.md` L13 retained legacy prose counts `2,775 / 3,281 / 997`). Cross-matching all `221` Gaia stars against the `5` DESI GAIA tables via `223` ESA DR4 neighbourhood links gives `192` stars `"outside the 105"` (`+0.56 sigma`) and `128` strictly non-DESI stars (removing `93` matches, `91` with `RVS_WARN = 0`) with pre/post on/off counts `3/0` and `6/1` (`-0.18 sigma`), so Gaia alone does not independently confirm the bend. The `2.652e-7` geometric binomial applies strictly under uniform sampling and equal completeness; fitted-orbit reselection adds `3685726563020243200` (`11 -> 12`), and overlapping controls weaken independence on `0/50`.
2. **Strict Fold-Internal LOO-CV (`54` Folds per Observable):** Repeating both `81`-knot searches and M3 Nelder-Mead optimization inside every held-out fold (`108/108` M3 refits converged; only M3 uses individual RV errors with latitude error fixed at `0.05 deg`) gives fixed-`+10 deg` continuous bend `BIC = 205.83` (`LOO = 1.486 deg`) vs discrete step `BIC = 214.11` (`LOO = 1.623 deg`), Free Step `1.415 deg / 6.472 km/s`, Free Bend `1.441 deg / 6.955 km/s`, and M3 Widening Mixture `1.731 deg / 6.523 km/s`. In an oblate `q = 0.70` halo, the RV contrast reverses sign to `-1.28 km/s`.
3. **Dynamical Scope & 2027 Forecast Precision Notes (Independent R3 Audit):** Independent R3 verification confirmed the `-2.782 deg` southern bend reproduces, all three E1 classifications stand, unified mask + Gaia cross-match PASS, fold-internal LOO-CV PASS, exact anchors (`+2.0013 / +10.0005 deg`) & 1 Gyr energy drifts (`2.78e-6` `+10` node, `4.20e-6` stream, `0.0131` all `252` bodies) PASS, all `4` 300-DPI figures PASS (`0` clipped points, `0` collisions, `NGC 5634` clears `NGC 5139` by `53 px`), and dual-mode cold replay PASS (`50/50` exact for BOTH bare `reproduce_all.py` and `--run-tests`). Candid R3 precision notes: (i) scalar impulse differences cannot predict a signed RV contrast, and satellite/debris uncertainties, coupled Galactic response, evolving bar, gas, and survey-matched stripping histories remain open (the `"Luminous Perturber Elimination"` wording is withdrawn); (ii) the exact LMC spray shift is `-0.039 deg` (correcting `-0.038` in draft L20); (iii) across `+14 to +24 deg`, `results/sylgr_2027_predictions.csv` branch latitude separation grows from `1.184` to `4.155 deg` (correcting `REPORT.md` L248) with overlapping `1-sigma` latitude bands at `+14, +16, +18 deg`, so future observations require pre-registered eligibility and branch-assignment rules before data collection; under independent sampling of `N = 15` assigned stars, `P(K >= 10) = 1.1323e-4` at `p_s = 0.20` (`93.9%` power at `p_s = 0.80`), whereas under equal occupancy `p_s = 0.50`, `P(K >= 10) = P(K <= 5) = 0.15088`, `K = 6-9` is inconclusive, and counts alone cannot confer E2 without kinematic/completeness confirmation.

## Reproducibility and Archives

- **GitHub Archive (`v1.0.0`):** https://github.com/Belzedar94/gaia-dr4-desi-sylgr-6d-stream-bend/releases/tag/v1.0.0
- **Zenodo Permanent DOI:** https://doi.org/10.5281/zenodo.25418494 (`https://zenodo.org/records/25418494`)
- **Offline Verification:** `PYTHONHASHSEED=0 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python -B -W error::RuntimeWarning reproduce_all.py` (both bare and `--run-tests`) reproduces all `50/50` files byte-identically (zero warnings, zero network access).
