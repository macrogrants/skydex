---
id: 2025-ne552-precovery
name: "2025 NE552"
short_description: "10.07-yr, 5-opposition DECam precovery of dwarf planet 2025 NE552 (H_MPC 4.33, ~430–640 km) at 65 AU"
subtitle: "Dwarf Planet Candidate · H_MPC = 4.33 (H_V ≈ 4.55–4.75) · a = 52.89 AU · q = 35.98 AU · 5 oppositions"
claim: "Archival CTIO 4 m / DECam (W84) single-exposure precovery of the bright hydrostatic-equilibrium dwarf planet candidate 2025 NE552 (K25Nt2E; H_MPC = 4.33, transformed H_V ≈ 4.55–4.75, D ≈ 430–578 km at H_V or 522–640 km at H_MPC for p_V = 0.08–0.12) across 5 Gaia-DR3-registered frames in 2016, 2017, and 2018 extends its 2-opposition (U = 8, 2025–2026) MPC arc to 5 oppositions over 10.07 years (25 observations; 8-planet N-body RMS_1D = 0.0858\", RMS_2D = 0.1214\"), locking a barycentric orbit of a = 52.893 AU, e = 0.3197, q = 35.984 AU, Q = 69.801 AU, and i = 18.037°, with true cold-start leave-one-opposition-out blind predictions of 0.100\"–0.256\", 5/5 clean IMCCE SkyBoT checks, and 0/38 shifted-orbit false positives."
claim_type: precovery
status: candidate
kind: dwarf-planet-candidate
moving: true
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
discovered_date: "2026-12-11"
viewer: solar-orbit
coords:
  ra_deg: 359.3889604
  dec_deg: 8.3018282
  epoch_mjd: 58433.145701
identifiers:
  - "2025 NE552"
  - "K25Nt2E"
  - "doi:10.5281/zenodo.25099487"
images:
  cutout: findings/assets/2025-ne552-precovery/2025_NE552_blinker.webp
  cutout_label: "North-up East-left 24″ × 24″ single-epoch DECam (W84) precovery blinker for 2025 NE552: 5 epochs (DECam Sci | Legacy Survey DR10 Ref | Difference Sci − Ref)"
  crosshair: false
  fov_arcsec: 24.0
  scale_label: '24" × 24" WCS-reprojected DECam single-epoch stamps (North up, East left) vs. Legacy Survey DR10 & Difference'
summary_rows:
  - label: orbit
    value: "a 52.893 AU · e 0.3197 · i 18.037°"
    dim: "barycentric J2000 · q 35.984 AU · Q 69.80 AU · P 384.4 yr"
  - label: arc upgrade
    value: "2 opp (U=8) → 5 opp · 10.07 yr (2016–2026)"
    dim: "20 MPC obs (13 Rubin X05 + 7 CFHT T14) + 5 Gaia-DR3 DECam (W84) precoveries"
  - label: astrometry
    value: "N-body RMS_1D 0.0858\" (RMS_2D 0.1214\")"
    dim: "25 obs · max 0.4096\" · cold-start LOOO 0.100\"–0.256\""
  - label: controls
    value: "0/38 shifted-orbit nulls · 5/5 SkyBoT clean"
    dim: "min Gaia DR3 sep 24.73\" · max DR10 static SNR +0.73σ"
  - label: size
    value: "H_MPC 4.33 · H_V ≈ 4.55–4.75 (H_r 4.43, H_z 4.04)"
    dim: "D ≈ 430–578 km (H_V) / 522–640 km (H_MPC) at p_V 0.08–0.12 (405–905 km at 0.04–0.20)"
viewer_data:
  export_pill: "Dwarf Planet Candidate 2025 NE552 · a = 52.89 AU · q = 35.98 AU · 5 oppositions (10.07 yr)"
  el:
    a: 52.89288
    e: 0.31967
    i: 18.0369
    node: 338.6258
    peri: 239.4769
    M0: 126.3860
    n: 0.0025638903
    epoch: 2460408.035250
  obs_jd:
    - 2457611.788099
    - 2457612.792608
    - 2457961.841628
    - 2458379.606222
    - 2458433.645701
    - 2460860.846798
    - 2460860.847256
    - 2460864.845976
    - 2460866.810768
    - 2460866.811228
    - 2460866.834366
    - 2460866.834828
    - 2460868.818456
    - 2460875.782550
    - 2460876.781250
    - 2460876.789000
    - 2460878.834827
    - 2460880.798265
    - 2461266.909000
    - 2461266.916680
    - 2461266.924420
    - 2461266.932120
    - 2461266.939810
    - 2461266.947510
    - 2461287.981880
