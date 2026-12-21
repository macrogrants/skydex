---
id: gaia-dr4-galah-dr4-three-young-cluster-escapers
name: "TYC 9218-1195-1 + 2"
batch_count: 3
short_description: "Three zero-overlap young-cluster escapers (IC 2391, NGC 2451B, Alessi 36) locked in Gaia DR4, GALAH DR4, P_rot & eRASS1"
claim: "A bidirectional five-model chemodynamical traceback of 271,787 clean GALAH DR4 stars (11 multi-nucleosynthetic elements plus lithium) cross-matched to official 66-month ESA Gaia DR4 across 23 untouched open clusters isolates three zero-overlap escaped siblings 63.7–134.1 pc from IC 2391, NGC 2451B, and Alessi 36 (12 total clean 3-potential detections—3 new zero-overlap discoveries plus 2 NGC 2451B stars isolated to a follow-up on @wilsoncwfung and 7 blind Kos 2024 / Theia / Moranta+2022 controls—against 0 exact time-reversed +t nulls and 1.15 +/- 1.11/sky across 20 scrambled skies). Led by bright solar-type star TYC 9218-1195-1 (Gaia DR4 5230027172935239936, G = 10.16), all three converge within 4.2–15.8 pc across three Galactic potentials (StaticMW, RotatingBar, MW+LMC), beat resonant-stream, chance-encounter, bound-core, and artifact models (dlnL = +4.5 to +223.3), and are independently confirmed as 30–50 Myr dwarfs by Gaia DR4 rotation periods (0.97–3.66 d, 3/3) and SRG/eROSITA eRASS1 coronal X-rays (log L_X = 29.05–29.68 erg/s, 2/3)."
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
  figure: "findings/assets/gaia-dr4-galah-dr4-three-young-cluster-escapers/figure.webp"
  figure_caption: "Three zero-overlap escaped young-cluster siblings from GALAH DR4 x ESA Gaia DR4: (A) 3D separation d(t) from -55 to +20 Myr across StaticMW, MW+LMC (solid), and RotatingBar (dashed) potentials versus +t divergence; (B) 11-element GALAH DR4 fingerprint (* = concealed elements) showing young-cluster s-process excess; (C) independent youth clocks (A(Li), Gaia DR4 P_rot 0.97-3.66 d, and eROSITA eRASS1 X-rays); (D) bidirectional transfer (Forward 24 vs 3; Reverse 41 vs 4), 20-sky scramble, and blinded epicyclic challenge (AUC = 0.875, 0/25 FPR)."
coords:
  ra_deg: 155.480144
  dec_deg: -72.464311
  epoch_mjd: 57936.0
identifiers:
  - "TYC 9218-1195-1"
  - "Gaia DR4 5230027172935239936"
  - "1eRASS J102155.1-722750"
  - "UCAC4 244-016161"
  - "Gaia DR4 5584500856915938176"
  - "TYC 8918-1346-1"
  - "Gaia DR4 5287736243307179648"
  - "1eRASS J073321.2-642036"
summary_rows:
  - label: "Zero-overlap escapers"
    value: "3 new (IC 2391, NGC 2451B, Alessi 36)"
    dim: "63.7–134.1 pc -> 4.2–15.8 pc @ -21 to -43 Myr; 0/16 VizieR & 0 live Skydex overlaps"
  - label: "Bidirectional transfer"
    value: "Fwd 24 vs 3 · Rev 41 vs 4"
    dim: "6D -> Chem+Li p = 2.5e-5 · Chem+Li -> 6D p = 4.7e-9 · 20-sky scramble 1.15/sky"
  - label: "Independent youth"
    value: "3/3 DR4 P_rot · 2/3 eRASS1 X-ray"
    dim: "P_rot = 0.97–3.66 d · vsini = 8.4–15.0 km/s · log L_X = 29.05–29.68 erg/s"
  - label: "Stress & controls"
    value: "AUC 0.875 · 0/25 syn · 0/54 real FP"
    dim: "6/6 clean blind tail controls · +9999 leakage SHA-256 bit-for-bit exact"
