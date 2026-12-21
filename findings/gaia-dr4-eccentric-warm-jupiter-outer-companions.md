---
id: gaia-dr4-eccentric-warm-jupiter-outer-companions
name: "TOI-677 c + HD 45652"
claim_type: new discovery
batch_count: 2
kind: exoplanet
hunt: hot-jupiter-outer-giant-companions
status: candidate
short_description: "Eccentric warm Jupiter outer-giant excess (7.0x/4.5x), TOI-677 c 3D orbit (11.3 M_J), and HD 45652 accelerator"
claim: "A 1,087-host ESA Gaia DR4 astrometric census of confirmed warm (10 < P <= 150 d) and hot (P <= 10 d) Jupiter hosts reveals a 1:1 (log d, G, BP-RP)-matched outer-giant companion excess around transiting eccentric warm Jupiters (e >= 0.2) over both circular warm Jupiters (7/44 vs 1/44, 7.0x, Fisher p = 0.029) and classical hot Jupiters (9/54 vs 2/54, 4.5x, p = 0.026; all-method 20/89 vs 9/89, p = 0.021), while circular warm Jupiters show zero excess over hot Jupiters (6/99 vs 8/99). Five-model, bidirectionally transferred (FoV1 <-> FoV2 and Even <-> Odd) raw 66-month Gaia DR4 1D-AL epoch modeling (0/14 real-sky negative FP; 10/17 real positives; N=40 blinded synthetic ROC-AUC = 0.9975, TPR = 90.0%, FPR = 0.0%; sentinel = 0.0) delivers two zero-overlap discoveries around eccentric warm Jupiters: the 3D Keplerian orbit of TOI-677 c (P = 1,582 +33/-29 d, e = 0.65 +0.09/-0.11, M_c = 11.34 +0.72/-0.69 M_J, i = 95.2 +2.8/-3.6 deg, coplanar to |i_c - i_b| = 7.6 deg with aligned TOI-677 b and blindly predicting its concealed 2019 RV drift of 1.58 +/- 0.19 m/s/d), plus planetary-regime FoV-verified accelerator HD 45652 (e_b = 0.607, 10.2 sigma, M_min(5 AU) = 2.5 M_J, 26.25-yr HG4 PMa = 13.2 m/s)."
discovered_date: "2026-12-19"
discoverer: "@SinatrasC, with Paradigma Discovery Well"
moving: false
coords:
  ra_deg: 144.119338
  dec_deg: -50.463070
identifiers:
  - "TOI-677"
  - "TOI-677 c"
  - "Gaia DR4 5313031504751276032"
  - "HD 45652"
  - "HIP 30905"
  - "Gaia DR4 3327980255695313792"
uat:
  - "Astrometry"
  - "Exoplanets"
  - "Extrasolar gaseous giant planets"
  - "Exoplanet dynamics"
reported_to: "not yet"
viewer: figure
images:
  figure: "findings/assets/gaia-dr4-eccentric-warm-jupiter-outer-companions/figure.webp"
  figure_caption: "A: 1:1 (log d, G, BP-RP)-matched Gaia DR4 outer-companion rates comparing eccentric warm Jupiters (e >= 0.2) against circular warm Jupiters and hot Jupiters. B: Top, TOI-677 c raw 100-transit Gaia DR4 1D-AL orbital signal split by FoV1 (blue) and FoV2 (red) with concealed 1.5-yr tail (dlnL = +274.7); bottom, 2026.5-2028.5 RV forecast separating primary (1582 d) and secondary (2667 d) branches by ~660 m/s at 2028.0. C: Companion mass loci for HD 45652 and TOI-677 c. D: Five-model rival margin vs worst-direction FoV1<->FoV2 transfer separating both zero-overlap discoveries and 10/17 real positives from 0/14 real negatives (two additional eccentric-WJ hosts already published by @Belzedar94 are plotted as cited confirmations and isolated to a separate follow-up)."
