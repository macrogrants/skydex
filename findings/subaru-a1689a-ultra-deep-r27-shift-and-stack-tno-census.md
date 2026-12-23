---
id: subaru-a1689a-ultra-deep-r27-shift-and-stack-tno-census
name: "Subaru J131134-011025 (A1689A): Ultra-Faint Dual-Band Archival Subaru/Suprime-Cam (T09) Trans-Neptunian Object and r_50 = 27.19 Abell 1689 Shift-and-Stack Census"
short_description: "Uncatalogued faint archival Subaru/Suprime-Cam (T09) TNO and r_50 = 27.19 shift-and-stack census in Abell 1689"
claim: "A previously uncatalogued faint Trans-Neptunian Object, Subaru J131134-011025 (A1689A), discovered blindly via an ultra-deep dual-band (W-S-I+ and W-C-RC; 44 x 300 s = 3.62 hr; 0.2252 deg^2 across 10 tiles; 44-exposure 5-sigma r = 27.96, i = 27.61; empirical i_50 = 26.76-26.84, r_50 = 27.11-27.19; 1.10e11 trials) digital shift-and-stack search of archival 8.2m Subaru Telescope / Suprime-Cam (mpcCode T09) CADC imaging of Abell 1689 (program o09134, observers Y. Matsuda, T. Yamada, and E. Nakamura, May 23-24, 2009; beta_ecl = 5.8 deg, El = 134.7 deg), alongside calibrated >150 AU null surface-density limits (Sigma_95 = 20.5-22.6 deg^-2 at r = 26.35-26.85; Bowell horizons of 152-228 AU for 500 km Sednoids, 272-323 AU for 1,000 km dwarfs, and 2,424-2,564 AU for Planet Nine). Detected blindly at 17.84 sigma (T02) / 15.23 sigma (T10) (+9.75 sigma above global Track A REV_max = 8.089 sigma; SHUF = 0), A1689A is reduced via static sky-frame opposite-night subtraction before shifting (Method A), eliminating galaxy-wing trailing on N0b_I and N0_Rc to yield 5 clean native 0.2014 arcsec/px epochs over 1.060 d (N0a_I 8.1/10.8 sigma, N0b_I 7.7/13.1 sigma, N0_Rc 14.3/27.2 sigma, N1_I 7.5/13.9 sigma, N1_Rc 6.7/10.5 sigma in ap5/MF) plus blind 3rd-filter narrowband N-B-L711 (8 x 900 s) corroboration on both nights (N0 +3.24 sigma MF, N1 +4.11 sigma MF, combined +5.20 sigma MF, extending the span to 1.21 d). Across 22 clean blank-sky 300 s frames (N0a_I, N1_I, N1_Rc; excluding galaxy-wing epochs and edge frame SUPA0109986), 21/22 are positive (ap5), 22/22 positive (MF), 20/22 < 5 sigma ap5 (median 3.83 sigma ap5 / 5.78 sigma MF, L2O_min = 15.44 / 22.82 sigma, 0 cosmic rays). Recalibrated with full-CCD deg=2 Gaia DR3 WCS (15-30 stars/CCD, 3.4-8.5 mas RMS), 10-body JPL DE441 fits give 5-epoch bound (e <= 0.45) RMS_sky = 18.5 mas (chi2 = 1.91, cold-start LOEO 0.016-0.049 arcsec; strict 3-epoch blank-sky RMS = 12.3 mas) and strictly bound r_hel >= 36.2 AU (>5 sigma; 39.0-45.5 AU for e <= 0.45, 36.2-60+ AU for e < 0.995). Exhaustive global exclusions (d = 0.15-50 AU, including the El = 134.7 deg stationary-point window at r = 2.7-4.8 AU) reject classical MBAs (60.46 sigma), a <= 5 AU (49.45 sigma), Q <= 30 AU (33.14 sigma), a <= 25 AU (31.07 sigma; aphelion 94.36 sigma), and r_hel <= 29 AU (26.82 sigma; 10-29 AU 315.81 sigma), with the 3 blank-sky epochs alone rejecting all five regimes at 6.95-16.65 sigma. PS1 DR2 Method-A photometry gives i_PS1 = 25.27 +/- 0.08, r_PS1 = 25.54 +/- 0.08 (N0) / 26.09 +/- 0.16 (N1) (r - i = +0.35 N0, +0.65 +/- 0.22 N1; mild ~0.4-0.5 mag rotational modulation), Bowell H_i = 9.17-9.23, H_V = 10.23-10.43, and D = 24.4-59.8 km (p_V = 0.20-0.04). Zero prior claims were found across live SkyBoT, MPChecker (V <= 27.5), 1.60M MPCORB + 63 live get-obs DE440/441 fits, 8.94M MPC ITF (0 T09 obs in 2009), GCT-509+, SkyDex (595 PSVs), and o09134 literature. The archcheck --strict-public 0E/0W ADES 2022 T09 PSV is archived openly here (not submitted live to MPC)."
claim_type: new discovery
kind: trans-neptunian-object
uat:
  - "Trans-Neptunian objects"
  - "Classical Kuiper belt objects"
  - "Orbit determination"
  - "Astrometry"
