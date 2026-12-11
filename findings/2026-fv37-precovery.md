---
id: 2026-fv37-precovery
name: "2026 FV37 + RL021SE"
short_description: "12.26-yr, 4-opp rescue of 149.2-AU scattered-disk / boundary-ETNO 2026 FV37 via DECam + ITF RL021SE"
subtitle: "149.2-AU Distant Scattered-Disk / Boundary-ETNO · a = 149.17 AU · q = 35.09 AU · 4 opp (2014–2026, +RL021SE)"
claim: "Archival CTIO 4 m / DECam (W84) single-exposure precovery (4 Gaia-DR3-registered frames in 2019 and 2021) combined with cross-opposition linkage to the unlinked live MPC Isolated Tracklet File tracklet RL021SE (W84, 2014-03-26, 3 obs, live WAMO status='I') rescues the 1-opposition, 91-day (U = 7) Rubin distant scattered-disk / boundary-ETNO 2026 FV37 (K26F37V; H_MPC = 7.00) to 4 oppositions over 12.26 years (26 observations; 8-planet N-body RMS_1D = 0.0609\", RMS_2D = 0.0861\"), locking a barycentric orbit of a = 149.165 ± 0.017 AU (just shy of the 150 AU ETNO threshold), e = 0.76476 ± 0.00002, q = 35.0892 ± 0.0004 AU, Q = 263.24 ± 0.03 AU, and i = 20.2423°, with cold-start LOOO blind predictions of 0.093\"–1.016\" (predicting 2014 RL021SE across a 5-year gap to 0.73\"–1.02\"), direct same-band cross-night g-band null (-0.50σ) on 2019-03-02, 4/4 clean 125\" SkyBoT checks, and 1/236 equalized DR10-footprint null controls."
claim_type: link
status: candidate
kind: scattered-disk-tno
moving: true
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
discovered_date: "2026-12-11"
viewer: solar-orbit
coords:
  ra_deg: 198.5284512
  dec_deg: -14.5407680
  epoch_mjd: 59296.158019
identifiers:
  - "2026 FV37"
  - "K26F37V"
  - "RL021SE W84"
images:
  cutout: findings/assets/2026-fv37-precovery/2026_FV37_blinker.webp
  cutout_label: "North-up East-left 24″ × 24″ single-epoch DECam (W84) precovery blinker for 2026 FV37: 4 epochs across 2019 and 2021 (DECam Sci | Legacy Survey DR10 Static | Difference Sci − Ref)"
  crosshair: false
  fov_arcsec: 24.0
  scale_label: '24" × 24" WCS-reprojected DECam single-epoch stamps (North up, East left) vs. Legacy Survey DR10 & Difference'
summary_rows:
  - label: orbit
    value: "a 149.165 ± 0.017 AU · q 35.089 AU"
    dim: "distant scattered-disk / boundary-ETNO · e 0.76476 · Q 263.24 AU · i 20.242° · P 1,821 yr"
  - label: arc rescue
    value: "91 days (1 opp, U=7) → 12.26 yr (4 opp, 2014–2026)"
    dim: "19 Rubin X05 + 4 Gaia-DR3 DECam (2019, 2021) + 3 live MPC ITF RL021SE (2014 W84)"
  - label: astrometry
    value: "N-body RMS_1D 0.0609\" (RMS_2D 0.0861\")"
    dim: "26 obs · max 0.2048\" · cold-start LOOO 0.093\"–0.247\" (2019/2021), 0.73\"–1.02\" (2014)"
  - label: controls
    value: "1/236 equalized DR10 nulls · 4/4 SkyBoT clean"
    dim: "cross-night g-band null -0.50σ · live WAMO RL021SE status=\"I\" · min Gaia sep 22.30\""
  - label: size
    value: "H_MPC 7.00 (H_i 6.74) · H_V ≈ 7.20–7.40"
    dim: "D ≈ 118–265 km (H_MPC) / 103–230 km (H_V 7.30) at p_V 0.04–0.20"