summary_rows:
  - label: "Matched WJ_Ecc Excess"
    value: "7.0x vs Circ WJ (p=0.029) & 4.5x vs HJ (p=0.026)"
    dim: "1:1 (log d, G, BP-RP)-matched 1,087-host Gaia DR4 census; circular WJs show zero excess (6/99 vs 8/99)"
  - label: "TOI-677 c (3D Orbit)"
    value: "P = 1582 +33/-29 d, e = 0.65, M = 11.34 M_J, i = 95.2°"
    dim: "Coplanar |i_c - i_b| = 7.6° with TOI-677 b; blindly predicts 2019 RV drift (0.6 sigma); 1.5-yr conceal +274.7"
  - label: "HD 45652 (HIP 30905)"
    value: "10.2σ accel (M_min = 0.9/2.5 M_J at 3/5 AU; r < 11.4 AU)"
    dim: "e_b = 0.607 at 34.9 pc; 26.25-yr HG4 PMa = 13.2 m/s (2.79σ); 43 RVS flat (+4.9 +/- 23.1 m/s/yr)"
  - label: "Controls & Blinded ROC"
    value: "10/17 pos, 0/14 real neg FP, N=40 blind AUC = 0.9975"
    dim: "Zero Skydex overlap; corrupt-hidden-data leakage sentinel = 0.0"
credit:
  observed_by: "ESA Gaia (DR4 TAP, EPOCH_ASTROMETRY & EPOCH_PARAMETERS_RVS_SINGLE); NASA Exoplanet Archive; Hipparcos-2"
  measured_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)"
  found_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)"
data:
  survey: "ESA Gaia DR4; NASA Exoplanet Archive; Hipparcos-2"
  release: "Gaia DR4 (Dec 2026); NASA Exoplanet Archive ps & pscomppars (Dec 2026); Hipparcos-2"
  usage_rules: "Public archival data only; no proprietary observations used"
known_check:
  date: "2026-12-19"
  sources:
    - "All live Skydex exoplanet submissions as of 2026-12-19 including gaia-dr4-toi2158d-toi5027c-toi3362c-3d-orbits (@Belzedar94)"
    - "ESA Gaia DR4 gaia_source, nss_acceleration_astro, nss_two_body_orbit(_supp), nss_masses, nss_resolved_pair, all_source_rvs, spurious_signal, ap_xp"
    - "VizieR WDS, SIMBAD, NASA Exoplanet Archive ps, and arXiv literature (Jordan+2020, Dong+2021, Sedaghati+2023, Espinoza-Retamal+2023/2025, Tala Pinto+2024)"
  result: "Zero overlap (0/2 hosts) with all live Skydex submissions. TOI-677 had only an unsolved linear RV drift (1.58 +/- 0.19 m/s/d, Jordan+2020) and Gaia DR4 OrbitalPoorlyConstrained (sig=4.39) with no published 3D orbit; HD 45652 (e=0.607) has zero previously detected outer companions. Two additional eccentric warm-Jupiter accelerators from the same sweep (TOI-3362 and TOI-5027, published 2026-12-19 by @Belzedar94) were isolated out of this discovery batch into a dedicated Skydex follow-up."
reproduce:
  command: "python3 -I findings/code/gaia-dr4-eccentric-warm-jupiter-outer-companions/reproduce.py"
  files:
    - path: "findings/code/gaia-dr4-eccentric-warm-jupiter-outer-companions/reproduce.py"
      label: "Pure-stdlib offline verifier recomputing matched Fisher tests, 1D-AL GLS fits, FoV1<->FoV2 transfer, 1.5-yr concealment, sentinel, and blind SHA-256"
    - path: "findings/code/gaia-dr4-eccentric-warm-jupiter-outer-companions/catalog.csv"
      label: "Full 5-model astrometry, holdout, stress, RVS, and mass-locus catalog for both zero-overlap discoveries, 31 real controls, and 1 vetoed binary"
    - path: "findings/code/gaia-dr4-eccentric-warm-jupiter-outer-companions/transits_flagship.csv"
      label: "Frozen 170-transit Gaia DR4 1D-AL epoch astrometry for TOI-677 and HD 45652"
    - path: "findings/code/gaia-dr4-eccentric-warm-jupiter-outer-companions/summary_tables.json"
      label: "Matched population statistics, TOI-677 c bootstrap posterior and 2026-2028 RV forecasts, HD 45652 HG4 PMa, and N=40 blind summary"
    - path: "findings/code/gaia-dr4-eccentric-warm-jupiter-outer-companions/blind_scores_frozen.json"
      label: "SHA-256-frozen blinded scores for the N=40 independent-generator synthetic challenge"
  data_inputs: "ESA Gaia DR4 TAP & DataLink (EPOCH_ASTROMETRY, EPOCH_PARAMETERS_RVS_SINGLE); NASA Exoplanet Archive; Hipparcos-2"
