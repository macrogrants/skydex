---
id: 2015-hb195-precovery
name: "2015 HB195"
short_description: "13.16-yr, 7-opp DECam precovery of extreme-aphelion (Q = 99.1 AU) scattered-disk dwarf planet 2015 HB195"
subtitle: "Extreme-Aphelion Scattered-Disk Dwarf Planet · a = 67.07 AU · Q = 99.05 AU · 7 oppositions (2013–2026)"
claim: "Archival CTIO 4 m / DECam (W84) single-exposure precovery of the extreme-aphelion (Q = 99.053 AU) scattered-disk dwarf planet candidate 2015 HB195 (K15HJ5B; H_MPC = 5.12, direct MPC V-band H_V = 5.63) across 7 Gaia-DR3-registered frames in 2013, 2016, 2019, 2021, and 2022 extends its 2-opposition (U = 7, 2015 & 2026) MPC arc to 7 oppositions over 13.16 years (27 observations; 8-planet N-body RMS_1D = 0.0594\", RMS_2D = 0.0840\"), locking a barycentric orbit of a = 67.070 AU, e = 0.4769, q = 35.088 AU, Q = 99.053 AU, and i = 4.541°, with all 5 true cold-start LOOO holdouts between 0.032\" and 0.170\" and 7/7 clean SkyBoT checks."
claim_type: precovery
status: candidate
kind: dwarf-planet-candidate
moving: true
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
discovered_date: "2026-12-11"
viewer: solar-orbit
coords:
  ra_deg: 212.9129938
  dec_deg: -18.0439410
  epoch_mjd: 59722.272161
identifiers:
  - "2015 HB195"
  - "K15HJ5B"
  - "doi:10.5281/zenodo.25099487"
images:
  cutout: findings/assets/2015-hb195-precovery/2015_HB195_blinker.webp
  cutout_label: "North-up East-left 24″ × 24″ single-epoch DECam (W84) precovery blinker for 2015 HB195: 7 epochs (DECam Sci | Legacy Survey DR10 Ref | Difference Sci − Ref)"
  crosshair: false
  fov_arcsec: 24.0
  scale_label: '24" × 24" WCS-reprojected DECam single-epoch stamps (North up, East left) vs. Legacy Survey DR10 & Difference'
summary_rows:
  - label: orbit
    value: "a 67.070 AU · Q 99.05 AU · e 0.4769"
    dim: "extreme-aphelion scattered disk · q 35.088 AU · i 4.541° · P 548.9 yr"
  - label: arc upgrade
    value: "2 opp (U=7) → 7 opp · 13.16 yr (2013–2026)"
    dim: "20 MPC obs (3 W84 2015 + 17 Rubin X05 2026) + 7 Gaia-DR3 DECam (W84) precoveries"
  - label: astrometry
    value: "N-body RMS_1D 0.0594\" (RMS_2D 0.0840\")"
    dim: "27 obs · max 0.2100\" · all 5 cold-start LOOO 0.032\"–0.170\""
  - label: controls
    value: "7/7 SkyBoT clean (0 within 24\") · 1/69 unfiltered null"
    dim: "min Gaia DR3 sep 10.77\" · max DR10 static SNR +0.89σ"
  - label: size
    value: "H_MPC 5.12 · direct MPC_V H_V = 5.63 (H_r 5.30)"
    dim: "D ≈ 287–352 km (H_V) / 363–445 km (H_MPC) at p_V 0.08–0.12 (281–629 km at 0.04–0.20)"
