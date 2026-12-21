---
id: seven-multi-opp-detached-and-high-i-tnos-decam
name: "Multi-Opposition Archival DECam Orbit Locks for Seven Detached, High-Inclination, and Bright TNOs (2024 FZ26, 2016 AW401, 2013 EG191, 2023 FR54, 2019 SJ289, 2014 HS210, and 2015 HL198)"
batch_count: 7
short_description: "Ten Gaia DR3-anchored 2016–2021 DECam detections lock multi-opposition orbits for seven TNOs up to a = 76.1 AU"
claim: "Ten proper-motion-propagated Gaia DR3-calibrated archival CTIO/DECam (W84) precovery detections from 2016–2021 lock multi-opposition barycentric orbits across 6.08–13.30 yr arcs for seven unclaimed trans-Neptunian objects: bright dwarf-planet candidate 2024 FZ26 (3→4 opps, 6.08 yr, a = 47.924 ± 0.005 AU, q = 34.321 AU, H_V = 6.23, D = 169–377 km), high-a/high-inclination TNOs 2016 AW401 (2→3 opps, 10.26 yr, a = 76.107 ± 0.009 AU, q = 39.812 AU, i = 36.35°, H_V = 7.73, D = 85–189 km) and 2013 EG191 (2→3 opps, 13.30 yr, a = 52.942 ± 0.004 AU, q = 37.954 AU, i = 33.26°, H_V = 7.15, D = 110–247 km), and four q > 41 AU four-opposition worlds 2023 FR54 (3→4 opps, 8.08 yr, a = 42.541 AU, q = 41.117 AU, H_V = 6.43, D = 154–345 km), 2019 SJ289 (2→4 opps, 7.21 yr, a = 41.405 AU, q = 41.196 AU, i = 19.71°, H_V = 6.78, D = 131–292 km), 2014 HS210 (2→4 opps, 12.14 yr, a = 47.621 AU, q = 42.666 AU, H_V = 6.84, D = 127–285 km), and 2015 HL198 (2→4 opps, 11.23 yr, a = 44.360 AU, q = 41.049 AU, H_V = 6.71, D = 135–302 km)."
claim_type: precovery
kind: trans-neptunian-precovery
uat:
  - "Trans-Neptunian objects"
  - "Detached objects"
  - "Classical Kuiper belt objects"
  - "Orbit determination"
moving: true
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
affiliation: "Independent Researcher"
orcid: "0009-0007-9457-0096"
discovered_date: "2026-12-20"
viewer: solar-orbit
coords:
  ra_deg: 137.061411
  dec_deg: -3.184706
  epoch_mjd: 59294.119103
identifiers:
  - "2024 FZ26"
  - "K24F26Z"
  - "2016 AW401"
  - "K16Ae1W"
  - "2013 EG191"
  - "K13EJ1G"
  - "2023 FR54"
  - "K23F54R"
  - "2019 SJ289"
  - "K19SS9J"
  - "2014 HS210"
  - "K14HL0S"
  - "2015 HL198"
  - "K15HJ8L"
images:
  crosshair: false
  fov_arcsec: 13.9
  scale_label: "13.9″ × 13.9″ North-up East-left (0.262″/px)"
  cutout_label: "Ten archival CTIO/DECam (W84) precovery detections paired with blank orthogonal Legacy Survey DR10 reference sky and difference images, plus seven-object barycentric ecliptic orbits and dynamical (a, q) distribution"
  cutouts:
    - src: findings/assets/seven-multi-opp-detached-and-high-i-tnos-decam/single_epoch_high_i_and_bright.webp
      label: "Single-epoch W84 cutouts: 2024 FZ26 (2020 i, O−C 0.022″), 2016 AW401 (2021 i, 0.105″), 2013 EG191 (2019 g, 0.150″), and 2023 FR54 (2018 r, 0.038″) vs blank DR10 sky"
    - src: findings/assets/seven-multi-opp-detached-and-high-i-tnos-decam/two_epoch_2019_sj289_and_2014_hs210.webp
      label: "Two-epoch W84 cutouts: 2019 SJ289 (2018 g 0.037″, 2021 i 0.044″) and 2014 HS210 (2019 i 0.033″, 2021 r 0.100″) vs blank DR10 sky"
    - src: findings/assets/seven-multi-opp-detached-and-high-i-tnos-decam/two_epoch_2015_hl198.webp
      label: "Two-epoch W84 cutouts: 2015 HL198 (2016 r S9 0.100″, 2017 r N12 0.029″) vs blank DR10 i-band sky"
    - src: findings/assets/seven-multi-opp-detached-and-high-i-tnos-decam/orbits_overview.webp
      label: "Barycentric ecliptic orbits and dynamical (a, q) space for all seven TNOs showing high-i and q > 41 AU clusters"