moving: true
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
affiliation: "Independent Researcher"
orcid: "0009-0007-9457-0096"
discovered_date: "2026-12-23"
viewer: solar-orbit
coords:
  ra_deg: 197.8928270
  dec_deg: -1.1736859
  epoch_mjd: 54974.261873
identifiers:
  - "Subaru J131134-011025"
  - "A1689A"
images:
  crosshair: false
  fov_arcsec: 8.3
  scale_label: "8.3″ × 8.3″ native 0.2014″/px 8.2m Subaru/Suprime-Cam (T09) cutouts"
  cutout_label: "Five-epoch Subaru/Suprime-Cam Method-A cutouts, 22-frame blank-sky single-exposure SNRs, DE441 O-C residuals and photometry, global dynamical exclusions, and the Abell 1689 r_50 = 27.19 ultra-deep shift-and-stack census"
  cutouts:
    - src: findings/assets/subaru-a1689a-ultra-deep-r27-shift-and-stack-tno-census/subaru_a1689a_cutouts_and_diagnostics.webp
      label: "Subaru J131134-011025 (A1689A): 5-epoch Science, opposite-night static Reference, and sky-frame subtracted Difference cutouts (Method A), 22 clean blank-sky single-exposure SNRs, DE441 O-C residuals (18.5 mas) and dual-band/NB711 photometry, and exhaustive global DE441 exclusion profile"
    - src: findings/assets/subaru-a1689a-ultra-deep-r27-shift-and-stack-tno-census/abell1689_r27_census_and_limits.webp
      label: "Abell 1689 (o09134) 10-tile mosaic (0.2252 deg^2, 44x300 s = 3.62 hr), empirical completeness curves (r_50 = 27.11-27.19) and raw-pixel injections, global REAL/REV/SHUF SNR distribution across 1.10e11 trials, and calibrated >150 AU Sigma_95 upper limits with Bowell HG horizons"
