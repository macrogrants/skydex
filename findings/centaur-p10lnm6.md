---
id: centaur-p10lnm6
name: "WHOLE-ITF-CEN01 (P10lNM6)"
short_description: "Saturn-crossing Centaur (a = 10.13 AU, P = 32.2 yr) linked over 4 oppositions and confirmed in 3 DECam epochs"
subtitle: "Saturn-crossing Centaur · a = 10.13 AU · q = 8.01 AU · i = 12.79° · 4 oppositions"
claim: "Four-opposition Saturn-crossing Centaur (barycentric a = 10.13210 AU, e = 0.209703, i = 12.7888°, q = 8.00737 AU, P = 32.23 yr) newly linked from 5 unlinked MPC Isolated Tracklet File tracklets (19 observations across F51 and V00, 6.29-year arc 2015–2021) with 8-planet N-body RMS = 0.1821\" (vs. 3.6306\" 2-body), independently confirmed in 3 held-out August 2018 DECam archival exposures on empty Legacy DR10 sky."
claim_type: "link of existing observations"
status: candidate
kind: outer-solar-system-candidates
moving: true
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
discovered_date: "2026-12-11"
viewer: solar-orbit
coords:
  ra_deg: 32.3275000
  dec_deg: 15.4448889
  epoch_mjd: 59489.326706
identifiers:
  - "WHOLE-ITF-CEN01"
  - "P10lNM6 F51"
  - "P10IXzt F51"
  - "P10JgAJ F51"
  - "P116nWW F51"
  - "C07YYP5 V00"
  - "doi:10.5281/zenodo.25095864"
images:
  fov_arcsec: 25.2
  scale_label: '25.2" DECam single-epoch stamps (North up, East left, 0.262"/px) vs. matched Legacy DR10 deep stack'
  cutouts:
    - src: findings/assets/centaur-p10lnm6/decam-2018-08-12-g-764648-s1.webp
      label: "DECam g · 2018-08-12 05:04 UTC · 59 s · exp 764648 S1 · ap S/N 12.5 · offset 0.16\" (N up, E left)"
      crosshair: [0.50, 0.50]
    - src: findings/assets/centaur-p10lnm6/dr10-ref-2018-08-12.webp
      label: "Legacy DR10 deep stack · 2018-08-12 field · empty sky at ephemeris (N up, E left)"
      crosshair: [0.50, 0.50]
    - src: findings/assets/centaur-p10lnm6/decam-2018-08-09-g-763330-s1.webp
      label: "DECam g · 2018-08-09 06:06 UTC · 72 s · exp 763330 S1 · ap S/N 14.6 (N up, E left)"
      crosshair: [0.50, 0.50]
    - src: findings/assets/centaur-p10lnm6/decam-2018-08-30-z-767007-n16.webp
      label: "DECam z · 2018-08-30 02:57 UTC · 152 s · exp 767007 N16 · ap S/N 7.2 (N up, E left)"
      crosshair: [0.50, 0.50]
summary_rows:
  - label: orbit
    value: "a 10.132 AU · e 0.210 · i 12.79°"
    dim: "barycentric J2000 · q 8.007 AU · Q 12.257 AU · P 32.23 yr (helio a 10.158 AU, q 8.009 AU)"
  - label: arc
    value: "6.29 yr (2015–2021), 4 oppositions"
    dim: "19 MPC ITF obs (F51, V00) + 3 held-out DECam (W84) epochs · 8 total nights"
  - label: astrometry
    value: "8-planet N-body RMS 0.1821\" (max 0.2898\")"
    dim: "vs. 3.6306\" 2-body (19.9× gain) · leave-one-opp holdouts 1.15\"–5.75\""
  - label: confirmations
    value: "3 held-out 2018 DECam epochs (ap S/N 7.2–14.6)"
    dim: "0.16\" from ephemeris after N-up E-left registration · empty Legacy DR10 sky"
  - label: size
    value: "H = 12.50 ± 0.23 (median 12.45)"
    dim: "10.8–21.0 km for p_V = 0.15–0.04 (H–G, G = 0.15)"
