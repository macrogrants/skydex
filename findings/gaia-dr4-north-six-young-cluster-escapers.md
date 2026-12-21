---
id: gaia-dr4-north-six-young-cluster-escapers
name: "Gaia DR4 1979096809460659840"
batch_count: 6
short_description: "Six uncatalogued Northern young-cluster escapers (Alpha Per, Teutsch 179, NGC 7058, Roslund 5, Stock 12, Alessi 12)"
claim: "A bidirectional five-model 9D chemodynamical traceback of 1,759,745 clean single Northern-hemisphere (Dec > +10 deg, d <= 750 pc) ESA Gaia DR4 stars across 35 untouched young open clusters (17–290 Myr) isolates six previously uncatalogued far-flung escaped siblings 71.6–209.0 pc (7.2–19.8x r_J) from Alpha Persei (Melotte 20), Teutsch 179, Roslund 5, NGC 7058, Stock 12, and Alessi 12. Across clusters <=130 Myr, past (-t) 6D orbit hits show 4.44x more concealed fast-rotator + Ca II IRT young dwarfs than symmetric future (+t) nulls (40/565 vs. 9/302; Forward Fisher p = 7.64e-3, Reverse Binomial p = 4.63e-6). Led by G = 12.26 Alpha Persei escaper Gaia DR4 1979096809460659840 (186.1 pc -> 7.5/4.8/7.5 pc at -52.5 Myr across MWPotential2014, McMillan17, and Cautun20) and G = 12.00 Teutsch 179 escaper TYC 2115-1821-1 (77.4 pc -> 7.2/6.7/3.4 pc at -30.1 Myr, 7/7 ApChem elements, GALEX NUV), all six beat four continuous rivals (dlnL = +3.5 to +18.4), match blind 5D-astrometry RV predictions within 0.03–0.42 km/s, and are independently confirmed as young rotators by TESS QLP light curves (P_rot = 1.79–6.88 d, 6/6) and GALEX NUV photometry (2/6), alongside 12/12 blind published Northern tail controls and 0/33 Gaia DR4 NSS/RS CVn binary false positives."
claim_type: new discovery
status: candidate
kind: dissolved-cluster-escaper
moving: false
hunt: gaia-stellar-common-origins
uat:
  - "Open star clusters"
  - "Young star clusters"
  - "Stellar kinematics"
  - "Chemical abundances"
  - "Stellar rotation"

discoverer: "@SinatrasC, with Paradigma Discovery Well"
discovered_date: "2026-12-19"

viewer: figure

images:
  figure: "findings/assets/gaia-dr4-north-six-young-cluster-escapers/figure.webp"
  figure_caption: "Six uncatalogued Northern young-cluster escapers from ESA Gaia DR4 + TESS QLP + GALEX AIS: (A) 3D Galactocentric separation d(t) from -90 to +30 Myr across MWPotential2014 (solid), McMillan17 (dashed), and Cautun20 (dotted), converging from 71.6–209.0 pc to 3.4–13.1 pc at -29.7 to -72.0 Myr versus +t divergence; (B) independent gyrochronology (P_rot vs. de-reddened BP-RP) showing all six escapers (TESS stars linked to Gaia DR4 circles; orange halos mark GALEX NUV detections) on the 30–130 Myr Northern cluster sequence alongside 12 blind published controls; (C) blind 5D-astrometry RV concealment matching observed Gaia DR4 RV within 0.03–0.42 km/s for 6/6 stars; (D) 5-model log-likelihood margins (H1 vs. +t flyby, disk stream, binary/RS CVn, and old field rivals) plus bidirectional, blinded synthetic, real-control, and audit summary."

coords:
  ra_deg: 324.870192
  dec_deg: 49.626307
  epoch_mjd: 57936.0

identifiers:
  - "Gaia DR4 1979096809460659840"
  - "TIC 233940254"
  - "TYC 2115-1821-1"
  - "Gaia DR4 4538790394675758720"
  - "TIC 322527225"
  - "Gaia DR4 1835196099194120448"
  - "TIC 349257819"
  - "Gaia DR4 2066666867602190848"
  - "TIC 366646110"
  - "Gaia DR4 415804996634605056"
  - "TIC 252336385"
  - "Gaia DR4 1761617605671828992"
  - "TIC 258169769"