summary_rows:
  - label: "Subaru J131134-011025 (A1689A)"
    value: "2n (1.060 d; 1.21 d w/ NB711) · 5 ep · r_hel ≥ 36.2 AU"
    dim: "Rep. bound KBO r_hel = 39.06 AU, i = 5.85° · DE441 5-ep RMS = 18.5 mas (LOEO 0.016″–0.049″) · 3-ep blank-sky RMS = 12.3 mas"
  - label: "Photometry, Single-Frame & 3rd Filter"
    value: "i_PS1 = 25.27 ± 0.08 · r_PS1 = 25.54 / 26.09 · NB711 +5.20σ"
    dim: "22 blank frames: 21/22 pos (ap5), 22/22 pos (MF), 20/22 < 5σ ap5 (med 3.83σ/5.78σ, L2O 15.4σ/22.8σ, 0 CRs) · H_V = 10.23–10.43 (24–60 km)"
  - label: "Exhaustive Global Exclusions (0.15–50 AU)"
    value: "MBA 60.5σ · a≤5 49.5σ · Q≤30 33.1σ · a≤25 31.1σ · r≤29 26.8σ"
    dim: "Includes El = 134.7° stationary-pt window (r = 2.7–4.8 AU) · Strict 3 blank-sky epochs alone reject all five at 6.95σ–16.65σ"
  - label: "Abell 1689 Ultra-Deep >150 AU Census"
    value: "r_50 = 27.11–27.19 (44-exp 5σ r = 27.96) · 0 det > 150 AU"
    dim: "0.2252 deg² · Σ_95 = 20.5–22.6 deg⁻² (r = 26.35–26.85) · 500 km Sednoid 152–228 AU · 1,000 km dwarf 272–323 AU · Planet Nine 2,424–2,564 AU"
  - label: "Prior Claims & Archival ADES Bundle"
    value: "0 prior claims · 1 Subaru (T09) PSV (5 rows) · archcheck 0E/0W"
    dim: "SkyBoT + MPChecker + 1.60M MPCORB (63 live DE441 fits) + 8.94M ITF (0 T09 obs in 2009) + GCT-509+ + SkyDex clear · SkyDex-only release"
viewer_data:
  el:
    a: 70.858
    e: 0.45005
    i: 5.846
    node: 112.852
    peri: 78.167
    M0: 2.377
    n: 0.00165354
    epoch: 2454974.762639
  obs_jd:
    - 2454974.761873
    - 2454974.793042
    - 2454974.831593
    - 2454975.776687
    - 2454975.821631
  orbits_file: findings/code/subaru-a1689a-ultra-deep-r27-shift-and-stack-tno-census/orbits.csv
  orbits:
    - { label: "Subaru J131134-011025 (A1689A, rep. KBO)", a: 70.858, e: 0.45005, i: 5.846, node: 112.852, peri: 78.167, color: "#2563eb" }
reproduce:
  command: "python3 -I -W error findings/code/subaru-a1689a-ultra-deep-r27-shift-and-stack-tno-census/verify.py"
  repo: null
  data_inputs: "Public CADC SUBARUCADC 8.2m Subaru Telescope / Suprime-Cam (mpcCode T09) archival imaging from program o09134 (field Abell 1689, observers Y. Matsuda, T. Yamada, E. Nakamura, May 23-24, 2009; W-S-I+, W-C-RC, and N-B-L711), ESA Gaia DR3, Pan-STARRS1 DR2, Legacy Survey DR10, JPL DE441, IMCCE SkyBoT, and live IAU MPC catalogs (Distant.txt, Unusual.txt, MPCORB.DAT.gz, get-obs, itf.txt.gz, WAMO)."
  files:
    - path: findings/code/subaru-a1689a-ultra-deep-r27-shift-and-stack-tno-census/verify.py
      label: "Zero-dependency stdlib verifier checking pure LF, both WebP figures (<= 148 KB), archcheck 0E/0W ADES 2022 T09 PSV integrity and pixel parity, Keplerian identities, Bowell HG diameters, viewer parity, and clean public metadata"
    - path: findings/code/subaru-a1689a-ultra-deep-r27-shift-and-stack-tno-census/orbits.csv
      label: "Representative bound KBO (e <= 0.45) 10-body JPL DE441 barycentric orbital elements for short-arc Subaru J131134-011025 (A1689A; 1.060 d)"
    - path: findings/code/subaru-a1689a-ultra-deep-r27-shift-and-stack-tno-census/catalog.csv
      label: "Consolidated summary of arcs, photometry, 5-epoch and 3-epoch blank-sky DE441 fits, LOEO holdouts, exhaustive global exclusions, NB711 corroboration, and Bowell IAU HG diameters"
    - path: findings/code/subaru-a1689a-ultra-deep-r27-shift-and-stack-tno-census/pixels.csv
      label: "All 5 Gaia DR3-calibrated Subaru/Suprime-Cam (T09) Method-A sky-frame astrometric and photometric epochs with DE441 O-C residuals"
    - path: findings/code/subaru-a1689a-ultra-deep-r27-shift-and-stack-tno-census/diagnostics.json
      label: "Complete verification ledger: Abell 1689 r_50 = 27.19 census and >150 AU limits, 22-frame blank-sky statistics, N-B-L711 corroboration, full-CCD Gaia DR3 WCS, global DE441 exclusions, and live anti-scoop clearance"
    - path: findings/code/subaru-a1689a-ultra-deep-r27-shift-and-stack-tno-census/psvs/A1689A_T09_ades2022.psv
      label: "Clean ADES 2022 PSV for Subaru J131134-011025 (A1689A; 5 Subaru T09 rows, 2 nights, 1.060 d, W-S-I+ and W-C-RC; archcheck --strict-public 0E/0W; SkyDex-only)"