viewer_data:
  export_pill: "Saturn-crossing Centaur WHOLE-ITF-CEN01 · a = 10.13 AU · q = 8.01 AU · 4 oppositions"
  el:
    a: 10.13210
    e: 0.209703
    i: 12.7888
    node: 23.6654
    peri: 296.5666
    M0: 20.7626
    n: 0.0305806035
    epoch: 2458504.503400
  obs_jd:
    - 2457191.958160
    - 2457191.969210
    - 2457191.979480
    - 2457191.989730
    - 2458342.057980
    - 2458342.069680
    - 2458342.081350
    - 2458349.017290
    - 2458349.029820
    - 2458349.042340
    - 2458349.054840
    - 2459108.977330
    - 2459108.986500
    - 2459108.996650
    - 2459109.006400
    - 2459489.826706
    - 2459489.831032
    - 2459489.835355
    - 2459489.839687
reproduce:
  command: "python3 findings/code/centaur-p10lnm6/verify.py"
  files:
    - path: findings/code/centaur-p10lnm6/verify.py
      label: "Stdlib-only verifier: MPC-80 <-> ADES parity, (O - C) RMS/max, Kepler elements, H-G photometry, and viewer_data parity"
    - path: findings/code/centaur-p10lnm6/WHOLE_ITF_CEN01_ades.psv
      label: "ADES 2022 PSV astrometry (19 obs across F51, V00 with astCat and 7-decimal unrounded coordinates)"
    - path: findings/code/centaur-p10lnm6/WHOLE_ITF_CEN01_mpc80.txt
      label: "Original verbatim 80-column MPC ITF astrometry (19 observations, 5 tracklets)"
    - path: findings/code/centaur-p10lnm6/nbody_residuals.csv
      label: "8-planet DOP853 N-body astrometric residuals in standard MPC (O - C) convention with H-G photometry"
    - path: findings/code/centaur-p10lnm6/summary.json
      label: "Machine-readable orbital elements, holdout tests, DECam confirmation receipts, novelty gate, and 2026-2028 ephemeris"
  repo: "https://github.com/nnnvs/planet-hunt/tree/5890fe5"
  data_inputs: "Public MPC Isolated Tracklet File (itf.txt.gz, 8,882,954 parsed ground observations), MPCORB.DAT.gz (1,598,841 orbits), Distant.txt (9,551 orbits), CometEls.txt (983 comets), ObsCodes.html, and public Legacy Survey DR10 DECam single-epoch exposure panels and deep stacks."
credit:
  observed_by: "Original survey observers at Pan-STARRS 1 (F51), Bok 90\" Telescope / Spacewatch (V00), and CTIO Blanco 4 m / DECam (W84)"
  measured_by: "Original survey astrometry as archived in the public MPC Isolated Tracklet File (ITF); independent visual and background-galaxy-registered centroid checks on Legacy Survey DR10 DECam exposure panels"
  found_by: "Nikhil Vinay Sharma (@nnnvs; ORCID 0009-0007-9457-0096; Independent researcher, USA)"
data:
  survey: "MPC Isolated Tracklet File (F51, V00) + Legacy Survey DR10 DECam public archive (W84)"
  release: "MPC ITF, MPCORB, Distant, CometEls, and live MPC WAMO snapshots of 2026-12-11; Legacy Survey DR10 public archive"
  usage_rules: "100% public MPC ITF astrometry and public Legacy Survey DR10 / NOIRLab DECam cutouts."