viewer_data:
  export_pill: "149.2-AU Scattered-Disk / Boundary-ETNO 2026 FV37 + RL021SE · Q = 263.2 AU · 4 opp (12.26 yr)"
  el:
    a: 149.16456
    e: 0.76476
    i: 20.2423
    node: 5.3822
    peri: 242.1119
    M0: 356.3797
    n: 0.0005413732
    epoch: 2460314.001598
  obs_jd:
    - 2456742.647380
    - 2456742.715320
    - 2456742.784720
    - 2458542.813674
    - 2458544.816511
    - 2459287.821028
    - 2459296.658019
    - 2461129.654016
    - 2461136.779194
    - 2461138.770299
    - 2461142.773391
    - 2461151.722644
    - 2461151.748415
    - 2461152.766458
    - 2461155.624934
    - 2461156.601751
    - 2461172.693933
    - 2461172.719268
    - 2461179.682506
    - 2461179.719188
    - 2461180.555803
    - 2461184.558425
    - 2461218.561225
    - 2461218.588891
    - 2461219.600783
    - 2461220.643020
reproduce:
  command: "python3 -I findings/code/2026-fv37-precovery/verify.py"
  files:
    - path: findings/code/2026-fv37-precovery/verify.py
      label: "Stdlib-only verifier (python3 -I): hygiene, ADES/MPC-80/CSV/ITF-linkage parity, N-body RMS, cross-night g-null & excised-frame checks, H-G photometry, LOOO, and viewer_data parity"
    - path: findings/code/2026-fv37-precovery/2026_FV37_precovery_ades2022.psv
      label: "ADES 2022 PSV astrometry (4 Gaia-DR3 DECam W84 precoveries, contact email stripped)"
    - path: findings/code/2026-fv37-precovery/2026_FV37_precovery_mpc80.txt
      label: "80-column MPC astrometry (4 Gaia-DR3 DECam W84 precoveries, Col 72 = 'W')"
    - path: findings/code/2026-fv37-precovery/2026_FV37_itf_linkage_mpc80.txt
      label: "Combined 80-column MPC ITF linkage file (3 verbatim live-ITF RL021SE W84 rows + 4 Gaia-DR3 DECam precoveries)"
    - path: findings/code/2026-fv37-precovery/2026_FV37_nbody_residuals.csv
      label: "8-planet DOP853 N-body astrometric residuals across all 26 observations"
    - path: findings/code/2026-fv37-precovery/summary.json
      label: "Machine-readable barycentric elements, 1σ uncertainties, IAU H-G photometry, cold-start LOOO holdouts, DECam receipts, excised-spike audit log, and SkyBoT / null controls"
  repo: null
  data_inputs: "NOIRLab Astro Data Archive public DECam InstCal CCDs (W84; expnum 828522 S23, 829227 N7, 973612 S14, 976132 N3; exact MD5/HDU in summary.json), public MPC ITF (RL021SE W84, 2014-03-26), live MPC observations of 2026 FV37 (X05), Gaia DR3 TAP, IMCCE SkyBoT, and Legacy Survey DR10."
credit:
  observed_by: "CTIO Blanco 4 m / DECam (NOIRLab archival W84 program 2019A-0305 [Jeff Carlin, Yumi Choi, Andrew Pace, David Nidever, Erik Tollerud, Ting Li, Julio Carballo] and 2014 MPC ITF RL021SE) and Vera C. Rubin Observatory (2026 MPC X05)"
  measured_by: "Original 2026 Rubin (X05) and 2014 ITF RL021SE (W84) astrometry as archived at MPC; 2019 and 2021 Gaia-DR3-registered archival DECam precovery measurements and cross-opposition linkage by Nikhil Vinay Sharma"
  found_by: "Nikhil Vinay Sharma (@nnnvs; ORCID 0009-0007-9457-0096; Independent researcher, USA)"
data:
  survey: "NOIRLab DECam Public Archive (W84) + MPC Isolated Tracklet File (RL021SE) + MPC Rubin (X05) + Gaia DR3 + Legacy Survey DR10"
  release: "Public NOIRLab DECam InstCal archive, live MPC observations/ITF/WAMO, Gaia DR3, IMCCE SkyBoT, and Legacy Survey DR10 as of 2026-12-11"
  usage_rules: "100% public archival data (NOIRLab DECam, MPC, Gaia DR3, Legacy Survey DR10)."