known_check:
  date: "2026-12-23"
  sources:
    - "IMCCE SkyBoT (-loc=T09 and 568, -filter=0, r = 15'; both nights) and live MPC MPChecker (oc=T09, V <= 27.5, r = 15'; both nights)"
    - "Live IAU MPC Distant.txt (10,382), Unusual.txt (43,551), streamed MPCORB.DAT.gz (1,603,515 orbits; 9,566 a > 20 AU 360-deg swept), plus 63 live get-obs 10-body DE440/441 joint N-body fits"
    - "Streamed 8,938,099-line MPC Isolated Tracklet File (itf.txt.gz; 0 T09 observations in all of 2009) and live MPC WAMO API"
    - "Live GCT-509+ catalog (509 orbits 360-deg swept, 4,400 PSV rows), SkyDex archive (595 PSVs), and o09134 / Abell 1689 / Matsuda et al. (2010) literature"
  result: "Zero prior claims, zero matching known bodies, and zero viable 1-opp/2-opp precovery linkages across all live SkyBoT, MPChecker, MPCORB, 63 joint DE440/441 fits, 8.94M-line ITF, GCT-509+, SkyDex, and literature checks."
credit:
  observed_by: "Archival 8.2m Subaru Telescope / Suprime-Cam (mpcCode T09) CADC SUBARUCADC imaging from program o09134 (field Abell 1689, May 23-24, 2009; observers Y. Matsuda, T. Yamada, and E. Nakamura; Matsuda et al. 2010, MNRASL 403, L54)"
  measured_by: "Blind digital shift-and-stack discovery, static sky-frame opposite-night subtraction, full-CCD deg=2 Gaia DR3 WCS astrometry, Pan-STARRS1 DR2 aperture photometry, and JPL DE441 orbit determination by Nikhil Vinay Sharma"
  found_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent Researcher)"
data:
  survey: "8.2m Subaru/Suprime-Cam (T09, CADC SUBARUCADC program o09134), ESA Gaia DR3, Pan-STARRS1 DR2, Legacy Survey DR10, JPL DE441, IAU MPC, and IMCCE SkyBoT"
  release: "Public CADC SUBARUCADC archive (May 23-24, 2009), live MPC catalogs through 2026-12-23 UTC, Gaia DR3, PS1 DR2, and Legacy Survey DR10"
---

## Summary