known_check:
  date: "2026-12-11"
  sources:
    - "Live MPC WAMO API (all 5 tracklets, 19/19 verbatim MPC-80 lines verified status='I', iau_desig=null)"
    - "IMCCE SkyBoT conesearch (180\" radius across all 4 oppositions: 2015, 2018, 2020, 2021)"
    - "Gaia DR3 TAP (5\" cone across all 8 epochs: 5 ITF + 3 DECam)"
    - "MPCORB.DAT.gz (1,598,841 orbits), Distant.txt (9,551 orbits), and CometEls.txt (983 comets)"
    - "OrbitSift catalog (arXiv:2611.14330v4, all 407 GCT orbits)"
    - "Zenodo, arXiv, and Skydex catalog full-repository scan"
  result: "No match in any catalog or literature source on 2026-12-11. All 19/19 ITF observations remain unlinked (status='I', iau_desig=null) in live MPC WAMO; 0 IMCCE SkyBoT hits across all 4 oppositions (180\"); 0 Gaia DR3 background stars across all 8 epochs (5\"); 0 hits in MPCORB, Distant, CometEls, OrbitSift, Zenodo, arXiv, and Skydex."
reported_to: "Zenodo preprint doi:10.5281/zenodo.25095864 (2026-12-11)"
---

## Evidence

**Whole-ITF 6D barycentric HelioLinC + 8-planet N-body discovery.** Searching `130,950` slow outer-Solar-System tracklets (`rate <= 15.0"/hr`, `r = 6.5–115 AU`) from the `2026-12-11` MPC Isolated Tracklet File (`itf.txt.gz`, `8,882,954` ground observations) linked 5 unlinked tracklets (`P10lNM6`, `P10IXzt`, `P10JgAJ`, `P116nWW` from Pan-STARRS 1 `F51`, plus `C07YYP5` from Bok `V00`) spanning **4 oppositions (`2015, 2018, 2020, 2021`) and `6.29 yr` (`2,297.88 d`)**. Because the object crosses Saturn's orbit (`q = 8.01 AU`, `Q = 12.26 AU`), Jupiter and Saturn perturbations shift the 2015 opposition by several arcseconds relative to a 2-body trajectory: a barycentric 2-body fit yields `RMS = 3.6306"` (max `4.7148"`), whereas an 8-planet + Sun `DOP853` N-body fit collapses the residual by **19.9× (~20×)** to **`RMS = 0.1821"`** (`RA 0.1387"`, `Dec 0.1180"`, max `0.2898"`). Prior to linking, the same `DOP853` integrator matched JPL Horizons topocentric ephemerides for `2017 HT119` and `2017 DO166` to `0.00161"` and `0.00108"` over 14 years (`2013–2027`).

| Orbital Frame (Epoch `JD 2458504.503400` / `MJD 58504.003400 TDB`) | `a` (AU) | `e` | `i` (°) | `Ω` (°) | `ω` (°) | `M` (°) | `q` (AU) | `Q` (AU) | `P` (yr) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Barycentric J2000 ecliptic** | `10.13210` | `0.209703` | `12.7888` | `23.6654` | `296.5666` | `20.7626` | `8.00737` | `12.25683` | `32.23` |
| **Heliocentric osculating J2000 ecliptic** | `10.15821` | `0.211562` | `12.7884` | `23.6056` | `296.6918` | `20.5981` | `8.00911` | `12.30730` | `32.38` |

**Cold-start leave-one-opposition-out holdouts.** Refitting the 8-planet N-body orbit from scratch (`r_init = 10 AU`, no warm-start from the full solution) with each entire opposition removed in turn predicts the held-out observations within `1.15"–5.75"`:

| Cold-Start Holdout Test | Extrapolation Span | Mean Sky Offset |
|---|---|---:|
| Drop **2015** (`P10lNM6`, `F51`) | −3.2 yr backward | **5.75″** |
| Drop **2018** (both `P10IXzt` + `P10JgAJ`, `F51`) | Interior opposition (both nights removed) | **1.15″** |
| Drop **2020** (`P116nWW`, `F51`) | Interior opposition | **1.24″** |
| Drop **2021** (`C07YYP5`, `V00`) | +1.0 yr forward (from `2015+2018+2020`) | **2.25″** |
| Fit `2018+2020` only → predict **2021** (`V00`) | +1.0 yr forward (2-opp baseline) | **0.77″** |

**Three independent held-out 2018 DECam (`W84`) confirmations.** Querying Legacy Survey DR10 archival exposures along the August 2018 ephemeris (none of which are in the MPC ITF or used in the orbit fit) yielded three clean moving-source detections across two bands (`g` and `z`), all absent from the deep static DR10 stack:

