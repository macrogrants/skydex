---
id: 2026-fz35-precovery
name: "2026 FZ35 + RL00k8R"
short_description: "11.15-yr, 4-opp rescue locking high-q detached outer-belt dwarf planet 2026 FZ35 at q = 50.67 AU (267σ > 50 AU)"
subtitle: "High-Perihelion Detached Outer-Belt Dwarf Planet (2004 XR190-Class) · q = 50.67 AU · a = 55.40 AU · 4 opp (2015–2026)"
claim: "Archival CTIO 4 m / DECam (W84) single-exposure precovery across 5 Gaia-DR3-registered frames in 2015, 2018, and 2019 (including 3 Gaia-DR3 re-measurements of the 2015-04-14 VR triplet replacing the unlinked live MPC ITF tracklet RL00k8R with zero double-counting, plus 2018-05-05 r and 2019-03-01 g) rescues the 1-opposition, 84-day (U = 7) Rubin dwarf planet candidate 2026 FZ35 (K26F35Z; H_MPC = 5.62) to 4 oppositions over 11.15 years (27 observations; 8-planet N-body RMS_1D = 0.0716\", RMS_2D = 0.1013\"), locking a high-perihelion (2004 XR190-class) detached outer-belt orbit of q = 50.6695 ± 0.0025 AU (267σ above 50 AU), a = 55.4043 ± 0.0022 AU, e = 0.08546, and i = 29.0681°, with cold-start LOOO blind errors of 0.032\"–0.195\", 5/5 clean 125\" SkyBoT checks, and 3/292 equalized DR10-footprint null controls."
claim_type: link
status: candidate
kind: dwarf-planet-candidate
moving: true
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
discovered_date: "2026-12-11"
viewer: solar-orbit
coords:
  ra_deg: 175.1858897
  dec_deg: -20.9551362
  epoch_mjd: 57126.001256
identifiers:
  - "2026 FZ35"
  - "K26F35Z"
  - "RL00k8R W84"
images:
  cutout: findings/assets/2026-fz35-precovery/2026_FZ35_blinker.webp
  cutout_label: "North-up East-left 24″ × 24″ single-epoch DECam (W84) precovery blinker for 2026 FZ35: 5 epochs across 2015, 2018, and 2019 (DECam Sci | Legacy Survey DR10 Static | Difference Sci − Ref)"
  crosshair: false
  fov_arcsec: 24.0
  scale_label: '24" × 24" WCS-reprojected DECam single-epoch stamps (North up, East left) vs. Legacy Survey DR10 & Difference'
summary_rows:
  - label: orbit
    value: "q 50.6695 ± 0.0025 AU (267σ > 50 AU)"
    dim: "high-q detached outer-belt (2004 XR190-class) · a 55.404 AU · e 0.08546 · i 29.068° · P 412.1 yr"
  - label: arc rescue
    value: "84 days (1 opp, U=7) → 11.15 yr (4 opp, 2015–2026)"
    dim: "22 Rubin X05 + 5 Gaia-DR3 DECam (3 replacing RL00k8R, zero double-count, + 2018 r + 2019 g)"
  - label: astrometry
    value: "N-body RMS_1D 0.0716\" (RMS_2D 0.1013\")"
    dim: "27 obs · max 0.2046\" · cold-start LOOO 0.032\"–0.195\" across 2015/2018/2019"
  - label: controls
    value: "3/292 equalized DR10 nulls · 5/5 SkyBoT clean"
    dim: "live WAMO RL00k8R status=\"I\" · 125\" SkyBoT (0 unrelated) · min Gaia sep 29.82\""
  - label: size
    value: "H_MPC 5.62 (H_r 5.50) · H_V ≈ 5.70–5.85"
    dim: "D ≈ 223–499 km (H_MPC) / 208–465 km (H_V 5.775) at p_V 0.04–0.20"