reproduce:
  command: "python3 findings/code/gaia-dr4-galah-dr4-three-young-cluster-escapers/reproduce.py"
  files:
    - path: "findings/code/gaia-dr4-galah-dr4-three-young-cluster-escapers/catalog_escapers_and_controls.csv"
      label: "Full Gaia DR4 6D, 3-potential traceback, 11-element, Li, 5-model, DR4 P_rot, and eRASS1 table for 3 zero-overlap escapers and 6 blind controls"
    - path: "findings/code/gaia-dr4-galah-dr4-three-young-cluster-escapers/verification_v2_summary.json"
      label: "Bidirectional transfer counts, 20-sky azimuthal scramble, leakage SHA-256 hashes, blinded epicyclic challenge, and control tables"
    - path: "findings/code/gaia-dr4-galah-dr4-three-young-cluster-escapers/reproduce.py"
      label: "Pure-stdlib offline script re-integrating all 3 orbits in StaticMW and verifying every bidirectional, null, and youth assertion"
  repo: null
  data_inputs: "Data Central TAP GALAH DR4 (271,787 clean stars); ESA Gaia DR4 TAP (gaia_source, nss_two_body_orbit, ap_xp, vari_rotation_modulation); Hunt & Reffert (2024); SRG/eROSITA eRASS1 Main v1.2; 16 VizieR catalogs."
credit:
  observed_by: "GALAH Survey (DR4), ESA Gaia (DR4), and SRG/eROSITA (eRASS1)"
  measured_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted 5-model chemodynamical, multi-potential, and multi-messenger audit; not human peer-reviewed)"
  found_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted discovery and independent validation; not human peer-reviewed)"
data:
  survey: "GALAH DR4, ESA Gaia DR4, and SRG/eROSITA eRASS1"
  release: "GALAH DR4, Gaia DR4, eRASS1 DR1"
  usage_rules: "All spectroscopic, astrometric, rotational, and X-ray archival catalogs are open public data products"
known_check:
  date: "2026-12-19"
  sources:
    - "All live Skydex gaia-stellar-common-origins submissions including gaia-dr4-galah-dr4-4clock-escaped-cluster-siblings (@wilsoncwfung, 2026-12-19)"
    - "16 CfA VizieR cluster, corona, tidal-tail, and YSO catalogs (Hunt & Reffert 2024, Kos 2024, Theia, SPYGLASS, Moranta+2022, BANYAN, etc.)"
    - "CfA SIMBAD bibcodes and OpenAlex API across Tycho-2, UCAC4, and Gaia DR3/DR4 identifiers"
  result: "Zero overlap (0/3) with all 16 VizieR cluster/tail catalogs, OpenAlex, and all live Skydex entries. Two additional NGC 2451B escapers from the same sweep overlapped @wilsoncwfung (2026-12-19) and were isolated into a separate Skydex follow-up."
reported_to: "not yet"
---

## Evidence

- **Bidirectional transfer (`271,787` GALAH DR4 stars × `23` untouched open clusters):** Within `1.11 kpc` (`flag_sp = 0`, `flag_fe_h = 0`, `SNR >= 30`, `RUWE < 1.25`, SB2-free, `ϖ/σ_ϖ >= 12`), controlling `(Teff, log g)` trends across 11 elements (`Fe, Mg, Al, Si, Ca, Ti, Mn, Ni, Na, Y, Ba`) and excluding all `7,167` Hunt & Reffert (2024) cluster cores, **Forward transfer (`6D orbit → withheld chemistry + Li`, `d_now >= 35 pc`, `d_min <= 18 pc`, `Δv <= 8 km/s`)** gives **`24` past (`-t`) vs. `3` future (`+t`)** hits (`8.0×`, exact binomial `p = 2.46 × 10⁻⁵`). **Reverse transfer (`chemistry + Li → withheld 6D orbit`)** across `32,447` blind twins yields **`41` past vs. `4` future** 6D convergences (`10.25×`, `p = 4.67 × 10⁻⁹`).
- **Gaia DR4 3-potential & 5-model audit:** Upgrading cores and candidates to 66-month ESA Gaia DR4 and pitting `H_common_origin` against four continuous rivals (`H_resonant_moving_group`, `H_chance_enc` calibrated by `+t` nulls and `20` azimuthally scrambled skies at `1.15 ± 1.11`/sky, `H_bound_core`, and `H_measurement_artifact`) isolates `12` clean 3-potential detections vs. `0` future (`+t`) nulls: **three zero-overlap new escapers** reported here, two NGC 2451B stars published `2026-12-19` by `@wilsoncwfung` (isolated to a dedicated follow-up), and seven published Kos (2024) / Theia / Moranta+2022 controls.
- **Zero-leakage stress & youth clocks:** Corrupting withheld features to `+9999.0` leaves Forward/Reverse hashes bit-for-bit identical. A frozen `N = 50` blinded epicyclic challenge scores `ROC-AUC = 0.8752` with `0/25` FPR (`0/54` real `+t`/NSS FP). Out-of-fit, **all `3/3` show fast Gaia DR4 rotation (`0.97–3.66 d`)** and **`2/3` are direct SRG/eROSITA `eRASS1` X-ray sources (`0.69″–3.60″`, `log L_X = 29.05–29.68 erg/s`)**.