summary_rows:
  - label: "Bright & High-i"
    value: "2024 FZ26 (H_V 6.23) · 2016 AW401 · 2013 EG191"
    dim: "2024 FZ26 4-opp (6.08 yr, 0.022″) · 2016 AW401 a 76.1 AU, i 36.35° · 2013 EG191 13.30 yr, i 33.26°"
  - label: "High-q Quartet"
    value: "2023 FR54 · 2019 SJ289 · 2014 HS210 · 2015 HL198"
    dim: "All 4-opp (q 41.05–42.67 AU, arcs 7.21–12.14 yr) · σ_a ↓1.3×–26.2×, σ_q ↓1.3×–50.7×"
  - label: "Astrometry"
    value: "10 W84 pixels · Indep Gaia3 WCS 1.8–15.0 mas"
    dim: "Joint RMS_1D 0.058″–0.101″ (χ²/dof 0.16–0.56) · new-pixel O−C 0.022″–0.150″ · timing ≤ 4.5 ms"
  - label: "Photometry (IAU HG)"
    value: "H_V 6.23 to 7.73 (G = 0.15)"
    dim: "Diameters D = 85–377 km across p_V = 0.20–0.04 (2024 FZ26: 169–377 km; 2023 FR54: 154–345 km)"
  - label: "Verification"
    value: "10 ADES 2022 PSVs · 7/7 CLEAN_NOVEL"
    dim: "0/168 shifted nulls · cold LOOOs ≤ 1.95σ · strict-public 0E/0W + MPC submit_psv_test HTTP 200 dry-run"
viewer_data:
  el:
    a: 76.107388
    e: 0.4769021
    i: 36.352789
    node: 294.629102
    peri: 221.838338
    M0: 359.690073
    n: 0.00148544
    epoch: 2461118.599650
  obs_jd:
    - 2457398.901771
    - 2457398.914551
    - 2457402.845321
    - 2457402.854171
    - 2457402.862271
    - 2457402.873061
    - 2457402.878481
    - 2457402.886581
    - 2457403.098091
    - 2457421.827641
    - 2457421.895171
    - 2457421.897881
    - 2457421.928401
    - 2457421.933851
    - 2457421.942051
    - 2459294.619903
    - 2461057.753099
    - 2461057.774378
    - 2461060.781990
    - 2461112.617783
    - 2461112.618234
    - 2461112.621616
    - 2461112.623353
    - 2461112.625478
    - 2461112.626356
    - 2461114.611333
    - 2461114.613487
    - 2461114.615609
    - 2461114.619919
    - 2461118.599650
    - 2461118.600068
    - 2461118.601354
    - 2461118.602223
    - 2461118.603516
    - 2461118.605643
    - 2461119.598466
    - 2461119.599343
    - 2461119.600188
    - 2461119.601060
    - 2461119.607089
    - 2461119.607509
    - 2461126.581447
    - 2461126.582322
    - 2461126.587035
    - 2461132.563143
    - 2461132.563561
    - 2461145.525166
    - 2461145.526022
    - 2461145.527318
    - 2461145.527772
    - 2461145.528189
    - 2461145.529067
    - 2461145.529927
    - 2461145.530801
    - 2461145.531225
    - 2461145.532513
    - 2461145.533794
    - 2461145.534245
    - 2461145.534664
  orbits_file: findings/code/seven-multi-opp-detached-and-high-i-tnos-decam/orbits.csv
  orbits:
    - { label: "2024 FZ26", a: 47.924187, e: 0.2838422, i: 7.780876, node: 301.543429, peri: 48.901057, color: "#f59e0b" }
    - { label: "2016 AW401", a: 76.107388, e: 0.4769021, i: 36.352789, node: 294.629102, peri: 221.838338, color: "#38bdf8" }
    - { label: "2013 EG191", a: 52.941786, e: 0.2831040, i: 33.258618, node: 20.637281, peri: 204.017674, color: "#a78bfa" }
    - { label: "2023 FR54", a: 42.540501, e: 0.0334589, i: 10.626773, node: 352.699520, peri: 345.969963, color: "#fb7185" }
    - { label: "2019 SJ289", a: 41.404961, e: 0.0050476, i: 19.705432, node: 337.939672, peri: 35.998499, color: "#34d399" }
    - { label: "2014 HS210", a: 47.620588, e: 0.1040399, i: 6.473406, node: 148.276343, peri: 76.243805, color: "#f97316" }
    - { label: "2015 HL198", a: 44.359531, e: 0.0746377, i: 4.298105, node: 111.578222, peri: 226.793802, color: "#22d3ee" }