viewer_data:
  export_pill: "High-q Detached Outer-Belt Dwarf Planet 2026 FZ35 · q = 50.67 AU · a = 55.40 AU · 4 opp (11.15 yr)"
  el:
    a: 55.40432
    e: 0.08546
    i: 29.0681
    node: 321.8922
    peri: 155.7894
    M0: 69.8666
    n: 0.0023915519
    epoch: 2460489.966727
  obs_jd:
    - 2457126.501256
    - 2457126.609771
    - 2457126.680094
    - 2458243.632937
    - 2458543.813542
    - 2461115.786799
    - 2461115.787640
    - 2461115.788475
    - 2461115.791826
    - 2461115.794336
    - 2461115.794752
    - 2461116.784463
    - 2461116.785307
    - 2461116.788240
    - 2461116.789090
    - 2461130.762185
    - 2461141.522026
    - 2461141.545146
    - 2461142.749849
    - 2461151.729941
    - 2461151.755682
    - 2461152.707074
    - 2461162.650790
    - 2461172.646896
    - 2461172.672597
    - 2461179.621854
    - 2461199.587500
reproduce:
  command: "python3 -I findings/code/2026-fz35-precovery/verify.py"
  files:
    - path: findings/code/2026-fz35-precovery/verify.py
      label: "Stdlib-only verifier (python3 -I): hygiene, ADES/MPC-80/CSV/ITF-linkage parity, zero double-counting, q>50 AU significance, N-body RMS, H-G photometry, LOOO, and viewer_data parity"
    - path: findings/code/2026-fz35-precovery/2026_FZ35_precovery_ades2022.psv
      label: "ADES 2022 PSV astrometry (5 Gaia-DR3 DECam W84 precoveries replacing RL00k8R + 2018/2019, contact email stripped)"
    - path: findings/code/2026-fz35-precovery/2026_FZ35_precovery_mpc80.txt
      label: "80-column MPC astrometry (5 Gaia-DR3 DECam W84 precoveries, Col 72 = 'W')"
    - path: findings/code/2026-fz35-precovery/2026_FZ35_itf_linkage_mpc80.txt
      label: "Combined 80-column MPC ITF linkage file (3 verbatim live-ITF RL00k8R W84 rows + 2018/2019 Gaia-DR3 DECam precoveries)"
    - path: findings/code/2026-fz35-precovery/2026_FZ35_nbody_residuals.csv
      label: "8-planet DOP853 N-body astrometric residuals across all 27 observations (zero double-counting of RL00k8R)"
    - path: findings/code/2026-fz35-precovery/summary.json
      label: "Machine-readable barycentric elements, 1σ uncertainties, IAU H-G photometry, cold-start LOOO holdouts, DECam receipts, and SkyBoT / null controls"
  repo: null
  data_inputs: "NOIRLab Astro Data Archive public DECam InstCal CCDs (W84; expnum 432554/432573/432584 S19, 742580 S4, 828874 S18; exact MD5/HDU in summary.json), public MPC ITF (RL00k8R W84, 2015-04-14), live MPC observations of 2026 FZ35 (X05), Gaia DR3 TAP, IMCCE SkyBoT, and Legacy Survey DR10."
credit:
  observed_by: "CTIO Blanco 4 m / DECam (NOIRLab archival W84 programs 2015A-0351 [S. Sheppard, C. Trujillo; also MPC ITF RL00k8R], 2018A-0911 [F. Foster], and 2019A-0305 [Andrew Pace, Jeff Carlin]) and Vera C. Rubin Observatory (2026 MPC X05)"
  measured_by: "Original 2026 Rubin (X05) and 2015 ITF RL00k8R (W84) astrometry as archived at MPC; 2015–2019 Gaia-DR3-registered archival DECam re-measurements, precoveries, and cross-opposition linkage by Nikhil Vinay Sharma"
  found_by: "Nikhil Vinay Sharma (@nnnvs; ORCID 0009-0007-9457-0096; Independent researcher, USA)"