known_check:
  date: "2026-12-11"
  sources:
    - "Live MPC get-obs & Distant.txt for 2026 FV37 (confirmed 1-opp 91-day arc, 19 X05 obs only, U=7, 2026-03-30 to 2026-06-29)"
    - "Live MPC WAMO API for RL021SE (W84, 2014-03-26, 3/3 rows status='I', iau_desig=null — unlinked)"
    - "IMCCE SkyBoT 125\" conesearch across all 4 DECam precovery epochs (4/4 OK, 0 Solar System objects within 125\")"
    - "Gaia DR3 TAP across all 4 DECam epochs (min star separation 22.30\"–54.96\")"
    - "Legacy Survey DR10 deep stacks (independent-band static SNR -1.29σ to +0.43σ) + direct same-band cross-night g-band null (-0.50σ on expnum 828522 for 2019-03-02), arXiv/Zenodo literature check, OrbitSift 407-GCT (nearest GCT0431 at pole 1.256°, a=64.89 AU — unrelated), and full Skydex scan"
  result: "2026 FV37 holds only 19 Rubin X05 observations (91-day 2026 arc) at the MPC, and RL021SE (3 W84 rows from 2014-03-26) remains unlinked (status='I') in live MPC WAMO as of 2026-12-11. Zero prior recoveries or linkages exist in MPC, Skydex, arXiv, Zenodo, or OrbitSift."
reported_to: "Zenodo preprint doi:10.5281/zenodo.25108796 (2026-12-11); not yet submitted to MPC"
---

## Evidence

**4-opposition, 12.26-year rescue of the `149.2 AU` distant scattered-disk / boundary-ETNO `2026 FV37` (`K26F37V`) via DECam precoveries and live ITF linkage `RL021SE`.** Prior to this work, `2026 FV37` was an unsecured 1-opposition, 91-day Rubin (`X05`) object (`U = 7`, `19` obs from `2026-03-30` to `2026-06-29`, short-arc `a = 150.58 AU, e = 0.7673, q = 35.041 AU, Q = 266.1 AU`). Barycentric Line-of-Variations propagation across the live 8.96M-line MPC Isolated Tracklet File (`itf.txt.gz`) and the public NOIRLab DECam (`W84`) archive linked `2026 FV37` to the unlinked 2014 DECam ITF tracklet **`RL021SE`** (`W84`, `2014-03-26`, 3 obs, live MPC WAMO `status = "I"`, `iau_desig = null`) and independently recovered **4 Gaia-DR3-registered single-epoch DECam FITS detections forming two clean multi-night pairs in 2019 (`2019-02-28` & `2019-03-02`, `g 90 s`) and 2021 (`2021-03-14` & `2021-03-23`, `i 90 s`, reaching `SNR = 11.2`, `C−O = 0.054"`)**. Across all **26 observations over 4 oppositions (`2014, 2019, 2021, 2026`) and `12.260 yr` (`4478.00 d`)**, our 8-planet `DOP853` N-body fit achieves **`RMS_1D = 0.0609"`** (`RMS_2D = 0.0861"`, `RA 0.0674"`, `Dec 0.0536"`, max `0.2048"` on an ITF row; DECam max `0.1727"`), locking **`a = 149.165 ± 0.017 AU`**, `e = 0.76476 ± 0.00002`, `q = 35.0892 ± 0.0004 AU`, `Q = 263.24 ± 0.03 AU`, and `i = 20.2423°`, with dual independent N-body engine parity (`bary_nbody` vs `nbody_engine`, Astropy `builtin`) of **`0.00002"`**.

| Barycentric J2000 Ecliptic Orbit (`JD 2460314.001598` / `MJD 60313.501598 TDB`) | `a` (AU) | `e` | `i` (°) | `Ω` (°) | `ω` (°) | `M` (°) | `q` (AU) | `Q` (AU) | `P` (yr) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **New locked 4-opp N-body fit (`±1σ`)** | `149.1646 ± 0.0166` | `0.76476 ± 0.00002` | `20.2423 ± 0.0000` | `5.3822` | `242.1119` | `356.3797` | `35.0892 ± 0.0004` | `263.24 ± 0.03` | `1,820.60` |
| *Prior MPC 1-opp orbit (`U = 7`, `91 days`)* | `150.5782` | `0.76729` | `20.234` | `5.360` | `242.352` | `356.890` | `35.041` | `266.115` | — |