| DECam Epoch (UTC) | Exposure & CCD | Band / Exp | Predicted RA, Dec (deg) | Ap. S/N | N-up E-left Offset | Static DR10 |
|---|---|---|---|---:|---:|---|
| `2018-08-09 06:06:38` | `763330 S1` | `g` / `72 s` | `353.618917, -12.538190` | **14.6** | `0.16″` (matches `764648` to `0.01″`) | Empty sky |
| `2018-08-12 05:04:16` | `764648 S1` | `g` / `59 s` | `353.441438, -12.617244` | **12.5** | **`0.16″`** (`Δx = +0.01″, Δy = +0.16″`) | Empty sky |
| `2018-08-30 02:57:49` | `767007 N16` | `z` / `152 s` | `352.152008, -13.116532` | **7.2** | `0.17″` | Empty sky |

Legacy Survey `exposure_panels` single-epoch stamps are transposed (`arr.T`) relative to North-up, East-left DR10 stacks with a 1-pixel crop offset; registering `764648 S1` to its two bright field galaxies in the DR10 stack locks both galaxies in place and places the Centaur `0.16″` from the exact 8-planet N-body ephemeris (Frames 1–2 in the cutout viewer).

**Controls and blind recoveries.** Running the identical 6D HelioLinC + 8-planet N-body sweep on a matched season-rotated null control (`130,950` tracklets) produced **0 false alarms** at `>= 4` oppositions and **0 false alarms** at `3 opp + >= 4 nights`. On real data, the same sweep blindly recovered `MC-KBO01` / `GCT0280`, `Hk7Q1Lz`, `2018 FO76`, and `cfeps5j`.

## Measured

All 19 astrometric positions, timestamps, magnitudes, bands, and astrometric catalog codes (`L -> 2MASS`, `U -> Gaia1`, `V -> Gaia2` from MPC-80 column 72) are taken verbatim from `WHOLE_ITF_CEN01_mpc80.txt` and formatted to ADES 2022 PSV in `WHOLE_ITF_CEN01_ades.psv`. Residuals below follow the standard MPC `(O - C)` convention (`nbody_residuals.csv`):