data:
  survey: "NOIRLab DECam Public Archive (W84) + MPC Isolated Tracklet File (RL00k8R) + MPC Rubin (X05) + Gaia DR3 + Legacy Survey DR10"
  release: "Public NOIRLab DECam InstCal archive, live MPC observations/ITF/WAMO, Gaia DR3, IMCCE SkyBoT, and Legacy Survey DR10 as of 2026-12-11"
  usage_rules: "100% public archival data (NOIRLab DECam, MPC, Gaia DR3, Legacy Survey DR10)."
known_check:
  date: "2026-12-11"
  sources:
    - "Live MPC get-obs & Distant.txt for 2026 FZ35 (confirmed 1-opp 84-day arc, 22 X05 obs only, U=7, 2026-03-16 to 2026-06-08)"
    - "Live MPC WAMO API for RL00k8R (W84, 2015-04-14, 3/3 rows status='I', iau_desig=null — unlinked)"
    - "IMCCE SkyBoT 125\" conesearch across all 5 DECam epochs (5/5 OK, 0 unrelated Solar System objects within 125\"; self-matches 2026 FZ35 itself on 2018 & 2019 epochs at 103.3\" & 66.7\" from its 1-opp MPC orbit)"
    - "Gaia DR3 TAP across all 5 DECam epochs (min star separation 29.82\"–57.50\")"
    - "Legacy Survey DR10 deep stacks (independent-band static SNR -2.07σ to +0.83σ), arXiv/Zenodo literature check, OrbitSift 407-GCT (nearest GCT0159 at pole 2.193°, a=83.45 AU — unrelated), and full Skydex scan"
  result: "2026 FZ35 holds only 22 Rubin X05 observations (84-day 2026 arc) at the MPC, and RL00k8R (3 W84 rows from 2015-04-14) remains unlinked (status='I') in live MPC WAMO as of 2026-12-11. Zero prior recoveries or linkages exist in MPC, Skydex, arXiv, Zenodo, or OrbitSift."
reported_to: "Zenodo preprint doi:10.5281/zenodo.25108796 (2026-12-11); not yet submitted to MPC"
---

## Evidence

**4-opposition, 11.15-year rescue locking the high-perihelion (`2004 XR190`-class) detached outer-belt dwarf planet candidate `2026 FZ35` (`K26F35Z`) strictly above `q = 50 AU` at `267σ`.** In the MPC catalog, `2026 FZ35` was an unsecured 1-opposition, 84-day Rubin (`X05`) object (`U = 7`, `22` obs from `2026-03-16` to `2026-06-08`, short-arc `a = 55.251 AU, e = 0.0540, q = 52.266 AU, i = 29.022°`), leaving its true perihelion and dynamical detachment unconstrained. Barycentric Line-of-Variations propagation across the live 8.96M-line MPC Isolated Tracklet File (`itf.txt.gz`) and the public NOIRLab DECam (`W84`) archive linked `2026 FZ35` to the unlinked 2015 DECam ITF tracklet **`RL00k8R`** (`W84`, `2015-04-14`, 3 obs, live MPC WAMO `status = "I"`, `iau_desig = null`) and recovered **5 high-significance (`SNR = 8.1–27.1`) Gaia-DR3-registered single-epoch DECam FITS detections across 3 pre-discovery oppositions (`2015, 2018, 2019`)**:
- **Zero double-counting of `RL00k8R`:** The 3 `2015-04-14 VR` exposures (`expnum 432554, 432573, 432584`, `480 s / 400 s / 650 s`, `SNR = 27.1 / 21.0 / 8.1`) are the exact archival frames from which `RL00k8R` originated. Our fresh Gaia-DR3 proper-motion-propagated re-measurements **replace** the un-Gaia'd `RL00k8R` MPC lines in all orbit fits (`n_obs_itf = 0`, zero double-counting), while `2026_FZ35_itf_linkage_mpc80.txt` pairs the 3 verbatim `RL00k8R` lines with our `2018` and `2019` precoveries for MPC ITF linkage.
- **Two independent bridging oppositions:** `2018-05-05` UTC (`expnum=742580`, `r 120 s`, `SNR = 11.5`, `C−O = 0.046"`) and `2019-03-01` UTC (`expnum=828874`, `g 90 s`, `SNR = 12.8`, `C−O = 0.013"`).

