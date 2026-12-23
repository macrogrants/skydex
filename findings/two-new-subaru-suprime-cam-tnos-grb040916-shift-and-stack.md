---
id: two-new-subaru-suprime-cam-tnos-grb040916-shift-and-stack
name: "Subaru J230220-053130 (GRB04A) and Subaru J230232-053939 (GRB04B): Two Faint Multi-Filter Archival Subaru/Suprime-Cam (T09) Trans-Neptunian Objects in GRB040916"
batch_count: 2
short_description: "Two faint uncatalogued archival Subaru/Suprime-Cam (T09) TNOs found via shift-and-stack in GRB040916 (o04123)"
claim: "Two previously uncatalogued faint Trans-Neptunian Objects discovered blindly via an ultra-deep (i_50 = 26.21, r_50 ~ 26.51, 32-exposure 5-sigma = 26.82; 9.05e11 trials) digital shift-and-stack search of archival 8.2m Subaru Telescope / Suprime-Cam (mpcCode T09) CADC imaging of GRB040916 (program o04123, PI G. Kosugi / NAOJ, Sep 2004, beta_ecl = +0.62 deg, El = 159.3 deg), recalibrated with full-CCD deg=2 Gaia DR3 WCS (49-61 stars/CCD, 15-46 mas RMS), exact raw-header mid-exposure timestamps MJD_mid = 0.5*(MJD-STR+MJD-END), and Pan-STARRS1 DR2 / Tonry+ (2012) V_J photometry. Subaru J230220-053130 (GRB04A) is tracked across 3 nights (4.251 d), 8 epochs, 31 clean exposures (excluding bad-pixel frames SUPA0034482 and SUPA0034975), 2 CCDs (EXT2 -> EXT1), and 3 filters (V_J + R_c + i'), with i_PS1 = 24.84 +/- 0.04 (5-epoch RMS 0.04 mag), V_J = 25.60 +/- 0.07, V_J - i_PS1 = +0.76 +/- 0.08, N0_Rc = 25.45 vs N1_Rc = 24.89 (0.56 mag brightening, likely rotational lightcurve), Bowell IAU HG H_i = 8.46, H_V = 9.22 (D = 43-95 km for p_V = 0.20-0.04), free DE441 RMS_sky = 48.9 mas, representative bound KBO (e <= 0.45) RMS_sky = 53.4 mas (r_hel = 43.00 AU, Delta = 42.00 AU, a = 44.36 AU, q = 24.39 AU, i = 0.69 deg), and cold-start LONO N0+N1 -> unseen N2_i / N2_V = 0.443 arcsec (1.14 sigma) / 0.409 arcsec (1.33 sigma); Night 3 is quarantined due to a 105.9-sigma static source 3.42 arcsec away and the EXT 3/4/5/6 chip gap. Subaru J230232-053939 (GRB04B) is tracked across 2 nights (2.305 d), 5 epochs, and 2 filters (R_c + i'), with 17/17 positive 200 s i' frames (15/17 < 5 sigma in r=5 px aperture, median 3.20 sigma, max 5.48 sigma; 4.49 sigma Gaussian MF) stacking to 13.97 sigma (ap5) / 18.25 sigma (MF), L2O_min = 11.91 sigma, drop_top3 = 10.87 sigma, chi2_red = 1.08, 0 cosmic rays, independent N0_Rc (6.84 sigma MF) and N1_Rc (6.80 sigma MF) detections, i_PS1 = 25.29 +/- 0.08, r_PS1 = 25.63 +/- 0.16 (r - i = +0.34 +/- 0.18), H_i = 9.36, H_V = 9.85 (D = 32-71 km), free DE441 RMS_sky = 94.7 mas, and representative bound KBO RMS_sky = 157.3 mas (r_hel = 38.77 AU, i = 7.94 deg); Night 2 lay +0.66 to +3.26 arcmin East of the mosaic and Night 3 hit the EXT 3/4 gap. Both strongly reject a <= 5 AU (>= 190 sigma), r <= 29 AU (>= 656 sigma), and Q <= 30 AU (>= 915 sigma), while extreme aphelion Centaurs (a <= 25 AU) remain open (< 3 sigma: 2.16 sigma for GRB04A, 2.13 sigma vs bound for GRB04B) on short 2.3-4.3 d arcs. Zero prior claims were found across live SkyBoT, MPChecker, 9,646 MPC outer-SS objects, 116 live get-obs joint DE441 fits, 8.94M-line MPC ITF, SkyDex, and o04123 literature (noting ssd-api.jpl.nasa.gov timed out under strict TLS). Both archcheck 0E/0W ADES 2022 T09 PSVs are archived openly here (not submitted live to MPC)."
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
  ra_deg: 345.5840708
  dec_deg: -5.5250395
  epoch_mjd: 53264.291170