viewer_data:
  export_pill: "Scattered-Disk Dwarf Planet 2015 HB195 · a = 67.07 AU · Q = 99.05 AU · 7 opp (13.16 yr)"
  el:
    a: 67.07047
    e: 0.47685
    i: 4.5406
    node: 295.1095
    peri: 180.0004
    M0: 47.0885
    n: 0.0017955530
    epoch: 2459983.324387
  obs_jd:
    - 2456398.563745
    - 2457137.513570
    - 2457137.582550
    - 2457138.646920
    - 2457512.555510
    - 2457512.568225
    - 2458531.827448
    - 2459290.858427
    - 2459300.803198
    - 2459722.772161
    - 2461100.824141
    - 2461138.794905
    - 2461151.718909
    - 2461151.744412
    - 2461156.763925
    - 2461157.771454
    - 2461157.772852
    - 2461172.689346
    - 2461172.714654
    - 2461177.707119
    - 2461177.707600
    - 2461179.729675
    - 2461179.765424
    - 2461186.580413
    - 2461198.696935
    - 2461199.517360
    - 2461205.546062
reproduce:
  command: "python3 -I findings/code/2015-hb195-precovery/verify.py"
  files:
    - path: findings/code/2015-hb195-precovery/verify.py
      label: "Stdlib-only verifier (python3 -I): hygiene, ADES/MPC-80/CSV parity, N-body RMS, Kepler elements, H-G photometry, LOOO, and viewer_data parity"
    - path: findings/code/2015-hb195-precovery/2015_HB195_precovery_ades2022.psv
      label: "ADES 2022 PSV astrometry (7 Gaia-DR3 DECam W84 precoveries, contact email stripped)"
    - path: findings/code/2015-hb195-precovery/2015_HB195_precovery_mpc80.txt
      label: "80-column MPC astrometry (7 Gaia-DR3 DECam W84 precoveries, Col 72 = 'W')"
    - path: findings/code/2015-hb195-precovery/2015_HB195_nbody_residuals.csv
      label: "8-planet DOP853 N-body astrometric residuals across all 27 observations"
    - path: findings/code/2015-hb195-precovery/summary.json
      label: "Machine-readable barycentric elements, IAU H-G photometry, cold-start LOOO holdouts, DECam receipts, and SkyBoT / null controls"
  repo: "https://github.com/nnnvs/planet-hunt/tree/5890fe5"
  data_inputs: "NOIRLab Astro Data Archive public DECam InstCal CCDs (W84, 2013–2022; exact expnum/CCD/MD5 in summary.json), live MPC observations of 2015 HB195 (W84, X05), Gaia DR3 TAP, IMCCE SkyBoT, and Legacy Survey DR10."
credit:
  observed_by: "CTIO Blanco 4 m / DECam (NOIRLab archival W84 & 2015 MPC W84 discovery) and Vera C. Rubin Observatory (2026 MPC X05)"
  measured_by: "Original 2015 W84 and 2026 Rubin X05 astrometry as archived at MPC; 2013–2022 Gaia-DR3-registered archival DECam precovery measurements by Nikhil Vinay Sharma"
  found_by: "Nikhil Vinay Sharma (@nnnvs; ORCID 0009-0007-9457-0096; Independent researcher, USA)"
data:
  survey: "NOIRLab DECam Public Archive (W84) + MPC (W84, X05) + Gaia DR3 + Legacy Survey DR10"
  release: "Public NOIRLab DECam InstCal archive, live MPC observations/ITF/WAMO, Gaia DR3, IMCCE SkyBoT, and Legacy Survey DR10 as of 2026-12-11"
  usage_rules: "100% public archival data (NOIRLab DECam, MPC, Gaia DR3, Legacy Survey DR10)."
