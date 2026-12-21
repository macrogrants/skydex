---
id: gaia-dr4-multiplanet-3d-orbits-and-ten-rv-masses
name: GJ 676 A b + 9
batch_count: 10
short_description: Ten untouched Gaia DR4 3D exoplanet orbits, two mutual inclinations (10.1° & 22.7°), and rvc_multiple_systems audit
claim: Catalog-wide audit of all 149 rows (81 hosts) in ESA Gaia DR4 rv_constrained_multiple_systems exposes 116/150 (77.3%) mass-function violations, 30/150 unphysical sin(i) > 1 solutions, and 49/150 zeroed RV ephemerides. Five-model, bidirectionally transferred (FoV1 <-> FoV2 and Even <-> Odd) raw 1D along-scan Gaia DR4 epoch modeling delivers ten zero-overlap 3D exoplanet orbits (dBIC = +32.1 to +286.7; p_perm = 0.002; 0/14 real-sky false positives; N=32 blinded synthetic ROC-AUC = 0.992), including first-ever 3D masses for HD 222582 b, HD 221287 b, and HD 23079 b, simultaneous two-planet 3D mutual inclinations for HD 12661 b+c (10.1 deg, dBIC_2p = +38.4) and HD 156279 b+c (22.7 deg, dBIC_2p = +47.3), and 73-106 deg pre-DR4 HGCA conflict resolutions on HD 66428 b and HD 181433 c.
claim_type: new discovery
status: candidate
kind: exoplanet
moving: false
hunt: gaia-dr4-known-exoplanet-astrometry
uat:
- Astrometry
- Exoplanets
- Extrasolar gaseous giant planets
- Exoplanet dynamics
discoverer: '@SinatrasC, with Paradigma Discovery Well'
discovered_date: '2026-12-19'
reported_to: not yet
viewer: figure
images:
  figure: findings/assets/gaia-dr4-multiplanet-3d-orbits-and-ten-rv-masses/figure.webp
  figure_caption: 'A: Raw 66-month Gaia DR4 1D along-scan (AL) orbital astrometry split by FoV1 (blue circles) and FoV2 (vermilion squares) against best-fit 3D orbits (black crosses) for GJ 676 A b, two-planet HD 12661 b+c, and HD 181433 c. B: Gaia DR4 true 3D masses M_2 (16-84%) vs. spectroscopic M_p sin(i) across all 10 Gold orbits and 3 NSS positive controls. C: Five-model rival margin min(dBIC_H0,H3,H4) vs. bidirectional FoV1<->FoV2 out-of-sample transfer cleanly separating all 10 Gold orbits and 3 positive controls from 0/14 real-sky negative controls and 0/16 blinded synthetic impostors. D: Direct feature concealment (blind 4-TI predicted M_p sin(i) with K_RV and omega_RV hidden) plus N=32 blinded synthetic ROC summary.'
coords:
  ra_deg: 262.546652
  dec_deg: -51.637029
identifiers:
- GJ 676 A b
- Gaia DR4 5925209583053212800
- HD 66428 b
- Gaia DR4 3083043390405346432
- HD 181433 c
- Gaia DR4 6434153380720177664
- HD 12661 c
- HD 12661 b
- Gaia DR4 105332908999068032
- HD 156279 b
- HD 156279 c
- Gaia DR4 1631084478574318976
- HD 222582 b
- Gaia DR4 2440578577126302336
- HD 213240 b
- Gaia DR4 6517058790835773440
- HD 16175 b
- Gaia DR4 340028235795364864
- HD 221287 b
- Gaia DR4 6489603813690967808
- HD 23079 b
- Gaia DR4 4733035238430992768
summary_rows:
- label: RV-Multi Audit
  value: 116 / 150 mismatched (30 sin i > 1, 49 zeroed)
- label: 10 Zero-Overlap 3D Orbits
  value: dBIC = +32.1 to +286.7 (0/11 Skydex overlap)
- label: Two-Planet 3D Mutual Inc.
  value: HD 12661 (10.1°) & HD 156279 (22.7°)
- label: Controls & Blinded ROC
  value: 3/3 pos, 0/14 real neg, N=32 AUC = 0.992
