---
id: gaia-dr4-toi2530b-hd103774c-toi2518-3d-astrometry
name: 'Gaia DR4 3D Epoch Astrometry of TOI-2530 b (A/E2), HD 103774 c (A/E1), and the TOI-2518 Outer Candidate (B/E1)'
short_description: "Gaia DR4 3D epoch astrometry: TOI-2530 b node Omega=348.3 deg (A/E2), HD 103774 c (A/E1) & TOI-2518 candidate (B/E1)"
subtitle: "TOI-2530 b Direct Match A/E2 (Omega=348.3 deg) | HD 103774 c A/E1 | TOI-2518 Outer B/E1 | Overall A/E1"
claim: "Across three known exoplanet hosts absent from the audited ESA Gaia DR4 orbital and mass tables, GAMS DR4, and arXiv:2612.15775 (explicitly crediting ESA DR4 nss_acceleration_astro JerkColour on HD 103774 and TOI-2518 without double-counting), we present three offline-reproducible 3D epoch-astrometry characterizations certified in independent R3 arbitration. (1) TIC 52059926 b / TOI-2530 b (Gaia DR4 4692151513459769088, A / E2 / [OBJ], direct hunt match): building explicitly on Subjak et al. (2026) and Richard Atkinson's prior RV-constrained DR4 mass in SkyDex PR #1700 (catalog.csv:36), we report the directed 3D ascending node Omega = 348.28 +/- 10.45 deg (1-parameter fixed-phase d2NLL_AL vs 5p = +33.34, jit = 0.0 uas, 0/250 local white-noise null, T_c-free Omega = 348.29 deg) and free-AL-amplitude mass check 17.87 [14.88, 20.89] M_Jup from 81 DR4 AL transits + 35 FEROS RVs without double-counting P prior (SOAR 2021-07-14 projected sep 0.89 mas inside 36 mas limit). (2) HD 103774 c (Gaia DR4 3574907305749250432 / HIP 58263, A / E1 / [OBJ], outer-companion extension): joint 122 HARPS + 70 DR4 AL modeling resolves bimodal prograde face-on solutions (Mode A P = 1536.85 d, M = 6.38 M_Jup, i = 11.87 deg, TOT = +133.94; Mode B P = 1583.37 d, M = 5.43 M_Jup, i = 14.82 deg, TOT = +128.27; A-B = +5.68), verified under scaled exact Keplerian inner b (+133.98 / +128.17), 8-indicator activity, ~750 d cycle, AR(1) GP, 7/7 leave-one-season-out drops (min +105.9), Mugrauer (2019) HD 103774 B (0.384 Msun, 42.0x too weak), and 85-obs Hipparcos-2 window Brandt HGCA 2x2 (chi2 = 2.31 / 0.38). (3) TOI-2518 outer candidate (Gaia DR4 5578799133210115328, multi-yr P, B / E1 / [OBJ], outer-companion extension): 89 DR4 AL transits give d2NLL vs 9p = +34.65 (Drop-3 = +28.29), zero-contradiction 1,000-16,000 d matched-e margins (+7.92 / +5.76 / +2.74), wide centered-phase posterior P = 2020 (+566/-322) d, 38-epoch RVS check, and twin-mass photocenter root q = 0.9963."
claim_type: characterization
status: candidate
known_host: true
kind: exoplanet-3d-astrometry
hunt: gaia-dr4-known-exoplanet-astrometry
uat:
- Exoplanets
- Astrometry
- Radial velocity
- Brown dwarfs
- Orbital elements
moving: false
discoverer: David Jimenez Alba (@Belzedar94)
discovered_date: '2026-12-19'
viewer: figure
reproduce:
  repo: https://github.com/Belzedar94/gaia-dr4-toi2530b-hd103774c-toi2518-3d-astrometry
  command: python -B -W error::RuntimeWarning reproduce_all.py --check-manifest
coords:
  ra_deg: 16.772658
  dec_deg: -68.368110
identifiers:
- TIC 52059926 b
- TOI-2530 b
- Gaia DR4 4692151513459769088
- HD 103774 c
- HIP 58263
- Gaia DR4 3574907305749250432
- TOI-2518
- Gaia DR4 5578799133210115328
images:
  figure: findings/assets/gaia-dr4-toi2530b-hd103774c-toi2518-3d-astrometry/fig2_tic52059926_3d_phase_lock.webp
