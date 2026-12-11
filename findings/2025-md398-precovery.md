---
id: 2025-md398-precovery
name: "2025 MD398"
short_description: "9.22-yr, 4-opp DECam rescue of 25-day Rubin dwarf planet 2025 MD398 (31.5 mas N-body RMS across 18 obs)"
subtitle: "Hot Classical Dwarf Planet Candidate · a = 43.68 AU · i = 20.98° · 31.5 mas RMS · 4 oppositions"
claim: "Archival CTIO 4 m / DECam (W84) single-exposure precovery of the unsecured 1-opposition, 25-day (U = 9) Rubin dwarf planet candidate 2025 MD398 (K25Md8D; H_MPC = 5.21, H_V ≈ 5.51, V = 21.82) across 6 high-S/N (SNR 8.0–37.9) Gaia-DR3-registered frames in g, VR, i, and z (2016, 2017, 2019) rescues its arc to 4 oppositions over 9.22 years (18 observations) with an extraordinary 8-planet N-body RMS_1D = 0.0315\" (31.5 mas; RMS_2D = 0.0446\", max = 0.0713\"), locking a hot classical orbit (a = 43.683 AU, e = 0.0961, q = 39.486 AU, i = 20.977°) passing every cold-start LOOO holdout to 0.027\"–0.089\", 6/6 clean SkyBoT checks, 0/54 shifted-orbit nulls, and a same-band DECam z cross-night transient proof on 2017-04-07 UTC."
claim_type: precovery
status: candidate
kind: dwarf-planet-candidate
moving: true
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
discovered_date: "2026-12-11"
viewer: solar-orbit
coords:
  ra_deg: 234.4545051
  dec_deg: -25.3350188
  epoch_mjd: 57509.185475
identifiers:
  - "2025 MD398"
  - "K25Md8D"
  - "doi:10.5281/zenodo.25099487"
images:
  cutout: findings/assets/2025-md398-precovery/2025_MD398_blinker.webp
  cutout_label: "North-up East-left 24″ × 24″ single-epoch DECam (W84) precovery blinker for 2025 MD398: 6 epochs (DECam Sci | Legacy Survey DR10 Ref | Difference Sci − Ref)"
  crosshair: false
  fov_arcsec: 24.0
  scale_label: '24" × 24" WCS-reprojected DECam single-epoch stamps (North up, East left) vs. Legacy Survey DR10 & Difference'
summary_rows:
  - label: orbit
    value: "a 43.683 AU · e 0.0961 · i 20.977°"
    dim: "hot classical TNO · q 39.486 AU · Q 47.88 AU · P 288.5 yr"
  - label: arc rescue
    value: "25 days (1 opp, U=9) → 9.22 yr (4 opp, 2016–2025)"
    dim: "12 Rubin X05 (2025) + 6 Gaia-DR3 DECam (W84) precoveries in g, VR, i, z"
  - label: astrometry
    value: "N-body RMS_1D 0.0315\" (31.5 mas; max 0.0713\")"
    dim: "18 obs · RMS_2D 0.0446\" · ALL cold-start LOOO 0.027\"–0.089\""
  - label: controls
    value: "0/54 shifted-orbit nulls · 6/6 SkyBoT clean"
    dim: "min Gaia DR3 sep 11.85\" · max DR10 static SNR +0.60σ"
  - label: size
    value: "H_MPC 5.21 · H_V ≈ 5.51 (V = 21.82; g−i = +1.13)"
    dim: "D ≈ 303–372 km (H_V) / 348–427 km (H_MPC) at p_V 0.08–0.12 (270–603 km at 0.04–0.20)"
viewer_data:
  export_pill: "Dwarf Planet Candidate 2025 MD398 · a = 43.68 AU · i = 20.98° · 31.5 mas RMS · 4 opp (9.22 yr)"
  el:
    a: 43.68343
    e: 0.09608
    i: 20.9771
    node: 252.6553
    peri: 194.6459
    M0: 151.6811
    n: 0.0034160180
    epoch: 2459905.102141
  obs_jd:
    - 2457509.685475
    - 2457511.853880
    - 2457849.686170
    - 2457850.780076
    - 2458543.869119
    - 2458619.581990
    - 2460851.526223
    - 2460858.672231
    - 2460859.677122
    - 2460867.496302
    - 2460867.498156
    - 2460868.620863
    - 2460869.621127
    - 2460869.622224
    - 2460870.693221
    - 2460870.693663
    - 2460875.644580
    - 2460876.601723