reproduce:
  command: "python3 -I -W error findings/code/seven-multi-opp-detached-and-high-i-tnos-decam/verify.py"
  repo: null
  data_inputs: "Public CTIO/DECam (W84) full-CCD InstCal FITS via Legacy Survey DR10 (proposals 2014B-0404, 2019A-0305, 2020A-0399, 2021A-0149), live IAU MPC astrometry (269, 304, 568, 695, G37, T09, W84, X05), ESA Gaia DR3, Legacy Survey DR10, and IMCCE SkyBoT."
  files:
    - path: findings/code/seven-multi-opp-detached-and-high-i-tnos-decam/verify.py
      label: "Zero-dependency stdlib verifier checking pure LF, 4 WebPs, all 10 PSVs, 7 Keplerian r(epoch) identities, 221 residuals, Bowell HG photometry, viewer parity, and forensics"
    - path: findings/code/seven-multi-opp-detached-and-high-i-tnos-decam/orbits.csv
      label: "10-body barycentric orbital elements (>=6 decimals) and formal uncertainties for all seven TNOs"
    - path: findings/code/seven-multi-opp-detached-and-high-i-tnos-decam/catalog.csv
      label: "Per-object summary of oppositions, arcs, RMS, chi2/dof, uncertainty reductions, LOOOs, Bowell HG photometry, and diameters"
    - path: findings/code/seven-multi-opp-detached-and-high-i-tnos-decam/pixels.csv
      label: "All 10 Gaia DR3-anchored archival DECam (W84) precovery detections with independent WCS diffs, PSF, O-C, timing, and DR10 metadata"
    - path: findings/code/seven-multi-opp-detached-and-high-i-tnos-decam/residuals.csv
      label: "All 221 per-observation O-C residuals (211 live MPC + 10 archival DECam pixels) from 10-body barycentric fits"
    - path: findings/code/seven-multi-opp-detached-and-high-i-tnos-decam/diagnostics.json
      label: "Cold-start LOOOs, 9x9 raw sigma-map PSF proofs, 2024 FZ26 / 2023 FR54 / 2015 HL198 forensic notes, 0/168 shifted nulls, and anti-scoop ledger"
    - path: findings/code/seven-multi-opp-detached-and-high-i-tnos-decam/psvs/2024_FZ26_W84_2020_g1_ades2022.psv
      label: "Single-block ADES 2022 PSV: 2024 FZ26 W84 2020-02-14 i (N3, EXP 933586)"
    - path: findings/code/seven-multi-opp-detached-and-high-i-tnos-decam/psvs/2016_AW401_W84_2021_g1_ades2022.psv
      label: "Single-block ADES 2022 PSV: 2016 AW401 W84 2021-03-21 i (S3, EXP 975252)"
    - path: findings/code/seven-multi-opp-detached-and-high-i-tnos-decam/psvs/2013_EG191_W84_2019_g1_ades2022.psv
      label: "Single-block ADES 2022 PSV: 2013 EG191 W84 2019-06-06 g (N26, EXP 862559)"
    - path: findings/code/seven-multi-opp-detached-and-high-i-tnos-decam/psvs/2023_FR54_W84_2018_g1_ades2022.psv
      label: "Single-block ADES 2022 PSV: 2023 FR54 W84 2018-03-17 r (N24, EXP 731103)"
    - path: findings/code/seven-multi-opp-detached-and-high-i-tnos-decam/psvs/2019_SJ289_W84_2018_g2_ades2022.psv
      label: "Single-block ADES 2022 PSV: 2019 SJ289 W84 2018-09-03 g (S16, EXP 768280)"
    - path: findings/code/seven-multi-opp-detached-and-high-i-tnos-decam/psvs/2019_SJ289_W84_2021_g1_ades2022.psv
      label: "Single-block ADES 2022 PSV: 2019 SJ289 W84 2021-08-17 i (N25, EXP 1026141)"
    - path: findings/code/seven-multi-opp-detached-and-high-i-tnos-decam/psvs/2014_HS210_W84_2019_g2_ades2022.psv
      label: "Single-block ADES 2022 PSV: 2014 HS210 W84 2019-03-01 i (N14, EXP 828920)"
    - path: findings/code/seven-multi-opp-detached-and-high-i-tnos-decam/psvs/2014_HS210_W84_2021_g1_ades2022.psv
      label: "Single-block ADES 2022 PSV: 2014 HS210 W84 2021-02-21 r (S13, EXP 966993)"
    - path: findings/code/seven-multi-opp-detached-and-high-i-tnos-decam/psvs/2015_HL198_W84_2016_g2_ades2022.psv
      label: "Single-block ADES 2022 PSV: 2015 HL198 W84 2016-04-10 r (S9, EXP 536017)"
    - path: findings/code/seven-multi-opp-detached-and-high-i-tnos-decam/psvs/2015_HL198_W84_2017_g1_ades2022.psv
      label: "Single-block ADES 2022 PSV: 2015 HL198 W84 2017-04-06 r (N12, EXP 637741)"