**True cold-start leave-one-opposition-out (LOOO) blind predictions.** Holding out each precovery/linked opposition completely and refitting the 8-planet N-body orbit from scratch (`init_state=None`, cold barycentric 2-body initialization) recovers the interior `2019` and `2021` pairs blindly to **`0.093"–0.247"`** and predicts all 3 `2014-03-26` `RL021SE` positions across a 5-year backward extrapolation to **`0.730"–1.016"` (`0.880"` median)**:

| Cold-Start Holdout Opposition (`init_state=None`) | Held-Out Obs | Individual Blind Offsets | Median Blind Offset | Max Blind Offset |
|---|---:|---|---:|---:|
| Drop **2014** (`RL021SE` ITF, 5-yr jump) | 3 | `0.880"`, `1.016"`, `0.730"` | **0.880″** | 1.016″ |
| Drop **2019** (`W84` DECam `g` pair) | 2 | `0.093"`, `0.247"` | **0.170″** | 0.247″ |
| Drop **2021** (`W84` DECam `i` pair) | 2 | `0.213"`, `0.125"` | **0.169″** | 0.213″ |

**Gaia-DR3-registered single-epoch DECam (`W84`) detections.** All 4 surviving archival CCDs were independently registered to proper-motion-propagated Gaia DR3 ICRF (`60–64` field stars per CCD). Both 2019 `g` (`H_g = 7.86, 7.63`) and 2021 `i` (`H_i = 6.51, 6.49`) pairs match the 2026 Rubin `g`/`i` magnitudes (`MPC H_g = 7.79`, `H_i = 6.74`) and sit `22.3"–55.0"` from any Gaia DR3 star:

| # | UTC Timestamp | ExpNum & CCD | Band / Exp | Gaia-DR3 RA (deg) | Gaia-DR3 Dec (deg) | ADES `σ` | Gaia Stars (`Δα, Δδ` mas) | Min Gaia | Mag (`H_band`) | Ap. S/N | DR10 Static | N-Body `(C−O)` |
|---:|---|---|---|---:|---:|---|---|---:|---|---:|---|---:|
| 1 | `2019-02-28T07:31:41.43Z` | `828522 S23` | `g` / `90 s` | `196.2063498` | `-12.2596810` | `0.07"` | 63 (`-41, -24`) | `55.0"` | `24.08` (`7.86`) | **4.0** | `g = -0.21σ` | **`0.057″`** |
| 2 | `2019-03-02T07:35:46.55Z` | `829227 N7` | `g` / `90 s` | `196.1767586` | `-12.2541388` | `0.13"` | 64 (`-73, -12`) | `32.5"` | `23.85` (`7.63`) | **4.5** | `i = -0.61σ` (`g` cross-night `-0.50σ`) | **`0.173″`** |
| 3 | `2021-03-14T07:42:16.82Z` | `973612 S14` | `i` / `90 s` | `198.6912248` | `-14.5784827` | `0.08"` | 64 (`-38, -39`) | `26.6"` | `22.61` (`6.51`) | **6.1** | `i = +0.43σ` | **`0.148″`** |
| 4 | `2021-03-23T03:47:32.84Z` | `976132 N3` | `i` / `90 s` | `198.5284512` | `-14.5407680` | `0.05"` | 60 (`-72, -32`) | `22.3"` | `22.57` (`6.49`) | **11.2** | `i = -1.29σ` | **`0.054″`** |

**Direct same-band cross-night `g`-band null (`-0.50σ`) & red-team forensic excision.** On `2019-03-02` (`expnum=829227`, `g 90 s`), this exposure was co-added into the Legacy Survey DR10 `g`-band stack without moving-object clipping, producing a `+9.22σ` DR10 `g` coadd ghost. Transience is doubly proven: both independent DR10 bands are empty (`i = -0.61σ`, `z = -1.47σ`), **and** our same-band DECam `g` exposure 48.07 hours earlier (`2019-02-28`, `expnum=828522`) directly measures **`SNR = -0.50σ`** at the exact `2019-03-02` Gaia-DR3 coordinate! Live IMCCE SkyBoT (`125"` radius) returns `4/4 OK` with **`0` Solar System objects**, and equalized DR10-footprint null controls (`SNR >= 3.8`) yield **`1 / 236`** (`0.42%`). As detailed in `## Left out`, an initially flagged fifth DECam epoch (`2025-05-21`, `expnum=1388398`) failed red-team PSF inspection and was cleanly excised prior to final fitting.