reproduce:
  command: "python3 -I findings/code/2025-md398-precovery/verify.py"
  files:
    - path: findings/code/2025-md398-precovery/verify.py
      label: "Stdlib-only verifier (python3 -I): hygiene, ADES/MPC-80/CSV parity, N-body RMS, Kepler elements, H-G photometry, LOOO, and viewer_data parity"
    - path: findings/code/2025-md398-precovery/2025_MD398_precovery_ades2022.psv
      label: "ADES 2022 PSV astrometry (6 Gaia-DR3 DECam W84 precoveries, contact email stripped)"
    - path: findings/code/2025-md398-precovery/2025_MD398_precovery_mpc80.txt
      label: "80-column MPC astrometry (6 Gaia-DR3 DECam W84 precoveries, Col 72 = 'W')"
    - path: findings/code/2025-md398-precovery/2025_MD398_nbody_residuals.csv
      label: "8-planet DOP853 N-body astrometric residuals across all 18 observations"
    - path: findings/code/2025-md398-precovery/summary.json
      label: "Machine-readable barycentric elements, IAU H-G photometry, cold-start LOOO holdouts, DECam receipts, and SkyBoT / null controls"
  repo: "https://github.com/nnnvs/planet-hunt/tree/5890fe5"
  data_inputs: "NOIRLab Astro Data Archive public DECam InstCal CCDs (W84, 2016–2019; exact expnum/CCD/MD5 in summary.json), live MPC observations of 2025 MD398 (X05), Gaia DR3 TAP, IMCCE SkyBoT, and Legacy Survey DR10."
credit:
  observed_by: "CTIO Blanco 4 m / DECam (NOIRLab archival W84) and Vera C. Rubin Observatory (2025 MPC X05)"
  measured_by: "Original 2025 Rubin (X05) astrometry as archived at MPC; 2016–2019 Gaia-DR3-registered archival DECam precovery measurements by Nikhil Vinay Sharma"
  found_by: "Nikhil Vinay Sharma (@nnnvs; ORCID 0009-0007-9457-0096; Independent researcher, USA)"
data:
  survey: "NOIRLab DECam Public Archive (W84) + MPC Rubin Observatory (X05) + Gaia DR3 + Legacy Survey DR10"
  release: "Public NOIRLab DECam InstCal archive, live MPC observations/ITF/WAMO, Gaia DR3, IMCCE SkyBoT, and Legacy Survey DR10 as of 2026-12-11"
  usage_rules: "100% public archival data (NOIRLab DECam, MPC, Gaia DR3, Legacy Survey DR10)."
known_check:
  date: "2026-12-11"
  sources:
    - "Live MPC get-obs & Distant.txt for 2025 MD398 (confirmed 1-opp 25-day arc, 12 X05 obs only, U=9, ref E2026-P02; zero 2016–2019 obs)"
    - "IMCCE SkyBoT conesearch across all 6 DECam precovery epochs (6/6 OK, 0 other Solar System objects within 30\")"
    - "Gaia DR3 TAP across all 6 DECam epochs (min star separation 11.85\"–43.13\")"
    - "Legacy Survey DR10 static stacks (max independent static SNR +0.60σ) + same-band DECam z cross-night check (expnum=637614 vs 638077: -0.24σ empty sky)"
    - "MPCORB.DAT.gz, CometEls.txt, OrbitSift 407-GCT (nearest GCT0044 at pole 0.873°, a=30.0 AU, H=7.2 — unrelated), and full Skydex scan"
  result: "2025 MD398 holds only 12 Rubin X05 observations (25-day 2025 arc, U=9) at the MPC as of 2026-12-11, with zero prior 2016–2019 recoveries in MPC, Skydex, or OrbitSift. SkyBoT is 6/6 clean, 0 Gaia DR3 stars lie within 11.8\", and independent DR10 + same-band cross-night controls confirm 100% transient nature on all 6 epochs."
reported_to: "Zenodo preprint doi:10.5281/zenodo.25099487 (2026-12-11); not yet submitted to MPC"
---