identifiers:
  - "Subaru J230220-053130"
  - "GRB04A"
  - "Subaru J230232-053939"
  - "GRB04B"
images:
  crosshair: false
  fov_arcsec: 8.3
  scale_label: "8.3″ × 8.3″ native 0.201″/px 8.2m Subaru/Suprime-Cam (T09) cutouts"
  cutout_label: "Multi-night, multi-filter Subaru/Suprime-Cam cutouts, single-exposure SNR diagnostics, DE441 O-C residuals, Gaia DR3 WCS calibration, ultra-deep shift-and-stack limits, and dynamical orbit-family rejections for GRB04A and GRB04B"
  cutouts:
    - src: findings/assets/two-new-subaru-suprime-cam-tnos-grb040916-shift-and-stack/subaru_grb04a_3night_cutouts.webp
      label: "Subaru J230220-053130 (GRB04A): 3-night, 8-epoch V_J+R_c+i' cutouts and blank off-epoch references, Gaia DR3 DE441 O-C residuals (48.9 mas free / 53.4 mas bound), and 3-filter PS1 DR2 / Tonry+2012 photometry"
    - src: findings/assets/two-new-subaru-suprime-cam-tnos-grb040916-shift-and-stack/subaru_grb04b_2night_cutouts.webp
      label: "Subaru J230232-053939 (GRB04B): 2-night, 5-epoch R_c+i' cutouts and blank off-epoch references, all 17x200 s i' single-exposure SNRs (17/17 positive, 15/17 < 5 sigma ap5, stack 13.97 sigma ap5 / 18.25 sigma MF), and DE441 O-C residuals"
    - src: findings/assets/two-new-subaru-suprime-cam-tnos-grb040916-shift-and-stack/grb040916_depth_wcs_and_exclusions.webp
      label: "Full-CCD deg=2 Gaia DR3 WCS RMS across all 13 epochs (49-61 stars/CCD), GRB040916 empirical shift-and-stack depth and >150 AU surface-density limits, and DE441 orbit-family rejections (noting a <= 25 AU aphelion Centaur < 3 sigma open)"
