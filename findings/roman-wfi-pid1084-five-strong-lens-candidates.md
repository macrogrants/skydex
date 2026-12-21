---
id: roman-wfi-pid1084-five-strong-lens-candidates
name: "Five NASA Roman WFI (PID 1084 x PID 1088) Strong Gravitational Lens Candidates and 70-Control Benchmark"
short_description: "5 new Roman WFI PID 1084 x 1088 strong-lens candidates (B/E1 each, A/E1 sample) + 70-control benchmark"
subtitle: "Overall A/E1 [POP] | Five New Roman WFI Candidates (L6, L5, L8, L4, L1: B/E1) | 0/5 Prior Matches"
claim: "Screening 75 standard-parity (vparity=-1) NASA Roman Space Telescope WFI PID 1084 skycells (~0.437 deg^2, 2,474 red ETGs) and cross-verifying against independent PID 1088 F106 mosaics plus 28 individual L2 SCA cutouts (27 products, 21 exposures), we present five previously uncataloged strong-lens follow-up candidates with zero prior lens matches within 10 arcsec across SkyDex main + 15 open PRs, Lines et al. Zenodo 25235257 (579 objects, nearest 142.59-421.32 arcsec), Zenodo 25146635, Cao tables, lenscat (32,838), ECLIPSE (26,662), DESI-SL, GLUE, COWLS, HST/JWST, and 4 VizieR catalogs (SIMBAD unavailable on 2026-12-19): L6 (Roman J173434.90+731511.3, thE=1.200 arcsec, PID 1088 40.5 sig), L5 (Roman J173036.49+731402.9, thE=1.164 arcsec, 22.1 sig), L8 (Roman J173241.96+725645.0, LS DR8 z=1.275+/-0.082, thE=0.827 arcsec, 15.2 sig), L4 (Roman J173145.81+725129.8, thE=1.231 arcsec, 18.5 sig), and L1 (Roman J173217.82+725658.6, LS DR8 z=0.885+/-0.101, thE=0.623 arcsec, 93.1 sig, ring fraction 0.88). Under equal 5-start rival optimization (Ring2C, Spiral2C both pitch signs, G1, G2) and consistent 7x7/13x13 sub-pixel ray averaging, unlensed two-clump models (G2) outperform fixed-geometry SIE on F106 in all five candidates and Ring2C/Spiral2C win on several systems (whereas positive control PC0, crediting @pmcao, Anna Cao, Alex Cao 2026-12-12 and Lines et al. arXiv:2612.29317, beats every rival in both bands). Accordingly, each candidate is honestly graded B / E1 / [OBJ] and the reusable multi-program Roman sample Overall A / E1 / [POP], backed by an adaptive parity-aware root solver passing caustic fold counterexamples and 70 real controls (incl. 30 fresh field-separated ETGs across 10 non-candidate skycells: 0/70 T1, CP95 <= 4.19%)."
claim_type: new discovery
status: candidate
known_host: false
kind: strong-gravitational-lens-sample
hunt: strong-lenses-roman
uat:
- Strong gravitational lensing
- Gravitational lensing
- Elliptical galaxies
- Space telescopes
- Galaxy photometry
moving: false
discoverer: David Jimenez Alba (@Belzedar94)
discovered_date: '2026-12-19'
viewer: figure
reproduce:
  repo: https://github.com/Belzedar94/roman-wfi-pid1084-five-strong-lens-candidates
  command: python -B -W error::RuntimeWarning reproduce_all.py --check-manifest
coords:
  ra_deg: 263.645407
  dec_deg: 73.253141
identifiers:
- Roman J173434.90+731511.3
- Roman J173036.49+731402.9
- Roman J173241.96+725645.0
- Roman J173145.81+725129.8
- Roman J173217.82+725658.6
images:
  figure: findings/assets/roman-wfi-pid1084-five-strong-lens-candidates/fig1_flagship_gradeA_6col.webp