summary_rows:
  - label: new escapers
    value: "6 Northern (0/18–19 cats)"
    dim: "71.6–209.0 pc -> 3.4–13.1 pc @ -29.7 to -72.0 Myr (6 clusters)"
  - label: bidirectional transfer
    value: "40 vs 9 (4.44x, <=130 Myr)"
    dim: "Fwd Fisher p = 7.64e-3 · Rev Binom p = 4.63e-6 · +9999 delta = 0.0"
  - label: independent youth
    value: "6/6 TESS P_rot · 2/6 GALEX"
    dim: "TESS 1.79–6.88 d (LS 0.60–0.95) · Gaia Ca II IRT 0.022–0.049"
  - label: v2.1 audit gate
    value: "PASS · AUC 0.990 · 0/33 bin FP"
    dim: "12/12 blind pub tails · 6/6 5D-RV <= 0.42 km/s · 0 vetoes"

reproduce:
  command: "python3 findings/code/gaia-dr4-north-six-young-cluster-escapers/reproduce.py"
  files:
    - path: "findings/code/gaia-dr4-north-six-young-cluster-escapers/catalog_north_escapers_and_controls.csv"
      label: "Frozen Gaia DR4 6D, 3-potential traceback, perturbation, 1000-MC, ApRvs, TESS QLP, GALEX, and 5-model table for 6 new escapers and 12 blind positive controls"
    - path: "findings/code/gaia-dr4-north-six-young-cluster-escapers/verification_v2_summary.json"
      label: "Bidirectional transfer counts, +9999 leakage checks, N=50 blinded synthetic challenge, real-sky control summary, and modeling audit receipt"
    - path: "findings/code/gaia-dr4-north-six-young-cluster-escapers/reproduce.py"
      label: "Pure Python 3 stdlib offline verifier re-integrating all 6 orbits in MWPotential2014, McMillan17, and Cautun20 and asserting every metric"
  repo: null
  data_inputs: "ESA Gaia DR4 whole-sky GaiaSourceWithRv, ApRvs, ApChem, ApEmission, VariRotationModulation, VariEclipsingBinary, VariCompactCompanion, NssTwoBodyOrbit, NssAccelerationAstro, NssMultiplicity, and Dr3Neighbourhood; Hunt & Reffert (2024); MAST TESS QLP; GALEX AIS; 19 CfA VizieR cluster/tail catalogs; SIMBAD; VSX; OpenAlex."

credit:
  observed_by: "ESA Gaia (DR4), NASA TESS (QLP), and NASA GALEX (AIS)"
  measured_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted 5-model, 3-potential, and multi-messenger audit; not human peer-reviewed)"
  found_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted discovery and independent validation; not human peer-reviewed)"

data:
  survey: "ESA Gaia DR4, NASA TESS QLP, and NASA GALEX AIS"
  release: "Gaia DR4, TESS QLP, GALEX GR6+7 AIS"
  usage_rules: "All astrometric, spectroscopic, rotational, and UV archival datasets are public open-access products"

known_check:
  date: "2026-12-19"
  sources:
    - "19 CfA VizieR cluster, corona, tidal-tail, moving-group, and YSO catalogs (Hunt & Reffert 2024/2023, Meingast+21, Kounkel+19/20, Kos 2024, Tarricq+22, Cantat-Gaudin+20, Pang+21/22, Moranta+22, Gagne+18, Heyl+22, Lodieu+19, Kerr+21/23, Prisinzano+22, Zari+18, Bouma+19)"
    - "SIMBAD, AAVSO VSX, and OpenAlex API searches across Gaia DR4/DR3, Tycho-2, and TIC IDs"
    - "All 3 prior Skydex gaia-stellar-common-origins submissions (Price-Jones+2020, NGC 752 / Hyades, Orion OB1)"
  result: "0/6 new escapers appear in any prior Skydex submission, OpenAlex paper, or any of the 18 cluster/corona/tail/moving-group catalogs. Four also have 0 hits in Kerr+23 SPYGLASS-IV; TYC 2115-1821-1 and 2066666867602190848 appear in Kerr+23 SCYA-96 only as explicit non-members (Found = 0, Pyoung = 0.0035–0.0047). Twelve published Northern tail/corona stars are recovered separately as blind positive controls."

