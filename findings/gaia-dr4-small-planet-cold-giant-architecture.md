---
id: gaia-dr4-small-planet-cold-giant-architecture
name: "L 168-9 + 5"
claim_type: new discovery
batch_count: 6
kind: exoplanet
hunt: gaia-dr4-known-exoplanet-astrometry
status: candidate
short_description: "Bipolar Gaia DR4 SE-CJ census (0% binaries, 3.6x giants) and 6 zero-overlap cold-giant accelerators led by L 168-9"
claim: "A zero-bias Gaia DR4 astrometric census of 622 nearby (d <= 250 pc) transiting super-Earth and sub-Neptune (SE) hosts matched 20:1 against 12,440 field stars from the same 120 HEALPix regions (resolving Gaia DR4's 82.9% GaiaSource parallax-nulling trap for NSS accelerators via COALESCE across NSS tables) uncovers a sharp bipolar architecture law: solved close stellar binaries (M_2 >= 80 M_J, P > 150 d) are completely suppressed around transiting SE hosts (0/622 vs 476/12,440, 0.00% vs 3.83%, Fisher p = 8.6e-11), whereas solved planetary cold-giant orbits (M_2 < 13 M_J) show a 3.57x excess (5/622 vs 28/12,440, 0.80% vs 0.225%, p = 0.019; 3.12x at fixed [M/H], p = 0.036) and outer companions are strongly metallicity-gated within single-star SE hosts ([Fe/H] >= 0: 13/214 = 6.07% vs [Fe/H] < 0: 4/257 = 1.56%, 3.90x, p = 0.012; 1:1 matched 11.0x, p = 0.0056). Five-model continuous raw 66-month Gaia DR4 1D-AL epoch modeling (0/24 real-sky negative FP; 11/15 real positive controls; N=44 SHA-256-frozen blinded synthetic ROC-AUC = 1.000, TPR = 95.5%, FPR = 0.0%; leakage sentinel = 0.0) delivers six zero-overlap outer cold-giant/substellar companion candidates around confirmed SE hosts (L 168-9, K2-58, Kepler-1698, TIC 153919886, Kepler-1361, Kepler-140) passing bidirectional FoV1 <-> FoV2 and Even <-> Odd transfer, 8/8 perturbation sweeps, single-star CMD placement (|Delta M_G| <= 0.21 mag), zero < 5 arcsec neighbors, and 0/259 SB2 Gaia DR4 RVS epochs, plus independent raw-epoch confirmation of TOI-929 c."
discovered_date: "2026-12-19"
discoverer: "@SinatrasC, with Paradigma Discovery Well"
moving: false
coords:
  ra_deg: 350.028236
  dec_deg: -60.065800
identifiers:
  - "L 168-9"
  - "Gaia DR4 6491962300492857472"
  - "K2-58"
  - "Gaia DR4 2599975224481836672"
  - "Kepler-1698"
  - "Gaia DR4 2052368955838887808"
  - "TIC 153919886"
  - "Gaia DR4 1061028965618200704"
  - "Kepler-1361"
  - "Gaia DR4 2107563271311787136"
  - "Kepler-140"
  - "Gaia DR4 2130443730330509312"
uat:
  - "Astrometry"
  - "Exoplanets"
  - "Extrasolar gaseous giant planets"
  - "Exoplanet dynamics"
reported_to: "not yet"
viewer: figure
images:
  figure: "findings/assets/gaia-dr4-small-planet-cold-giant-architecture/figure.webp"
  figure_caption: "A: Zero-bias 20:1 matched Gaia DR4 census (622 transiting SE hosts vs 12,440 field stars) showing complete close-binary suppression (0.00% vs 3.83%, p = 8.6e-11), a 3.57x solved cold-giant excess (p = 0.019; 3.12x at fixed [M/H]), and a 3.90x metallicity gate ([Fe/H] >= 0 vs < 0, p = 0.012). B: Raw 66-month Gaia DR4 1D-AL curvature split by FoV1 (blue) and FoV2 (red) for flagship accelerators L 168-9 (25.2 pc; 1.25-yr concealed tail dlnL = +55.3) and K2-58 (183.6 pc, 3-planet SE host). C: Newtonian companion minimum-mass loci M_min(r) for all 6 zero-overlap SE-CJ discoveries plus benchmark TOI-929 c. D: Five-model rival margin vs worst-direction FoV1 <-> FoV2 transfer separating all 6 discoveries and 11/15 real positive controls from 0/24 real negatives."