reproduce:
  command: "python3 -I findings/code/2025-ne552-precovery/verify.py"
  files:
    - path: findings/code/2025-ne552-precovery/verify.py
      label: "Stdlib-only verifier (python3 -I): hygiene, ADES/MPC-80/CSV parity, N-body RMS, Kepler elements, H-G photometry, LOOO, and viewer_data parity"
    - path: findings/code/2025-ne552-precovery/2025_NE552_precovery_ades2022.psv
      label: "ADES 2022 PSV astrometry (5 Gaia-DR3 DECam W84 precoveries, contact email stripped)"
    - path: findings/code/2025-ne552-precovery/2025_NE552_precovery_mpc80.txt
      label: "80-column MPC astrometry (5 Gaia-DR3 DECam W84 precoveries, Col 72 = 'W')"
    - path: findings/code/2025-ne552-precovery/2025_NE552_nbody_residuals.csv
      label: "8-planet DOP853 N-body astrometric residuals across all 25 observations"
    - path: findings/code/2025-ne552-precovery/summary.json
      label: "Machine-readable barycentric elements, IAU H-G photometry, cold-start LOOO holdouts, DECam receipts, and SkyBoT / null controls"
  repo: "https://github.com/nnnvs/planet-hunt/tree/5890fe5"
  data_inputs: "NOIRLab Astro Data Archive public DECam InstCal CCDs (W84, 2016–2018; exact expnum/CCD/MD5 in summary.json), live MPC observations of 2025 NE552 (X05, T14), Gaia DR3 TAP, IMCCE SkyBoT, and Legacy Survey DR10 static cutouts."
credit:
  observed_by: "CTIO Blanco 4 m / DECam (NOIRLab archival W84), Vera C. Rubin Observatory (X05), and Canada-France-Hawaii Telescope (T14)"
  measured_by: "Original 2025–2026 astrometry by Rubin (X05) and CFHT (T14) via MPC; 2016–2018 Gaia-DR3-registered archival DECam precovery measurements by Nikhil Vinay Sharma"
  found_by: "Nikhil Vinay Sharma (@nnnvs; ORCID 0009-0007-9457-0096; Independent researcher, USA)"
data:
  survey: "NOIRLab DECam Public Archive (W84) + MPC (X05, T14) + Gaia DR3 + Legacy Survey DR10"
  release: "Public NOIRLab DECam InstCal archive, live MPC observations/ITF/WAMO, Gaia DR3, IMCCE SkyBoT, and Legacy Survey DR10 as of 2026-12-11"
  usage_rules: "100% public archival data (NOIRLab DECam, MPC, Gaia DR3, Legacy Survey DR10)."
known_check:
  date: "2026-12-11"
  sources:
    - "Live MPC get-obs & Distant.txt for 2025 NE552 (confirmed 2-opp 2025–2026 arc, 20 obs from X05/T14, U=8, ref E2026-TC5; zero 2016–2018 obs)"
    - "IMCCE SkyBoT conesearch across all 5 precovery epochs (5/5 OK, 0 other Solar System objects within 30\")"
    - "Gaia DR3 TAP across all 5 precovery epochs (min star separation 24.73\"–42.64\")"
    - "Legacy Survey DR10 deep static stacks across all 5 epochs (max static SNR +0.73σ)"
    - "MPCORB.DAT.gz, CometEls.txt, OrbitSift 407-GCT catalog (nearest GCT0050 at pole 2.286°, a=45.3 AU, H=7.2 — unrelated), and full macrogrants/skydex repository scan"
  result: "No archival 2016–2018 detections of 2025 NE552 exist in the MPC record, Skydex, or OrbitSift as of 2026-12-11. SkyBoT is 5/5 clean (0 other moving bodies within 30\"), 0 Gaia DR3 stars lie within 24.7\", and DR10 static sky is empty on all 5 epochs."
