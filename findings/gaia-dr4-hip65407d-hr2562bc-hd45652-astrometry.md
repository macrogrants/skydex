---
id: gaia-dr4-hip65407d-hr2562bc-hd45652-astrometry
name: "Gaia DR4 Epoch Astrometry of HIP 65407 d (Absent from NSS), HR 2562 Physical B+c, and HD 45652"
short_description: "Gaia DR4 AL+RV cold-Jupiter candidate HIP 65407 d (dBIC +24.9), HR 2562 physical B+c (+18.5) & HD 45652 (B/E1)"
subtitle: "Overall B/E1 [POP] | HIP 65407 d (B/E1), HR 2562 B+c (B/E1) & HD 45652 (B/E2) | HIP 31292 LDS 169 Withdrawn"
claim: "Analyzing raw ESA Gaia DR4 1D-AL epoch astrometry alongside archival SOPHIE, HPF, Gaia RVS, and GRAVITY data for David Nataf's /hunt: gaia-dr4-known-exoplanet-astrometry, we present two follow-up outer-planet candidates and one certified acceleration (Overall B / E1 / [POP]): (1) HIP 65407 d (Gaia DR4 1553084230347385344, 61.69 pc, RUWE=1.017, candidate absent from DR4 NSS; B / E1 / [OBJ], RV follow-up priority #1): joint 100-transit Gaia AL + 65 Hebrard+2016 SOPHIE RVs with inner planets b,c free & 2 jitters yields P=1,014.5 d, i=14.2 deg, K=5.66 m/s, d2=38.79+11.66, dBIC=+24.93 (+18.55 with RV slope+BIS, r=0.085; +20.44 with 6 Morgan+2025 HPF RVs; eccentric refit +21.71 at 1,083.3 d; May 8-12 2015 drop d2=44.07; 4d-group LOO 38.59; isotropic median i=11.51 deg; J2027.0 node-averaged RV -1.44+/-4.19 m/s, magnetic cycle open); (2) HR 2562 (Gaia DR4 5480006192386819456, 34.02 pc; B / E1 / [OBJ]): empirical 7p+Circ gains only +1.61 BIC over unconstrained 9p jerk, whereas full physical 3D B+c (70 AL + 35 valid Gaia RVs + 20 Roberts+2025 imaging epochs preserving |rho|<=0.968, B-only jerk 0.00154 mas/yr^3) yields dBIC_145=+18.49 (AL +39.62, imaging +3.80) with both node branches viable (9.83 & 166.5 deg, equal-weight P(i_mut<20 deg)=45.9%); (3) HD 45652 (B / E2 / [OBJ]): perspective-corrected 7p acceleration 0.10781+/-0.01093 mas/yr^2 (dBIC7=+62.47, NSS=+46.46, crediting @SinatrasC PR #2425 merged 2026-12-19 15:32 UTC, HGCA, Ment+2018, Do O+2026). Known-binary check HIP 31292 (C / E2 / [OBJ], LDS 169 at 21.679 arcsec, chi2=1.11) is excluded from the discovery count. Validated on LP 768-113 b & HD 122562 b, 0/25+0/26 NSS/GBMS-cleaned controls, and 153 randomized injections."
claim_type: characterization
status: candidate
known_host: true
kind: exoplanet-3d-astrometry
hunt: gaia-dr4-known-exoplanet-astrometry
uat:
- Exoplanets
- Astrometry
- Radial velocity
- Orbital elements
- Brown dwarfs
moving: false
discoverer: David Jimenez Alba (@Belzedar94)
discovered_date: '2026-12-19'
viewer: figure
reproduce:
  repo: https://github.com/Belzedar94/gaia-dr4-hip65407d-hr2562bc-hd45652-astrometry
  command: python -B -W error::RuntimeWarning reproduce_all.py --check-manifest
coords:
  ra_deg: 201.087663
  dec_deg: 48.884685
identifiers:
- HIP 65407 d
- Gaia DR4 1553084230347385344
- HR 2562
- Gaia DR4 5480006192386819456
- HD 45652
- Gaia DR4 3327980255695313792
images:
  figure: findings/assets/gaia-dr4-hip65407d-hr2562bc-hd45652-astrometry/fig01_hr2562_dual_discovery.webp
---

## Summary

Addressing David Nataf's `/hunt: gaia-dr4-known-exoplanet-astrometry`, we combine raw ESA Gaia DR4 1D-AL epoch astrometry (`137/137` basic-angle FoV pairs verified preceding -> following, official `EPOCH_FLAGS_NSS` masks frozen alongside `AGIS`, `TCB -> TDB` aligned, `May 8-12 2015` glitch checked) with archival `SOPHIE`, `HPF`, `Gaia RVS`, and `GRAVITY` measurements. No survey rate is inferred from this bounded target analysis, and prior literature and SkyDex rows (`@SinatrasC` PR `#2425` merged `2026-12-19 15:32:09 UTC` on `HD 45652`, `HGCA`, `Ment+2018`, `Do O+2026`, `Maire+2018`, `Zhang+2023`, `Roberts+2025`, `Hebrard+2016`, `Morgan+2025`, and earlier SkyDex CSV mentions `controls_3000.csv`, `census_hosts.csv`, `pc2.csv`) are explicitly credited.