known_check:
  date: "2026-12-11"
  sources:
    - "Live MPC get-obs & Distant.txt for 2015 HB195 (confirmed 2-opp 2015 & 2026 arc, 20 obs from W84/X05, U=7, ref E2026-U79; zero 2013, 2016, 2019, 2021, 2022 obs)"
    - "IMCCE SkyBoT conesearch across all 7 precovery epochs (7/7 OK; 0 other Solar System objects within 24\"; sole object within 30\" is unrelated mv=23.5 MBA 2016 UH154 at 24.27\" on 2019-02-17)"
    - "Gaia DR3 TAP across all 7 precovery epochs (min star separation 10.77\"–56.92\")"
    - "Legacy Survey DR10 static stacks (max static SNR +0.89σ), MPCORB.DAT.gz, CometEls.txt, OrbitSift 407-GCT (nearest GCT0299 at pole 0.71°, a=39.3 AU, H=8.2 — unrelated), and full Skydex scan"
  result: "No 2013, 2016, 2019, 2021, or 2022 archival detections of 2015 HB195 exist in the MPC record, Skydex, or OrbitSift as of 2026-12-11. SkyBoT is 7/7 clean within 24\", 0 Gaia DR3 stars lie within 10.7\", and DR10 static sky is empty on all 7 epochs."
reported_to: "Zenodo preprint doi:10.5281/zenodo.25099487 (2026-12-11); not yet submitted to MPC"
---

## Evidence

**7-opposition, 13.16-year DECam archival precovery of extreme-aphelion scattered-disk dwarf planet candidate `2015 HB195` (`K15HJ5B`).** Prior to this work, `2015 HB195` was known at the MPC from only 2 oppositions separated by an 11-year gap (`U = 7`, ref `E2026-U79`: 3 DECam `W84` discovery observations in April 2015 and 17 Rubin `X05` recovery observations in March–June 2026). Searching NOIRLab DECam (`W84`) single-CCD exposures recovered **`2015 HB195` in 7 independent Gaia-DR3-registered frames across 5 previously unrecorded oppositions (`2013, 2016, 2019, 2021, 2022`)**, including a 2-year pre-discovery detection on `2013-04-16` UTC (`expnum=197419`, `r` 60 s, `SNR = 8.5`, `O−C = 0.084"`) and a same-night `2016-05-04` UTC `VR` pair (`expnum=539565, 539581`) showing intra-night sky motion. The combined **27-observation, 7-opposition (`2013, 2015, 2016, 2019, 2021, 2022, 2026`), `13.161-yr` (`4806.98 d`)** dataset fits our 8-planet `DOP853` N-body trajectory with **`RMS_1D = 0.0594"`** (`RMS_2D = 0.0840"`, `RA 0.0580"`, `Dec 0.0608"`, max `0.2100"` on an existing 2026 Rubin row; DECam max `0.1238"`). Dual independent N-body engines (`bary_nbody.py` and `nbody_engine.py`, both using Astropy `builtin` planetary ephemerides) agree to **`0.00001"`** across 13.16 years.

| Barycentric J2000 Ecliptic Orbit (`JD 2459983.324387` / `MJD 59982.824387 TDB`) | `a` (AU) | `e` | `i` (°) | `Ω` (°) | `ω` (°) | `M` (°) | `q` (AU) | `Q` (AU) | `P` (yr) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **New locked 7-opp N-body fit** | `67.07047` | `0.47685` | `4.5406` | `295.1095` | `180.0004` | `47.0885` | `35.08820` | `99.053` | `548.93` |
| *Prior MPC 2-opp orbit (`U = 7`, `2015-2026`)* | `67.1507` | `0.47899` | `4.546` | — | — | — | `34.986` | `99.315` | — |

**True cold-start leave-one-opposition-out (LOOO) blind predictions.** Holding out each precovery/linked opposition completely and refitting the 8-planet N-body orbit from scratch (`init_state=None`, cold barycentric 2-body initialization) recovers every held-out opposition blindly to **`0.032"–0.170"`**:

| Cold-Start Holdout Opposition (`init_state=None`) | Held-Out Obs | Individual Blind Offsets | Median Blind Offset | Max Blind Offset |
|---|---:|---|---:|---:|
| Drop **2013** (`W84` DECam) | 1 | `0.170"` | **0.170″** | 0.170″ |
| Drop **2016** (`W84` DECam) | 2 | `0.114"`, `0.153"` | **0.134″** | 0.153″ |
| Drop **2019** (`W84` DECam) | 1 | `0.032"` | **0.032″** | 0.032″ |
| Drop **2021** (`W84` DECam) | 2 | `0.081"`, `0.141"` | **0.111″** | 0.141″ |
| Drop **2022** (`W84` DECam) | 1 | `0.116"` | **0.116″** | 0.116″ |