Across all **27 observations over 4 oppositions (`2015, 2018, 2019, 2026`) and `11.152 yr` (`4073.09 d`)**, our 8-planet `DOP853` N-body fit achieves **`RMS_1D = 0.0716"`** (`RMS_2D = 0.1013"`, `RA 0.0693"`, `Dec 0.0739"`, max `0.2046"` on an existing 2026 Rubin row; DECam max `0.1697"`), with dual independent N-body engine parity (`bary_nbody` vs `nbody_engine`, Astropy `builtin`) of **`0.00000"`**. The locked barycentric perihelion **`q = 50.6695 ± 0.0025 AU`** exceeds `50 AU` at **`267σ`** (`(50.66949 - 50.0) / 0.002508 = 266.9σ`).

| Barycentric J2000 Ecliptic Orbit (`JD 2460489.966727` / `MJD 60489.466727 TDB`) | `a` (AU) | `e` | `i` (°) | `Ω` (°) | `ω` (°) | `M` (°) | `q` (AU) | `Q` (AU) | `P` (yr) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **New locked 4-opp N-body fit (`±1σ`)** | `55.4043 ± 0.0022` | `0.08546 ± 0.00004` | `29.0681 ± 0.0001` | `321.8922` | `155.7894` | `69.8666` | `50.6695 ± 0.0025` | `60.139 ± 0.004` | `412.13` |
| *Prior MPC 1-opp orbit (`U = 7`, `84 days`)* | `55.2514` | `0.05404` | `29.022` | `321.735` | `163.271` | `67.910` | `52.266` | `58.237` | — |

**True cold-start leave-one-opposition-out (LOOO) blind predictions.** Holding out each precovery opposition completely and refitting the 8-planet N-body orbit from scratch (`init_state=None`, cold barycentric 2-body initialization) recovers every held-out opposition blindly to **`0.032"–0.195"`**:

| Cold-Start Holdout Opposition (`init_state=None`) | Held-Out Obs | Individual Blind Offsets | Median Blind Offset | Max Blind Offset |
|---|---:|---|---:|---:|
| Drop **2015** (`W84` DECam `VR` / `RL00k8R`, 3-yr jump) | 3 | `0.160"`, `0.195"`, `0.152"` | **0.160″** | 0.195″ |
| Drop **2018** (`W84` DECam `r`) | 1 | `0.057"` | **0.057″** | 0.057″ |
| Drop **2019** (`W84` DECam `g`) | 1 | `0.032"` | **0.032″** | 0.032″ |

**Gaia-DR3-registered single-epoch DECam (`W84`) detections.** All 5 archival CCDs were independently registered to proper-motion-propagated Gaia DR3 ICRF (`56–64` field stars per CCD). Every detection (`ap S/N = 8.1–27.1`) lands tightly on the 4-opposition N-body trajectory with `29.8"–57.5"` isolation from any Gaia DR3 star:

| # | UTC Timestamp | ExpNum & CCD | Band / Exp | Gaia-DR3 RA (deg) | Gaia-DR3 Dec (deg) | ADES `σ` | Gaia Stars (`Δα, Δδ` mas) | Min Gaia | Mag (`H_band`) | Ap. S/N | DR10 Static | N-Body `(C−O)` |
|---:|---|---|---|---:|---:|---|---|---:|---|---:|---|---:|
| 1 | `2015-04-14T00:01:48.52Z` | `432554 S19` | `VR` / `480 s` | `175.1858897` | `-20.9551362` | `0.05"` | 56 (`-204, -85`) | `30.8"` | `23.19` (`5.84`) | **27.1** | `r = -0.66σ` | **`0.054″`** |
| 2 | `2015-04-14T02:38:04.21Z` | `432573 S19` | `VR` / `400 s` | `175.1843129` | `-20.9543055` | `0.05"` | 58 (`-141, -62`) | `29.8"` | `23.31` (`5.96`) | **21.0** | `r = -2.07σ` | **`0.102″`** |
| 3 | `2015-04-14T04:19:20.12Z` | `432584 S19` | `VR` / `650 s` | `175.1832896` | `-20.9538477` | `0.09"/0.08"` | 64 (`-150, -61`) | `30.1"` | `22.91` (`5.56`) | **8.1** | `r = -1.73σ` | **`0.170″`** |
| 4 | `2018-05-05T03:11:25.76Z` | `742580 S4` | `r` / `120 s` | `177.0538174` | `-22.8195471` | `0.05"` | 61 (`+93, +8`) | `45.0"` | `22.83` (`5.43`) | **11.5** | `r = +0.83σ` | **`0.046″`** |
| 5 | `2019-03-01T07:31:30.03Z` | `828874 S18` | `g` / `90 s` | `178.7632179` | `-23.8839435` | `0.05"` | 61 (`-16, -9`) | `57.5"` | `23.49` (`6.10`) | **12.8** | `r = -0.13σ` | **`0.013″`** |

**DR10 coadd-ghost verification, live SkyBoT (`125"`), and equalized null controls.** On `2019-03-01` (`expnum=828874`, `g 90 s`, `SNR = 12.8`, `C−O = 0.013"`), this exposure was co-added into the Legacy Survey DR10 `g`-band stack without moving-object rejection, creating a matching-band coadd ghost (`DR10 g = +13.21σ`); both independent DR10 bands at the exact coordinate are completely empty (`r = -0.13σ`, `i = -2.40σ`), proving the source is transient. All 4 other epochs show empty DR10 static sky (`-2.07σ` to `+0.83σ`). Live IMCCE SkyBoT conesearches (`125"` radius) return `5/5 OK` with **`0` unrelated Solar System objects** (self-matching `2026 FZ35` itself on the `2018` and `2019` epochs at `103.3"` and `66.7"` from its uncertain 1-opposition MPC orbit). In equalized off-track null controls strictly inside the DR10 cutout footprint at the exact detector threshold (`SNR >= 3.8`), **`3 / 292`** (`1.0%`) background hits occurred across the 5 CCDs — negligible compared to 5 `8.1σ–27.1σ` detections aligned on one 8-planet N-body trajectory with `0.013"–0.170"` residuals and `0.032"–0.195"` cold-start LOOO blind predictions.

## Measured

All 5 archival DECam (`W84`) detections are packaged in ADES 2022 PSV (`2026_FZ35_precovery_ades2022.psv`, `astCat = Gaia3`, `photCat = PS1_DR1`, 7-decimal coordinates, quadrature `rmsRA`/`rmsDec`) and strict 80-column MPC-80 (`2026_FZ35_precovery_mpc80.txt`, Col 72 = `W`), alongside the 5-line MPC ITF linkage file (`2026_FZ35_itf_linkage_mpc80.txt`: 3 verbatim `RL00k8R` rows + `2018`/`2019` Gaia-DR3 DECam rows). Full 27-observation 8-planet N-body residual table (`2026_FZ35_nbody_residuals.csv`, `RMS_1D = 0.0716"`, `RMS_2D = 0.1013"`, max `0.2046"`):