We report **`Subaru J131134-011025` (`A1689A`)**, an uncatalogued ultra-faint Trans-Neptunian Object discovered blindly in a dual-band (`W-S-I+` + `W-C-RC`) shift-and-stack census of **`Abell 1689`** using archival `8.2m` **Subaru Telescope / Suprime-Cam (`T09`)** imaging (`CADC SUBARUCADC` **`o09134`**, May 23–24, 2009; observers Y. Matsuda, T. Yamada, E. Nakamura; `β_ecl = 5.8°`, `El = 134.7°`). Stacking `44 × 300 s = 3.62 hr` (`0.2252 deg²`, `0.46″–0.88″` seeing) reaches `44`-exp `5σ r = 27.96` (`i = 27.61`) and empirical `r_50 = 27.11–27.19`, detecting **`A1689A`** at `17.84σ` (`+9.75σ` above global `Track A REV_max = 8.089σ`, `SHUF = 0`) with `0` genuine `>150 AU` detections. Static sky-frame subtraction (`Method A`) yields `5` native `0.2014″/px` epochs (`1.060 d`; DE441 `RMS_sky = 18.5 mas`, `r_hel >= 36.2 AU`), corroborated blindly in narrowband `N-B-L711` (`+5.20σ`, `1.21 d` span). Its `archcheck --strict-public` `0E/0W` ADES 2022 `T09` PSV is archived here (not submitted live to MPC).

## Archival Data and Methods

We searched `44` `SUBARUCADC` exposures (`24` `W-S-I+`, `20` `W-C-RC`; `13,024 s`) across `10` tiles (`0.2252 deg²`, `72.95%` unmasked) over `1.10 × 10¹¹` velocity trials (`Track A` KBO/Sednoid + `Track B` `>150 AU`), calibrated with `REV`/`SHUF` null controls and raw-pixel injections (`9/14` recovered; `6/6` on `250–1,000 AU`).

Timestamps use mid-exposures `MJD_mid = 0.5×(MJD-STR+MJD-END)`. Chip `EXT3` was tied to **Gaia DR3** (`ruwe <= 1.4`, `2016.0→2009.39`) via full-CCD `deg=2` WCS (`15–30` stars/CCD, `3.4–8.5 mas` RMS), with `r = 5 px` (`1.01″`) photometry calibrated to **Pan-STARRS1 DR2** (cross-checked at `r = 3.5 px`). Because `N0b_I` and `N0_Rc` cross a background galaxy wing (`Ref = +16.8σ, +38.1σ`), opposite-night sky-frame subtraction *before* shifting (`Method A`) cancels it cleanly without trailing dipoles. Orbits use 10-body JPL DE441 (`T09`, `UTC→TDB`, LTT-exact) and Bowell `HG` (`G = 0.15`).

## Results

`A1689A` is detected across all `5` epochs (`pixels.csv`): `N0a_I` (`8.1σ ap5 / 10.8σ MF`), `N0b_I` (`7.7σ / 13.1σ`), `N0_Rc` (`14.3σ / 27.2σ`), `N1_I` (`7.5σ / 13.9σ`), and `N1_Rc` (`6.7σ / 10.5σ`). Across the `22` clean blank-sky `300 s` exposures (`N0a_I, N1_I, N1_Rc`, excluding galaxy-wing epochs and edge frame `SUPA0109986`), `21/22` are positive (`ap5`), `22/22` positive (`MF`), and `20/22 < 5σ` in `ap5` (`med = 3.83σ ap5 / 5.78σ MF`, `L2O_min = 15.44σ / 22.82σ`, `0` CRs). Blind archival `8 × 900 s` `N-B-L711` (711 nm) exposures recover `A1689A` on both nights (`N0 = +3.24σ MF`, `N1 = +4.11σ MF`, combined `+5.20σ MF`, span `1.21 d`).