reported_to: "Zenodo preprint doi:10.5281/zenodo.25099487 (2026-12-11); not yet submitted to MPC"
---

## Evidence

**5-opposition, 10.07-year DECam archival precovery of dwarf planet candidate `2025 NE552` (`K25Nt2E`).** Prior to this precovery, `2025 NE552` was held at the MPC as an insecure 2-opposition object (`U = 8`, `2025–2026`, 20 observations: 13 Rubin `X05` + 7 CFHT `T14`, ref `E2026-TC5`) with `a = 53.5259 AU` and `q = 35.642 AU`. Searching public NOIRLab CTIO 4 m / DECam (`W84`) single-CCD InstCal exposures along the 8-planet N-body Line of Variations recovered **`2025 NE552` in 5 independent single-epoch frames across three earlier oppositions (`2016`, `2017`, `2018`)**, including a back-to-back nightly `r`-band pair on `2016-08-11` and `2016-08-12` UTC (`expnum=562845` and `563218`, where the 24.11 hr same-band cross-night stamp at the `2016-08-11` coordinate measures `SNR = -0.94σ` empty sky). The combined **25-observation, 5-opposition (`2016, 2017, 2018, 2025, 2026`), `10.065-yr` (`3676.19 d`)** dataset fits our Solar-System-Barycentric 8-planet `DOP853` N-body trajectory with **`RMS_1D = 0.0858"`** (`RMS_2D = 0.1214"`, `RA 0.1037"`, `Dec 0.0631"`, max `0.4096"` on an existing 2025 Rubin row; DECam max `0.1687"`). Two independent N-body ODE implementations (`bary_nbody.py` and `nbody_engine.py`, both using Astropy `builtin` planetary ephemerides) agree to **`0.00000"`** across the entire 10.07-year arc.

| Barycentric J2000 Ecliptic Orbit (`JD 2460408.035250` / `MJD 60407.535250 TDB`) | `a` (AU) | `e` | `i` (°) | `Ω` (°) | `ω` (°) | `M` (°) | `q` (AU) | `Q` (AU) | `P` (yr) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **New locked 5-opp N-body fit** | `52.89288` | `0.31967` | `18.0369` | `338.6258` | `239.4769` | `126.3860` | `35.98437` | `69.801` | `384.43` |
| *Prior MPC 2-opp orbit (`U = 8`, `2025-2026`)* | `53.5259` | `0.33412` | `18.068` | — | — | — | `35.642` | `71.410` | — |

**True cold-start leave-one-opposition-out (LOOO) blind predictions.** Holding out each precovery/linked opposition completely and refitting the 8-planet N-body orbit from scratch (`init_state=None`, cold barycentric 2-body initialization) recovers every held-out opposition blindly to **`0.100"–0.256"`**:

| Cold-Start Holdout Opposition (`init_state=None`) | Held-Out Obs | Individual Blind Offsets | Median Blind Offset | Max Blind Offset |
|---|---:|---|---:|---:|
| Drop **2016** (`W84` DECam) | 2 | `0.115"`, `0.209"` | **0.162″** | 0.209″ |
| Drop **2017** (`W84` DECam) | 1 | `0.211"` | **0.211″** | 0.211″ |
| Drop **2018** (`W84` DECam) | 2 | `0.100"`, `0.256"` | **0.178″** | 0.256″ |

**Gaia-DR3-registered single-epoch DECam (`W84`) detections.** Each archival CCD was independently registered to Gaia DR3 ICRF (`45–63` clean proper-motion-propagated field stars per CCD). All 5 detections (`ap S/N = 5.9–11.5`) land cleanly on the joint N-body trajectory on empty static sky:

| # | UTC Timestamp | ExpNum & CCD | Band / Exp | Gaia-DR3 RA (deg) | Gaia-DR3 Dec (deg) | ADES `σ` | Gaia Stars (`Δα, Δδ` mas) | Min Gaia | Mag (`H_band`) | Ap. S/N | DR10 Static | N-Body `(O−C)` |
|---:|---|---|---|---:|---:|---|---|---:|---|---:|---|---:|
| 1 | `2016-08-11T06:54:51.722Z` | `562845 N17` | `r` / `80 s` | `359.5148318` | `+7.9441395` | `0.07"` | 63 (`+182, -89`) | `42.6"` | `22.93` (`4.76`) | **7.3** | `-1.16σ` | **`0.040″`** |
| 2 | `2016-08-12T07:01:21.326Z` | `563218 N18` | `r` / `49 s` | `359.5051804` | `+7.9419097` | `0.09"` | 61 (`+191, -114`) | `36.5"` | `22.61` (`4.44`) | **7.9** | `-0.24σ` | **`0.136″`** |
| 3 | `2017-07-27T08:11:56.646Z` | `662725 N5` | `r` / `125 s` | `0.1026599` | `+8.3510540` | `0.10"` | 45 (`-1, -33`) | `41.9"` | `22.63` (`4.42`) | **5.9** | `+0.73σ` | **`0.169″`** |
| 4 | `2018-09-18T02:32:57.550Z` | `775039 S5` | `z` / `144 s` | `0.0093829` | `+8.5835878` | `0.10"` | 57 (`+16, -24`) | `37.9"` | `22.16` (`4.04`) | **6.2** | `-1.53σ` | **`0.028″`** |
| 5 | `2018-11-11T03:29:48.532Z` | `793083 N10` | `r` / `57 s` | `359.3889604` | `+8.3018282` | `0.05"` | 58 (`+12, -39`) | `24.7"` | `22.60` (`4.40`) | **11.5** | `-0.83σ` | **`0.036″`** |

**Same-band cross-night transient proof & lowest-SNR transparency.** On `2016-08-11` UTC (`expnum=562845`, `r` 80 s, `SNR = 7.3`), the DECam `r` exposure taken `+24.11 hr` later (`expnum=563218`) measures `SNR = -0.94σ` at the exact `2016-08-11` Gaia-DR3 coordinate, confirming unambiguous sky motion independent of Legacy Survey DR10 (`-1.16σ`). The lowest-SNR precovery epoch (`2017-07-27` UTC, `r` 125 s, `expnum=662725`, `ap S/N = 5.9`) is independently locked by a true cold-start LOOO blind prediction error of `0.211"`, empty DR10 sky (`+0.73σ`), and `41.9"` separation from the nearest Gaia DR3 star. Across 38 shifted-orbit off-track control trials (`±20"..±100"`), **`0/38`** triggered.

## Measured

All 5 archival DECam (`W84`) detections are packaged in ADES 2022 PSV (`2025_NE552_precovery_ades2022.psv`, `astCat = Gaia3`, `photCat = UNK`, 7-decimal coordinates, quadrature `rmsRA`/`rmsDec`) and strict 80-column MPC-80 (`2025_NE552_precovery_mpc80.txt`, Col 72 = `W`). Full chronological 8-planet N-body residuals (`2025_NE552_nbody_residuals.csv`, 25 observations, `RMS_1D = 0.0858"`, `RMS_2D = 0.1214"`, max `0.4096"`):