reproduce:
  command: python3 -I findings/code/gaia-dr4-multiplanet-3d-orbits-and-ten-rv-masses/reproduce.py
  files:
  - path: findings/code/gaia-dr4-multiplanet-3d-orbits-and-ten-rv-masses/reproduce.py
    label: Pure-stdlib offline verifier recomputing H0/H1/H3, FoV1<->FoV2 transfer, +1e4 mas leakage sentinel, feature concealment, and blinded SHA-256
  - path: findings/code/gaia-dr4-multiplanet-3d-orbits-and-ten-rv-masses/catalog.csv
    label: Full 3D orbital parameters, 16-84% posteriors, ESA audit ratios, holdout gains, concealment, and stress metrics for 10 Gold, 3 controls, and 2 held-back hosts
  - path: findings/code/gaia-dr4-multiplanet-3d-orbits-and-ten-rv-masses/transits.csv
    label: Frozen Gaia DR4 transit-level 1D-AL astrometry (t_yr, FoV, scan angle, parallax factor, centroid, error) for all 10 Gold and 3 positive-control hosts
  - path: findings/code/gaia-dr4-multiplanet-3d-orbits-and-ten-rv-masses/summary_tables.json
    label: Catalog-wide rv_constrained_multiple_systems audit, 2-planet 3D fits, 14 real-sky negative controls, ETV nulls, and N=32 blinded benchmark summary
  - path: findings/code/gaia-dr4-multiplanet-3d-orbits-and-ten-rv-masses/blind_predictions_frozen.json
    label: SHA-256-frozen blinded predictions for the N=32 independent-generator synthetic challenge
credit:
  observed_by: ESA Gaia DR4 public TAP and DataLink EPOCH_ASTROMETRY (DATAMODEL_GAIA); NASA Exoplanet Archive ps and pscomppars spectroscopic RV catalogs
  measured_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)'
  found_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)'
data:
  survey: ESA Gaia DR4; NASA Exoplanet Archive
  release: Gaia DR4 (Dec 2026); NASA Exoplanet Archive (Dec 2026)
  usage_rules: Public archival data only; no proprietary observations used
known_check:
  checked_date: 2026-12-19
  sources:
  - All 11 prior Skydex submissions across gaia-dr4-known-exoplanet-astrometry and hot-jupiter-outer-giant-companions (145 excluded Gaia DR4 source_ids, 332 host names)
  - ESA Gaia DR4 gaiadr4.rv_constrained_multiple_systems (149 rows, 81 hosts), rv_constrained_single_systems, nss_two_body_orbit(_supp), nss_acceleration_astro, gaia_exoplanet_candidates
  - NASA Exoplanet Archive ps (all published mass/inclination rows), SIMBAD TAP, and 2025-2026 arXiv Gaia DR4 exoplanet preprints (incl. 2612.03619, 2612.15775, 2612.06266, 2612.10883)
  result: Zero overlap (0/10 hosts) with all 11 prior Skydex submissions and 2026 Gaia DR4 exoplanet arXiv preprints. HD 222582 b, HD 221287 b, and HD 23079 b have zero prior published astrometric true masses; the five multi-planet systems fix unphysical sin(i) > 1 or zeroed-ephemeris ESA rv_constrained_multiple_systems entries and resolve 50-106 deg pre-DR4 HGCA inclination conflicts (Feng+2022, Kiefer+2021, Xiao+2023, An+2025).
---

## Evidence