## Measured

All 4 surviving archival DECam (`W84`) detections are packaged in ADES 2022 PSV (`2026_FV37_precovery_ades2022.psv`, `astCat = Gaia3`, `photCat = PS1_DR1`, 7-decimal coordinates, quadrature `rmsRA`/`rmsDec`) and strict 80-column MPC-80 (`2026_FV37_precovery_mpc80.txt`, Col 72 = `W`), plus the 7-line combined MPC ITF linkage file (`2026_FV37_itf_linkage_mpc80.txt`: 3 verbatim `RL021SE` rows + 4 Gaia-DR3 DECam rows). Full 26-observation 8-planet N-body residual table (`2026_FV37_nbody_residuals.csv`, `RMS_1D = 0.0609"`, `RMS_2D = 0.0861"`, max `0.2048"`):

| # | Source | Stn | UTC Timestamp | RA (deg) | Dec (deg) | `(C−O)_α cosδ` (″) | `(C−O)_δ` (″) | Total (″) | `r` (AU) | `Δ` (AU) |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `MPC` | `X05` | `2026-03-30T03:41:46.98Z` | `206.0152333` | `-20.7239306` | `+0.0677` | `-0.0405` | `0.0789` | `38.0711` | `37.1584` |
| 2 | `MPC` | `X05` | `2026-04-06T06:42:02.36Z` | `205.8664750` | `-20.6940889` | `-0.0341` | `+0.0719` | `0.0796` | `38.0643` | `37.1108` |
| 3 | `MPC` | `X05` | `2026-04-08T06:29:13.83Z` | `205.8238917` | `-20.6846389` | `-0.0281` | `-0.0265` | `0.0386` | `38.0624` | `37.1000` |
| 4 | `MPC` | `X05` | `2026-04-12T06:33:40.98Z` | `205.7373458` | `-20.6644028` | `-0.0501` | `-0.0049` | `0.0503` | `38.0586` | `37.0818` |
| 5 | `MPC` | `X05` | `2026-04-21T05:20:36.44Z` | `205.5417500` | `-20.6136556` | `+0.0285` | `-0.0494` | `0.0570` | `38.0500` | `37.0582` |
| 6 | `MPC` | `X05` | `2026-04-21T05:57:43.06Z` | `205.5411875` | `-20.6134972` | `-0.0050` | `-0.0559` | `0.0561` | `38.0500` | `37.0581` |
| 7 | `MPC` | `X05` | `2026-04-22T06:23:41.97Z` | `205.5189792` | `-20.6073333` | `-0.0841` | `+0.0139` | `0.0852` | `38.0490` | `37.0570` |
| 8 | `MPC` | `X05` | `2026-04-25T02:59:54.30Z` | `205.4568208` | `-20.5896167` | `+0.0425` | `+0.0513` | `0.0666` | `38.0463` | `37.0553` |
| 9 | `MPC` | `X05` | `2026-04-26T02:26:31.29Z` | `205.4356875` | `-20.5834444` | `+0.0377` | `+0.0622` | `0.0727` | `38.0454` | `37.0552` |
| 10 | `MPC` | `X05` | `2026-05-12T04:39:15.81Z` | `205.1018208` | `-20.4759250` | `-0.0271` | `-0.0270` | `0.0383` | `38.0301` | `37.0941` |
| 11 | `MPC` | `X05` | `2026-05-12T05:15:44.76Z` | `205.1013208` | `-20.4757389` | `-0.0407` | `-0.0640` | `0.0758` | `38.0301` | `37.0942` |
| 12 | `MPC` | `X05` | `2026-05-19T04:22:48.52Z` | `204.9701083` | `-20.4278556` | `+0.0005` | `+0.0195` | `0.0195` | `38.0235` | `37.1333` |
| 13 | `MPC` | `X05` | `2026-05-19T05:15:37.84Z` | `204.9694458` | `-20.4275944` | `-0.0396` | `-0.0066` | `0.0401` | `38.0235` | `37.1336` |
| 14 | `MPC` | `X05` | `2026-05-20T01:20:21.38Z` | `204.9544667` | `-20.4218917` | `-0.0009` | `+0.0634` | `0.0634` | `38.0227` | `37.1391` |
| 15 | `MPC` | `X05` | `2026-05-24T01:24:07.92Z` | `204.8849958` | `-20.3946889` | `+0.0432` | `-0.0271` | `0.0510` | `38.0189` | `37.1682` |
| 16 | `MPC` | `X05` | `2026-06-27T01:28:09.84Z` | `204.5005917` | `-20.2022250` | `-0.0390` | `-0.0247` | `0.0462` | `37.9868` | `37.5518` |
| 17 | `MPC` | `X05` | `2026-06-27T02:08:00.18Z` | `204.5004292` | `-20.2021028` | `+0.0148` | `-0.0541` | `0.0561` | `37.9867` | `37.5522` |
| 18 | `MPC` | `X05` | `2026-06-28T02:25:07.65Z` | `204.4956292` | `-20.1980694` | `-0.0178` | `+0.0149` | `0.0232` | `37.9858` | `37.5665` |
| 19 | `MPC` | `X05` | `2026-06-29T03:25:56.93Z` | `204.4910833` | `-20.1940278` | `+0.0578` | `+0.0318` | `0.0660` | `37.9848` | `37.5814` |
| 20 | `DECam_GaiaDR3` | `W84` | `2019-02-28T07:31:41.43Z` | `196.2063498` | `-12.2596810` | `+0.0456` | `+0.0338` | `0.0568` | `40.9460` | `40.1902` |
| 21 | `DECam_GaiaDR3` | `W84` | `2019-03-02T07:35:46.55Z` | `196.1767586` | `-12.2541388` | `-0.0798` | `+0.1532` | `0.1727` | `40.9435` | `40.1654` |
| 22 | `DECam_GaiaDR3` | `W84` | `2021-03-14T07:42:16.82Z` | `198.6912248` | `-14.5784827` | `+0.1478` | `+0.0124` | `0.1483` | `40.0411` | `39.1744` |
| 23 | `DECam_GaiaDR3` | `W84` | `2021-03-23T03:47:32.84Z` | `198.5284512` | `-14.5407680` | `+0.0137` | `-0.0518` | `0.0536` | `40.0307` | `39.0989` |
| 24 | `ITF_W84` | `W84` | `2014-03-26T03:32:13.63Z` | `189.6320833` | `-6.5666667` | `+0.0361` | `+0.0020` | `0.0362` | `43.3154` | `42.3244` |
| 25 | `ITF_W84` | `W84` | `2014-03-26T05:10:03.65Z` | `189.6307917` | `-6.5662222` | `+0.1138` | `-0.1116` | `0.1594` | `43.3153` | `42.3241` |
| 26 | `ITF_W84` | `W84` | `2014-03-26T06:49:59.81Z` | `189.6295833` | `-6.5658333` | `-0.2045` | `+0.0112` | `0.2048` | `43.3152` | `42.3239` |