---

## Summary

Addressing Alessandro Sonnenfeld's `/hunt: strong-lenses-roman`, we screen `75` standard-parity (`vparity = -1`) NASA Roman Space Telescope WFI `PID 1084` skycells (`~0.437 deg^2`, `2,474` red ETGs), verify every candidate across independent `PID 1088 F106` mosaics and `28` individual L2 SCA cutouts (`27` products, `21` exposures, all `14` target `F087/F106` and `60` field-separated control stamps verified byte-for-byte against STScI), and compare `SIE+shear` (`7x7` / `13x13` sub-pixel ray averaging, adaptive `32,768`-ray + `256x` fold-refinement parity-aware root solver) against equal multi-start unlensed rivals (`Ring2C`, `Spiral2C` both pitch signs, `G1`, `G2`). All five discoveries have **zero prior lens matches within `10"`** across SkyDex `main` (`e6deb22b3b0d`, `13` hunt entries, `15` open PRs), `Lines et al.` (`Zenodo 25235257`, `579` objects, nearest `142.59-421.32"`), `Zenodo 25146635` (`1,373/1,287/558`), `@pmcao` tables (`380/420`), `lenscat` (`32,838`), `ECLIPSE` (`26,662`), `DESI-SL`, `GLUE`, `COWLS`, `HST/JWST`, and `4` VizieR lens catalogs (`SIMBAD` logged as `UNVERIFIED_SERVICE_UNAVAILABLE` on `2026-12-19`).

| ID | Roman Name | RA, Dec (deg) | `theta_E` (`"`) | `PID 1088 F106` S/N | `F087 dBIC` (`R2C / Sp2C / G2`) | `1088 dchi2` (`G2 - SIE`) | Certified Grade |
|---|---|---|---:|---:|---|---:|---|
| **`L6`** | `Roman J173434.90+731511.3` | `263.645407, +73.253141` | `1.200` | `40.5` (`4/4` L2, `4` SCAs) | `+83.92 / -39.57 / -135.39` | `-47.563` | **`B / E1 / [OBJ]`** |
| **`L5`** | `Roman J173036.49+731402.9` | `262.652053, +73.234125` | `1.164` | `22.1` (`4/4` L2, `3` SCAs) | `+70.72 / -3.80 / -6.84` | `-31.391` | **`B / E1 / [OBJ]`** |
| **`L8`** | `Roman J173241.96+725645.0` | `263.174818, +72.945846` | `0.827` | `15.2` (`LS DR8 z=1.275`) | `+10.58 / +6.48 / +4.57` | `-6.647` | **`B / E1 / [OBJ]`** |
| **`L4`** | `Roman J173145.81+725129.8` | `262.940864, +72.858277` | `1.231` | `18.5` (`4/4` L2, `2` SCAs) | `-65.00 / +60.52 / -86.07` | `-24.153` | **`B / E1 / [OBJ]`** |
| **`L1`** | `Roman J173217.82+725658.6` | `263.074268, +72.949612` | `0.623` | `93.1` (`LS DR8 z=0.885`, ring `0.88`) | `-253.05 / -108.97 / -51.62` | `-171.299` | **`B / E1 / [OBJ]`** |
| **`PC0`** | `Roman J173416.98+731800.9` | `263.570748, +73.300262` | `1.260` | Positive control (`@pmcao` + `Lines+`) | `+101.07 / +85.58 / +18.30` | `+3.386` | `POSITIVE_CONTROL` |
| **`L7`** | `Roman J173551.78+730639.4` | `263.965739, +73.110948` | `1.023` | Auto-rejected nearby galaxy | `-8.40 / -36.21 / -64.33` | `-9.766` | `REJECTED_FINALIST` |
| **Overall** | **Reusable Roman Sample** | `75` skycells (`2,474` ETGs) | `0.62-1.23` | `70` controls (`0/70` T1, `2/70` T1+T2) | Honest rival & `S+E` host audit | `4`-way byte-exact | **`A / E1 / [POP]`** |