summary_rows:
  - label: "Subaru J230220-053130 (GRB04A)"
    value: "3n (4.251 d) · 8 ep · V_J+R_c+i' · r = 43.00 AU · i = 0.69°"
    dim: "i_PS1 = 24.84 ± 0.04 · V_J = 25.60 ± 0.07 (V−i = +0.76 ± 0.08) · H_V = 9.22 (43–95 km) · RMS_sky = 48.9 / 53.4 mas · LONO N2 = 0.41″–0.44″"
  - label: "Subaru J230232-053939 (GRB04B)"
    value: "2n (2.305 d) · 5 ep · R_c+i' · r = 38.77 AU · i = 7.94°"
    dim: "17/17 pos (15/17 < 5σ ap5, med 3.20σ), Stack 13.97σ ap5 / 18.25σ MF · i_PS1 = 25.29 ± 0.08 (r−i = +0.34 ± 0.18) · H_V = 9.85 (32–71 km)"
  - label: "Ultra-Deep Search & >150 AU Census"
    value: "i_50 = 26.21 · r_50 ≈ 26.51 · 0 det > 150 AU"
    dim: "32-exp 5σ = 26.82 · Σ_95(1,000 AU, i=26.0) = 36.50 deg⁻² · 500 km Sednoid 129–193 AU · Planet Nine 1,904–2,013 AU"
  - label: "Dynamical Bounds & Prior Claims"
    value: "a ≤ 5 / r ≤ 29 / Q ≤ 30 rej ≥ 190–2,541σ · 0 prior claims"
    dim: "Aphelion Centaur a ≤ 25 AU open (< 3σ: 2.16σ / 2.13σ) · 160 SkyBoT + 175 MPChecker + 9,646 MPC + 116 DE441 fits + 8.94M ITF clear"
  - label: "Archival ADES 2022 Bundle"
    value: "2 Subaru (T09) PSVs · 13 rows · archcheck 0E/0W"
    dim: "Full-CCD deg=2 Gaia DR3 WCS + PS1 DR2 / Tonry+2012 photometry · SkyDex open archival release (not submitted live to MPC)"
viewer_data:
  el:
    a: 44.355
    e: 0.45005
    i: 0.687
    node: 288.278
    peri: 169.737
    M0: 299.628
    n: 0.00333873
    epoch: 2453264.742301
  obs_jd:
    - 2453264.741558
    - 2453264.791169
    - 2453264.916056
    - 2453267.021247
    - 2453267.036164
    - 2453267.060826
    - 2453268.791433
    - 2453268.992743
  orbits_file: findings/code/two-new-subaru-suprime-cam-tnos-grb040916-shift-and-stack/orbits.csv
  orbits:
    - { label: "Subaru J230220-053130 (GRB04A, rep. KBO)", a: 44.355, e: 0.45005, i: 0.687, node: 288.278, peri: 169.737, color: "#2563eb" }
    - { label: "Subaru J230232-053939 (GRB04B, rep. KBO)", a: 70.434, e: 0.45005, i: 7.938, node: 341.741, peri: 358.612, color: "#ea580c" }
reproduce:
  command: "python3 -I -W error findings/code/two-new-subaru-suprime-cam-tnos-grb040916-shift-and-stack/verify.py"
  repo: null
  data_inputs: "Public CADC SUBARUCADC 8.2m Subaru Telescope / Suprime-Cam (mpcCode T09) archival exposures from program o04123 (field GRB040916, PI G. Kosugi / NAOJ, Sep-Oct 2004), ESA Gaia DR3, Pan-STARRS1 DR2, Legacy Survey DR10, JPL DE441, IMCCE SkyBoT, and live IAU MPC catalogs (Distant.txt, Unusual.txt, MPCORB.DAT.gz, get-obs, itf.txt.gz, WAMO)."
  files:
    - path: findings/code/two-new-subaru-suprime-cam-tnos-grb040916-shift-and-stack/verify.py
      label: "Zero-dependency stdlib verifier checking pure LF, 3 WebPs (<= 148 KB), both archcheck 0E/0W ADES 2022 T09 PSVs, Keplerian identities, Bowell HG diameters, viewer parity, and CSV/JSON/MD consistency"
    - path: findings/code/two-new-subaru-suprime-cam-tnos-grb040916-shift-and-stack/orbits.csv
      label: "Representative bound KBO (e <= 0.45) 10-body JPL DE441 barycentric orbital elements for short-arc GRB04A (4.251 d) and GRB04B (2.305 d)"
    - path: findings/code/two-new-subaru-suprime-cam-tnos-grb040916-shift-and-stack/catalog.csv
      label: "Consolidated summary of arcs, CCDs, PS1 DR2 / Tonry+2012 photometry, DE441 orbits, LONO/LOEO holdouts, dynamical rejections, and Bowell IAU HG diameters"
    - path: findings/code/two-new-subaru-suprime-cam-tnos-grb040916-shift-and-stack/pixels.csv
      label: "All 13 Gaia DR3-calibrated Subaru/Suprime-Cam (T09) astrometric and photometric epochs across GRB04A (8) and GRB04B (5) with DE441 O-C residuals"
    - path: findings/code/two-new-subaru-suprime-cam-tnos-grb040916-shift-and-stack/diagnostics.json
      label: "Complete verification ledger: shift-and-stack depth and >150 AU census limits, full-CCD Gaia DR3 WCS calibration, 17-exposure sub-threshold statistics, LONO/LOEO holdouts, Night-2/3 footprint limits, and live anti-scoop clearance"
    - path: findings/code/two-new-subaru-suprime-cam-tnos-grb040916-shift-and-stack/psvs/GRB04A_T09_ades2022.psv
      label: "Clean ADES 2022 PSV for Subaru J230220-053130 (GRB04A; 8 Subaru T09 rows, 3 nights, 4.251 d, V_J+R_c+i'; archcheck --strict-public 0E/0W; SkyDex-only)"
    - path: findings/code/two-new-subaru-suprime-cam-tnos-grb040916-shift-and-stack/psvs/GRB04B_T09_ades2022.psv
      label: "Clean ADES 2022 PSV for Subaru J230232-053939 (GRB04B; 5 Subaru T09 rows, 2 nights, 2.305 d, R_c+i'; archcheck --strict-public 0E/0W; SkyDex-only)"