## Inferred

- **Dynamical class (`149.2 AU` distant scattered-disk / boundary-ETNO):** Locking `2026 FV37` across 4 oppositions and `12.26 yr` pins its barycentric semi-major axis to **`a = 149.165 ± 0.017 AU`** — sitting `0.835 AU` (`50σ`) just shy of the `a = 150 AU` ETNO boundary (whereas the unsecured 91-day MPC orbit had placed it at `150.58 AU`) — with `e = 0.76476 ± 0.00002`, scattered-disk perihelion `q = 35.0892 ± 0.0004 AU`, **`Q = 263.24 ± 0.03 AU`**, and `i = 20.2423°` (`P = 1,820.6 yr`), approaching perihelion (`M = 356.38°`, `r = 38.0 AU` in 2026).
- **Exact IAU `H–G` (`G = 0.15`) photometry & color:** MPC lists `H_MPC = 7.00`. Exact IAU `H–G` (`G = 0.15`) shows clean multi-year color consistency: DECam `g`-band `H_g = 7.743 ± 0.113` (`n = 2`) matches Rubin `X05` `g`-band `H_g = 7.790` (`n = 1`) to `0.047 mag`; DECam `i`-band `H_i = 6.503 ± 0.011` (`n = 2`) compares closely with Rubin `i`-band `6.737 ± 0.140` (`n = 8`), `r`-band `6.963 ± 0.037` (`n = 3`), and `z`-band `6.589 ± 0.121` (`n = 6`), indicating a distinctly red surface (`g - i ≈ 1.05–1.24`, `g - r ≈ 0.83`). Converting via `V - r ≈ +0.25–0.45` implies **`H_V ≈ 7.20–7.40`**. For `p_V = 0.04–0.20`, `H_MPC = 7.00` corresponds to **`D ≈ 118–265 km`** (`153–187 km` at `p_V = 0.08–0.12`), while midpoint `H_V = 7.30` gives **`D ≈ 103–230 km`** (`127–171 km` across `H_V = 7.20–7.40` at `p_V = 0.08–0.12`).