## Controls, Rival Honesty, and Independent R2 Disclosures

1. **Honest Rival Comparison & Positive Control:** Under equal multi-start rival optimization, **only positive control `PC0`** (explicitly crediting `@pmcao, Anna Cao, Alex Cao 2026-12-12` and `Lines et al. arXiv:2612.29317`) beats every rival in both `F087` and `PID 1088 F106`. For all five new candidates, two unlensed clumps (`G2`) beat fixed-geometry `SIE+shear` on `F106`, all five touch the `q = 0.50` mass axis-ratio floor, `L6/L5/L4` have detected `F087` cores (`AB 24.65/24.57/24.66` in `0.35"`), and `Sersic+Exponential` host fits shift arc A flux by `+0.66%` to `-9.77%`. Consequently, each individual candidate is graded **`B / E1 / [OBJ]`** pending spatially resolved spectroscopy or parity-matched high-resolution imaging, while the reusable, multi-program-verified sample is graded **`A / E1 / [POP]`**.
2. **Adaptive Root Solver, 70 Controls & L2 Chronology:** The parity-aware root solver (`32,768` rays + `256x` local fold refinement) passes both caustic fold counterexamples (`0.000924"` opposite-parity pair -> `4` images `2+/2-`; `+2e-7"` -> `2` images `1+/1-`). Across `70` real `PID 1084` controls (`15` Dev + `25` HeldOut + `30` fresh field-separated `FSEP_01-30` across `10` non-candidate skycells), `T1` false positives are `0/70` (`CP95 <= 4.19%`) and `T1+T2` are `2/70` (`HOLD_16`, `FSEP_09`, `CP95 <= 8.72%`; `HOLD_05` fails `V5 = 107.8 < 250`). L2 chronology candidly documents `L8 WFI16` prior saturation (`304,246 s` earlier, `15.49 px` from A, later `F146` clear) and `PC0 WFI15` saturation (`26.29 h` earlier, `0.47 px` from B, recurring on `WFI12`).
3. **Independent R2 Referee Disclosures:** Independent R2 verification confirmed all classifications stand, `0/5` prior lens matches within `10"`, `14/14` target and `60/60` `FSEP` stamps match STScI byte-for-byte, `T03` passes, and **all 4 reproducibility runs** (populated in-place, cold bare, and cold `--run-tests`) achieve **`26/26` byte-exact parity** (`17/17` tests, `0 B` stderr). Three minor R2 items are candidly disclosed: (i) `DEV_10` and `HOLD_01` control `F158` stamps retain `7/8` pixels differing from STScI (referee confirmed archive substitution leaves both rejected at `V5 = 0`); (ii) the `18` Stage-2 controls ran `2` starts for `Ring2C/Spiral2C` without `G1/G2` (referee confirmed full multi-start refits shift scores, e.g. `HOLD_16` to `-31.68 / -4.76`, without changing any tier); and (iii) `PC0` is tagged known in the input rather than blind, `FSEP_27` overlaps A1's 5th `novel_top80` entry, Fig 2's single `PC0` circle omits `19` union-mask pixels, and Fig 4B's annotation touches `HOLD_24` over `24 px`.

## Reproducibility and Archives

- **GitHub Archive (`v1.0.0`):** https://github.com/Belzedar94/roman-wfi-pid1084-five-strong-lens-candidates/releases/tag/v1.0.0
- **Zenodo Permanent DOI:** https://doi.org/10.5281/zenodo.25422613 (`https://zenodo.org/records/25422613`)
- **Offline Verification:** `PYTHONHASHSEED=0 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python -B -W error::RuntimeWarning reproduce_all.py` (cold bare, cold `--run-tests`, and populated in-place) reproduces all `26/26` files byte-identically (zero warnings, zero network access).