## Evidence

**4-opposition, 9.22-year, 31.5-mas-RMS rescue of 25-day `U = 9` Rubin dwarf planet candidate `2025 MD398` (`K25Md8D`).** In the MPC catalog (`ref E2026-P02`), `2025 MD398` was an unsecured 1-opposition, 25-day Rubin (`X05`) object (`U = 9`, 12 obs from `2025-06-25` to `2025-07-20`, short-arc `a = 50.7777 AU, q = 45.588 AU, i = 18.172°`, `2015–2020` ephemeris uncertainty `82'–259'`). Searching NOIRLab DECam (`W84`) single-CCD InstCal exposures along the barycentric N-body Line of Variations recovered **`2025 MD398` at high S/N (`ap S/N = 8.0–37.9`) in 6 independent Gaia-DR3-registered frames spanning 3 earlier oppositions (`2016, 2017, 2019`) across 4 distinct filters (`g, VR, i, z`)**. The combined **18-observation, 4-opposition (`2016, 2017, 2019, 2025`), `9.218-yr` (`3366.92 d`)** dataset fits our 8-planet `DOP853` N-body trajectory with an extraordinary **`RMS_1D = 0.0315"` (`31.5 mas`)**, `RMS_2D = 0.0446"`, `RA = 0.0319"`, `Dec = 0.0311"`, and **maximum residual `0.0713"` across all 18 observations** (DECam max `0.0662"`, peaking at `0.0068"` on `2016-05-03`). Dual independent N-body engines (`bary_nbody.py` and `nbody_engine.py`, both using Astropy `builtin` planetary ephemerides) agree to **`0.00000"`** across the entire 9.22-year arc.

| Barycentric J2000 Ecliptic Orbit (`JD 2459905.102141` / `MJD 59904.602141 TDB`) | `a` (AU) | `e` | `i` (°) | `Ω` (°) | `ω` (°) | `M` (°) | `q` (AU) | `Q` (AU) | `P` (yr) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **New locked 4-opp N-body fit** | `43.68343` | `0.09608` | `20.9771` | `252.6553` | `194.6459` | `151.6811` | `39.48612` | `47.881` | `288.53` |
| *Prior MPC 1-opp orbit (`U = 9`, `25 days`)* | `50.7777` | `0.10221` | `18.172` | — | — | — | `45.588` | `55.968` | — |

**True cold-start leave-one-opposition-out (LOOO) blind predictions.** Holding out each precovery/linked opposition completely and refitting the 8-planet N-body orbit from scratch (`init_state=None`, cold barycentric 2-body initialization) recovers every held-out opposition blindly to **`0.027"–0.089"`**:

| Cold-Start Holdout Opposition (`init_state=None`) | Held-Out Obs | Individual Blind Offsets | Median Blind Offset | Max Blind Offset |
|---|---:|---|---:|---:|
| Drop **2016** (`W84` DECam) | 2 | `0.058"`, `0.052"` | **0.055″** | 0.058″ |
| Drop **2017** (`W84` DECam) | 2 | `0.077"`, `0.028"` | **0.052″** | 0.077″ |
| Drop **2019** (`W84` DECam) | 2 | `0.089"`, `0.027"` | **0.058″** | 0.089″ |

**Gaia-DR3-registered single-epoch DECam (`W84`) detections.** Each archival CCD was independently registered to Gaia DR3 ICRF (`60–64` clean proper-motion-propagated field stars per CCD). All 6 detections (`ap S/N = 8.0–37.9`) land cleanly on the joint N-body trajectory on empty static sky:

| # | UTC Timestamp | ExpNum & CCD | Band / Exp | Gaia-DR3 RA (deg) | Gaia-DR3 Dec (deg) | ADES `σ` | Gaia Stars (`Δα, Δδ` mas) | Min Gaia | Mag (`H_band`) | Ap. S/N | DR10 Static | N-Body `(O−C)` |
|---:|---|---|---|---:|---:|---|---|---:|---|---:|---|---:|
| 1 | `2016-05-01T04:27:05.061Z` | `538377 N22` | `VR` / `100 s` | `234.4545051` | `-25.3350188` | `0.05"` | 63 (`-56, -36`) | `43.1"` | `22.40` (`5.62`) | **37.9** | `+0.60σ` | **`0.015″`** |
| 2 | `2016-05-03T08:29:35.220Z` | `539240 N22` | `VR` / `100 s` | `234.4139744` | `-25.3253442` | `0.05"` | 60 (`-56, -24`) | `11.8"` | `22.34` (`5.57`) | **17.6** | `-1.08σ` | **`0.007″`** |
| 3 | `2017-04-06T04:28:05.066Z` | `637614 S25` | `z` / `90 s` | `236.0586397` | `-25.2868392` | `0.06"` | 61 (`-29, -18`) | `30.2"` | `21.79` (`4.94`) | **8.0** | `-0.71σ` | **`0.066″`** |
| 4 | `2017-04-07T06:43:18.597Z` | `638077 N18` | `z` / `149 s` | `236.0436782` | `-25.2841398` | `0.05"` | 64 (`-12, -16`) | `20.2"` | `21.65` (`4.80`) | **12.5** | `+0.14σ` | **`0.037″`** |
| 5 | `2019-03-01T08:51:31.869Z` | `828913 S22` | `g` / `90 s` | `238.6694133` | `-25.0181973` | `0.05"` | 63 (`-31, -29`) | `28.8"` | `23.05` (`6.13`) | **10.8** | `-0.47σ` | **`0.066″`** |
| 6 | `2019-05-16T01:58:03.923Z` | `858533 N6` | `i` / `120 s` | `237.7546492` | `-24.8457204` | `0.05"` | 64 (`-56, -25`) | `22.4"` | `21.76` (`5.01`) | **13.6** | `-1.15σ` | **`0.032″`** |

**Smoking-gun same-band cross-night transient proof (`2017-04-07` UTC `z`, `expnum=638077`) & controls.** On `2017-04-07` UTC (`expnum=638077`, `z` 149 s, `SNR = 12.5`, `O−C = 0.037"`), the Legacy Survey DR10 `z` mosaic shows a `+8.8σ` coadd ghost because `expnum=638077` itself was co-added into the DR10 `z` stack. Two independent controls prove 100% transient nature: (1) the independent DR10 `r`-band static stack at the exact same pixel measures **`+0.14σ`** empty sky, and (2) our **same-band DECam `z` exposure `expnum=637614` taken `-26.25 hr` earlier** (`2017-04-06` UTC) measures **`SNR = -0.24σ` empty sky** at the exact `2017-04-07` Gaia-DR3 coordinate (and symmetrically, `expnum=638077` measures `-1.14σ` empty sky at the `2017-04-06` coordinate). Likewise, the `2016-05-01` (`expnum=538377`, `VR`, `SNR = 37.9`) and `2016-05-03` (`expnum=539240`, `VR`, `SNR = 17.6`) pair confirms cross-night motion across `±52.04 hr` (`+1.15σ` and `-2.08σ` empty sky). Across all 6 epochs: `6/6` SkyBoT `OK` (`0` other objects within `30"`), `0/54` shifted-orbit nulls, and `min_Gaia_sep = 11.85"–43.13"`.

## Measured

All 6 archival DECam (`W84`) detections are packaged in ADES 2022 PSV (`2025_MD398_precovery_ades2022.psv`, `astCat = Gaia3`, `photCat = UNK`, 7-decimal coordinates, quadrature `rmsRA`/`rmsDec`) and strict 80-column MPC-80 (`2025_MD398_precovery_mpc80.txt`, Col 72 = `W`). Full chronological 8-planet N-body residuals (`2025_MD398_nbody_residuals.csv`, 18 observations, `RMS_1D = 0.0315"`, `RMS_2D = 0.0446"`, max `0.0713"`):