known_check:
  date: "2026-12-23"
  sources:
    - "IMCCE SkyBoT (-loc=T09 and 568, -filter=0, r = 15'; 160 objects across 4 epochs) and live MPC MPChecker (oc=T09, V <= 27.0, r = 15'; 175 objects)"
    - "Live IAU MPC Distant.txt (10,376), Unusual.txt (43,543), streamed MPCORB.DAT.gz (1,602,980; 9,646 outer-SS objects), plus 116 live get-obs joint DE441 N-body fits on 1-opp/2-opp TNOs"
    - "Streamed 8,940,929-line MPC Isolated Tracklet File (itf.txt.gz; 0 Sep-Oct 2004 T09 obs) and live MPC WAMO API"
    - "SkyDex catalog (761 orbits, 593 PSVs) and o04123 / 2001-2010 Subaru Suprime-Cam TNO literature (noting ssd-api.jpl.nasa.gov read-timed-out at 30 s under strict TLS)"
  result: "Zero prior claims for either object across all live SkyBoT, MPChecker, MPC catalog, 116 joint DE441 linkage fits (refuting spurious 2-day linkages 2020 VL40 and 2016 RK107), 8.94M-line ITF, SkyDex, and literature checks."
credit:
  observed_by: "Archival 8.2m Subaru Telescope / Suprime-Cam (mpcCode T09) CADC SUBARUCADC imaging from program o04123 (field GRB040916, PI G. Kosugi / NAOJ; observers N. Kawai and G. Kosugi, Sep-Oct 2004)"
  measured_by: "Blind digital shift-and-stack discovery, full-CCD deg=2 Gaia DR3 WCS astrometry, Pan-STARRS1 DR2 and Tonry+ (2012) V_J aperture photometry, and DE441 orbit determination by Nikhil Vinay Sharma"
  found_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent Researcher)"
data:
  survey: "8.2m Subaru/Suprime-Cam (T09, CADC SUBARUCADC program o04123), ESA Gaia DR3, Pan-STARRS1 DR2, Legacy Survey DR10, JPL DE441, IAU MPC, and IMCCE SkyBoT"
  release: "Public CADC SUBARUCADC archive (Sep-Oct 2004), live MPC catalogs through 2026-12-23 UTC, Gaia DR3, PS1 DR2, and Legacy Survey DR10"
---

## Summary

