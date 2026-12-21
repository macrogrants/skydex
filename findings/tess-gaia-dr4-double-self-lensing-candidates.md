---
id: tess-gaia-dr4-double-self-lensing-candidates
name: 'Two TESS Self-Lensing Binary Candidates (TIC 63082902 and TIC 52869343) and an Epoch-Corrected Gaia DR4 Black-Hole Audit'
short_description: Two TESS self-lensing binary candidates (P=10.30d TIC 63082902; 1.27-1.33 Msun TIC 52869343) + Gaia DR4 BH audit
subtitle: Candidate A S/E2 (P=10.30 d) | Candidate B S/E1 (1.27-1.33 Msun) | Pillar 3 BH Null B/E2 (0/13)
claim: Auditing 303 preselected Gaia DR4 compact-binary orbits (303/303 live MAST TESSCut audited; 271 measurable; 13 measurable at M_2 >= 2.5 Msun after correcting Gaia DR4 ref_epoch = 2017.5 / BTJD 936.875 before sector selection and calibrating a deduplicated 60-star 900-trial unique-cycle matched-filter recovery benchmark with 0/111 null false promotions), we find 0 promoted M_2 >= 2.5 Msun black-hole self-lensing candidates under R3 branch rules (B / E2 / [NULL]) and report two recurrent brightening candidates outside G < 13.0. Candidate A (TIC 63082902 / Gaia DR4 668547707285277440 / TOI 6936, G = 13.032, P = 10.29857 d, 0.474x SLB6; S / E2 / [PHYS] for periodic conjunction pulse candidate, recurrence A / E2 / [PHYS], mechanism/radius E1) recovers +1438.7 +/- 171.5 ppm across 8/8 asteroid-cleaned TESS cycles via exact-CCD STScI PRF v2.0 (SNR = +8.39, cont-infl +7.54, worst LOO +7.46, fixed-phase Rank #1/63; dynamic joint TRF + eccentric Roemer +26.83 s gives +1506.1 ppm, SNR = +8.86; WCS localization dChi2 = +52.9), crediting Motherway et al. (2026) and SkyDex row 408. Candidate B (TIC 52869343 / Gaia DR4 5583084926455785728, G = 13.080, P = 16.618589 d, Gaia/Mathur dark mass 1.27-1.33 Msun; S / E1 / [PHYS], recurrence A / E2 / [PHYS]) yields 12/12 linear (+6.59) and 11/12 quadratic (+7.08) positive cycles at zero-tuning raw Gaia DR4 phase (global refined 12/12 +8.46 Rank #1/63 and 11/12 +9.37), with exact 14x14 Gaia DR4 covariance, bit-exact 2026-invariant <=S87 early cut (P(|b|<=1.35) = 0.3997 vs global 0.9999), neighbor PSF injections, and disk-verified 2027 ephemerides (36/36 <= 0.0805 ms), crediting Stahl, Russell (AS-008, AS-022), Pieck, and Mathur.
claim_type: characterization
status: candidate
known_host: true
kind: self-lensing-binary-candidates
hunt: self-lensing-bh-tess
uat:
- Gravitational lensing
- Binary stars
- Compact objects
- White dwarf stars
- Stellar mass black holes
moving: false
discoverer: David Jimenez Alba (@Belzedar94)
discovered_date: '2026-12-19'
viewer: figure
reproduce:
  repo: https://github.com/Belzedar94/tess-gaia-dr4-double-self-lensing-candidates
  command: python -B -W error::RuntimeWarning reproduce_all.py --check-manifest
coords:
  ra_deg: 117.990508
  dec_deg: 18.126386
identifiers:
- TIC 63082902
- Gaia DR4 668547707285277440
- TOI 6936
- UCAC4 541-043811
- TIC 52869343
- Gaia DR4 5583084926455785728
images:
  figure: findings/assets/tess-gaia-dr4-double-self-lensing-candidates/fig4_census_and_blindspot_landscape.webp
---

## Summary

Auditing `303` preselected **Gaia DR4** compact-binary orbits (`303/303` live MAST TESSCut checked; `271` measurable with finite positive error; `25` preselected / `13` measurable at `M_2 >= 2.5 Msun` after fixing the Gaia DR4 `ref_epoch = 2017.5` / `BTJD 936.875` `548.375`-day epoch offset prior to sector selection) alongside positive controls `SLB5` (`+7.69`) and `SLB6` (`+13.54`), we find **`0` promoted `M_2 >= 2.5 Msun` black-hole self-lensing candidates** under uniform R3 branch rules (`B / E2 / [NULL]`), and report **two recurrent brightening candidates** at `G = 13.032` and `G = 13.080` (outside Kawahara et al. 2026's `G < 13.0` cut):

| System | Gaia DR4 ID | Period (d) | Companion Mass | Raw / Joint Pulse | Independent Audited Grade |
|---|---|---:|---|---|---|
| **Candidate A (`TIC 63082902` / `TOI 6936`)** | `668547707285277440` | `10.29857` | `1.08 +/- 0.06 Msun` WD (Motherway+26) | `8/8`, `+1438.7 ppm` (`+8.39`; joint retarded `+8.86`), Rank `#1/63` | **`S / E2 / [PHYS]`** (recurrence `A / E2`; mechanism/radius `E1`) |
| **Candidate B (`TIC 52869343`)** | `5583084926455785728` | `16.618589` | `1.27-1.33 Msun` dark prior (Gaia / Mathur) | Gaia raw: `12/12` lin (`+6.59`), `11/12` quad (`+7.08`); global `+8.46 / +9.37` | **`S / E1 / [PHYS]`** (recurrence `A / E2`) |
| **Pillar 3 (Gaia DR4 BH Audit)** | `303` preselected / `13` BH measurable | All branches | `M_2 >= 2.5 Msun` | `0/13` BH promoted under R3 branch cuts; `0/111` null FP in 900-trial benchmark | **`B / E2 / [NULL]`** |

## Key Evidence and Honest Limits

1. **Candidate A (`TIC 63082902` / `TOI 6936`, `S / E2 / [PHYS]`):**
   - Shortest period relative to all `7` net-positive Kepler/TESS comparators in our frozen `2026-12-18` census (`0.474x` `SLB6`'s `21.705295 d`; `KIC 7190639`, `TIC 92198581`, and `KOI-256` kept in explicit separate categories). Credits **Motherway et al. (2026)** (`arXiv:2601.14378v2`, secondary WD occultation & RV orbit) and SkyDex `gaia-dr4-astrometric-eclipses` row 408 (free-phase scan).
   - Exact-CCD STScI SPOC PRF v2.0 extraction across `8/8` asteroid-cleaned cycles (excising `(71543) 2000 CM120` in `S46 k = -69` over `[2561.023900, 2561.523900]` BTJD, `0.008 s` unified true-UT receipt alignment) gives `+1438.7 +/- 171.5 ppm` (`SNR = +8.39`, continuum-inflated `+7.54`, worst LOO `+7.46`, fixed `62`-phase Rank `#1/63`), verified independently on `TESS-SPOC+QLP` (`+7.32`), `HLSP TARS` (`+8.06`), and empirical PSF (`+8.98`).
   - Dynamic joint TRF fit (`18` APOGEE/NEID RVs + `11` occultations + `8` pulses, `cond(J_u) = 92.6`, dynamic Agol + eccentric Roemer delay `+26.83 s` matching Kaplan 2010) yields `O-C = -0.50 min` (`+1506.1 ppm`, `SNR = +8.86`, `sigma(T_occ) = 1.24 min`, `sigma(T_SL-T_occ) = 2.00 min`, `sigma(T_SL) = 1.73 min`). Native WCS localization yields `dChi2 = +52.9`. Single-epoch XMM-Newton detection (`ObsID 0111100301`, `4XMM J075157.6+180734` / `2XMM J075157.7+180733`) is compatible with coronal activity. Exclusive lensing mechanism, WD radius, and amplitude excess (`0/62` injections reaching observed for both `0.70` and `1.54 R_earth`) remain `E1`.
2. **Candidate B (`TIC 52869343`, `S / E1 / [PHYS]` / recurrence `A / E2 / [PHYS]`):**
   - Credits prior TESS searches by **Stahl** (`zenodo.24910217`, inconclusive QLP) and **Russell** (`AS-008`, `zenodo.25017597`, S6-7 upper limit; `AS-022`, `zenodo.25082060`, Gaia dark-companion selection), **Pieck** (`zenodo.25260040`, timeout), and **Mathur** (`zenodo.25338322`, `1.33 [1.25, 1.41] Msun` dark-companion prior).
   - At **zero-tuning raw Gaia DR4 ephemeris** (`P = 16.618989 d`, `T0 = 3679.696080 BTJD`), exact-CCD PRF v2.0 recovers **`12/12` positive cycles linear (`+948.3 +/- 143.9 ppm`, `SNR = +6.59`)** and **`11/12` positive quadratic (`+1015.7 +/- 143.5 ppm`, `SNR = +7.08`)**. Global refined ephemeris yields `12/12` linear (`+8.46`, LOO `+7.44`, symmetric `1275`-grid Rank `#1/63`) and `11/12` quadratic (`+9.37`, primary raw `z_emp = +3.96`), surviving strict quality/sky cuts (`8/8`, `+6.37`), neighbor-centered pixel injections (`19/20` at `6.34"`, `18/20` at `9.73"`), and simultaneous 2-source blended fits (`1005.4` vs `0.0 ppm`).
   - **Honest `E1` scope:** Nominal Gaia inclination `i = 93.88 +/- 2.06 deg` is non-transiting (`b = 2.49`). Propagating the exact ESA `14x14` Gaia DR4 covariance over full `[82, 102] deg` support gives global `P(|b| <= 1.35) = 0.9999` and bit-exact 2026-invariant `<= S87` `P(|b| <= 1.35) = 0.3997`. Because 2026 sectors (`S108-S110`) entered selection (`<= S87 -> 2026` PRF `4/5`, `+2.98`, Rank `#2/63`; empirical PSF `5/5`, `+3.64`) and Gaussian `M5` remains tied with `M1` under uniform fold-internal OOS CV, physical lens identification awaits our 2027 multi-band follow-up protocol (`11.0 h` per center / `13.63-13.69 h` all-3-center nominal baseline; full 95% predictive intervals and all `36` disk-verified geocentric UTC/BJD rows `<= 0.0805 ms`).
3. **Pillar 3 (Epoch-Corrected Gaia DR4 BH Search Audit, `B / E2 / [NULL]`):**
   - Corrects the Gaia DR4 `ref_epoch = 2017.5` (`BTJD 936.875`) origin before `CH5` sector selection (`14/15` measurable, `3/3` BH measurable). Discloses transparently that R2's looser `CH5` cut passed `Gaia 3367617134479939200` (`3.05 Msun`, extraction/continuum-dependent across 16 matched-window PSF/aperture configs, provisional) and `893284551107484032`, whereas uniform R3 cuts (`z >= 5, loo >= 3.5`) promote `0/13` BH candidates. Retains `TIC 340846891` (`1.02 Msun`) explicitly unadjudicated; fixes `Gaia BH4` (`6081751760764752640`) rejection diagnostics crediting Spergel (`zenodo.24831894`) and SkyDex `gaia-bh4-self-lensing-times`.
   - Deduplicated `60`-star, `582` unique `(TIC, sector)` matched-filter recovery benchmark (`720` signal + `180` null trials, `0` duplicate `k`, `0/111` null false promotions = `0.000` FPR) characterizes matched-filter sensitivity without claiming an astrophysical BH population exclusion. Minor audit disclosures: NASA TESS special Jan-2026 `3I/ATLAS` sector `S1751` was outside the `< 200` ordinary sector filter (non-overlapping A's pulses or flagged targets), and Q1 cache-file cadence counts in the auxiliary `preselection_303_ledger_v5.csv` reflect all cached providers rather than Q1's 24-sector priority subset (separate from A/B extractions and the deduplicated 900-trial benchmark).

## Reproducibility and Archives

- **GitHub Archive (`v1.0.0`):** https://github.com/Belzedar94/tess-gaia-dr4-double-self-lensing-candidates/releases/tag/v1.0.0
- **Zenodo Permanent DOI:** https://doi.org/10.5281/zenodo.25403884 (`https://zenodo.org/records/25403884`)
- **Offline Verification:** `PYTHONHASHSEED=0 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 SOURCE_DATE_EPOCH=0 python -B -W error::RuntimeWarning reproduce_all.py --check-manifest` reproduces all `17/17` generated products (`115/115` archive files byte-identically, zero warnings, zero network access).