---

## Evidence

- **Matched eccentric warm-Jupiter excess:** Cross-matching `1,087/1,097` confirmed warm (`10 < P <= 150 d`) and hot (`P <= 10 d`) Jupiter hosts against 14 Gaia DR4 tables reveals a strong outer-companion excess (`nss_acceleration_astro` or outer `P > 300 d` orbit, `sy_snum = 1`) around eccentric warm Jupiters (`e >= 0.20`). In 1:1 `(log d, G, BP-RP)`-matched transiting samples, eccentric warm Jupiters show a **7.0x** excess over circular warm Jupiters (`e < 0.10`: `7/44` vs. `1/44`, Fisher `p = 0.029`) and a **4.5x** excess over hot Jupiters (`9/54` vs. `2/54`, `p = 0.026`; all-method `20/89` vs. `9/89`, `p = 0.021`), while circular warm Jupiters show no excess over hot Jupiters (`6/99` vs. `8/99`, `p = 0.80`).
- **Five-model raw 1D-AL inference (zero overlap):** Strictly excluding all live Skydex exoplanet findings (including `TOI-3362` and `TOI-5027`, published `2026-12-19` by `@Belzedar94` and isolated into a separate follow-up), we fit five continuous models (`H0` 5p; `H1` 3D Keplerian `0.5-12 yr`; `H2` 7p/9p accel/jerk; `H3` `2psi + 3psi` scan harmonics + `delta_FoV`; `H4` Student-t/outlier jitter) to raw 66-month Gaia DR4 `EPOCH_ASTROMETRY`.
- **Holdouts, sentinel, concealment, and RVS:** Both zero-overlap discoveries pass bidirectional `FoV1 <-> FoV2` (`cos_FoV = 0.985-0.990`) and `Even <-> Odd` transfers over `H0` and `H3`, survive simultaneous `H_dyn + H3` (`d2lnL = +54.9` to `+164.8`), `2018-12-03` refocus steps (`+35.4` to `+112.0`), `1.5x` error inflation, and leave-one-transit-out jackknives, yield `0.0` parameter shift under `+10^4` mas `FoV2` corruption, predict their concealed final `1.5 yr` (`dlnL = +117.0` and `+274.7`), and have `0` SB2 Gaia RVS epochs and `0` `< 5"` neighbors.

## Measured

| Host (`Gaia DR4`) | Inner WJ (`P_b`, `e_b`, `d`) | Model | `dBIC (H0/H3/H4)` | `FoV1<->2` (`cos`) | Conceal `1.5 yr` | Mass / `M_min(3/5 AU)` | Raw RVS Drift |
|---|---|---|---:|---:|---:|---|---|
| **TOI-677** (`5313031504751276032`) | `11.24 d`, `0.46`, `142.7 pc` | `H1` 3D Orbit | `+140.3/+151.9/+145.0` | `+43.2/+29.5` (`0.985`) | `+274.7` | `11.34 +0.72/-0.69 M_J` (`2.82 AU`) | `+144 +/- 72 m/s/yr` (`30` ep) |
| **HD 45652** (`3327980255695313792`) | `44.07 d`, `0.607`, `34.9 pc` | `H2` 7p (`10.2s`) | `+56.4/+59.7/+60.7` | `+6.1/+20.5` (`0.990`) | `+117.0` | `0.9 / 2.5 M_J` (`r_<13 = 11.4 AU`) | `+4.9 +/- 23.1 m/s/yr` (`43` ep) |