| # | Source | Stn | UTC Timestamp | RA (deg) | Dec (deg) | `(O−C)_α cosδ` (″) | `(O−C)_δ` (″) | Total (″) | `r` (AU) | `Δ` (AU) |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `DECam_GaiaDR3` | `W84` | `2016-08-11T06:54:51.722` | `359.5148318` | `+7.9441395` | `+0.0387` | `+0.0093` | `0.0398` | `64.3516` | `63.6239` |
| 2 | `DECam_GaiaDR3` | `W84` | `2016-08-12T07:01:21.326` | `359.5051804` | `+7.9419097` | `-0.0871` | `+0.1048` | `0.1363` | `64.3521` | `63.6129` |
| 3 | `DECam_GaiaDR3` | `W84` | `2017-07-27T08:11:56.646` | `0.1026599` | `+8.3510540` | `+0.0807` | `-0.1481` | `0.1687` | `64.5114` | `63.9897` |
| 4 | `DECam_GaiaDR3` | `W84` | `2018-09-18T02:32:57.550` | `0.0093829` | `+8.5835878` | `+0.0124` | `+0.0248` | `0.0277` | `64.7004` | `63.7156` |
| 5 | `DECam_GaiaDR3` | `W84` | `2018-11-11T03:29:48.532` | `359.3889604` | `+8.3018282` | `-0.0226` | `-0.0278` | `0.0358` | `64.7247` | `64.0352` |
| 6 | `MPC` | `X05` | `2025-07-04T08:19:23.347` | `3.8573417` | `+11.3235250` | `-0.0688` | `-0.0341` | `0.0768` | `65.7461` | `65.6645` |
| 7 | `MPC` | `X05` | `2025-07-04T08:20:02.918` | `3.8572667` | `+11.3234944` | `+0.1945` | `+0.0803` | `0.2104` | `65.7461` | `65.6645` |
| 8 | `MPC` | `X05` | `2025-07-08T08:18:12.326` | `3.8526375` | `+11.3332500` | `+0.0960` | `-0.0207` | `0.0982` | `65.7477` | `65.5997` |
| 9 | `MPC` | `X05` | `2025-07-10T07:27:30.355` | `3.8490750` | `+11.3373778` | `-0.1247` | `+0.1617` | `0.2042` | `65.7484` | `65.5681` |
| 10 | `MPC` | `X05` | `2025-07-10T07:28:10.099` | `3.8491500` | `+11.3373917` | `-0.3931` | `+0.1151` | `0.4096` | `65.7484` | `65.5681` |
| 11 | `MPC` | `X05` | `2025-07-10T08:01:29.222` | `3.8490125` | `+11.3374611` | `-0.0918` | `+0.0354` | `0.0984` | `65.7484` | `65.5677` |
| 12 | `MPC` | `X05` | `2025-07-10T08:02:09.139` | `3.8489917` | `+11.3374889` | `-0.0219` | `-0.0612` | `0.0650` | `65.7484` | `65.5677` |
| 13 | `MPC` | `X05` | `2025-07-12T07:38:34.598` | `3.8444042` | `+11.3412833` | `+0.0601` | `-0.0093` | `0.0608` | `65.7492` | `65.5360` |
| 14 | `MPC` | `X05` | `2025-07-19T06:46:52.320` | `3.8213792` | `+11.3513917` | `+0.0586` | `-0.0080` | `0.0591` | `65.7519` | `65.4267` |
| 15 | `MPC` | `X05` | `2025-07-20T06:45:00.000` | `3.8172000` | `+11.3524306` | `+0.0379` | `-0.0460` | `0.0596` | `65.7523` | `65.4113` |
| 16 | `MPC` | `X05` | `2025-07-20T06:56:09.600` | `3.8171583` | `+11.3524444` | `+0.0626` | `-0.0682` | `0.0926` | `65.7523` | `65.4112` |
| 17 | `MPC` | `X05` | `2025-07-22T08:02:09.053` | `3.8079083` | `+11.3541944` | `+0.0048` | `+0.0117` | `0.0126` | `65.7531` | `65.3800` |
| 18 | `MPC` | `X05` | `2025-07-24T07:09:30.096` | `3.7981708` | `+11.3554639` | `+0.0344` | `+0.0392` | `0.0522` | `65.7539` | `65.3505` |
| 19 | `MPC` | `T14` | `2026-08-14T09:48:57.600` | `4.1030625` | `+11.7103306` | `+0.0506` | `-0.0252` | `0.0565` | `65.9025` | `65.2182` |
| 20 | `MPC` | `T14` | `2026-08-14T10:00:01.152` | `4.1030000` | `+11.7103167` | `+0.0217` | `-0.0172` | `0.0277` | `65.9025` | `65.2181` |
| 21 | `MPC` | `T14` | `2026-08-14T10:11:09.888` | `4.1029167` | `+11.7103111` | `+0.0641` | `-0.0395` | `0.0753` | `65.9025` | `65.2180` |
| 22 | `MPC` | `T14` | `2026-08-14T10:22:15.168` | `4.1028625` | `+11.7102944` | `+0.0046` | `-0.0217` | `0.0222` | `65.9025` | `65.2179` |
| 23 | `MPC` | `T14` | `2026-08-14T10:33:19.584` | `4.1027875` | `+11.7102833` | `+0.0188` | `-0.0240` | `0.0305` | `65.9025` | `65.2178` |
| 24 | `MPC` | `T14` | `2026-08-14T10:44:24.864` | `4.1027292` | `+11.7102722` | `-0.0264` | `-0.0263` | `0.0373` | `65.9025` | `65.2178` |
| 25 | `MPC` | `T14` | `2026-09-04T11:33:54.432` | `3.8804458` | `+11.6565833` | `-0.0049` | `-0.0036` | `0.0061` | `65.9105` | `65.0187` |