summary_rows:
  - label: "Bipolar SE-CJ Law"
    value: "0/622 stellar binaries (p=8.6e-11) vs 3.57x cold giants (p=0.019)"
    dim: "20:1 matched 622 SE hosts vs 12,440 field stars; 3.12x cold-giant excess at fixed [M/H] (p=0.036)"
  - label: "Metallicity Gate"
    value: "6.07% ([Fe/H]>=0) vs 1.56% (<0) — 3.90x (p=0.012)"
    dim: "11.0x in 1:1 matched single-star SE hosts (p=0.0056); resolves 82.9% GaiaSource parallax-nulling trap"
  - label: "Lead: L 168-9 (25.2 pc)"
    value: "M_min = 0.46–1.29 M_J (3–5 AU); dBIC = +65.2; cos_FoV = +0.998"
    dim: "Nearby JWST super-Earth host; 1.25-yr concealed tail dlnL = +55.3; 0/43 SB2 RVS epochs"
  - label: "5 Additional Accelerators"
    value: "K2-58, Kepler-1698, TIC 153919886, Kepler-1361, Kepler-140"
    dim: "All pass bidirectional FoV1<->FoV2, Even<->Odd, 8/8 sweeps, 0% Skydex overlap; Furlan+17 AO Nc=0 on 3 Kepler hosts"
  - label: "Controls & Blinded ROC"
    value: "11/15 pos, 0/24 real neg FP, N=44 blind AUC = 1.000"
    dim: "Corrupt-hidden-data sentinel = 0.0; sealed modeling_experiment.json PASS (0 vetoes)"
credit:
  observed_by: "ESA Gaia (DR4 TAP, NSS tables, EPOCH_ASTROMETRY & EPOCH_PARAMETERS_RVS_SINGLE); NASA Exoplanet Archive; VizieR (Furlan+2017 AO, WDS, 2MASS, AllWISE)"
  measured_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)"
  found_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)"
data:
  survey: "ESA Gaia DR4; NASA Exoplanet Archive"
  release: "Gaia DR4 (Dec 2026); NASA Exoplanet Archive pscomppars & TOI (Dec 2026)"
  usage_rules: "Public archival data only; no proprietary observations used"
known_check:
  date: "2026-12-19"
  sources:
    - "All live Skydex exoplanet submissions as of 2026-12-19 including gaia-dr4-toi2530b-hd103774c-toi2518-3d-astrometry (@Belzedar94)"
    - "Masuda (2026) Gaia DR4 SE-CJ orbital study, arXiv, and NASA Exoplanet Archive pscomppars"
    - "ESA Gaia DR4 nss_two_body_orbit(_supp), nss_acceleration_astro(_supp), nss_masses(_supp), nss_resolved_pair, gaia_exoplanet_candidates, spurious_signal"
    - "VizieR WDS, El-Badry+2021, Gaia DR3 NSS, Brandt HGCA, Furlan+2017 Kepler AO, and Ziegler+2020/2021 SOAR speckle catalogs"
  result: "Zero overlap (0/6 hosts) with all live Skydex submissions, Gaia DR4 NssTwoBodyOrbit, GaiaExoplanetCandidates astrometric orbits, and Masuda (2026). TOI-929 c (Masuda 2026) serves strictly as an independent raw-epoch benchmark, and TOI-2518 (published 2026-12-19 by @Belzedar94) was isolated out of this batch into a dedicated Skydex follow-up. Furlan+2017 high-resolution AO imaging directly confirms zero close companions (Nc = 0) on Kepler-1698 (6 obs), Kepler-1361 (1 obs), and Kepler-140 (7 obs)."
reproduce:
  command: "python3 -I findings/code/gaia-dr4-small-planet-cold-giant-architecture/reproduce.py"
  files:
    - path: "findings/code/gaia-dr4-small-planet-cold-giant-architecture/reproduce.py"
      label: "Pure-stdlib offline verifier recomputing bipolar SE-CJ Fisher tests, 1D-AL fits, FoV1<->FoV2 transfer, concealment, sentinel, and SHA-256 digests"
    - path: "findings/code/gaia-dr4-small-planet-cold-giant-architecture/catalog.csv"
      label: "Full 5-model astrometry, holdout, stress, CMD, RVS, and mass-locus ledger for 6 zero-overlap discoveries, TOI-929 benchmark, and 39 real controls"
    - path: "findings/code/gaia-dr4-small-planet-cold-giant-architecture/transits_flagship.csv"
      label: "Frozen 600-transit Gaia DR4 1D-AL epoch astrometry for all 6 zero-overlap SE-CJ discoveries and TOI-929"
    - path: "findings/code/gaia-dr4-small-planet-cold-giant-architecture/summary_tables.json"
      label: "20:1 and 10:1 [M/H]-matched population census tables, parallax-nulling audit, real-control calibration, and N=44 blind truth"
    - path: "findings/code/gaia-dr4-small-planet-cold-giant-architecture/blind_scores_frozen.json"
      label: "SHA-256-frozen blinded predictions for the N=44 independent-generator synthetic challenge"
    - path: "findings/code/gaia-dr4-small-planet-cold-giant-architecture/modeling_experiment.json"
      label: "SHA-256-sealed modeling experiment bundle passing audit with zero vetoes"
  data_inputs: "ESA Gaia DR4 TAP & DataLink (EPOCH_ASTROMETRY, EPOCH_PARAMETERS_RVS_SINGLE); NASA Exoplanet Archive pscomppars"