| # | Source | Stn | UTC Timestamp | RA (deg) | Dec (deg) | `(C−O)_α cosδ` (″) | `(C−O)_δ` (″) | Total (″) | `r` (AU) | `Δ` (AU) |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `MPC` | `X05` | `2026-03-16T06:52:59.43Z` | `183.7357458` | `-28.3359556` | `+0.0009` | `+0.0782` | `0.0782` | `54.2647` | `53.4110` |
| 2 | `MPC` | `X05` | `2026-03-16T06:54:12.10Z` | `183.7357458` | `-28.3359194` | `-0.0450` | `-0.0414` | `0.0611` | `54.2647` | `53.4110` |
| 3 | `MPC` | `X05` | `2026-03-16T06:55:24.24Z` | `183.7357125` | `-28.3359194` | `+0.0150` | `-0.0311` | `0.0345` | `54.2647` | `53.4110` |
| 4 | `MPC` | `X05` | `2026-03-16T07:00:13.77Z` | `183.7356500` | `-28.3359167` | `+0.0301` | `+0.0003` | `0.0301` | `54.2647` | `53.4109` |
| 5 | `MPC` | `X05` | `2026-03-16T07:03:50.63Z` | `183.7356167` | `-28.3359222` | `-0.0013` | `+0.0513` | `0.0513` | `54.2647` | `53.4109` |
| 6 | `MPC` | `X05` | `2026-03-16T07:04:26.57Z` | `183.7355792` | `-28.3358917` | `+0.0948` | `-0.0535` | `0.1089` | `54.2647` | `53.4109` |
| 7 | `MPC` | `X05` | `2026-03-17T06:49:37.60Z` | `183.7187833` | `-28.3324667` | `+0.0226` | `-0.0411` | `0.0469` | `54.2649` | `53.4057` |
| 8 | `MPC` | `X05` | `2026-03-17T06:50:50.52Z` | `183.7187542` | `-28.3324667` | `+0.0688` | `-0.0302` | `0.0751` | `54.2649` | `53.4057` |
| 9 | `MPC` | `X05` | `2026-03-17T06:55:03.94Z` | `183.7187250` | `-28.3324778` | `+0.0007` | `+0.0478` | `0.0478` | `54.2649` | `53.4057` |
| 10 | `MPC` | `X05` | `2026-03-17T06:56:17.38Z` | `183.7187250` | `-28.3324333` | `-0.0459` | `-0.1012` | `0.1111` | `54.2649` | `53.4057` |
| 11 | `MPC` | `X05` | `2026-03-31T06:17:32.78Z` | `183.4791708` | `-28.2680167` | `-0.1347` | `-0.0872` | `0.1605` | `54.2677` | `53.3598` |
| 12 | `MPC` | `X05` | `2026-04-11T00:31:43.05Z` | `183.2989208` | `-28.2006139` | `-0.0461` | `-0.0438` | `0.0636` | `54.2699` | `53.3606` |
| 13 | `MPC` | `X05` | `2026-04-11T01:05:00.61Z` | `183.2985833` | `-28.2004750` | `-0.1884` | `+0.0224` | `0.1897` | `54.2699` | `53.3606` |
| 14 | `MPC` | `X05` | `2026-04-12T05:59:46.95Z` | `183.2788500` | `-28.1921083` | `+0.0651` | `+0.0286` | `0.0711` | `54.2701` | `53.3627` |
| 15 | `MPC` | `X05` | `2026-04-21T05:31:06.90Z` | `183.1382917` | `-28.1254417` | `+0.0514` | `+0.1740` | `0.1814` | `54.2719` | `53.3903` |
| 16 | `MPC` | `X05` | `2026-04-21T06:08:10.92Z` | `183.1378625` | `-28.1252222` | `+0.1694` | `+0.1148` | `0.2046` | `54.2719` | `53.3904` |
| 17 | `MPC` | `X05` | `2026-04-22T04:58:11.19Z` | `183.1237417` | `-28.1177222` | `-0.1014` | `-0.0379` | `0.1083` | `54.2721` | `53.3946` |
| 18 | `MPC` | `X05` | `2026-05-02T03:37:08.26Z` | `182.9846500` | `-28.0364111` | `-0.0344` | `+0.0303` | `0.0458` | `54.2741` | `53.4520` |
| 19 | `MPC` | `X05` | `2026-05-12T03:31:31.81Z` | `182.8652167` | `-27.9505722` | `+0.0539` | `+0.0554` | `0.0773` | `54.2762` | `53.5335` |
| 20 | `MPC` | `X05` | `2026-05-12T04:08:32.38Z` | `182.8649500` | `-27.9503250` | `+0.0013` | `-0.0244` | `0.0244` | `54.2762` | `53.5337` |
| 21 | `MPC` | `X05` | `2026-05-19T02:55:28.19Z` | `182.7961542` | `-27.8898694` | `-0.0163` | `+0.0149` | `0.0221` | `54.2776` | `53.6032` |
| 22 | `MPC` | `X05` | `2026-06-08T02:06:00.00Z` | `182.6731125` | `-27.7230583` | `+0.0468` | `-0.1221` | `0.1308` | `54.2816` | `53.8508` |
| 23 | `DECam_GaiaDR3` | `W84` | `2015-04-14T00:01:48.52Z` | `175.1858897` | `-20.9551362` | `+0.0112` | `-0.0532` | `0.0544` | `53.5045` | `52.6186` |
| 24 | `DECam_GaiaDR3` | `W84` | `2015-04-14T02:38:04.21Z` | `175.1843129` | `-20.9543055` | `+0.0060` | `-0.1023` | `0.1025` | `53.5045` | `52.6192` |
| 25 | `DECam_GaiaDR3` | `W84` | `2015-04-14T04:19:20.12Z` | `175.1832896` | `-20.9538477` | `+0.0051` | `+0.1696` | `0.1697` | `53.5045` | `52.6195` |
| 26 | `DECam_GaiaDR3` | `W84` | `2018-05-05T03:11:25.76Z` | `177.0538174` | `-22.8195471` | `-0.0413` | `-0.0209` | `0.0463` | `53.7144` | `52.9680` |
| 27 | `DECam_GaiaDR3` | `W84` | `2019-03-01T07:31:30.03Z` | `178.7632179` | `-23.8839435` | `+0.0126` | `+0.0018` | `0.0127` | `53.7698` | `52.9628` |