---

## Summary

Addressing David Nataf's `/hunt: gaia-dr4-known-exoplanet-astrometry`, we present three offline-reproducible **Gaia DR4 1D along-scan (AL)** + radial-velocity 3D orbital characterizations across hosts with **zero orbital solutions** in the audited ESA Gaia DR4 orbital/mass tables (`nss_two_body_orbit`, `nss_masses`, `rv_constrained_single/multiple_systems`, `rv_combined_orbital_solutions`), GAMS DR4, and `arXiv:2612.15775` (explicitly crediting ESA DR4 `nss_acceleration_astro` `JerkColour` on `HD 103774` and `TOI-2518` without double-counting acceleration):

| System | Gaia DR4 ID | Hunt Role | Key Measured Parameters | Certified R3 Grade |
|---|---|---|---|---|
| **`TIC 52059926 b` / `TOI-2530 b`** | `4692151513459769088` | **Direct hunt match** (known transiting BD) | Directed 3D **`Omega = 348.28 +/- 10.45 deg`** (`dAL_5p = +33.34`, `jit = 0.0 uas`, `0/250` local null, `T_c`-free `348.29 deg`); free-AL mass **`17.87 [14.88, 20.89] M_Jup`** | **`A / E2 / [OBJ]`** |
| **`HD 103774 c`** (`HIP 58263`) | `3574907305749250432` | Outer-companion extension | Bimodal prograde face-on: **Mode A** `P = 1536.85 d, M = 6.38 M_Jup, i = 11.87 deg, TOT = +133.94`; **Mode B** `1583.37 d, 5.43 M_Jup, 14.82 deg, TOT = +128.27` (`A-B = +5.68`) | **`A / E1 / [OBJ]`** |
| **`TOI-2518` outer candidate** (`multi-yr P`) | `5578799133210115328` | Outer-companion extension | `89` DR4 AL transits (`dAL_9p = +34.65`, `Drop-3 = +28.29`), wide centered-phase `P = 2020 (+566/-322) d`, `K ~ 121 m/s` (awaits precise RVs) | **`B / E1 / [OBJ]`** |
| **Overall 3-System Series** | `3` hosts | Certified R3 package | `34/34` byte-exact cold replay, `57/57` zero-contradiction profile points, all 4 Vehtari+2021 MH chains `Rhat <= 1.0059`, `ESS >= 1,114` | **`A / E1 / [OBJ]`** |

## Attribution, Key Evidence, and Honest Limits

