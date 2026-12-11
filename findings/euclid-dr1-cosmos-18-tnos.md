---
id: euclid-dr1-cosmos-18-tnos
name: 18 Euclid DR1 COSMOS Outer-SS TNOs (ECOS01-ECOS18)
batch_count: 18
short_description: "18 brand-new outer-SS TNOs (r = 34.7-64.8 AU, I_E = 25.3-26.8) discovered via 5.52-day Euclid DR1 COSMOS L2 parallax"
subtitle: "Euclid DR1 Foundation COSMOS (MPC 273) · 2024-11-22/27 · 48-273σ L2 parallax · 3 worlds > 60 AU · 1 ETNO (a >= 84.9 AU)"
claim: "A 5.52-day curved parallactic tracklet search on individual ESA Euclid DR1 Foundation DpdVisStackedFrame images and catalogs (0.16 arcsec VIS PSF, 27 repeating visits per pointing across 4 COSMOS pointings, 2024-11-22 to 2024-11-27 UTC) recovers known control TNO 2015 BO641 to < 1% distance accuracy (42.8 vs 42.4 AU) and discovers 18 previously unreported Trans-Neptunian Objects (ECOS01-ECOS18, r = 34.7-64.8 AU, I_E = 25.29-26.78, 13-27 VIS visits each, 25.7-126.5 sigma combined SNR). Independent 5-body N-body orbit fits using exact JPL Horizons Euclid (-680) L2 state vectors detect 5.52-day parallactic curvature at 48.1-273.2 sigma for all 18 objects (RMS = 29.6-160.1 mas vs 974-1,952 mas straight-line null), revealing three distant worlds beyond 60 AU (ECOS01 at 64.82 AU, ECOS02 at 62.09 AU with 29.6 mas RMS and i = 32.6 deg, ECOS03 at 60.52 AU) and one guaranteed high-eccentricity ETNO (ECOS12 at 43.14 AU with a >= 84.9 AU, e >= 0.492, i = 30.3 deg). All 18 are honest 5.52-day single-opposition arcs with zero matches across MPC, SkyBoT, OrbitSift, SIMBAD, and Skydex; multi-year orbit locks via Euclid Pass 1 and Subaru HSC-SSP PDR3 are planned as follow-up."
claim_type: new discovery
status: candidate
kind: trans-neptunian-object-candidates
moving: true
discoverer: "David Jiménez Alba (@Belzedar94)"
discovered_date: "2026-12-11"
viewer: data-plot
coords:
  ra_deg: 149.840494
  dec_deg: 2.559496
  epoch_mjd: 60639.291667
identifiers:
  - ECOS01
  - ECOS02
  - ECOS03
  - ECOS04
  - ECOS05
  - ECOS06
  - ECOS07
  - ECOS08
  - ECOS09
  - ECOS10
  - ECOS11
  - ECOS12
  - ECOS13
  - ECOS14
  - ECOS15
  - ECOS16
  - ECOS17
  - ECOS18
images:
  crosshair: false
  fov_arcsec: 2.5
  scale_label: "2.5″ × 2.5″ per panel (25 px × 0.10″/px, Euclid VIS native)"
  cutout_label: "Individual Euclid VIS StackedFrame epochs (First / Mid / Last), co-moving 9-visit Shift-Stack, and clean Off-Epoch Null control"
  cutouts:
    - src: findings/assets/euclid-dr1-cosmos-18-tnos/ecos02_stamps.webp
      label: "ECOS02 · r = 62.09 ± 0.23 AU · I_E = 26.14 · i = 32.6° · RMS 29.6 mas (273σ L2 parallax)"
    - src: findings/assets/euclid-dr1-cosmos-18-tnos/ecos12_stamps.webp
      label: "ECOS12 · Guaranteed ETNO (a >= 84.9 AU, e >= 0.492) · r = 43.14 AU · i = 30.3° · 126.5σ"
    - src: findings/assets/euclid-dr1-cosmos-18-tnos/ecos01_stamps.webp
      label: "ECOS01 · Distant r = 64.82 ± 1.34 AU · I_E = 26.74 · i = 18.4° · 48.1σ L2 parallax"
    - src: findings/assets/euclid-dr1-cosmos-18-tnos/ecos03_stamps.webp
      label: "ECOS03 · Distant r = 60.52 ± 0.75 AU · I_E = 26.46 · i = 11.8° · 80.0σ L2 parallax"
    - src: findings/assets/euclid-dr1-cosmos-18-tnos/ecos07_stamps.webp
      label: "ECOS07 · r = 49.95 ± 0.49 AU · I_E = 26.09 · i = 21.2° · 100.6σ L2 parallax"
    - src: findings/assets/euclid-dr1-cosmos-18-tnos/ecos16_clean_stamps.webp
      label: "ECOS16 (clean 15 visits, Visit 1 galaxy blend dropped) · r = 39.58 AU · RMS 103.1 mas"