- **TOI-677 c 3D orbit (bootstrap 16-84%):** `P = 1582 +33/-29 d` (`4.33 yr`), `e = 0.65 +0.09/-0.11`, `a_0 = 0.181 mas`, `i = 95.2 +2.8/-3.6 deg`, `Omega = 43.6 deg`, `a = 2.82 AU`, `M_c = 11.34 +0.72/-0.69 M_J`, beating `7p` (`dBIC = +40.5`) and `9p` (`+37.0`). Evaluated blindly at `2019.3`, this orbit predicts `|dv/dt| = 2.49 +2.16/-1.58 m/s/d`, matching the concealed `1.58 +/- 0.19 m/s/d` RV drift (Jordan et al. 2020) within `0.6 sigma`.
- **HD 45652 (HIP 30905) HG4 PMa:** Hipparcos-2 to Gaia DR4 (`26.25 yr`) yields `dv_tan = 13.2 m/s` (`2.79 sigma`), which alongside flat RVS (`+4.9 +/- 23.1 m/s/yr`) confines the companion to the giant-planet regime.

## Inferred

Both discoveries orbit eccentric warm Jupiters (`e_b = 0.46, 0.607`), reinforcing high-eccentricity migration. Solving `TOI-677 c` as an `11.3 M_J`, `e_c = 0.65`, edge-on (`i_c = 95.2 deg`) companion within `|i_c - i_b| = 7.6 deg` of aligned (`lambda ~ 0 deg`) `TOI-677 b` directly matches coplanar high-eccentricity migration (Petrovich 2015).

## Confidence

- **Blinded synthetic benchmark (`N = 40`, frozen before unblinding):** `TPR = 18/20 (90.0%)`, `FPR = 0/20 (0.0%)` across scan-angle blends (`0/7`), FoV/refocus jumps (`0/5`), Student-t jitter (`0/4`), and 2-transit glitches (`0/4`); `ROC-AUC = 0.9975`; `max_sentinel_diff = 0.0`.
- **Real-sky controls & gap:** Recovers `10/17 (58.8%)` known outer-giant/BD controls with `0/14 (0.0%)` false positives (`8` quiet WJs + `6` high-IPD/scan-angle blends); lower real-sky TPR reflects known RV planets below Gaia DR4's `~2 M_J` floor.

## Left out

- **Isolated to dedicated Skydex follow-up on `gaia-dr4-toi2158d-toi5027c-toi3362c-3d-orbits` (`@Belzedar94`):** Two additional passing eccentric warm-Jupiter accelerators from this sweep (`TOI-3362` and `TOI-5027`, published `2026-12-19` by `@Belzedar94`) were removed from this batch and packaged as an independent supportive follow-up.
- **TOI-5232 (`HJ`):** Passed curvature (`dBIC_H0 = +35.5`) but vetoed as a `1.42"` comoving binary (`nss_resolved_pair`, `Delta G = 4.58`).
- **RV-only warm Jupiters (`N = 20` pairs):** Equal `4/20` vs. `4/20` rates reflect historical RV multi-planet selection bias; the eccentric excess sits in the untargeted transiting sample.

## Open questions

- **TOI-677 c 2027-2028 RV test:** A secondary branch (`P = 2,667 d`, `M_c = 15.4 M_J`) sits at `dlnL = -2.23`. Relative to `2026.5`, the primary orbit surges to `+88 m/s` (`2027.5`) and `+425 m/s` (`2028.0`) vs. `-151` and `-235 m/s` for the secondary (`~660 m/s` split), decisive with 2-3 HARPS/FEROS/ESPRESSO RVs.
- **HD 45652 follow-up:** Multi-year RVs and AO imaging of `HD 45652` will break the `M_c-a` degeneracy.

## Reproduce

```bash
python3 -I findings/code/gaia-dr4-eccentric-warm-jupiter-outer-companions/reproduce.py
```

## Corrections

None yet (initial 2026-12-19 submission).