| # | Tracklet | Stn | Cat | UTC Epoch | RA (deg) | Dec (deg) | `(O−C)_α cosδ` (″) | `(O−C)_δ` (″) | `r` (AU) | `Δ` (AU) | Mag | `H` (H–G) |
|---:|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | `P10lNM6` | `F51` | `2MASS` | 2015-06-18 10:59:45 | 298.4318250 | −35.5056167 | −0.1292 | +0.0004 | 8.197 | 7.304 | 21.40 w | 12.17 |
| 2 | `P10lNM6` | `F51` | `2MASS` | 2015-06-18 11:15:39 | 298.4309125 | −35.5059139 | −0.2401 | +0.0554 | 8.197 | 7.303 | 21.70 w | 12.47 |
| 3 | `P10lNM6` | `F51` | `2MASS` | 2015-06-18 11:30:27 | 298.4302125 | −35.5062028 | +0.0930 | +0.0583 | 8.197 | 7.303 | 21.80 w | 12.57 |
| 4 | `P10lNM6` | `F51` | `2MASS` | 2015-06-18 11:45:12 | 298.4294375 | −35.5064500 | +0.2034 | +0.2064 | 8.197 | 7.303 | 21.60 w | 12.37 |
| 5 | `P10IXzt` | `F51` | `Gaia1` | 2018-08-11 13:23:29 | 353.4815375 | −12.5998944 | +0.1383 | −0.0175 | 8.136 | 7.255 | 21.60 w | 12.39 |
| 6 | `P10IXzt` | `F51` | `Gaia1` | 2018-08-11 13:40:20 | 353.4807500 | −12.6002250 | −0.0316 | −0.0770 | 8.136 | 7.255 | 21.40 w | 12.19 |
| 7 | `P10IXzt` | `F51` | `Gaia1` | 2018-08-11 13:57:08 | 353.4800042 | −12.6005500 | −0.0627 | −0.1206 | 8.136 | 7.255 | 21.60 w | 12.39 |
| 8 | `P10JgAJ` | `F51` | `Gaia1` | 2018-08-18 12:24:53 | 353.0250417 | −12.7916167 | +0.1288 | −0.0319 | 8.139 | 7.209 | 21.40 w | 12.25 |
| 9 | `P10JgAJ` | `F51` | `Gaia1` | 2018-08-18 12:42:56 | 353.0241333 | −12.7919861 | +0.0969 | −0.1012 | 8.139 | 7.209 | 21.60 w | 12.45 |
| 10 | `P10JgAJ` | `F51` | `Gaia1` | 2018-08-18 13:00:58 | 353.0232292 | −12.7923278 | +0.0766 | −0.0730 | 8.139 | 7.209 | 21.50 w | 12.35 |
| 11 | `P10JgAJ` | `F51` | `Gaia1` | 2018-08-18 13:18:58 | 353.0223000 | −12.7926472 | −0.0375 | +0.0318 | 8.139 | 7.209 | 21.70 w | 12.55 |
| 12 | `P116nWW` | `F51` | `Gaia1` | 2020-09-16 11:27:21 | 20.1923208 | +7.0468611 | +0.1095 | −0.0327 | 8.721 | 7.817 | 22.10 w | 12.62 |
| 13 | `P116nWW` | `F51` | `Gaia1` | 2020-09-16 11:40:33 | 20.1915875 | +7.0467361 | −0.2402 | +0.0973 | 8.721 | 7.817 | 21.90 w | 12.42 |
| 14 | `P116nWW` | `F51` | `Gaia1` | 2020-09-16 11:55:10 | 20.1909750 | +7.0465528 | +0.0852 | +0.0799 | 8.721 | 7.817 | 22.00 w | 12.52 |
| 15 | `P116nWW` | `F51` | `Gaia1` | 2020-09-16 12:09:12 | 20.1902417 | +7.0463500 | −0.1197 | −0.0322 | 8.721 | 7.817 | 22.00 w | 12.52 |
| 16 | `C07YYP5` | `V00` | `Gaia2` | 2021-10-02 07:50:27 | 32.3275000 | +15.4448889 | +0.1896 | −0.0201 | 9.124 | 8.217 | 22.62 G | 12.95 |
| 17 | `C07YYP5` | `V00` | `Gaia2` | 2021-10-02 07:56:41 | 32.3270833 | +15.4448889 | −0.1682 | +0.1785 | 9.124 | 8.217 | 22.65 G | 12.98 |
| 18 | `C07YYP5` | `V00` | `Gaia2` | 2021-10-02 08:02:54 | 32.3268333 | +15.4448611 | +0.0518 | +0.2771 | 9.124 | 8.217 | 22.61 G | 12.94 |
| 19 | `C07YYP5` | `V00` | `Gaia2` | 2021-10-02 08:09:08 | 32.3264583 | +15.4446667 | −0.1595 | −0.2236 | 9.124 | 8.217 | 22.03 G | 12.36 |

## Inferred

- **Dynamical class:** With `a = 10.13 AU`, `q = 8.01 AU < a_Saturn (9.58 AU)`, and `Q = 12.26 AU > a_Saturn`, `WHOLE-ITF-CEN01` is a Saturn-crossing Centaur on a moderately inclined (`12.79°`) 32.23-year orbit.
- **Photometry & physical size:** Evaluating the IAU `H–G` phase law (`G = 0.15`) across all 19 observations gives `H = 12.50 ± 0.23` (median `12.45`), with apparent magnitude fading smoothly from `21.55 w` near perihelion (`r = 8.14 AU` in 2018) to `22.62 G` at `r = 9.12 AU` in 2021. Assuming geometric albedos `p_V = 0.15–0.04` (standard Centaur range) yields an estimated diameter of **`10.8–21.0 km`**.
- **2026–2028 geocentric (`500`) recovery ephemeris (`H–G`, `G = 0.15`, median `H = 12.45`):**