1. **Precedence & Explicit Credit:**
   - **`TIC 52059926 b` / `TOI-2530 b` (`A / E2 / [OBJ]`):** Explicitly credits **Subjak et al. (2026)** (`arXiv:2602.02836`, `J/A+A/709/A130/rvs`) for transit+FEROS discovery and **Richard Atkinson** (`SkyDex PR #1700`, `findings/code/gaia-dr4-known-planet-hosts-census/catalog.csv:36`, 2026-12-15) for the prior RV-constrained Gaia DR4 mass (`17.0 M_Jup`, `i = 87.7 deg`, `dlnL = 9.0`). Our distinct novel observables are the **directed 3D ascending node (`Omega = 348.28 +/- 10.45 deg`)** and **free-AL-amplitude mass check (`17.87 [14.88, 20.89] M_Jup`)** at Subjak+2026 transit phase, verified with `0/250` targeted white-noise null (`max = 11.04`, 95% UL `1.19%`), `218/250` recovery `>= 20`, no double-counted `P` Gaussian prior (`P = 175.5391 d`, `T_c`-free local `Omega = 348.29 deg`), and exact SOAR `2021-07-14` epoch-projected separation (`0.89 mas`, `+-6h: 0.861-0.924 mas`, 6k orbital `0.807-0.968 mas`, inside the `36 mas` limit).
   - **`HD 103774 c` (`A / E1 / [OBJ]`):** Credits **Lo Curto et al. (2013)** (`K_b = 34.3 +/- 1.8 m/s`, noting the `~750 d` chromospheric cycle harmonic), **Mugrauer (2019)** (`HD 103774 B`, `0.384 Msun` at `348 AU` -> `42.01x` too weak), **SkyDex `PR #2237`** (`hg4_results.csv:27` host PMA `0.0428 +/- 0.0278 mas/yr`), and **ESA DR4 `nss_acceleration_astro`**. Joint `122` HARPS RVBank (`Flag=0`, literal `e_DRVmlcnzp`) + `70` DR4 AL modeling confirms both prograde modes under scaled 8-start exact Keplerian `b` (`2NLL = 1027.8130` -> `+133.98 / +128.17`), prograde vs retrograde (`+56.18 / +50.50`), short vs long (`+78.16 / +72.48`), 8-indicator linear activity (`+149.0`), `~750 d` cycle (`+79.1 / +73.0`), AR(1) exponential GP (`+70.7`), `7/7` leave-one-season-out drops (`min +105.9`), and verbatim 85-observation **ESA Hipparcos-2 `hip2_H058263.d`** Brandt HGCA `2x2` covariance check (`chi2 = 2.31` Mode A / `0.38` Mode B vs `4.15` null, diagnostic only, not added to AL `2NLL`). Retained at `E1` pending full nonlinear selection calibration and follow-up RVs splitting Mode A (`+3.53 m/s`) vs Mode B (`+13.41 m/s`) over `638.75 d`.
   - **`TOI-2518` outer candidate (`B / E1 / [OBJ]`):** Credits **Lafarga et al. (2026)**, **TICv8 (Stassun+2019)** (`M_* = 1.11 +0.185/-0.115 Msun`), **Zenodo `25210788`** (noting a distinct `3.287281 d` transit candidate, hence identifying our outer candidate by Gaia ID and multi-yr period), and **ESA DR4 `nss_acceleration_astro`**. Continuous 19-point `1,000-16,000 d` matched-`e` profiles give zero-contradiction margins `+7.92` (`e <= 0.65`), `+5.76` (`e <= 0.72`, `long <= -351.7621`), and `+2.74` (`e <= 0.85`). Centered-phase (`BJD 2457900`) MH gives `P = 2020 (+566/-322) d` (`1/P -> 1950 d`, `1/P^2 -> 1888 d`), verbatim 38-row Gaia DR4 RVS is uninformative (`S/N = 0.58`), and the `q -> 1` twin-mass photocenter root (`q = 0.9963`) is transparently kept open (`ms_binary_ruled_out_by_ast_alone = False`).
2. **Controls, Timing, Convergence & Prospective Ephemerides:** Exact two-part integer-ns IAU-2006 `TCB -> BJD_TDB` agrees with Astropy to `< 0.05 ms` across all `6` stars (`427` transits, `3,764` CCDs); `WASP-81 c` (`67.86 deg` vs `67.8 +/- 1.5 deg`), `HD 81040 b` (`23` ELODIE + `3` HIRES sign check), and `HD 209458` (`rchi2 = 1.054`) pass; `240`-trial linear Thiele-Innes blind calibration (`40`/arm) is transparently distinguished from full nonlinear orbital selection; all `4` independent frozen-covariance MH posteriors satisfy Vehtari+2021 `Split/Rank Rhat <= 1.0059` and `Bulk/Tail ESS >= 1,114`; future events `>= 2027-01-01 UTC` include `P16/P50/P84`, `cycle_split_counts`, and both `+K/-K` branches for `TOI-2518`.

## Reproducibility and Archives

- **GitHub Archive (`v1.0.0`):** https://github.com/Belzedar94/gaia-dr4-toi2530b-hd103774c-toi2518-3d-astrometry/releases/tag/v1.0.0
- **Zenodo Permanent DOI:** https://doi.org/10.5281/zenodo.25408754 (`https://zenodo.org/records/25408754`)
- **Offline Verification:** `PYTHONHASHSEED=0 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python -B -W error::RuntimeWarning reproduce_all.py --check-manifest` reproduces all `34/34` files byte-identically (zero warnings, zero network access; certified **`ASTRA_CERTIFIED_P2_EUREKA`** in R3).