| Property | 5-Epoch Method A (`N0a_I..N1_Rc`) | Strict 3-Epoch Blank Sky (`N0a_I, N1_I, N1_Rc`) |
| :--- | :--- | :--- |
| DE441 Bound (`e <= 0.45`) `RMS_sky` | `18.5 mas` (`χ² = 1.91`; LOEO `0.016″–0.049″`) | `12.3 mas` (`χ² = 0.50`; `r_hel = 41.65 AU`) |
| Distance / Inclination | `r_hel >= 36.2 AU` (`>5σ`; rep. `39.06 AU`, `i = 5.85°`) | `r_hel = 41.65 AU`, `i = 5.92°` |
| Photometry & Bowell `HG` | `i_PS1 = 25.27 ± 0.08`, `r_PS1 = 25.54 (N0) / 26.09 (N1)` | `H_i = 9.17–9.23`, `H_V = 10.23–10.43`, `D = 24–60 km` |
| Global Exclusions (`0.15–50 AU`) | MBA `60.5σ`, `a<=5` `49.5σ`, `Q<=30` `33.1σ`, `a<=25` `31.1σ`, `r<=29` `26.8σ` | MBA `16.7σ`, `a<=5` `13.4σ`, `Q<=30` `8.7σ`, `a<=25` `8.1σ`, `r<=29` `7.0σ` |

Method-A colors (`r − i = +0.35` N0, `+0.65 ± 0.22` N1) and `~0.4–0.5 mag` dimming (`i = 25.05→25.32→25.44`, `r = 25.54→26.09`) fit a normal KBO with mild rotational modulation. Zero `> 150 AU` detections set `Σ_95 = 20.5–22.6 deg⁻²` (`150–1,000 AU`, `r = 26.35–26.85`; `24.3 deg⁻²` at `r = 27.15`), with Bowell horizons at `r_50 = 27.13–27.19` of `152–228 AU` (`500 km` Sednoids, `p_V = 0.04–0.20`), `272–323 AU` (`1,000 km` dwarfs, `p_V = 0.10–0.20`), and `2,424–2,564 AU` (`3 R_⊕` Planet Nine, `p_V = 0.40–0.50`).

## Validation and Prior-Claim Audit

- **Dynamical bounds & caveats:** On this `1.06 d` arc, profile-likelihood DE441 scans prove `r_hel >= 36.2 AU` (`> 5σ`), spanning `39.0–45.5 AU` (`e <= 0.45`) and `36.2–60+ AU` (`e < 0.995`; `orbits.csv` and `viewer_data` show a representative `e <= 0.45` KBO orbit). At `El = 134.7°`, inner stationary-point orbits (`r = 2.7–4.8 AU`) set the global minima (`26.8σ–60.5σ` on `5` epochs; `7.0σ–16.7σ` on `3` blank epochs), while outer sub-regimes are rejected even more strongly (`10–29 AU`: `315.8σ`; aphelion `a <= 25 AU` Centaurs: `94.4σ`). A `±90 d` CADC/ESO search found `0` 3rd-night exposures covering `A1689A`.
- **Anti-scoop (`2026-12-23`):** Zero prior claims were found across live SkyBoT (`T09`/`568`, `15′`), MPChecker (`V <= 27.5`), `1,603,515` streamed `MPCORB` orbits (`9,566` `a > 20 AU` `360°`-swept) + `63` live `get-obs` DE440/441 joint fits (`0` linkages), `8,938,099` MPC ITF lines (`0` `T09` obs in 2009) + WAMO, `GCT-509+`, SkyDex (`595` PSVs), and `o09134` literature (Matsuda et al. 2010 studied `z = 4.86` galaxies only).

## Discussion and Attribution

Archival imaging originates from **8.2m Subaru/Suprime-Cam (`T09`)** `CADC SUBARUCADC` program **`o09134`** (`Abell 1689`, May 23–24, 2009; observers **Y. Matsuda, T. Yamada, and E. Nakamura**; Matsuda et al. 2010, MNRASL 403, L54), recalibrated to **Gaia DR3** and **Pan-STARRS1 DR2**. Because this is a short single-opposition arc, `A1689A` was not submitted live to MPC; its `archcheck --strict-public` `0E/0W` ADES 2022 `T09` PSV (`5` rows, `rms_1d = 17.3 mas`) is released openly with `verify.py` for future recovery.