## Inferred

- **Dynamical class:** With barycentric `a = 52.89288 AU`, `e = 0.31967`, `q = 35.98437 AU`, `Q = 69.801 AU`, and `i = 18.0369°` (`P = 384.43 yr`), `2025 NE552` is a high-inclination scattered/detached outer trans-Neptunian body currently approaching aphelion (`r = 64.35 → 65.91 AU` across `2016–2026`).
- **Exact IAU `H–G` (`G = 0.15`) photometry & dwarf-planet size regime:** MPC lists `H_MPC = 4.33` (mixed Rubin/CFHT). Evaluating exact IAU `H–G` (`G = 0.15`) phase corrections per bandpass gives DECam `H_r = 4.429 ± 0.148` (`n = 4`, matching MPC `H_r = 4.243 ± 0.303`, `n = 7`) and DECam `H_z = 4.037` (`n = 1`, matching MPC `H_z = 4.086 ± 0.132`, `n = 3`; MPC `H_i = 4.101 ± 0.112`, `n = 5`). Applying a standard red-TNO color transform `V − r ≈ +0.25–0.35` implies `H_V ≈ 4.55–4.75`, yielding **`D ≈ 430–578 km`** for `p_V = 0.08–0.12` (vs. **`522–640 km`** at `H_MPC = 4.33` for `p_V = 0.08–0.12`, or **`405–905 km`** across the broad TNO albedo range `p_V = 0.04–0.20`), placing `2025 NE552` squarely in the icy-body hydrostatic-equilibrium dwarf planet candidate regime.

## Confidence

High. Combining 5 independent single-epoch, Gaia-DR3-registered DECam (`W84`) detections with the existing MPC observations locks a 5-opposition, 10.07-year 8-planet N-body orbit (`RMS_1D = 0.0858"`, dual-engine agreement `0.00000"`) verified by true cold-start LOOO blind predictions (`0.100"–0.256"`), 5/5 clean IMCCE SkyBoT checks, `>= 24.7"` Gaia DR3 isolation, empty independent Legacy Survey DR10 static sky, and `0/38` shifted-orbit null controls.

## Left out

- Only clean, Gaia-DR3-registered single-epoch DECam exposures passing aperture/matched-filter S/N, empty DR10 static-sky absence, and `> 10"` Gaia DR3 isolation are included (`5/5` epochs).
- Raw NOIRLab FITS CCD cutouts are excluded from git per repository size limits; exact `expnum`, CCD `extname`, HDU, and NOIRLab `md5` receipts for every epoch are recorded in `summary.json`.

## Open questions

- Formal MPC ADES 2022 submission of the 5 Gaia-DR3 DECam precoveries (lowering `U` from `8` to `~2–3` and securing permanent numbering eligibility).
- High-SNR multi-band `g, r, i, z` photometry and thermal-IR/occultation follow-up to measure albedo `p_V`, true diameter, and rotational light-curve amplitude.
- Long-term N-body resonance stability integration (testing proximity to the `7:3` or `12:5` Neptunian mean-motion resonances).

## Reproduce

- **Preprint & Code:** https://doi.org/10.5281/zenodo.25099487 · https://github.com/nnnvs/planet-hunt/tree/5890fe5

Run `python3 -I findings/code/2025-ne552-precovery/verify.py` (100% Python 3 standard library, zero network calls, `< 1 s`). The script verifies hygiene (no personal emails or local paths), exact ADES 2022 PSV ↔ MPC-80 (Col 72 = `W`) ↔ residual CSV parity, recomputes `(O - C)` `RMS_1D` (`0.0858"`), `RMS_2D` (`0.1214"`), and max residual (`0.4096"`), checks barycentric Keplerian element consistency, recomputes exact IAU `H–G` (`G = 0.15`) photometry and diameter bounds, validates all cold-start LOOO holdouts and SkyBoT receipts, and asserts exact parity with `viewer_data.el` and all 25 sorted `viewer_data.obs_jd` entries in `findings/2025-ne552-precovery.md`.

## Corrections

- `2026-12-11`: Initial Skydex submission.