## Inferred

- **Dynamical class (high-perihelion detached outer-belt TNO, `2004 XR190`-class — explicitly NOT a Sednoid):** With barycentric **`q = 50.6695 ± 0.0025 AU`** (`267σ` above `50 AU`), `a = 55.4043 ± 0.0022 AU`, low eccentricity `e = 0.08546 ± 0.00004`, `Q = 60.139 ± 0.004 AU`, and high inclination **`i = 29.0681 ± 0.0001°`** (`P = 412.13 yr`), `2026 FZ35` does **not** meet the `a > 150 AU` Sednoid criterion (`a = 55.40 AU << 150 AU`). Instead, it belongs to the rare `2004 XR190` / `2014 FZ71` / `2015 FJ345` population of nearly circular, steeply inclined, `q > 50 AU` fossilized detached outer-belt bodies — right near the `5:2` Neptunian mean-motion semi-major axis (`~55.4 AU`) where past resonant / Kozai-Lidov perihelion lifting can fossilize high-`i`, `q > 50 AU` orbits well outside Neptune's scattering zone.
- **Exact IAU `H–G` (`G = 0.15`) photometry & dwarf-planet scale:** MPC lists `H_MPC = 5.62`. Exact IAU `H–G` (`G = 0.15`) gives tightly consistent multi-survey photometry: DECam `r`-band `H_r = 5.435` vs. 6 Rubin `X05` `r`-band measurements at `H_r = 5.502 ± 0.136` (`0.067 mag` agreement across 8 years), DECam `g`-band `H_g = 6.102` (`g - r ≈ 0.60–0.67`, neutral-to-moderately red), DECam `VR` `5.844 ± 0.168` (`n = 3`), Rubin `i`-band `5.303 ± 0.125` (`n = 15`), and Rubin `z`-band `4.989` (`n = 1`). This yields **`H_V ≈ 5.70–5.85`**. For `p_V = 0.04–0.20`, `H_MPC = 5.62` corresponds to **`D ≈ 223–499 km`** (`288–353 km` at `p_V = 0.08–0.12`), while midpoint `H_V = 5.775` gives **`D ≈ 208–465 km`** (`259–340 km` across `H_V = 5.70–5.85` at `p_V = 0.08–0.12`).