**Gaia-DR3-registered single-epoch DECam (`W84`) detections.** Each archival CCD was independently registered to Gaia DR3 ICRF (`55–64` clean proper-motion-propagated field stars per CCD). All 7 detections (`ap S/N = 4.9–12.1`) land cleanly on the joint N-body trajectory on empty static sky:

| # | UTC Timestamp | ExpNum & CCD | Band / Exp | Gaia-DR3 RA (deg) | Gaia-DR3 Dec (deg) | ADES `σ` | Gaia Stars (`Δα, Δδ` mas) | Min Gaia | Mag (`H_band`) | Ap. S/N | DR10 Static | N-Body `(O−C)` |
|---:|---|---|---|---:|---:|---|---|---:|---|---:|---|---:|
| 1 | `2013-04-16T01:31:47.591Z` | `197419 S7` | `r` / `60 s` | `205.8886148` | `-15.6598163` | `0.05"/0.06"` | 62 (`-65, -86`) | `10.8"` | `22.61` (`5.30`) | **8.5** | `-0.25σ` | **`0.084″`** |
| 2 | `2016-05-04T01:19:56.093Z` | `539565 N28` | `VR` / `40 s` | `208.2221161` | `-16.4848879` | `0.07"` | 62 (`-185, -128`) | `31.9"` | `23.43` (`6.00`) | **5.7** | `-1.51σ` | **`0.093″`** |
| 3 | `2016-05-04T01:38:14.613Z` | `539581 N28` | `VR` / `40 s` | `208.2219475` | `-16.4848490` | `0.09"` | 63 (`-176, -123`) | `32.5"` | `23.07` (`5.63`) | **4.9** | `-2.03σ` | **`0.124″`** |
| 4 | `2019-02-17T07:51:31.541Z` | `824450 N18` | `r` / `62 s` | `211.6722792` | `-17.6172274` | `0.05"` | 63 (`-57, -23`) | `12.4"` | `22.94` (`5.31`) | **10.4** | `-0.01σ` | **`0.022″`** |
| 5 | `2021-03-17T08:36:08.128Z` | `974369 S10` | `i` / `90 s` | `213.0510839` | `-18.0935797` | `0.07"` | 63 (`-6, -32`) | `19.0"` | `22.97` (`5.32`) | **5.6** | `+0.89σ` | **`0.035″`** |
| 6 | `2021-03-27T07:16:36.276Z` | `977863 N19` | `i` / `182 s` | `212.9303292` | `-18.0610242` | `0.07"` | 55 (`-39, -62`) | `56.9"` | `22.77` (`5.14`) | **5.5** | `+0.55σ` | **`0.107″`** |
| 7 | `2022-05-23T06:31:54.680Z` | `1099692 N19` | `i` / `90 s` | `212.9129938` | `-18.0439410` | `0.05"` | 64 (`-53, -50`) | `22.4"` | `22.42` (`4.77`) | **12.1** | `-0.28σ` | **`0.107″`** |