credit:
  observed_by: "CTIO/DECam (W84; proposals 2014B-0404, 2019A-0305, 2020A-0399, 2021A-0149; A. Dey, A. Diaz, A. Hughes, A. Meisner, A. Pace, A. Prakash, A. Zenteno, D. Herrera, D. J. James, J. Carlin, L. Santana-Silva, M. Landriau, M. McNanna, S. Mau, Z. Slepian), Vera C. Rubin Observatory (X05), Subaru/HSC (T09), CFHT (568), KPNO (695), Lowell Discovery Telescope (G37), Las Campanas (304), and Las Cumbres (269) via IAU MPC"
  measured_by: "Public MPC astrometry as archived at IAU MPC; Gaia DR3-registered 2016–2021 archival CTIO/DECam (W84) astrometry by Nikhil Vinay Sharma"
  found_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent Researcher)"
data:
  survey: "CTIO/DECam (Legacy Survey DR10), Vera C. Rubin Observatory (IAU MPC), ESA Gaia DR3, and IMCCE SkyBoT"
  release: "Public archival DECam InstCal exposures, live MPC astrometry, Distant.txt, Unusual.txt, ITF, Gaia DR3, DR10, and SkyBoT as of 2026-12-20"
  usage_rules: "100% public archival data (Legacy Survey DR10 / NOIRLab, IAU MPC, ESA Gaia DR3, IMCCE SkyBoT)."