| # | Source | Stn | UTC Timestamp | RA (deg) | Dec (deg) | `(O−C)_α cosδ` (″) | `(O−C)_δ` (″) | Total (″) | `r` (AU) | `Δ` (AU) |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `DECam_GaiaDR3` | `W84` | `2016-05-01T04:27:05.061` | `234.4545051` | `-25.3350188` | `+0.0122` | `-0.0089` | `0.0151` | `47.1887` | `46.2294` |
| 2 | `DECam_GaiaDR3` | `W84` | `2016-05-03T08:29:35.220` | `234.4139744` | `-25.3253442` | `+0.0068` | `+0.0007` | `0.0068` | `47.1890` | `46.2191` |
| 3 | `DECam_GaiaDR3` | `W84` | `2017-04-06T04:28:05.066` | `236.0586397` | `-25.2868392` | `-0.0640` | `-0.0170` | `0.0662` | `47.2331` | `46.5018` |
| 4 | `DECam_GaiaDR3` | `W84` | `2017-04-07T06:43:18.597` | `236.0436782` | `-25.2841398` | `+0.0368` | `-0.0018` | `0.0368` | `47.2333` | `46.4890` |
| 5 | `DECam_GaiaDR3` | `W84` | `2019-03-01T08:51:31.869` | `238.6694133` | `-25.0181973` | `+0.0283` | `+0.0596` | `0.0660` | `47.3170` | `47.1621` |
| 6 | `DECam_GaiaDR3` | `W84` | `2019-05-16T01:58:03.923` | `237.7546492` | `-24.8457204` | `-0.0216` | `-0.0236` | `0.0320` | `47.3255` | `46.3236` |
| 7 | `MPC` | `X05` | `2025-06-25T00:37:45.667` | `243.9771500` | `-23.5937444` | `-0.0122` | `+0.0157` | `0.0199` | `47.5421` | `46.6357` |
| 8 | `MPC` | `X05` | `2025-07-02T04:08:00.758` | `243.8625917` | `-23.5645111` | `+0.0562` | `-0.0117` | `0.0574` | `47.5427` | `46.6975` |
| 9 | `MPC` | `X05` | `2025-07-03T04:15:03.341` | `243.8473833` | `-23.5604972` | `-0.0339` | `+0.0200` | `0.0394` | `47.5428` | `46.7071` |
| 10 | `MPC` | `X05` | `2025-07-10T23:54:40.493` | `243.7370917` | `-23.5301167` | `+0.0087` | `-0.0167` | `0.0188` | `47.5435` | `46.7904` |
| 11 | `MPC` | `X05` | `2025-07-10T23:57:20.678` | `243.7370750` | `-23.5301139` | `-0.0183` | `-0.0019` | `0.0184` | `47.5435` | `46.7904` |
| 12 | `MPC` | `X05` | `2025-07-12T02:54:02.563` | `243.7224625` | `-23.5259139` | `-0.0086` | `+0.0302` | `0.0314` | `47.5436` | `46.8035` |
| 13 | `MPC` | `X05` | `2025-07-13T02:54:25.373` | `243.7097708` | `-23.5221861` | `-0.0360` | `-0.0142` | `0.0387` | `47.5437` | `46.8154` |
| 14 | `MPC` | `X05` | `2025-07-13T02:56:00.154` | `243.7097542` | `-23.5221944` | `-0.0275` | `+0.0305` | `0.0411` | `47.5437` | `46.8154` |
| 15 | `MPC` | `X05` | `2025-07-14T04:38:14.294` | `243.6964333` | `-23.5182583` | `-0.0072` | `+0.0613` | `0.0617` | `47.5438` | `46.8283` |
| 16 | `MPC` | `X05` | `2025-07-14T04:38:52.483` | `243.6964083` | `-23.5182278` | `+0.0571` | `-0.0427` | `0.0713` | `47.5438` | `46.8283` |
| 17 | `MPC` | `X05` | `2025-07-19T03:28:11.712` | `243.6391667` | `-23.5005694` | `-0.0092` | `-0.0161` | `0.0185` | `47.5443` | `46.8910` |
| 18 | `MPC` | `X05` | `2025-07-20T02:26:28.867` | `243.6289167` | `-23.4972528` | `+0.0325` | `-0.0628` | `0.0707` | `47.5444` | `46.9036` |

## Inferred