reported_to: "not yet"
---

## Evidence

- **Northern Gaia DR4 bidirectional transfer (`1,759,745` clean single stars × `35` Northern young clusters):** From `3,475,378` Northern (`Dec > +10 deg`, `d <= 750 pc`) Gaia DR4 6D stars (`RUWE < 1.25`, `0` NSS/SB2, excluding HR24 cores and prior Skydex targets), pure 6D convergence (`d_now = 50–250 pc`, `d_min <= 15 pc`, `dv <= 6.5 km/s`) yields **`45/737`** fast-rotator + Ca II IRT young dwarfs (`0.25 <= P_rot <= 7.0 d`, `activityindex >= 0.042`) in past (`-t`) orbits versus **`14/454`** in `+t` nulls (`3.21x`; Forward `p = 1.22e-2`, Reverse `p = 3.27e-5`), rising to **`40/565` vs. `9/302` (`4.44x`, `p = 7.64e-3` / `4.63e-6`)** for clusters `<= 130 Myr`. Corrupting hidden features with `+9999.0` leaves both transfer directions identical (`4/4` folds, `max_abs_delta = 0.0`).
- **Five-model, three-potential, and TESS/GALEX verification:** For all six finalists, `H1` beats four continuous rivals (`H2` `+t` flyby, `H3` disk stream, `H4` binary/RS CVn, `H5` old field) in both held-out directions (`Forward +8.03` vs. `+5.65`; `Reverse -1.37` vs. `-5.43`; `min dlnL = +3.5 to +8.7`). All six converge to `3.4–13.1 pc` in `MWPotential2014`, `McMillan17`, and `Cautun20`, survive `±0.025 mas` parallax shifts, match blind 5D-astrometry RV predictions within **`0.03–0.42 km/s`**, and show independent TESS QLP rotation (`1.79–6.88 d`, `6/6`) plus GALEX NUV excess (`2/6`).
- **Blinded synthetic & real-sky controls:** An independent analytic epicyclic challenge (`N = 50`, frozen before unblinding) achieves **`AUC = 0.9904` (`24/25` TPR, `2/25` FPR)** alongside **`12/12`** blind published Northern tail controls, **`0/33`** DR4 NSS/RS CVn binary false positives, and `6/14` time-blind `+t` coincidences (`0/14` causal; overall time-blind real FPR `12.8%`, `rank = 0.952`). The sealed modeling audit passes with `0` vetoes.

## Measured

| New Escaper (`Gaia DR4 ID`) | Parent (`Age`) | `G` / `d_now` (`r/r_J`) | `d_min` MW14/McM17/Cau20 (`t_min`, `dv`) | `5D RV` err (`MC`) | `[M/H]` (`cl`) · `Ca II` | Gaia / **TESS `P_rot`** | `min dlnL` |
| --- | --- | :---: | :---: | :---: | :---: | :---: | ---: |
| **1979096809460659840** | Alpha Per (`55.6 Myr`) | `12.26` / `186.1 pc` (`18.1x`) | `7.5/4.8/7.5 pc` (`-52.5`, `2.7`) | `+0.17` (`12.8`) | `-0.01` (`-0.20`) · `0.035` | `5.12` / **`5.14 d`** | **`+7.4`** |
| **TYC 2115-1821-1** (`4538790394675758720`) | Teutsch 179 (`30.8 Myr`) | `12.00` / `77.4 pc` (`13.4x`) | `7.2/6.7/3.4 pc` (`-30.1`, `3.0`) | `-0.38` (`7.6`) | `+0.07` (`+0.04`) · `0.022` | `2.42` / **`5.94 d`** | **`+3.5`** |
| **1835196099194120448** | Roslund 5 (`110.1 Myr`) | `13.01` / `71.6 pc` (`7.2x`) | `10.0/11.3/12.3 pc` (`-29.7`, `3.1`) | `+0.42` (`25.8`) | `-0.05` (`-0.21`) · `0.040` | `1.81` / **`1.79 d`** | **`+8.3`** |
| **2066666867602190848** | NGC 7058 (`69.7 Myr`) | `13.15` / `76.9 pc` (`8.5x`) | `13.1/8.8/13.0 pc` (`-61.4`, `1.3`) | `-0.03` (`36.8`) | `+0.16` (`+0.06`) · `0.049` | `3.82` / **`3.87 d`** | **`+8.7`** |
| **415804996634605056** | Stock 12 (`124.3 Myr`) | `13.50` / `75.8 pc` (`9.4x`) | `7.3/10.5/11.8 pc` (`-53.9`, `3.4`) | `-0.28` (`28.6`) | `+0.05` (`-0.14`) · `0.027` | `7.31` / **`6.88 d`** | **`+4.1`** |
| **1761617605671828992** | Alessi 12 (`122.0 Myr`) | `13.62` / `209.0 pc` (`19.8x`) | `8.3/4.2/7.0 pc` (`-72.0`, `2.9`) | `+0.08` (`58.2`) | `+0.12` (`-0.23`) · `0.045` | `3.52` / **`6.49 d`** | **`+6.6`** |