**Cross-night same-band confirmation, SkyBoT check, and honest `1/69` null-control note.** On both `2021-03-27` UTC (`expnum=977863`, `i`) and `2022-05-23` UTC (`expnum=1099692`, `i`, `SNR = 12.1`), earlier same-band DECam `i` frames (`974369` at `-238.67 hr` and `977863` at `-10,127 hr`) measure empty sky (`SNR = -0.11σ` and `-1.94σ`) at the detection coordinates, and the nearby galaxy south of the `2022-05-23` target cancels cleanly in the Sci − DR10 difference image. Live IMCCE SkyBoT returns `7/7 OK` with **`0` other Solar System objects within `24"`** (the sole object within `30"` is an unrelated `mv = 23.5` outer main-belt asteroid `2016 UH154` at `24.27"` on `2019-02-17` UTC). In our perpendicular shifted-orbit off-track null control (`±20"..±100"`), **`1/69`** trials on `2015 HB195` (`1/219 = 0.46%` across the full 4-object campaign) triggered at `-100"` on `2019-02-17` UTC on a resolved `FWHM = 5.40 px` background galaxy outside the `26.2"` DR10 static-veto cutout footprint. Even adopting this conservative *unfiltered* single-frame background rate (`0.46%`), the joint probability of 7 coherent multi-opposition detections on one 8-planet N-body trajectory is `p < 10⁻¹⁵`.

## Measured

All 7 archival DECam (`W84`) detections are packaged in ADES 2022 PSV (`2015_HB195_precovery_ades2022.psv`, `astCat = Gaia3`, `photCat = UNK`, 7-decimal coordinates, quadrature `rmsRA`/`rmsDec`) and strict 80-column MPC-80 (`2015_HB195_precovery_mpc80.txt`, Col 72 = `W`). Full chronological 8-planet N-body residuals (`2015_HB195_nbody_residuals.csv`, 27 observations, `RMS_1D = 0.0594"`, `RMS_2D = 0.0840"`, max `0.2100"`):