---

## Evidence

- **Zero-bias Gaia DR4 bipolar SE-CJ census:** Cross-matching all `6,488` confirmed planets (`4,527/4,536` Gaia DR4 matches) exposes a key catalog trap: **82.9% (`199/240`) of `nss_acceleration_astro`** and **89.5% of `OrbitalPoorlyConstrained`** hosts carry `parallax = NaN` in `gaia_source` because Gaia DR4 moves their parallax to NSS tables. Using `COALESCE(gaia_source.parallax, nss_acc.parallax, nss_orb.parallax)` across `264,867` clean field stars in the same `120` HEALPix regions (`d <= 250 pc`, `6.5 <= G <= 14.5`, `!nss_resolved_pair`), our `20:1` `(G, BP-RP, log plx, |b|)`-matched census (`622` transiting `R_p <= 4 R_earth` hosts vs. `12,440` field stars) separates two opposite effects hidden inside raw NSS totals (`4.34%` vs. `12.86%`): **complete close-binary suppression** (`m_2 >= 80 M_J`: `0/622` vs. `476/12,440`, `p = 8.6e-11`; high-mass accelerations `M_min(5 AU) >= 13 M_J`: `1/622` vs. `315/12,440`, `0.06x`, `p = 5.7e-6`) alongside a **`3.57x` excess of solved cold-giant orbits** (`m_2 < 13 M_J`: `5/622 = 0.80%` vs. `28/12,440 = 0.225%`, `p = 0.019`; **`3.12x`** at fixed Gaia RVS `[M/H]`, `p = 0.036`). Within single-star SE hosts, outer companions are strongly metallicity-gated (`[Fe/H] >= 0`: `13/214 = 6.07%` vs. `< 0`: `4/257 = 1.56%`, **`3.90x`, `p = 0.012`**; `1:1`-matched **`11.0x`, `p = 0.0056`**).
- **Five-model raw 1D-AL inference:** Strictly excluding all live Skydex exoplanet hosts (including `TOI-2518`, isolated into a dedicated follow-up on `@Belzedar94`'s `gaia-dr4-toi2530b-hd103774c-toi2518-3d-astrometry`) and `TOI-929` (Masuda 2026), we fit five continuous models (`H0` 5p; `H1` 7p/9p accel/jerk and 12p Keplerian; `H2` empirical CMD/RVS luminous-binary test; `H3` `2psi + 3psi` scan harmonics + `delta_FoV`; `H4` Student-t jitter) directly to raw 66-month ESA Gaia DR4 `EPOCH_ASTROMETRY`.
- **Holdouts, stress, and RVS:** All **6 zero-overlap discoveries** pass bidirectional `FoV1 <-> FoV2` (`cos_FoV = +0.842` to `+0.998`) and `Even <-> Odd` transfer over `H0` and `H3`, survive `8/8` perturbation sweeps (`3s`/`5s` clip, `1.2x` error inflation, `+/-20 uas` ZP, `+/-10%` host mass, leave-worst-visibility-period-out, and simultaneous `2psi+3psi+4psi+delta_FoV`), yield `0.0` leakage sentinel shift under `+10^4` mas `FoV2` corruption, lie on the single-star main sequence (`|Delta M_G| <= 0.21 mag`), have `0` `< 5"` neighbors, and show `0/259` SB2 Gaia DR4 RVS epochs (`chi2_red = 0.59-1.68`).

## Measured

| Host (`Gaia DR4`) | Inner SE (`d`, `G`) | Model | `dBIC (H0/H3/H4)` | `FoV1<->2` (`cos`) | `g_7p` | `M_min(3/5 AU)` | `r_<13` / `dM_G` |
|---|---|---|---:|---:|---:|---:|---|
| **L 168-9** (`6491962300492857472`) | `1.40 d`, `1.63 Re` (`25.2 pc`, `10.27`) | `H1_7p` | `+65.2/+80.4/+69.8` | `+16.0/+11.9` (`0.998`) | `0.075` | `0.46/1.29 Mj` | `15.9 AU`/`-0.21` |
| **K2-58** (`2599975224481836672`) | `3-pl` `2.5-22.9 d` (`183.6 pc`, `12.15`) | `H1_9p` | `+76.9/+78.0/+70.6` | `+11.2/+23.8` (`0.998`) | `0.064` | `2.73/7.59 Mj` | `6.5 AU`/`-0.16` |
| **Kepler-1698** (`2052368955838887808`) | `1.21 d`, `1.07 Re` (`222.4 pc`, `12.88`) | `H1_9p` | `+81.3/+102.7/+70.1` | `+55.5/+16.8` (`0.914`) | `0.052` | `2.79/7.76 Mj` | `6.5 AU`/`+0.03` |
| **TIC 153919886** (`1061028965618200704`) | `2.11 d`, `2.71 Re` (`132.7 pc`, `13.76`) | `H1_9p` | `+43.6/+50.2/+43.6` | `+12.1/+2.5` (`0.842`) | `0.052` | `1.70/4.72 Mj` | `8.3 AU`/`-0.10` |
| **Kepler-1361** (`2107563271311787136`) | `3.58 d`, `0.86 Re` (`391.8 pc`, `13.92`) | `H1_7p` | `+54.0/+74.8/+58.5` | `+15.9/+12.4` (`0.995`) | `0.073` | `6.85/19.0 Mj` | `4.1 AU`/`-0.07` |
| **Kepler-140** (`2130443730330509312`) | `2-pl` `3.25, 91.4 d` (`586.2 pc`, `12.95`) | `H1_9p` | `+23.7/+41.5/+28.0` | `+13.5/+6.9` (`0.991`) | `0.022` | `3.13/8.68 Mj` | `6.1 AU`/`+0.01` |

Two-window concealment (`0.75`/`1.25 yr`) holds with zero collapse on **L 168-9** (`dlnL = +14.6/+55.3`, `pred/obs = 0.89/1.00`) and **Kepler-1361** (`+38.4/+88.8`). On benchmark **TOI-929 c** (Masuda 2026), raw 1D-AL recovers `P = 4.45 [4.15, 6.96] yr`, `M_c = 2.52 [2.00, 3.14] M_J`, `i = 83.9 [71.7, 88.6] deg` (`min dBIC = +54.7`, `8/8` sweeps).

## Inferred

Gaia DR4 resolves the `SE-CJ` debate by separating close stellar binaries (`0%` vs. `3.83%`, strongly suppressing small planets) from planetary cold giants (`3.57x` excess; `3.12x` at fixed `[M/H]`), which coexist with compact multis (`K2-58`, `Kepler-140`) and concentrate in metal-rich hosts (`3.90x-11.0x`), matching Bryan & Lee (2024). **L 168-9** (`25.2 pc`, JWST target) is our closest planetary-regime accelerator (`0.46-1.29 M_J` at `3-5 AU`, `0.45 km/s` RVS scatter).

## Confidence

- **Blinded synthetic (`N = 44`, frozen before unblinding):** `TPR = 21/22 (95.5%)`, `FPR = 0/22 (0.0%)`, `ROC-AUC = 1.0000`, `sentinel = 0.0`.
- **Real controls & sim-real gap:** `11/15 (73.3%)` real positives vs. `0/24 (0.0%)` real negatives (`0/16` quiet SE + `0/8` high-IPD blends); the `+22.1%` TPR gap reflects short-period/low-SNR orbits (`GJ 876`, `TOI-1736`). Sealed `modeling_experiment.json` passes audit with `0` vetoes.

## Left out

- **Isolated to dedicated Skydex follow-up:** `TOI-2518` (published `2026-12-19` by `@Belzedar94` in `gaia-dr4-toi2530b-hd103774c-toi2518-3d-astrometry`) passed our pipeline independently and was moved out of this discovery batch into a separate supportive follow-up on that entry.
- `TOI-929` (Masuda 2026) serves solely as a benchmark. `HD 213519`, `TOI-4499`, and `TOI-1238` were excluded for `< 5"` neighbors; `TOI-5489`, `TOI-7550`, `TIC 38828280`, and `Kepler-1992` failed bidirectional `FoV1 <-> FoV2` transfer.

## Open questions

Astrometric accelerations retain `M_2 propto r^2` degeneracy, leaving wide faint M-dwarf or white-dwarf companions beyond `15-30 AU` open where AO imaging is absent. High-contrast AO (`VLT/SPHERE`, `Keck/NIRC2`), HARPS/ESPRESSO RV monitoring (`L 168-9`), and Gaia DR5 will close these orbits.

## Reproduce

```bash
python3 -I findings/code/gaia-dr4-small-planet-cold-giant-architecture/reproduce.py
```

## Corrections

None yet (initial 2026-12-19 local-staged submission).