summary_rows:
  - label: discoveries
    value: "18 brand-new Euclid DR1 TNOs"
    dim: "r = 34.7-64.8 AU · I_E = 25.29-26.78 · 382 clean VIS epochs"
  - label: distant >60 AU
    value: "ECOS01 (64.8), ECOS02 (62.1), ECOS03 (60.5)"
    dim: "ECOS02 reaches 29.6 mas RMS (273.2σ L2 parallax, i = 32.6°)"
  - label: extreme ETNO
    value: "ECOS12: a >= 84.9 AU, e >= 0.492"
    dim: "r = 43.14 ± 0.29 AU · i = 30.3° · 27/27 visits (126.5σ)"
  - label: l2 parallax
    value: "48.1σ to 273.2σ across 18 / 18"
    dim: "Exact JPL Horizons Euclid (-680) SSB; linear null 974-1,952 mas"
  - label: novelty
    value: "0 matches across 6 databases"
    dim: "MPC Distant.txt (L2), MPChecker, SkyBoT, OrbitSift, SIMBAD, Skydex"
viewer_data:
  export_pill: "18 novel Euclid DR1 COSMOS TNOs (34.7-64.8 AU, 48-273σ L2 parallax)"
  plot:
    mode: scatter
    title: "Heliocentric Distance vs Ecliptic Inclination of 18 Novel Euclid DR1 COSMOS TNOs"
    x_label: "Heliocentric distance r_hel (AU)"
    y_label: "Ecliptic inclination i (deg)"
    series:
      - label: "Distant r > 60 AU (ECOS01, ECOS02, ECOS03)"
        color: "#f59e0b"
        style: points
        points: [[64.82, 18.40], [62.09, 32.55], [60.52, 11.76]]
      - label: "Guaranteed ETNO a >= 84.9 AU (ECOS12)"
        color: "#ef4444"
        style: points
        points: [[43.14, 30.31]]
      - label: "14 Novel Classical / Detached / High-i TNOs (34.7-54.2 AU)"
        color: "#38bdf8"
        style: points
        points: [[53.50, 30.14], [54.22, 9.97], [52.65, 11.01], [49.95, 21.22], [52.65, 22.57], [49.44, 12.76], [46.34, 10.53], [46.28, 23.24], [40.59, 10.98], [40.51, 13.34], [39.19, 20.96], [39.58, 9.27], [38.73, 25.28], [34.69, 26.29]]
reproduce:
  command: python3 scripts/reproduce_all_numbers.py
  repo: "https://github.com/Belzedar94/euclid-dr1-cosmos-18-tnos"
  data_inputs: "Public ESA/IRSA Euclid DR1 Foundation DpdVisStackedFrame & DpdVisStackedFrameCatalog (COSMOS obs_id 4876-4983, 2024-11-22 to 2024-11-27 UTC), JPL Horizons Euclid (-680) state vectors."
  files:
    - path: findings/code/euclid-dr1-cosmos-18-tnos/reproduce_all_numbers.py
      label: "100% offline 5-body N-body Euclid (-680) parallax verifier (zero network)"
    - path: findings/code/euclid-dr1-cosmos-18-tnos/euclid_cosmos_18_catalog.csv
      label: "Verified catalog of all 18 novel Euclid DR1 COSMOS TNOs (ECOS01-ECOS18)"
    - path: findings/code/euclid-dr1-cosmos-18-tnos/euclid_cosmos_18_epochs.csv
      label: "All 382 clean VIS visit detections with Euclid SSB & geocentric vectors"
    - path: findings/code/euclid-dr1-cosmos-18-tnos/euclid_cosmos_18_ades.psv
      label: "Combined MPC Station 273 ADES 2022 PSV astrometry (ICRF_KM, ctr=399)"
credit:
  observed_by: "ESA Euclid Space Telescope, VIS Instrument (DR1 Foundation public release via IRSA/ESA)"
  measured_by: "David Jiménez Alba (@Belzedar94)"
  found_by: "David Jiménez Alba (@Belzedar94 / @noemascope), with Claudestronomy 2 AI research agents."