## Confidence

High. Combining 4 Gaia-DR3-registered DECam (`W84`) precoveries across two multi-night pairs (`2019`, `2021`) with the 3-observation 2014 live-ITF tracklet `RL021SE` and 19 Rubin (`X05`) observations locks a 4-opposition, 12.26-year 8-planet N-body orbit (`RMS_1D = 0.0609"`, dual-engine parity `0.00002"`) verified by cold-start LOOO blind predictions (`0.093"–0.247"` on 2019/2021; `0.73"–1.02"` across 5 yr to 2014 `RL021SE`), direct same-band cross-night `g`-band null (`-0.50σ`), `4/4` clean `125"` SkyBoT checks, `>= 22.3"` Gaia DR3 isolation, and `1/236` equalized DR10-footprint null controls.

## Left out

- **Excised sub-PSF spike (`2025-05-21`, `expnum=1388398`, `r 40 s`, `N27`):** An initial candidate detection in 2025 (`SNR = 3.87`, `mag = 23.57`, `H_r = 7.645`, `C−O = 0.122"`) was excised after independent red-team PSF inspection showed an over-concentrated sub-PSF core (`FWHM = 2.09 px = 0.62×` the CCD star PSF `3.38 px`) that was `+0.68 mag` fainter than the 2026 Rubin `r`-band median (`H_r = 6.963`). Excising this frame tightens the 4-opposition N-body `RMS_1D` from `0.0621"` to `0.0609"`.
- Raw NOIRLab FITS CCD files are omitted from git; exact `expnum`, CCD `extname`, HDU, and `md5` receipts are recorded in `summary.json`.

## Open questions

- Formal MPC submission of `2026_FV37_itf_linkage_mpc80.txt` and `2026_FV37_precovery_ades2022.psv` to link `RL021SE` into `2026 FV37` and upgrade `U` from `7` (1 opp) to `~2–3` (4 opp).
- Gyr-scale dynamical integration to classify `2026 FV37` (`a = 149.165 AU, q = 35.089 AU`) between actively scattering disk and temporary high-order Neptunian resonance sticking.
- Deep multi-band photometry (`g, r, i, z, J`) to refine its red spectral slope (`g - i ≈ 1.1`) as it approaches its `35.1 AU` perihelion.

## Reproduce

- **Preprint:** https://doi.org/10.5281/zenodo.25108796 (https://zenodo.org/record/25108796)

Run `python3 -I findings/code/2026-fv37-precovery/verify.py` (100% Python 3 standard library, zero network calls, `< 1 s`). The script verifies hygiene (no personal emails, local paths, or private repository links; `reproduce.repo: null`; shared DOI kept out of `identifiers:`), exact ADES 2022 PSV ↔ MPC-80 (Col 72 = `W`) ↔ residual CSV ↔ ITF linkage file parity, recomputes `(C - O)` `RMS_1D` (`0.0609"`), `RMS_2D` (`0.0861"`), and max residual (`0.2048"`), checks barycentric Kepler elements (`a = 149.165 ± 0.017 AU`), verifies the direct cross-night `g`-band null (`-0.50σ` on `expnum 828522`) and excised `expnum 1388398` audit log, recomputes exact IAU `H–G` (`G = 0.15`) photometry and diameter bounds, validates all cold-start LOOO holdouts, `125"` SkyBoT receipts, and `1/236` equalized DR10 null controls, and asserts exact parity with `viewer_data.el` and all 26 sorted `viewer_data.obs_jd` entries in `findings/2026-fv37-precovery.md`.

## Corrections

- `2026-12-11`: Initial Skydex submission.