known_check:
  date: "2026-12-20"
  sources:
    - "Live MPC get-obs (ADES_DF + OBS80 across all 7 targets: 211 total obs; 0 of 10 claimed epochs in live MPC or RecentMPECs), exact OBS80 packed IDs verified verbatim (0 mismatches), fresh Distant.txt (10,320 orbits) and Unusual.txt (43,520 orbits) with 0 non-self hits < 180″ and 0 duplicate-designation risks across 23 live-MPC-adjudicated 0°–25° candidates (min sep 365.4″), plus live MPC ITF stream (8,932,081 lines; 0 hits within 600″ and ±2 d)"
    - "Live SkyDex main (98b79f4e) and PRs through #2598 (52/52 single-term code searches across all 7 unpacked/packed IDs, 10 coordinate pairs, and 10 exposure numbers: 0 precovery hits), Cerati PR #2200, 470-row GCT PyERFA orbital-pole/M0 scan (min RMS 304.1″–8,019.3″ vs 7.6″–34.6″ self-RMS), arXiv, Zenodo, OpenAlex, Crossref, ADS, and Rubin Community: 0 prior precovery claims"
    - "Live IMCCE SkyBoT 600″ topocentric queries (default and -filter=0) at W84 across all 10 epochs: 0 non-self interlopers within 15″ (nearest 90.9″)"
  result: "All 7 objects and all 10 archival DECam precovery pixels are novel and unclaimed."
reported_to: "not yet"
---

## Plain-language summary

Ten archival 2016–2021 Dark Energy Camera detections lock multi-year orbits for seven distant icy worlds beyond Neptune. The group spans bright dwarf-planet candidate 2024 FZ26, two steeply tilted outer worlds (2016 AW401 at 76.1 AU and 2013 EG191 at 52.9 AU), and four high-perihelion objects staying beyond 41 AU from the Sun.

## Introduction

Many trans-Neptunian objects (TNOs) recently recovered by the Vera C. Rubin Observatory and other wide-field surveys remain stuck on two- or three-opposition arcs with sizable orbital uncertainties. Mining public Dark Energy Camera (DECam; observatory code `W84`) exposures from 2016–2021 extends those arcs to 6–13 years, locking dynamical classes across bright dwarf candidates, steeply inclined worlds, and high-perihelion detached bodies.

## Methods

We inspected full-CCD public CTIO/DECam (`W84`) InstCal FITS frames via Legacy Survey DR10 across proposals `2014B-0404`, `2019A-0305`, `2020A-0399`, and `2021A-0149`. Each of the ten precovery detections was registered to proper-motion-propagated Gaia DR3 stars (`82–109` stars/CCD, leave-one-out `0.0105″–0.0187″`; independent live ESA Gaia DR3 WCS refits agree within `1.8–15.0 mas` and `≤ 4.53 ms` mid-exposure timing, with DECam `+0.53 s` shutter latency shifting positions by `≤ 0.46 mas`). Every detection passed orthogonal DR10 blank-sky checks, equalized shifted-orbit nulls (`0/24` blank false positives per target; `0/168` total), and topocentric `600″` IMCCE SkyBoT queries (`0` non-self interlopers `< 15″`; nearest `90.9″`). Ten split single-block ADES 2022 PSV files (one per distinct verbatim FITS observer list; pure LF) passed `archcheck --strict-public` (`0` errors, `0` warnings) and live MPC `submit_psv_test` HTTP 200 dry-run validation. Orbits were fit cold-start alongside 211 live MPC observations using a 10-body barycentric integrator with full leave-one-opposition-out (LOOO) validation.

## Results

All seven TNOs lock cleanly onto three- and four-opposition barycentric orbits spanning `6.08–13.30 yr` (`RMS_1D = 0.058″–0.101″`, `χ²/dof = 0.16–0.56`, seed branch shifts `≤ 0.84σ`, and all cold-start LOOO holdouts `≤ 1.95σ`, with new-pixel holdouts `≤ 1.11σ`). Formal semimajor-axis uncertainties shrink by `1.28×–26.19×` and perihelion uncertainties by `1.29×–50.66×`. Exact Bowell et al. (1989) IAU HG (`G = 0.15`) phase corrections on archival photometry yield `H_V = 6.23–7.73` (`D = 85–377 km` at `p_V = 0.20–0.04`), agreeing closely with natural-band DECam magnitudes.