| Date (UTC) | RA (deg) | Dec (deg) | `r` (AU) | `Δ` (AU) | Phase `α` (°) | `V_est` |
|---|---:|---:|---:|---:|---:|---:|
| `2026-12-15` | `89.65260` | `+36.19423` | `11.196` | `10.240` | `1.27` | `22.93` |
| `2027-01-15` | `87.03857` | `+36.13136` | `11.223` | `10.356` | `2.46` | `23.05` |
| `2027-02-15` | `85.41009` | `+35.74691` | `11.251` | `10.728` | `4.37` | `23.25` |
| `2027-11-15` | `103.35643` | `+35.95589` | `11.478` | `10.821` | `3.80` | `23.28` |
| `2027-12-15` | `101.43217` | `+36.47055` | `11.501` | `10.580` | `1.80` | `23.10` |
| `2028-01-15` | `98.80747` | `+36.66692` | `11.525` | `10.603` | `1.78` | `23.11` |

## Confidence

High (quantitative controls plus independent out-of-sample visual confirmation). A 4-opposition linkage across 2 observatories with `0.1821"` 8-planet N-body RMS (improving 19.9× over a 2-body fit), `1.15"–5.75"` cold-start leave-one-opposition-out holdouts, 0 false alarms in the matched season-rotated control, and 3 independent held-out DECam archival detections (`ap S/N = 7.2–14.6`, landing `0.16"` from the ephemeris on empty DR10 sky) rules out chance coincidence. Novelty is cleared across live MPC WAMO (`19/19 status='I'`), IMCCE SkyBoT across all 4 oppositions, Gaia DR3 across all 8 epochs, full MPCORB/Distant/CometEls, OrbitSift, Zenodo, arXiv, and Skydex.

## Left out

- The 3 held-out August 2018 DECam (`W84`) exposures (`763330 S1`, `764648 S1`, `767007 N16`) are intentionally excluded from the 19-observation MPC ITF orbit fit so they serve as strictly out-of-sample visual confirmation.
- Five unconfirmed 3-night-only candidates from the same campaign (`RL00jxi`, `H321681`, `H247347`, `MA42673`, `P10vz1E`) showed empty sky at their predicted DECam archival epochs and were rejected rather than reported.

## Open questions

- MPC submission and assignment of an official provisional IAU designation.
- Targeted optical recovery during the `2026-12` to `2028-01` oppositions (`V ≈ 22.9–23.3`, Auriga/Gemini) to extend the arc beyond 11 years.
- Long-term (`10^5–10^7 yr`) N-body dynamical integration to measure Saturn close-encounter timescales and Lyapunov lifetime.

## Reproduce

Run `python3 findings/code/centaur-p10lnm6/verify.py` (Python 3 standard library only). The script parses `WHOLE_ITF_CEN01_mpc80.txt`, `WHOLE_ITF_CEN01_ades.psv`, `nbody_residuals.csv`, `summary.json`, and `findings/centaur-p10lnm6.md` directly and checks 19/19 MPC-80 ↔ ADES coordinate and `astCat` parity, recomputes `(O - C)` RMS (`0.1821"`) and max residual (`0.2898"`), verifies Keplerian element consistency (`a, e, q, Q, n, P`), recomputes `H = 12.50 ± 0.23` (median `12.45`), and checks exact parity of `viewer_data.el` and `viewer_data.obs_jd`.

- **Preprint & Code:** Zenodo preprint [https://doi.org/10.5281/zenodo.25095864](https://doi.org/10.5281/zenodo.25095864) · Pinned code repository [https://github.com/nnnvs/planet-hunt/tree/5890fe5](https://github.com/nnnvs/planet-hunt/tree/5890fe5).

## Corrections

- `2026-12-11`: Initial Skydex submission.
- `2026-12-11`: linked published Zenodo preprint (`doi:10.5281/zenodo.25095864`) and pinned repository commit (`5890fe5`).