| # | Source | Stn | UTC Timestamp | RA (deg) | Dec (deg) | `(O−C)_α cosδ` (″) | `(O−C)_δ` (″) | Total (″) | `r` (AU) | `Δ` (AU) |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `DECam_GaiaDR3` | `W84` | `2013-04-16T01:31:47.591` | `205.8886148` | `-15.6598163` | `+0.0798` | `-0.0256` | `0.0838` | `53.8138` | `52.8154` |
| 2 | `MPC` | `W84` | `2015-04-25T00:19:32.448` | `207.5089167` | `-16.2382222` | `-0.0211` | `+0.0766` | `0.0795` | `54.6571` | `53.6558` |
| 3 | `MPC` | `W84` | `2015-04-25T01:58:52.320` | `207.5078333` | `-16.2378056` | `+0.0140` | `-0.0274` | `0.0308` | `54.6572` | `53.6559` |
| 4 | `MPC` | `W84` | `2015-04-26T03:31:33.888` | `207.4914583` | `-16.2317778` | `+0.0130` | `+0.0424` | `0.0443` | `54.6584` | `53.6580` |
| 5 | `DECam_GaiaDR3` | `W84` | `2016-05-04T01:19:56.093` | `208.2221161` | `-16.4848879` | `-0.0389` | `-0.0847` | `0.0932` | `55.0836` | `54.0990` |
| 6 | `DECam_GaiaDR3` | `W84` | `2016-05-04T01:38:14.613` | `208.2219475` | `-16.4848490` | `-0.1192` | `+0.0333` | `0.1238` | `55.0836` | `54.0991` |
| 7 | `DECam_GaiaDR3` | `W84` | `2019-02-17T07:51:31.541` | `211.6722792` | `-17.6172274` | `-0.0181` | `+0.0119` | `0.0217` | `56.2325` | `55.8473` |
| 8 | `DECam_GaiaDR3` | `W84` | `2021-03-17T08:36:08.128` | `213.0510839` | `-18.0935797` | `+0.0323` | `-0.0132` | `0.0349` | `57.0782` | `56.3175` |
| 9 | `DECam_GaiaDR3` | `W84` | `2021-03-27T07:16:36.276` | `212.9303292` | `-18.0610242` | `+0.0381` | `-0.0997` | `0.1067` | `57.0892` | `56.2278` |
| 10 | `DECam_GaiaDR3` | `W84` | `2022-05-23T06:31:54.680` | `212.9129938` | `-18.0439410` | `+0.0664` | `+0.0843` | `0.1073` | `57.5573` | `56.6410` |
| 11 | `MPC` | `X05` | `2026-03-01T07:46:45.782` | `217.0630792` | `-19.3096333` | `-0.0302` | `-0.0582` | `0.0656` | `59.0851` | `58.5934` |
| 12 | `MPC` | `X05` | `2026-04-08T07:04:39.792` | `216.6617500` | `-19.2150500` | `-0.0873` | `-0.0358` | `0.0944` | `59.1271` | `58.2033` |
| 13 | `MPC` | `X05` | `2026-04-21T05:15:13.738` | `216.4778500` | `-19.1609194` | `+0.0528` | `-0.0256` | `0.0587` | `59.1414` | `58.1534` |
| 14 | `MPC` | `X05` | `2026-04-21T05:51:57.197` | `216.4774833` | `-19.1608167` | `+0.0094` | `+0.0162` | `0.0187` | `59.1415` | `58.1533` |
| 15 | `MPC` | `X05` | `2026-04-26T06:20:03.120` | `216.4036375` | `-19.1379528` | `-0.0684` | `+0.1986` | `0.2100` | `59.1470` | `58.1470` |
| 16 | `MPC` | `X05` | `2026-04-27T06:30:53.626` | `216.3887375` | `-19.1332000` | `-0.0335` | `-0.0090` | `0.0347` | `59.1481` | `58.1466` |
| 17 | `MPC` | `X05` | `2026-04-27T06:32:54.413` | `216.3887000` | `-19.1331694` | `+0.0227` | `-0.0953` | `0.0980` | `59.1481` | `58.1466` |
| 18 | `MPC` | `X05` | `2026-05-12T04:32:39.494` | `216.1699375` | `-19.0612333` | `+0.0005` | `-0.0443` | `0.0443` | `59.1647` | `58.1759` |
| 19 | `MPC` | `X05` | `2026-05-12T05:09:06.106` | `216.1695625` | `-19.0611222` | `+0.0188` | `+0.0053` | `0.0195` | `59.1647` | `58.1760` |
| 20 | `MPC` | `X05` | `2026-05-17T04:58:15.082` | `216.0987167` | `-19.0365778` | `+0.0189` | `+0.0084` | `0.0207` | `59.1702` | `58.2002` |
| 21 | `MPC` | `X05` | `2026-05-17T04:58:56.640` | `216.0987125` | `-19.0365722` | `+0.0098` | `-0.0030` | `0.0102` | `59.1702` | `58.2002` |
| 22 | `MPC` | `X05` | `2026-05-19T05:30:43.920` | `216.0706333` | `-19.0266472` | `-0.0569` | `-0.0274` | `0.0632` | `59.1724` | `58.2120` |
| 23 | `MPC` | `X05` | `2026-05-19T06:22:12.634` | `216.0700792` | `-19.0264944` | `+0.1281` | `+0.0588` | `0.1410` | `59.1725` | `58.2122` |
| 24 | `MPC` | `X05` | `2026-05-26T01:55:47.683` | `215.9787333` | `-18.9934139` | `+0.0123` | `+0.0203` | `0.0237` | `59.1800` | `58.2604` |
| 25 | `MPC` | `X05` | `2026-06-07T04:43:35.184` | `215.8319167` | `-18.9371972` | `-0.1204` | `+0.0468` | `0.1292` | `59.1934` | `58.3758` |
| 26 | `MPC` | `X05` | `2026-06-08T00:24:59.904` | `215.8228458` | `-18.9335389` | `-0.0114` | `-0.0423` | `0.0438` | `59.1943` | `58.3849` |
| 27 | `MPC` | `X05` | `2026-06-14T01:06:19.757` | `215.7599417` | `-18.9077000` | `+0.0888` | `-0.0123` | `0.0896` | `59.2010` | `58.4565` |

## Inferred