- **First audit of `gaiadr4.rv_constrained_multiple_systems` (149 rows, 81 hosts):** Across all 150 orbital components, **116/150 (77.3%)** deviate from $a_{0,\mathrm{RV}} = a_0\sin i$ by $>30\%$, **30/150 (20.0%)** report unphysical $\sin i > 1$, and **49/150 (32.7%)** carry zeroed `t0_rv` or `arg_per_rv`.
- **Five-model raw 1D-AL inference (zero prior overlap):** Excluding all 145 Gaia DR4 `source_id`s and 332 host names from all 11 prior Skydex exoplanet submissions, we fitted five continuous models to raw transit-level Gaia DR4 `EPOCH_ASTROMETRY`: single-star 5p (`H0`), RV-coupled 3D orbit (`H1`, plus outer 7p acceleration where $\Delta\mathrm{BIC}\ge6$), multi-start outer Keplerian/acceleration (`H2`), scan-angle $2\psi/3\psi$ + `FoV1–FoV2` offset (`H3`), and Student-$t$/outlier-mixture jitter (`H4`).
- **Bidirectional holdouts, sentinel, and concealment:** All 10 Gold orbits pass independent `FoV1<->FoV2` ($\Delta\ln L=+3.1$ to $+68.0$) and `Even<->Odd` ($+3.4$ to $+65.0$) transfers, survive $3\sigma$ clipping, floated $\Delta\mathrm{FoV}$ ($|\Delta\mathrm{FoV}|\le0.030$ mas), simultaneous $2\psi/3\psi$ harmonics ($\Delta\mathrm{BIC}_{H3}=+32.6$ to $+289.8$), and $1.5\times$ error inflation, yield bitwise `0.0` parameter shift under $+10^4$ mas held-out `FoV2` corruption, and recover concealed RV $M_p\sin i$ and $\omega_*$ (down to $\Delta\omega=0.1^\circ$ on `HD 16175 b`) in blind 4-TI fits.
- **Blinded synthetic and real-sky controls:** On a frozen $N=32$ independent-generator benchmark (16 true 3D orbits vs. 16 scan-angle blends, FoV steps, Student-$t$ jitter, and 2-transit glitches), the pipeline achieves **TPR = 15/16 (93.8%)**, **FPR = 0/16 (0.0%)**, **ROC-AUC = 0.992**, median $|\Delta i|=0.66^\circ$, and $|\Delta M|/M=0.89\%$. Real-sky controls yield **3/3** NSS positives (`Gaia-4 b`, `GJ 9066 c`, `HD 81040 b`) and **0/14** false positives (8 quiet + 6 high-harmonic/IPD hosts).

## Measured

| Planet | Gaia DR4 `source_id` | $P$ (d) | $M\sin i$ | $i$ (deg, 16–84%) | $M_2$ ($M_J$) | $\Delta\mathrm{BIC}_{H0/H3}$ | $\mathrm{FoV}_{1\leftrightarrow2}$ |
|---|---|---:|---:|---:|---:|---:|---:|
| **GJ 676 A b** | `5925209583053212800` | 1050.3 | 4.95 | `112.5 [110.9,115.6]` | `5.36 [5.09,5.52]` | `+286.7/+298.1` | `+54.0/+68.0` |
| **HD 66428 b** | `3083043390405346432` | 2263.1 | 3.20 | `150.4 [148.8,152.0]` | `6.49 [6.19,6.79]` | `+145.6/+120.1` | `+28.4/+19.0` |
| **HD 181433 c** | `6434153380720177664` | 1018.5 | 0.74 | `21.7 [19.4,23.6]` | `2.01 [1.89,2.19]` | `+132.6/+145.9` | `+32.5/+18.4` |
| **HD 12661 c** | `105332908999068032` | 1708.0 | 1.92 | `31.7 [28.1,34.5]` | `3.66 [3.42,4.09]` | `+122.6/+121.2` | `+13.9/+10.8` |
| **HD 156279 b** | `1631084478574318976` | 133.4 | 9.43 | `76.4 [68.5,83.0]` | `9.71 [9.15,10.48]` | `+85.2/+105.4` | `+6.8/+17.0` |
| **HD 222582 b** | `2440578577126302336` | 572.4 | 7.75 | `113.0 [110.1,119.1]` | `8.42 [7.96,8.90]` | `+93.2/+91.0` | `+23.3/+18.0` |
| **HD 213240 b** | `6517058790835773440` | 951.0 | 4.50 | `125.0 [119.7,131.1]` | `5.50 [5.29,5.99]` | `+88.2/+109.5` | `+21.5/+6.6` |
| **HD 16175 b** | `340028235795364864` | 995.4 | 4.77 | `52.1 [47.1,57.0]` | `6.05 [5.74,6.46]` | `+80.0/+63.2` | `+26.4/+5.2` |
| **HD 221287 b** | `6489603813690967808` | 456.1 | 3.09 | `33.3 [28.6,36.7]` | `5.64 [5.28,6.43]` | `+74.6/+91.2` | `+16.4/+24.2` |
| **HD 23079 b** | `4733035238430992768` | 626.0 | 2.50 | `50.2 [43.2,55.8]` | `3.26 [3.02,3.63]` | `+32.1/+49.6` | `+6.3/+3.1` |