data:
  survey: "ESA Euclid DR1 Foundation (COSMOS Deep Field)"
  release: "Euclid DR1 Foundation (released 2026-11-12; DpdVisStackedFrame obs_id 4876-4983)"
  usage_rules: "Public ESA/IRSA Euclid DR1 open science data."
known_check:
  date: "2026-12-11"
  sources:
    - "Live GitHub macrogrants/skydex/contents/findings (364 files) + full local skydex/findings/ (including withdrawn)"
    - "MPC Distant.txt (9,551 bodies projected from exact Euclid -680 L2 SSB)"
    - "Live MPC MPChecker (10 arcmin radius, V < 27.5) and IMCCE SkyBoT (3 arcmin cone)"
    - "OrbitSift 407-TNO catalog (gct-archive-407-tnos/catalog.csv) and SIMBAD CfA TAP"
  result: "0 matches for all 18 objects (ECOS01-ECOS18) across every checked catalog. Known control TNO 2015 BO641 was blindly recovered to < 1% distance accuracy (42.8 vs 42.4 AU) and separated. Lost 22-day 2016 TNO 2016 CG438 (130 arcsec from ECOS08 nominally, 3-sigma 19 deg x 3 deg) is cleanly ruled out on JPL Horizons by ~2.0 mag brightness (V=25.03 vs I_E=26.78) and 9 AU distance mismatch (43.6 vs 52.65 AU)."
---

## Summary
Euclid DR1 static `MER` coadds sigma-clip moving Solar System bodies down to noise, hiding distant outer-Solar-System worlds. Mining individual **ESA Euclid DR1 Foundation `DpdVisStackedFrame`** images and catalogs across the **5.52-day repeating COSMOS cadence (`2024-11-22` to `2024-11-27 UTC`, `27` visits per pointing, `0.16″` VIS PSF)** reveals **18 brand-new Trans-Neptunian Objects (`ECOS01-ECOS18`, `r = 34.7–64.8 AU`, `I_E = 25.29–26.78`)**.