## Confidence

High. Five high-S/N (`8.1σ–27.1σ`), Gaia-DR3-registered DECam (`W84`) detections spanning 3 pre-discovery oppositions (`2015, 2018, 2019` — replacing unlinked `WAMO=I` ITF `RL00k8R` with zero double-counting) lock a 4-opposition, 11.15-year 8-planet N-body orbit (`RMS_1D = 0.0716"`, dual-engine parity `0.00000"`) confirmed by cold-start LOOO blind predictions (`0.032"–0.195"`), `5/5` clean `125"` SkyBoT checks, `>= 29.8"` Gaia DR3 isolation, empty independent-band DR10 static sky, and `3/292` equalized DR10-footprint null controls.

## Left out

- The 3 raw un-Gaia'd `RL00k8R` MPC ITF lines are deliberately excluded from the 27-observation orbit fit to prevent double-counting against our superior Gaia-DR3 re-measurements of the exact same `2015-04-14 VR` exposures (`432554, 432573, 432584`); they are preserved verbatim in `2026_FZ35_itf_linkage_mpc80.txt` for MPC ITF linking.
- Raw NOIRLab FITS CCD files are omitted from git; exact `expnum`, CCD `extname`, HDU, and `md5` receipts are recorded in `summary.json`.

## Open questions

- Formal MPC submission of `2026_FZ35_itf_linkage_mpc80.txt` and `2026_FZ35_precovery_ades2022.psv` to link `RL00k8R` into `2026 FZ35` and upgrade its orbit from `U = 7` (1 opp) to `U ~ 2` (4 opp).
- Gyr-scale dynamical integration to determine whether `2026 FZ35` (`a = 55.404 AU, q = 50.670 AU, i = 29.07°`) currently librates in the `5:2` Neptunian resonance or was permanently detached via past resonant/Kozai drop-out.
- Precision `g, r, i, z, J` surface spectroscopy/photometry and stellar-occultation campaigns enabled by the `0.07"` 4-opposition ephemeris.

## Reproduce

- **Preprint:** https://doi.org/10.5281/zenodo.25108796 (https://zenodo.org/record/25108796)

Run `python3 -I findings/code/2026-fz35-precovery/verify.py` (100% Python 3 standard library, zero network calls, `< 1 s`). The script verifies hygiene (no personal emails, local paths, or private repository links; `reproduce.repo: null`; shared DOI kept out of `identifiers:`), exact ADES 2022 PSV ↔ MPC-80 (Col 72 = `W`) ↔ residual CSV ↔ ITF linkage file parity, asserts zero double-counting of `RL00k8R` in the 27-obs orbit fit, recomputes `(C - O)` `RMS_1D` (`0.0716"`), `RMS_2D` (`0.1013"`), and max residual (`0.2046"`), verifies `q = 50.6695 ± 0.0025 AU` (`267σ > 50 AU`), recomputes exact IAU `H–G` (`G = 0.15`) photometry and diameter bounds, validates all cold-start LOOO holdouts, `125"` SkyBoT receipts, and `3/292` equalized DR10 null controls, and asserts exact parity with `viewer_data.el` and all 27 sorted `viewer_data.obs_jd` entries in `findings/2026-fz35-precovery.md`.

## Corrections

- `2026-12-11`: Initial Skydex submission.