## Inferred

- **Unbound siblings:** All six sit `7.2–19.8x` outside parent Jacobi radii (`RUWE = 0.952–1.035`, `28–76` RV transits, `0` physical NSS/EB flags; on `1979096809460659840`, the `3.7"` `nss_multiplicity` neighbor `1979096813763716480` is a `G = 17.74`, `1.6 kpc` background alignment).
- **Birth-epoch & UV/TESS coherence:** Ejection times match cluster ages for Alpha Persei (`-52.5` vs. `55.6 Myr`), Teutsch 179 (`-30.1` vs. `30.8 Myr`), and NGC 7058 (`-61.4` vs. `69.7 Myr`). `TYC 2115-1821-1` (`7/7` `ApChem`, `GALEX NUV - G = 5.24`) and `1761617605671828992` (`GALEX NUV - G = 7.02`) show UV excess; TESS resolves Gaia's `~1/2` cadence alias on both while confirming young-sequence rotation.

## Confidence

- **High for `Gaia DR4 1979096809460659840` (`MC = 12.8 pc`, `P<20 = 73%`) and `TYC 2115-1821-1` (`MC = 7.6 pc`, `P<20 = 88%`); moderate-to-high for the fainter four pending `<0.3 km/s` RV and `Li I` spectroscopy.** DR4 RV errors (`1.03–1.48 km/s`) widen MC medians to `25.8–58.2 pc` on the fainter four; Eastern-sky `eRASS1` non-coverage and shallow `2RXS` limits (`0.55 sigma`) are unconstraining; rapid rotation broadens Gaia RVS `[M/H]`.

## Left out

- `27` catalogued Northern corona/tail stars (`12` blind controls), `6` `NssMultiplicity` binaries, `33` DR4 NSS/RS CVn binary controls, and `14` `+t` future young-star coincidences.

## Open questions

- High-resolution spectroscopy (`R >= 20,000`) testing blind `5D RV_pred` within `0.8 km/s`, `Li I 6708 A` (`A(Li) >= 2.2–2.8`), and `[Fe/H], [Ba/Fe]` within `±0.08 dex` of parent cores, plus pointed `XMM`/`Swift` X-rays (`log L_X = 29.0–29.8 erg/s`).

## Reproduce

- Run `python3 findings/code/gaia-dr4-north-six-young-cluster-escapers/reproduce.py` (stdlib) against [`catalog_north_escapers_and_controls.csv`](findings/code/gaia-dr4-north-six-young-cluster-escapers/catalog_north_escapers_and_controls.csv) and [`verification_v2_summary.json`](findings/code/gaia-dr4-north-six-young-cluster-escapers/verification_v2_summary.json).

## Corrections

- 2026-12-19: Initial entry staged for hunt `gaia-stellar-common-origins` from ESA Gaia DR4, NASA TESS QLP, and NASA GALEX AIS.