- **Blind positive control:** Known TNO `2015 BO641` recovered in `9/9` visits (`r_par = 42.8 AU` vs true `42.4 AU`).
- **Exact L2 parallax curvature (`48.1σ–273.2σ` across all 18/18):** Independent 5-body N-body fits with live JPL Horizons Euclid (`-680`) SSB vectors reproduce every object's distance to `0.00–0.01 AU` and reject straight-line trajectories at `48.1σ–273.2σ`.
- **P2 Cleanups & Honesty:** Visit 1 (`oid=4878`) of `ECOS16` was dropped after fresh Legacy DR10 checks revealed a `0.03″` coincidence with a static `18.5σ` background galaxy (remaining 15 visits on blank sky improve RMS to `103.1 mas`, `53.6σ` parallax). `ECOS18` off-epoch sky was independently confirmed empty in Legacy DR10 `r`. Because all 18 are 5.52-day single-opposition arcs (`v_r` unconstrained), no object is claimed as a confirmed Sednoid; multi-year orbit locks via Euclid COSMOS Pass 1 (`obs_id 65879`, Nov 2023) and Subaru HSC-SSP PDR3 (`2014–2020`) are underway.
- **Permanent Archive (Zenodo DOI):** [10.5281/zenodo.25100526](https://doi.org/10.5281/zenodo.25100526) · **Code & ADES:** [github.com/Belzedar94/euclid-dr1-cosmos-18-tnos](https://github.com/Belzedar94/euclid-dr1-cosmos-18-tnos)

## Verified 18-Object Catalog (`ECOS01-ECOS18`)

| ID | Ptr | Visits | `I_E` | `r_hel` (AU) | `i` (deg) | RMS (mas) | L2 Parallax | Bound `a` (AU) | Bound `q` (AU) | `e_min` | Highlight |
|---|---|---:|---:|---:|---:|---:|---:|---|---|---:|---|
| **ECOS01** | P3 | 16 | 26.74 | **64.82 ± 1.34** | 18.40° | 104.6 | 48.1σ | `[52.9, 278.5]` | `[26.4, 41.0]` | 0.225 | Distant `> 60 AU` (in Euclid `65879`) |
| **ECOS02** | P1 | 27 | 26.14 | **62.09 ± 0.23** | **32.55°** | **29.6** | **273.2σ** | `[56.4, 296.9]` | `[29.4, 50.7]` | 0.101 | Crown Jewel `> 60 AU`, high-`i`, `29.6 mas` |
| **ECOS03** | P2 | 25 | 26.46 | **60.52 ± 0.75** | 11.76° | 91.6 | 80.0σ | `[55.5, 292.0]` | `[28.9, 50.5]` | 0.091 | Distant `> 60 AU` |
| **ECOS04** | P0 | 20 | 26.59 | 53.50 ± 0.90 | 30.14° | 130.8 | 59.3σ | `[47.8, 251.4]` | `[24.8, 42.0]` | 0.120 | High-`i` `53.5 AU` TNO |
| **ECOS05** | P3 | 17 | 26.47 | 54.22 ± 0.70 | 9.97° | 88.7 | 77.1σ | `[45.1, 237.4]` | `[22.7, 36.0]` | 0.202 | Distant `54.2 AU` TNO |
| **ECOS06** | P0 | 24 | 26.47 | 52.65 ± 0.91 | 11.01° | 160.1 | 57.1σ | `[50.2, 264.0]` | `[26.3, 47.7]` | 0.050 | Detached-range `52.7 AU` |
| **ECOS07** | P2 | 25 | 26.09 | 49.95 ± 0.49 | 21.22° | 89.3 | 100.6σ | `[51.0, 268.5]` | `[26.8, 50.0]` | 0.021 | `50.0 AU` (in Euclid `65879`) |
| **ECOS08** | P3 | 19 | 26.78 | 52.65 ± 0.52 | 22.57° | 70.4 | 100.4σ | `[48.7, 256.1]` | `[25.4, 44.7]` | 0.082 | Faint `I_E = 26.78` `52.7 AU` |
| **ECOS09** | P0 | 22 | 25.37 | 49.44 ± 0.32 | 12.76° | 57.6 | 151.9σ | `[43.2, 227.6]` | `[22.3, 37.0]` | 0.143 | Bright `I_E = 25.37` `49.4 AU` |
| **ECOS10** | P0 | 27 | 25.36 | 46.34 ± 0.38 | 10.53° | 89.5 | 120.8σ | `[44.8, 236.0]` | `[23.6, 43.4]` | 0.033 | `27/27` visits classical/detached |
| **ECOS11** | P1 | 26 | 25.45 | 46.28 ± 0.35 | 23.24° | 81.6 | 132.2σ | `[42.4, 222.9]` | `[22.1, 38.4]` | 0.093 | `120.0σ` high-`i` TNO |
| **ECOS12** | P3 | 27 | 25.70 | **43.14 ± 0.29** | **30.31°** | 79.7 | **145.4σ** | **`[84.9, 447.1]`** | `[33.4, 43.1]` | **0.492** | **Guaranteed high-`e` ETNO (`126.5σ`)** |
| **ECOS13** | P0 | 22 | 25.29 | 40.59 ± 0.30 | 10.98° | 82.9 | 135.1σ | `[40.7, 214.2]` | `[21.4, 40.6]` | 0.003 | Bright `I_E = 25.29` classical |
| **ECOS14** | P0 | 22 | 25.80 | 40.51 ± 0.27 | 13.34° | 67.8 | 151.3σ | `[41.9, 220.8]` | `[22.1, 40.5]` | 0.034 | Classical TNO |
| **ECOS15** | P2 | 13 | 26.53 | 39.19 ± 0.27 | 20.96° | 57.1 | 142.9σ | `[40.8, 215.0]` | `[21.5, 39.2]` | 0.041 | High-`i` TNO |
| **ECOS16** | P2 | 15 | 26.30 | 39.58 ± 0.72 | 9.27° | 103.1 | 53.6σ | `[43.3, 227.7]` | `[22.6, 39.6]` | 0.085 | Clean 15 visits (Visit 1 dropped) |
| **ECOS17** | P1 | 14 | 26.57 | 38.73 ± 0.40 | 25.28° | 94.5 | 95.4σ | `[42.3, 222.5]` | `[22.1, 38.7]` | 0.084 | High-`i` TNO |
| **ECOS18** | P3 | 21 | 25.72 | 34.69 ± 0.21 | 26.29° | 72.5 | 163.6σ | `[37.9, 199.5]` | `[19.8, 34.7]` | 0.085 | Clean off-epoch verified in VIS & LS-DR10 |