- **Dynamical class (high-inclination hot classical TNO):** Rescuing the 25-day `U = 9` arc corrects `a` by `-7.09 AU` (`50.78 → 43.683 AU`), `q` by `-6.10 AU` (`45.59 → 39.486 AU`), and `i` by `+2.81°` (`18.17° → 20.977°`), locking a bright, high-inclination **hot classical Kuiper Belt orbit** (barycentric `a = 43.68343 AU`, `e = 0.09608`, `q = 39.48612 AU`, `Q = 47.881 AU`, `i = 20.9771°`, `P = 288.53 yr`).
- **Exact IAU `H–G` (`G = 0.15`) multi-band photometry & surface color:** MPC lists `H_MPC = 5.21` (`V ≈ 21.82`). Exact IAU `H–G` (`G = 0.15`) shows textbook cross-survey agreement between DECam and Rubin across every filter: DECam `H_i = 5.006` vs. MPC `H_i = 4.993 ± 0.065` (`0.013 mag` match!), DECam `H_z = 4.872 ± 0.068` (`n = 2`) vs. MPC `H_z = 4.766 ± 0.073` (`n = 5`), DECam `H_VR = 5.597 ± 0.024` (`n = 2`), MPC `H_r = 5.254` (`n = 1`), and DECam `H_g = 6.133` vs. MPC `H_g = 5.920 ± 0.009` (`n = 2`). This yields a moderately red hot-classical surface color `g − i = +1.13` and `H_V ≈ 5.51` (`V − r ≈ +0.26`), implying **`D ≈ 303–372 km`** at `H_V = 5.51` (`p_V = 0.08–0.12`) or **`D ≈ 348–427 km`** at `H_MPC = 5.21` (`p_V = 0.08–0.12`; **`270–603 km`** across `p_V = 0.04–0.20`).

## Confidence

High. Combining 6 independent single-epoch, Gaia-DR3-registered DECam (`W84`) detections with the existing MPC observations locks a 4-opposition, 9.22-year 8-planet N-body orbit (`RMS_1D = 0.0315"`, dual-engine agreement `0.00000"`) verified by true cold-start LOOO blind predictions (`0.027"–0.089"`), 6/6 clean IMCCE SkyBoT checks, `>= 11.8"` Gaia DR3 isolation, empty independent Legacy Survey DR10 static sky, and `0/54` shifted-orbit null controls.

## Left out

- **Strictly excluded 2013 ITF tracklet `D205c08` (`807`, `2013-05-10`, 2 obs):** Although `D205c08` initially appeared compatible with the loose 25-day Rubin arc, extrapolating the locked `31.5 mas` `2016–2025` orbit backward to `2013-05-10` misses `D205c08` by **`7.6"`** (`> 100×` our residual scatter). `D205c08` is therefore unrelated and strictly excluded from our fit, ADES, and MPC-80 files.
- Raw NOIRLab FITS CCD files are omitted from git; exact `expnum`, CCD `extname`, HDU, and `md5` receipts (including `expnum=638077` on `2017-04-07`) are preserved in `summary.json`.

## Open questions

- Formal MPC ADES 2022 submission of the 6 Gaia-DR3 DECam precoveries (upgrading `2025 MD398` from 1 opp `U = 9` to 4 opp `U ~ 2–3`, securing recovery in 2026+).
- Targeted stellar-occultation campaigns (immediately viable thanks to its bright `V ≈ 21.8` magnitude and `31.5 mas` N-body astrometric lock) to measure chord diameter and search for rings/satellites.
- Near-IR/JWST or deep ground-based spectroscopy to test volatile/water-ice absorption bands on this bright `i = 21°` hot-classical body.

## Reproduce

- **Preprint & Code:** https://doi.org/10.5281/zenodo.25099487 · https://github.com/nnnvs/planet-hunt/tree/5890fe5

Run `python3 -I findings/code/2025-md398-precovery/verify.py` (100% Python 3 standard library, zero network calls, `< 1 s`). The script verifies hygiene (no personal emails or local paths), exact ADES 2022 PSV ↔ MPC-80 (Col 72 = `W`) ↔ residual CSV parity, recomputes `(O - C)` `RMS_1D` (`0.0315"`), `RMS_2D` (`0.0446"`), and max residual (`0.0713"`), checks barycentric Keplerian element consistency, recomputes exact IAU `H–G` (`G = 0.15`) photometry and diameter bounds, validates all cold-start LOOO holdouts and SkyBoT receipts, and asserts exact parity with `viewer_data.el` and all 18 sorted `viewer_data.obs_jd` entries in `findings/2025-md398-precovery.md`.

## Corrections

- `2026-12-11`: Initial Skydex submission.