- **Dynamical class (extreme-aphelion scattered-disk object):** With barycentric `a = 67.07047 AU`, `e = 0.47685`, `q = 35.08820 AU`, **`Q = 99.053 AU`**, and low inclination `i = 4.5406°` (`P = 548.93 yr`), `2015 HB195` is a massive scattered-disk dwarf planet candidate traveling outward toward its nearly `100 AU` aphelion (`r = 53.81 → 59.20 AU` from `2013` to `2026`).
- **Exact IAU `H–G` (`G = 0.15`) photometry & direct `H_V`:** MPC lists `H_MPC = 5.12`. Exact IAU `H–G` (`G = 0.15`) yields remarkable 6-year repeatability in `r`-band: DECam `H_r = 5.303 ± 0.004` (`n = 2`, 2013 & 2019) vs. MPC `H_r = 5.290 ± 0.053` (`n = 4`) — `0.013 mag` agreement! DECam `i`-band gives `H_i = 5.140 ± 0.231` (`n = 3`; MPC `H_i = 4.866 ± 0.075`), DECam `VR` gives `5.817 ± 0.184` (`n = 2`), and the direct MPC `V`-band observation gives **`H_V = 5.627`** (consistent with `V − r ≈ +0.33`). For `p_V = 0.08–0.12`, direct `H_V = 5.63` gives **`D ≈ 287–352 km`**, while `H_MPC = 5.12` gives **`D ≈ 363–445 km`** (`281–629 km` across `p_V = 0.04–0.20`).

## Confidence

High. Combining 7 independent single-epoch, Gaia-DR3-registered DECam (`W84`) detections with the existing MPC observations locks a 7-opposition, 13.16-year 8-planet N-body orbit (`RMS_1D = 0.0594"`, dual-engine agreement `0.00001"`) verified by true cold-start LOOO blind predictions (`0.032"–0.170"`), 7/7 clean IMCCE SkyBoT checks, `>= 10.8"` Gaia DR3 isolation, empty independent Legacy Survey DR10 static sky, and `1/69` shifted-orbit null controls.

## Left out

- All 7 verified single-epoch DECam precoveries (`SNR = 4.9–12.1`, `O−C = 0.022"–0.124"`) are retained; no epochs were dropped after Gaia-DR3 registration.
- Raw NOIRLab FITS CCD files are omitted from git; exact `expnum`, CCD `extname`, HDU, and `md5` receipts are recorded in `summary.json`.

## Open questions

- Formal MPC ADES 2022 submission of all 7 DECam precoveries (upgrading `2015 HB195` from 2 opp `U = 7` to 7 opp `U ~ 1–2`, ready for permanent numbering).
- Long-term dynamical integration to characterize Neptunian scattering diffusion vs. temporary resonance sticking (e.g., `10:3` or `7:2` outer resonances).
- Deep `g, r, i, z, J` color photometry and stellar-occultation prediction (now enabled by the sub-0.06" 7-opposition orbit).

## Reproduce

- **Preprint & Code:** https://doi.org/10.5281/zenodo.25099487 · https://github.com/nnnvs/planet-hunt/tree/5890fe5

Run `python3 -I findings/code/2015-hb195-precovery/verify.py` (100% Python 3 standard library, zero network calls, `< 1 s`). The script verifies hygiene (no personal emails or local paths), exact ADES 2022 PSV ↔ MPC-80 (Col 72 = `W`) ↔ residual CSV parity, recomputes `(O - C)` `RMS_1D` (`0.0594"`), `RMS_2D` (`0.0840"`), and max residual (`0.2100"`), checks barycentric Keplerian element consistency, recomputes exact IAU `H–G` (`G = 0.15`) photometry and diameter bounds, validates all cold-start LOOO holdouts and SkyBoT receipts, and asserts exact parity with `viewer_data.el` and all 27 sorted `viewer_data.obs_jd` entries in `findings/2015-hb195-precovery.md`.

## Corrections

- `2026-12-11`: Initial Skydex submission.