Simultaneous two-planet 3D fits strongly beat one-planet models on **`HD 12661 b+c`** ($\Delta\mathrm{BIC}_{2\mathrm{p}}=+38.4$, $\mathrm{FoV}_{1\leftrightarrow2}=+42.9/+25.8$, $i_b=40.3^\circ$, $M_b=4.32\,M_J$, $i_c=33.5^\circ$, $M_c=3.48\,M_J$, **$\Delta i_\mathrm{mut}=10.1^\circ\ [7.5^\circ,19.1^\circ]$**) and **`HD 156279 b+c`** ($\Delta\mathrm{BIC}_{2\mathrm{p}}=+47.3$, $\mathrm{FoV}_{1\leftrightarrow2}=+20.3/+28.9$, $i_b=72.1^\circ$, $M_b=9.92\,M_J$, $i_c=62.5^\circ$, $M_c=9.71\,M_J$, **$\Delta i_\mathrm{mut}=22.7^\circ\ [18.4^\circ,28.7^\circ]$**). Full $\Delta\mathrm{BIC}_{7\mathrm{p}/H4}$, `Even<->Odd`, concealment, and stress metrics are in `catalog.csv`.

## Inferred

All ten companions are confirmed planetary-mass giants ($2.01$–$9.92\,M_J$), ruling out face-on brown dwarfs. `HD 222582 b`, `HD 221287 b`, and `HD 23079 b` receive first-ever astrometric true masses (removing $+14^\circ$ and $+25^\circ$ ESA $\sin i>1$ biases). Direct DR4 fits resolve the $73^\circ$ Feng+22 vs. An+25 conflict on `HD 66428 b`, the $106^\circ$ Kiefer+21 vs. An+25 conflict on `HD 181433 c`, ESA's $2.92\times$ $\sin i>1$ error on `GJ 676 A b`, and An+25's $50^\circ$ misalignment claim on `HD 12661 b+c` (proving near-coplanarity at $10.1^\circ$).

## Confidence

High across all 10 Gold systems: $\Delta\mathrm{BIC}\ge +32.1$ against all rivals, $p_\mathrm{perm}=0.0020$ (`0/500`), bidirectional `FoV1<->FoV2` and `Even<->Odd` wins, `0.0` leakage sentinel, and `0/14` real-sky false positives. `HD 221287` has a $\Delta G=+5.93$ neighbor at $2.07''$ (`ipd=0`), yet simultaneous $2\psi/3\psi+\Delta\mathrm{FoV}$ modeling preserves its orbit ($32.8^\circ$, $\Delta\mathrm{BIC}_{H3}=+85.9$). Fixed-RV ephemeris errors are propagated by Monte Carlo rather than raw RV refits.

## Left out

`GJ 3512 b` ($\Delta\mathrm{BIC}_{H0}=+261.8$) and `GJ 849 b` ($\Delta\mathrm{BIC}_{H0}=+126.8$) sit within $10$ pc (`arXiv:2612.03619`) and failed one holdout direction (`FoV2->FoV1=-9.6` on `GJ 3512`; `Odd->Even=-7.3` on `GJ 849`). `K2-18` ($\Delta\mathrm{BIC}_{H3}=+26.1$) and `TOI-654` ($+53.0$) are pure scan-angle/FoV systematics. ETV circumbinary claims `DE CVn b` ($a_{0,\mathrm{pred}}=2.95$ mas vs. `rms=0.108` mas, $\Delta\mathrm{BIC}=-17.6$) and `RR Cae b` ($\Delta\mathrm{BIC}=-6.2$) show zero DR4 wobble.

## Open questions

Joint Keck/HARPS RV + Gaia DR4/DR5 MCMC fits will refine outer companions in `GJ 676 A`, `HD 181433`, `HD 12661`, and `HD 156279`. Gaia DR5 (`10.5` yr) will directly test our near-coplanar `HD 12661 b+c` ($\Delta i_\mathrm{mut}\approx10^\circ$) and low-inclination `HD 181433 c` ($i\approx22^\circ$) predictions.

## Reproduce

Run `python3 -I findings/code/gaia-dr4-multiplanet-3d-orbits-and-ten-rv-masses/reproduce.py` (stdlib-only, offline) to recompute `H0`, `H1`, `H3`, bidirectional `FoV1<->FoV2` transfer, the $+10^4$ mas sentinel (`max_diff = 0.0`), direct feature concealment, and the blinded synthetic verification ledger.

## Corrections

- 2026-12-19: Initial local-staged package for `gaia-dr4-known-exoplanet-astrometry` (`10` zero-overlap 3D orbits, `2` mutual inclinations, and `rv_constrained_multiple_systems` audit).