|Object (Packed)|Opps (Arc)|Bary. a (AU)|q / Q (AU)|i (°)|New RMS / χ²/dof|H_MPC / H_V (D km)|
|:---|:---|:---|:---|:---|:---|:---|
|2024 FZ26 (`K24F26Z`)|3→4 (6.08 yr)|47.924 ± 0.005|34.321 / 61.53|7.78|0.015″ / 0.56|6.19 / 6.23 (169–377)|
|2016 AW401 (`K16Ae1W`)|2→3 (10.26 yr)|76.107 ± 0.009|39.812 / 112.40|36.35|0.075″ / 0.44|7.43 / 7.73 (85–189)|
|2013 EG191 (`K13EJ1G`)|2→3 (13.30 yr)|52.942 ± 0.004|37.954 / 67.93|33.26|0.106″ / 0.36|6.84 / 7.15 (110–247)|
|2023 FR54 (`K23F54R`)|3→4 (8.08 yr)|42.541 ± 0.004|41.117 / 43.96|10.63|0.027″ / 0.45|6.21 / 6.43 (154–345)|
|2019 SJ289 (`K19SS9J`)|2→4 (7.21 yr)|41.405 ± 0.002|41.196 / 41.61|19.71|0.029″ / 0.50|6.58 / 6.78 (131–292)|
|2014 HS210 (`K14HL0S`)|2→4 (12.14 yr)|47.621 ± 0.005|42.666 / 52.58|6.47|0.052″ / 0.22|6.51 / 6.84 (127–285)|
|2015 HL198 (`K15HJ8L`)|2→4 (11.23 yr)|44.360 ± 0.002|41.049 / 47.67|4.30|0.052″ / 0.16|6.42 / 6.71 (135–302)|

## Discussion

Three target-specific checks merit clear documentation. First, on `2024 FZ26` (`2020-02-14 W84 265s i`, `O−C = 0.022″`), the bright nearby Gaia `G = 20.00` field star lies `5.54″` SW (`ΔRA = −4.90″`, `ΔDec = −2.59″`) and subtracts cleanly with zero contamination; its raw `9×9` σ-map confirms a smooth multi-pixel seeing PSF (peak `3.30σ`, surrounded by six `1.57–2.90σ` pixels). Second, on `2023 FR54` (`2018-03-17 W84 71s r`, `O−C = 0.038″`), deep DR10 stacks show a faint red background galaxy `2.05″–2.22″` NE (`> 2 FWHM`, unseen in the `71 s r` science frame, zero contamination); because `2023 FR54` sits at aphelion (`M = 179.96°`, `e = 0.033`), the `3.06 → 8.08 yr` extension tightens `σ_a`/`σ_q` modestly (`1.28×`/`1.29×`) while collapsing barycentric velocity uncertainty `σ_v` by `8.96×` (`11.1×` under independent raw-ADES weights) and `σ_i` by `2.22×` (`2.27×` independent). Third, `2015 HL198`'s two exposures (`536017` on `2016-04-10`, CCD `S9`; `637741` on `2017-04-06`, CCD `N12`) share wide-field DECam pointings with `2015 HF199` (CCDs `S2` and `N11`, published separately in `three-four-opp-extreme-and-detached-tnos-decam`) but lie `287.6″` and `249.6″` away with zero overlap. For `2016 AW401` (`2021 i`) and `2014 HS210` (`2019 i`, `2021 r`), elevated same-band DR10 SNRs reflect expected self-stack inclusion while all orthogonal bands remain blank. All ten split single-block ADES 2022 PSVs pass `archcheck --strict-public` (`0E/0W`) and MPC `submit_psv_test` HTTP 200 dry-run validation and are held here as an archival SkyDex release pending MPC review queue submission.