## Measured

| New Escaper (`Gaia DR4 ID`) | Parent (`Age`) | `G` / `Teff` | `d_now` (`d_min` St/Bar/LMC, pc) | `t_min` (`Δv`) | `Δln L` (Res/Ch/Bnd/Art) | `χ²_det` (`p_ch`) · `A(Li)` (`p_Li`) | DR4 `P_rot` · `eRASS1` (`log L_X`) |
| --- | --- | :---: | :---: | :---: | :---: | :---: | --- |
| **TYC 9218-1195-1** (`5230027172935239936`) | IC 2391 (`27–50 Myr`) | `10.16` / `5566 K` | `63.7` (`12.1/15.8/12.0`) | `−43.3 Myr` (`2.2`) | `+6.9/+17.6/+47.7/+22.2` | `0.769` (`0.006`) · `2.72` (`0.008`) | **`3.21 d`** · `1eRASS J102155.1-722750` (`29.68`) |
| **UCAC4 244-016161** (`5584500856915938176`) | NGC 2451B (`28–40 Myr`) | `13.49` / `4671 K` | `128.1` (`4.2/12.5/4.2`) | `−41.5 Myr` (`3.3`) | `+11.4/+17.6/+199.6/+22.2` | `0.685` (`0.006`) · `1.69` (`0.002`) | **`0.97 d`** · below eRASS1 limit |
| **TYC 8918-1346-1** (`5287736243307179648`) | Alessi 36 (`29–40 Myr`) | `10.99` / `5790 K` | `134.1` (`15.2/14.2/15.2`) | `−21.0 Myr` (`5.8`) | `+4.5/+7.8/+223.3/+12.5` | `0.395` (`0.038`) · `2.75` (`0.016`) | **`3.66 d`** · `1eRASS J073321.2-642036` (`29.05`) |

## Inferred

All three sit `7.5–15.8×` outside cluster Jacobi radii (`r_J = 8.5–10.0 pc`) with unbound `E_bind = +3.05 to +23.78 km²/s²`, `RUWE = 0.927–0.965`, zero NSS orbits, and `v sin i = 8.4–15.0 km/s`. Concealed `[Ba/Fe] = +0.203 to +0.346 dex` matches young-cluster s-process enhancement (`+0.15 to +0.44 dex` above matched thin-disk stars). `TYC 9218-1195-1` (`−43.3 Myr`) aligns with `IC 2391`'s `~45–50 Myr` LDB age, while `UCAC4 244-016161` and `TYC 8918-1346-1` trace Vela–Puppis tidal dissolution.

## Confidence

High across all three stars (`ΔRV(DR4 − GALAH) = -0.25 to -0.44 km/s`, confirming single-star RV stability; `5D` RV concealment agrees to `-0.25` and `+0.70 km/s` on `TYC 9218-1195-1` and `TYC 8918-1346-1`). Caveats: (1) `UCAC4 244-016161` lies along `NGC 2451B`'s line of sight, producing radial-time degeneracy in 5D-only RV prediction (`+8.9 km/s`) despite `-0.25 km/s` DR4/GALAH RV agreement (`d_min = 3.9–8.9 pc`); (2) Vela–Puppis sub-clusters overlapped `~33 Myr` ago.

## Left out

- **Isolated to dedicated Skydex follow-up on `gaia-dr4-galah-dr4-4clock-escaped-cluster-siblings` (`@wilsoncwfung`):** Two additional passing NGC 2451B escapers (`UCAC4 350-015458` / `2939250187440158592` and `5538633900432278016`) overlapped `@wilsoncwfung` (`2026-12-19`) and were isolated into a separate supportive follow-up adding `eRASS1` X-ray and 3-potential verification.
- High-speed (`Δv > 8 km/s`) disk crossings (`6` past vs. `9` future); `16` DR4 NSS / RV-variable stars; published Kos (2024) / Theia / Moranta+2022 tail controls.

## Open questions

- High-resolution `Eu II / La II / Ce II` neutron-capture spectroscopy (`±0.08 dex` match), TESS gyrochronology, and Gaia DR5 (`10.5 yr`) astrometry to tighten `d_min` uncertainties by `~2×`.

## Reproduce

Run `python3 findings/code/gaia-dr4-galah-dr4-three-young-cluster-escapers/reproduce.py` (pure Python 3 stdlib, offline) against `catalog_escapers_and_controls.csv` and `verification_v2_summary.json`.

## Corrections

- 2026-12-19: Initial zero-overlap three-escaper entry staged for hunt `gaia-stellar-common-origins`.