| Target | Gaia DR4 ID (`d`) | Core Verified Quantitative Result | Certified Grade |
|---|---|---|---|
| **`HIP 65407 d`** *(RV Priority #1; absent from DR4 NSS)* | `1553084230347385344` (`61.69 pc`, `RUWE=1.017`) | Joint `100` AL + `65` SOPHIE RVs (`b,c` free, `2` jitters): circular **`P = 1,014.5 d`, `i = 14.2 deg`, `K = 5.66 m/s`, `d2 = 38.79 + 11.66`, `dBIC = +24.93`** (`+18.55` with slope+BIS `r = 0.085`; `+20.44` with `6` HPF RVs; converged eccentric `+21.71` at `1,083.3 d`; May 8-12 drop `44.07`; 4d-group LOO `38.59`; isotropic median `i = 11.51 deg`; `J2027.0` node-weighted RV `-1.44 +/- 4.19 m/s`; `0.73 mmag` magnetic cycle open) | **`B / E1 / [OBJ]`** |
| **`HR 2562 (B+c)`** *(competing physical explanation)* | `5480006192386819456` (`34.02 pc`, `G=6.02`) | Empirical `7p+Circ` gains only `dBIC = +1.61` over unconstrained `9p` jerk (`-0.88` on Pure Gate-4), **but** full physical 3D `B+c` (`70` AL + `35` valid Gaia RVs + `20` `Roberts+2025` imaging epochs with `|rho| <= 0.968`, `B`-only jerk `0.00154` vs empirical `0.107 mas/yr^3`) yields **`dBIC_145 = +18.49`** (`AL +39.62`, `RV -0.05`, `imaging +3.80`, `chi2_im = 63.71/40`); both node branches viable (`9.83 & 166.5 deg`, equal-weight `P(i_mut < 20 deg) = 45.9%`) | **`B / E1 / [OBJ]`** |
| **`HD 45652`** *(certified sky acceleration)* | `3327980255695313792` (`34.93 pc`) | Perspective-corrected `7p` acceleration **`0.10781 +/- 0.01093 mas/yr^2`** (`dBIC7 = +62.47`, `NSS = +46.46`, inner `44.073 d` check `+34.56`, `4.9 M_Jup` requires `r <= 7.0 AU`; explicitly credits `@SinatrasC` PR `#2425` `+56.36` on the same `70` transits, `HGCA`, `Ment+2018`, `Do O+2026`) | **`B / E2 / [OBJ]`** |
| **`HIP 31292`** *(known-binary check ONLY; excluded from discovery count)* | `5260759175761502976` (`8.84 pc`) | Hidden-companion inference **withdrawn**: known stellar companion `LDS 169 / HIP 31293` (`WDS/Luyten/Tokovinin`, `Gaia System 235 arXiv:2612.03619`) at `21.679"` (`191.7 AU`) explains the `0.06091 +/- 0.00948 mas/yr^2` acceleration (`chi2 = 1.11`, `2 dof`) | **`C / E2 / [OBJ]`** |
| **Controls & Overall** | `LP 768-113 b`, `HD 122562 b`, `51` clean controls, `153` injections | `LP 768-113 b` (`<= 2.012%` parity) & `HD 122562 b` PASS; NSS/GBMS-cleaned controls `0/25` G6 + `0/26` G9 FP; `153` randomized injections `54/75` & `49/78` | **`B / E1 / [POP]`** |

## Independent R2 Referee Verification and Candid Disclosures

Independent R2 verification confirmed all classifications stand, `HR 2562` physical `B+c` (`+18.49`) PASS, `HIP 31292` withdrawal PASS, controls and `153` injections PASS, all `4` 300-DPI PNGs PASS (`0` clipped data/errorbars/text, `0` legend-covered vertices, `0` omitted histogram draws), and **all 4 populated and cold replays PASS `101/101` byte-exact** (`16/16` tests, `0 B` stderr). Three R2 precision notes are candidly disclosed:
1. **Eccentric `HIP 65407 d` Convergence:** The archived eccentric fit stopped at `700` iterations (`dBIC = +20.98`); an independent converged refit improves `-ln L` from `25.523260` to `25.157349`, shifting eccentric `dBIC` to **`+21.71`** (`P = 1,083.3 d`, `e = 0.519`, `i = 12.6 deg`, `K = 6.39 m/s`), while circular `d` still leads at **`+24.93`**.
2. **Inner-Planet Reflex Node Treatment:** The archived `b,c` astrometric reflex test fixed the null node at `115 deg` while tying the alternative node to `d`; independent free-node joint refits preserve the strong signal (`dBIC = +28.15 / +28.53 / +25.61` at `10 / 15.54 / 90 deg`).
3. **Timescale & Posterior Scope:** VizieR lists `timescale = "UNKNOWN"` for the `6` `Morgan+2025` HPF velocities (assuming native `TDB` vs shifting by `69.184 s` changes `dBIC` by `< 0.001`); the exploratory MCMC chains use simplified likelihoods (`HIP`: fixed `b,c` shapes, `1` RV jitter; `HR`: AL with acceleration prior) distinct from the headline joint fits; and archived Fig 2 retains legacy `"Virgin"` phrasing rather than `"candidate absent from DR4 NSS"`.

## Reproducibility and Archives

- **GitHub Archive (`v1.0.0`):** https://github.com/Belzedar94/gaia-dr4-hip65407d-hr2562bc-hd45652-astrometry/releases/tag/v1.0.0
- **Zenodo Permanent DOI:** https://doi.org/10.5281/zenodo.25423285 (`https://zenodo.org/records/25423285`)
- **Offline Verification:** `PYTHONHASHSEED=0 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python -B -W error::RuntimeWarning reproduce_all.py` (cold bare, cold `--run-tests`, and populated in-place) reproduces all `101/101` files byte-identically (zero warnings, zero network access).