We report two uncatalogued faint Trans-Neptunian Objects found blindly via ultra-deep (`i_50 = 26.21`, `r_50 ≈ 26.51`, `32`-exp `5σ = 26.82`) shift-and-stack imaging from `8.2m` **Subaru/Suprime-Cam (`T09`)** (`o04123`, `GRB040916`, PI G. Kosugi / NAOJ; Sep 2004, `β_ecl = +0.62°`, `El = 159.3°`). **`Subaru J230220-053130` (`GRB04A`)** spans **3 nights (`4.251 d`)**, `8` epochs, and `3` filters (`V_J+R_c+i'`): `i_PS1 = 24.84 ± 0.04`, Tonry+2012 `V_J = 25.60 ± 0.07` (`V_J−i_PS1 = +0.76 ± 0.08`, `H_V = 9.22`, `D = 43–95 km`), DE441 `RMS_sky = 48.9 mas` free / `53.4 mas` bound (`r_hel = 43.00 AU`, `i = 0.69°`). **`Subaru J230232-053939` (`GRB04B`)** spans **2 nights (`2.305 d`)**, `5` epochs, and `2` filters (`R_c+i'`): `17/17` positive `200 s` `i'` frames (`15/17 < 5σ` `ap5`, stacked `13.97σ`/`18.25σ` `MF`, `i_PS1 = 25.29 ± 0.08`, `r−i = +0.34 ± 0.18`, `H_V = 9.85`, `D = 32–71 km`, free DE441 `RMS_sky = 94.7 mas`). Both `archcheck --strict-public` `0E/0W` ADES 2022 `T09` PSVs are archived here (not submitted live to MPC).

## Archival Data and Methods

We searched public `CADC SUBARUCADC` frames (`0.201″/px`, `32` `W-C-IC` exposures totaling `6,360 s`, plus `W-C-RC` `480 s` and `W-J-V` `600 s` frames; `0.235 deg²` 2-night / `0.121 deg²` 4-night area) across `9.05 × 10¹¹` velocity trials. Zero detections beyond `150 AU` set `Σ_95(1,000 AU, i = 26.0) = 36.50 deg⁻²`, with Bowell horizons of `129.0–193.1 AU` (`500 km` Sednoids, `p_V = 0.04–0.20`) and `1,904–2,013 AU` (`3 R_⊕` Planet Nine, `p_V = 0.40–0.50`).

Raw Subaru `MJD` headers store shutter open (`MJD-STR`), so all epochs use `MJD_mid = 0.5×(MJD-STR+MJD-END)`. Detection chips were recalibrated to **Gaia DR3** via full-CCD `deg=2` WCS (`49–61` stars/CCD, `15–46 mas` RMS), with `r = 5 px` (`1.01″`) aperture photometry tied to **Pan-STARRS1 DR2** and Tonry+2012 `V_J`. Orbits use 10-body JPL DE441 (`T09`, `UTC→TDB`) and Bowell `HG` (`G = 0.15`) diameters.

## Results

Both objects are clean point sources on blank static sky across all `13` epochs (`pixels.csv`).

| Designation (`trkSub`) | Arc / Ep / Filters | Photometry | `r_hel`/`Δ` (AU) | Rep. Bound `a`/`q`/`i` | `RMS_sky` (Free/Bound) | Holdout | `H_i`/`H_V` (`D` km) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`Subaru J230220-053130`** (`GRB04A`) | `3n`, `4.251 d`, `8` ep, `V_J+R_c+i'` | `i=24.84±0.04`, `V_J=25.60±0.07` | `43.00`/`42.00` | `44.36`/`24.39`/`0.69°` | `48.9`/`53.4 mas` | `N2`: `0.44″,0.41″` (`1.1–1.3σ`) | `8.46`/`9.22` (`43–95`) |
| **`Subaru J230232-053939`** (`GRB04B`) | `2n`, `2.305 d`, `5` ep, `R_c+i'` | `i=25.29±0.08`, `r=25.63±0.16` | `38.77`/`37.78` | `70.43`/`38.74`/`7.94°` | `94.7`/`157.3 mas` | LOEO `0.07″–0.23″` | `9.36`/`9.85` (`32–71`) |

- **`GRB04A`:** Excluding bad frames `SUPA0034482` and `SUPA0034975` yields flat `i_PS1 = 24.78–24.89` (`0.04 mag` RMS, `5` epochs) and `V_J−i_PS1 = +0.76 ± 0.08`; `N0_Rc = 25.45` brightens to `N1_Rc = 24.89` (`0.56 mag`, likely rotational lightcurve). Cold-start LONO (`N0+N1→N2_i, N2_V`) hits `0.443″ (1.14σ)` and `0.409″ (1.33σ)`. Night 3 is quarantined (`EXT 3/4/5/6` gap + `105.9σ` static source `3.42″` away).
- **`GRB04B`:** Across `17×200 s` `i'` frames: `17/17` positive, `15/17 < 5σ` in `r=5 px` (`med=3.20σ`, `max=5.48σ`; `4.49σ` MF), stacking to `13.97σ` (`ap5`) / `18.25σ` (`MF`), `L2O_min = 11.91σ`, `drop_top3 = 10.87σ`, `χ²_red = 1.08`, `0` cosmic rays, plus independent `N0_Rc` (`6.84σ MF`) and `N1_Rc` (`6.80σ MF`). Night 2 lay `+0.66′..+3.26′` East of the mosaic; Night 3 hit the `EXT 3/4` gap and South of the Night-2 reference.

## Validation and Prior-Claim Audit

- **Dynamical bounds & caveats:** `GRB04A` rejects `a<=5 AU` (`1,400σ`), `r<=29 AU` (`1,898σ`), and `Q<=30 AU` (`2,541σ`); `GRB04B` rejects `a<=5 AU` (`190σ`), `r<=29 AU` (`656σ`), and `Q<=30 AU` (`915σ`). On short `4.25 d`/`2.31 d` arcs, `(a,e)` is unconstrained (`orbits.csv` lists representative `e<=0.45` bound KBO orbits) and extreme aphelion Centaurs (`a<=25 AU` near `r≈47.5–49 AU`) remain open `<3σ` (`2.16σ` for `GRB04A`; `2.13σ` vs bound for `GRB04B`).
- **Static sky & anti-scoop (`2026-12-23`):** All `13/13` epochs are blank in off-epoch Subaru refs, Legacy DR10, and Gaia DR3. Zero prior claims were found across `160` SkyBoT (`T09`/`568`, `15′`) and `175` MPChecker (`V<=27.0`) entries, `9,646` outer-SS MPC objects, `116` live `get-obs` joint DE441 fits (refuting spurious 2-day linkages `2020 VL40` via `1.34 mag` `i`-band mismatch + Dec shear and `2016 RK107` at `14.9σ`), `8.94M` MPC ITF lines (`0` Sep–Oct 2004 `T09` obs), `761` SkyDex orbits / `593` PSVs, and `o04123` / 2001–2010 Subaru TNO literature (noting `ssd-api.jpl.nasa.gov` timed out under strict TLS).

## Discussion and Attribution

Archival imaging originates from **8.2m Subaru/Suprime-Cam (`T09`)** CADC `SUBARUCADC` program **`o04123`** (`GRB040916`, PI **G. Kosugi** / NAOJ; observers N. Kawai & G. Kosugi, Sep–Oct 2004), recalibrated to **Gaia DR3** and **Pan-STARRS1 DR2**. Because both are short single-opposition tracks, neither was submitted live to MPC; both `archcheck --strict-public` `0E/0W` ADES 2022 `T09` PSVs (`GRB04A`, 8 rows; `GRB04B`, 5 rows) are released openly with `verify.py` for future multi-opposition recovery.
