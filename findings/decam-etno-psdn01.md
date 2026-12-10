---
id: decam-etno-psdn01
name: PSDN01
short_description: "Extreme TNO candidate on a 19,750-yr orbit reaching 1,427 AU (15.1-yr DECam + Pan-STARRS1 arc)"
subtitle: "Extreme TNO Candidate · a_bary = 731.0 AU · q = 34.79 AU · i = 29.05 deg · 12 oppositions (2009–2025, W84 + F51)"
claim: "Candidate extreme trans-Neptunian object (PSDN01) recovered across 12 verified archival CTIO DECam (W84) single-exposure detections spanning 6 locked oppositions (2019–2025, 6.064 yr arc; pure-W84 1D RMS = 0.0966 arcsec, a_bary = 730.43 +/- 1.89 AU) plus an independent second-observatory Pan-STARRS1 (F51) 5-opposition precovery (2009–2014, 40 static-vetoed warps, +4.87 sigma global / +5.08 sigma in 2009–2012, 31/36 positive warps p = 1.0e-5), extending the verified arc to 15.134 yr (12 confirmed oppositions) and tightening the 9-body orbit to a_bary = 731.01 +/- 0.82 AU, q_bary = 34.7929 +/- 0.0003 AU, Q_bary = 1427.2 +/- 1.6 AU, e_bary = 0.95240, and i_bary = 29.04605 deg."
claim_type: new discovery
status: reported
kind: extreme-trans-neptunian-object
moving: true
discoverer: "Parker Tenney (@parker-spec)"
discovered_date: "2026-12-09"
viewer: solar-orbit
coords:
  ra_deg: 137.8949571
  dec_deg: -12.1438944
  epoch_mjd: 60712.176418
identifiers:
  - PSDN01
images:
  crosshair: false
  figure: findings/assets/decam-etno-psdn01/fig_ps1_15yr_precovery.webp
  cutouts:
    - src: findings/assets/decam-etno-psdn01/f11_ps1_2009_2014_stack.webp
      label: "Pan-STARRS1 (F51) 2009–2014 · 40-warp griz stack · +4.87 sigma"
    - src: findings/assets/decam-etno-psdn01/f12_ps1_2009_2012_half1.webp
      label: "Pan-STARRS1 (F51) 2009–2012 · 26-warp Half 1 · +5.08 sigma"
    - src: findings/assets/decam-etno-psdn01/f13_ps1_static_null.webp
      label: "Pan-STARRS1 (F51) · 3.5x deeper static-sky stack null (+1.01 sigma)"
    - src: findings/assets/decam-etno-psdn01/f01_2019_z.webp
      label: "DECam z (120s) · 2019-01-24 · z=22.38 · SNR 5.4"
    - src: findings/assets/decam-etno-psdn01/f09_2019_r_pair.webp
      label: "DECam r (83s) · 2019-01-26 · r=23.71 · SNR 4.0 (new same-night pair)"
    - src: findings/assets/decam-etno-psdn01/f02_2020_g.webp
      label: "DECam g (90s) · 2020-02-01 · g=23.67 · SNR 8.9"
    - src: findings/assets/decam-etno-psdn01/f03_2020_i.webp
      label: "DECam i (90s) · 2020-02-12 · i=22.73 · SNR 6.8"
    - src: findings/assets/decam-etno-psdn01/f10_2021_i.webp
      label: "DECam i (90s) · 2021-01-22 · i=23.36 · SNR 3.9 (locks 2021 opp.)"
    - src: findings/assets/decam-etno-psdn01/f04_2023_r.webp
      label: "DECam r (90s) · 2023-03-02 · r=23.36 · SNR 5.1"
    - src: findings/assets/decam-etno-psdn01/f05_2024_z.webp
      label: "DECam z (80s) · 2024-01-03 · z=22.69 · SNR 5.9"
    - src: findings/assets/decam-etno-psdn01/f06_2025_r.webp
      label: "DECam r (90s) · 2025-02-06 · r=23.20 · SNR 7.0"
    - src: findings/assets/decam-etno-psdn01/f07_2025_r2.webp
      label: "DECam r (90s) · 2025-02-16 · r=22.94 · SNR 5.8"
    - src: findings/assets/decam-etno-psdn01/f08_null_2020_i.webp
      label: "DECam i (90s) · 2020-02-06 · off-epoch null (-0.21 sigma at 2020-02-12 coord)"
  cutout_label: 'Pan-STARRS1 (F51, 2009–2014 stacks) & DECam (W84, 2019–2025) · 12.0" FOV (N up, E left)'
  fov_arcsec: 12.0
  scale_label: '2" (~53,500 km at 36.9 AU)'
summary_rows:
  - label: orbit
    value: "a_bary 731.0 ± 0.8 AU · e 0.9524 · i 29.05 deg"
    dim: "q 34.79 AU · Q 1427 AU · P ~ 19,752 ± 33 yr"
  - label: arc
    value: "15.134 yr (2009-12-29 to 2025-02-16)"
    dim: '12 W84 obs (6 opps, RMS 0.0966") + 40 F51 warps (5 opps, +4.87σ) + 2022 edge'
  - label: photometry
    value: "g=23.67, r~23.1, i~22.8, z~22.5 · H_V=7.32"
    dim: "g-r=+0.44, r-i=+0.27, i-z=+0.44 · D~91–228 km"
  - label: null & novelty
    value: "blank sky in 12/12 W84 nulls & 0/40 F51 PS1-DR2 catalog veto"
    dim: "0 MPC/SkyBoT/SBDB/DES/OrbitSift/huangzs/Skydex matches"
viewer_data:
  export_pill: "a_bary = 731.0 AU · q = 34.79 AU · i = 29.05 deg · 15.13-yr W84 + F51 arc"
  el:
    a: 731.008913
    e: 0.952404
    i: 29.046050
    node: 207.193807
    peri: 327.029652
    M0: 359.705784
    n: 0.0000499012
    epoch: 2460000.5
  obs_jd:
    - 2455208.074169
    - 2455545.086504
    - 2455924.417410
    - 2456298.676401
    - 2456651.478854
    - 2458507.746036
    - 2458509.568946
    - 2458509.596438
    - 2458880.786581
    - 2458891.707084
    - 2459236.622950
    - 2460005.748422
    - 2460312.800687
    - 2460712.676418
    - 2460712.718530
    - 2460722.629547
    - 2460722.671454
  nights:
    - [2455208.074169, 1, F51]
    - [2455545.086504, 1, F51]
    - [2455924.417410, 1, F51]
    - [2456298.676401, 1, F51]
    - [2456651.478854, 1, F51]
    - [2458507.746036, 0, W84]
    - [2458509.568946, 0, W84]
    - [2458509.596438, 0, W84]
    - [2458880.786581, 0, W84]
    - [2458891.707084, 0, W84]
    - [2459236.622950, 0, W84]
    - [2460005.748422, 0, W84]
    - [2460312.800687, 0, W84]
    - [2460712.676418, 0, W84]
    - [2460712.718530, 0, W84]
    - [2460722.629547, 0, W84]
    - [2460722.671454, 0, W84]
reproduce:
  command: "python3 findings/code/decam-etno-psdn01/reproduce.py"
  files:
    - path: findings/code/decam-etno-psdn01/PSDN01_ades.psv
      label: "IAU ADES 2022 PSV astrometry (12 locked pure-W84 archival DECam observations, 6 oppositions, submit.xsd validated, Gaia3 WCS, PS1_DR2 photometry)"
    - path: findings/code/decam-etno-psdn01/PSDN01_mpc80.txt
      label: "MPC 80-column W84 astrometry (12 locked observations, 2019–2025, chronological, exact MJD_mid UTC)"
    - path: findings/code/decam-etno-psdn01/reproduce.py
      label: "Standalone 9-body float64 orbit fitter reproducing 12-obs W84 elements, O-C table, and blind forward/backward hold-out tests"
  repo: null
  data_inputs: "Public NOIRLab Astro Data Archive CTIO DECam (W84) instcal FITS exposures across 4 independent programs: PROPIDs 2018A-0386 (PI Zenteno), 2019A-0305 (DELVE, PI Drlica-Wagner), 2014B-0404 (DECaLS, PI Schlegel), and 2025A-227091 (PI Narayan-Rest / Shen), plus off-epoch archival null controls; MAST Pan-STARRS1 DR2 (F51) 3pi single-epoch warps & static stacks (2009–2014); ESA Gaia DR3/DR4 TAP; MAST Pan-STARRS1 DR2 catalog TAP."
credit:
  observed_by: "CTIO Blanco 4 m / DECam (MPC W84) via NOIRLab Public Archive (PROPIDs 2018A-0386, 2019A-0305, 2014B-0404, 2025A-227091) & Pan-STARRS1 1.8 m (MPC F51) via MAST PS1 DR2"
  measured_by: "Parker Tenney"
  found_by: "Parker Tenney (@parker-spec)"
data:
  survey: "CTIO DECam (NOIRLab Public Archive) + Pan-STARRS1 DR2 (MAST)"
  release: "Public NOIRLab instcal FITS + MAST PS1 DR2 Warps + ESA Gaia DR3/DR4"
  usage_rules: "100% purely public archival CTIO DECam (W84) and Pan-STARRS1 DR2 (F51) FITS data; zero proprietary or embargoed Rubin/LSST observations are used in any measurement, fit, cutout, or astrometry file."
known_check:
  date: "2026-12-09"
  sources:
    - "MPC MPCORB.DAT.gz (1,598,445 orbits), Distant.txt (9,551), CometEls.txt (982)"
    - "Live JPL SBDB API (all 60 objects with a > 250 AU, q > 25 AU; all 14 with a > 500 AU, q > 30 AU)"
    - "Live IMCCE SkyBoT conesearch (10 arcmin cone at 2019-01-24, 2022-03-02, 2025-02-06 + positive control 136199 Eris recovered HTTP 200 at 0.039 arcsec)"
    - "DES Y6 TNO catalog (814 TNOs)"
    - "Cerati et al. OrbitSift (arXiv:2611.14330, all 476 rows)"
    - "huangzs/decam-tno-candidates (all 510 DECam + 346 Rubin rows)"
    - "ESA Gaia DR3/DR4 TAP & Pan-STARRS1 DR2 (nDet >= 3 static-star veto)"
    - "macrogrants/skydex GitHub (all 62 published findings & 38 PRs)"
  result: "Zero matches in any catalog, preprint, or live ephemeris service. SkyBoT returned HTTP 204 (0 objects in 10 arcmin cone) at 2019-01-24 and 2025-02-06, and only main-belt asteroid 842899 (2016 AZ144) 500.7 arcsec away at 2022-03-02, while recovering control object 136199 Eris to 0.039 arcsec. Closest known JPL SBDB object in orbital elements (2014 TU115, a=360 AU, i=23.5 deg, peri=225.5 deg) differs by >370 AU in a, 5.5 deg in i, and 101 deg in peri."
reported_to: "MPC submission ID 2026-12-10T02:19:20.997_0000COS2 (2026-12-10 UTC, 12 W84 obs, submit.xsd validated; supersedes bounced 2026-12-10T01:05:16.890_0000CORo); SARC W84 archival review pending"
---

## Evidence
- **Standalone 6.064-year pure-DECam (`W84`) recovery across 6 locked oppositions (plus visual confirmation on the 7th, 2022):** Candidate extreme trans-Neptunian object **PSDN01** is detected in **12 visually verified, interior-CCD archival CTIO DECam (`W84`)** FITS images spanning **2019-01-24 to 2025-02-16** across 4 independent NOIRLab programs (`2018A-0386`, `2019A-0305`, `2014B-0404`, `2025A-227091`) and all four optical bands (`g, r, i, z`). All 12 detections are measured directly from public NOIRLab `instcal` FITS images using 2D elliptical Gaussian PSF centroiding, CCD-by-CCD ESA **Gaia DR3** WCS calibration (proper-motion-propagated `RUWE < 1.3` stars per CCD, cross-checked against Gaia DR4 with median `|DR3 − DR4| = 2.1 mas`), and empirical Pan-STARRS1 DR2 (`PS1_DR2`) aperture-corrected zero points. Every timestamp is corrected to exact mid-exposure `MJD_mid = MJD-OBS + EXPTIME / (2 * 86400)`.
  - Compared to the initial 10-observation core, two additional clean `W84` detections passed full Gaia DR3 calibration and off-epoch blank-sky null verification: **`2019-01-26T01:39 r 83s`** (`EXPNUM 815738`, `CCD 44`, blind 10-obs `O−C = 0.072"`, off-epoch null `+0.01σ`, forming a 39-min same-night pair with `EXPNUM 815761`) and **`2021-01-22T02:57 i 90s`** (`EXPNUM 958680`, `CCD 29`, `SNR_mf = 3.85σ`, blind 10-obs `O−C = 0.110"`, off-epoch null `-1.45σ`, locking the **2021 opposition**). Adding both reduces the pure-`W84` 1D RMS from `0.1018"` to **`0.0966"`** (`max 2D |O−C| = 0.2399"`, `χ²/dof = 30.99 / 18 = 1.72`).
- **Independent second-observatory precovery in Pan-STARRS1 (`F51`, 2009–2014) — extending the arc to 15.134 years / 12 confirmed oppositions:** A multi-archive sweep via CADC SSOIS (834 covering exposures across 1995–2026) uncovered **40 clean `griz` Pan-STARRS1 (`F51`) single-epoch warps** spanning **2009-12-29 to 2014-02-27** (5 consecutive pre-discovery oppositions, 5–9 years before the first DECam image). Measuring 15 proper-motion-propagated Gaia DR3 stars inside the PS1 cutouts ties PS1 PV3 WCS directly to Gaia DR3 ICRS (`ΔRA = +40.0 ± 14.2 mas`, `ΔDec = -72.1 ± 11.5 mas`). Adaptive PSF (`CHIP.SEEING`) + optimal Neyman-Pearson flux-variance shift-and-stacking along the 9-body orbit recovers `PSDN01` at **`+4.87σ`** globally (`Mode A`, static-masked raw warps with zero self-subtraction; **`+4.60σ`** stack-subtracted `Mode B`), peaking at **`+5.08σ`** in Half 1 (`2009–2012`, `N = 26` warps, post-fit offset `(-0.005", +0.093")`):
  - **Coherent across every opposition, filter, and warp:** All 5 consecutive PS1 seasons are independently positive (`2009–10`: `+2.38σ`, `2010–11`: `+1.79σ`, `2011–12`: `+1.03σ`, `2012–13`: `+3.12σ`, `2013–14`: `+1.86σ`, 2D peak `+2.84σ`), all 4 filters are positive (`g`: `+0.89σ`, `r`: `+1.81σ`, `i`: `+4.51σ`, `z`: `+2.48σ`), and **`31 / 36` (`86.1%`)** of individual warps have positive flux (binomial **`p = 1.0 × 10⁻⁵`**; dropping the top 5 warps still yields `+2.52σ`).
  - **Five independent PS1 negative controls passed:** (1) Automated PS1 DR2 catalog veto: **`0 / 40`** warps lie within `2.5"` of any PS1 DR2 catalog source; (2) stacking the 3.5× deeper PS1 static stack (`stk`) at the exact same pixel coordinates collapses to blank sky (`+1.01σ`); (3) on the strongest individual night (`2012-12-23 i`, `90s`, `+3.76σ` Mode A), 8 independent off-epoch `i`-band warps (`2011–2013`) at the exact same sky coordinates combine to `+0.44σ` (`mean = +0.16σ`); (4) only **1 / 200** (`p = 0.005` post-trials) offset-sky Line-of-Variation null scans (`±4.5"`..`±10.5"`) exceeds Mode A; (5) rotating the LOV track 90° collapses the signal to `+1.03σ`. Stacked PS1 flux matches the 2019–2025 DECam `H`-magnitudes (`F_obs / F_pred = 0.66 ± 0.12` in stack-subtracted Mode B, consistent with ~10–15% PS1 stack self-subtraction).
- **Off-epoch blank-sky null controls & static-catalog veto (12/12 `W84` verified moving):** Every one of the 12 locked DECam detections measures blank sky (`-1.45σ` to `+1.82σ`) in an independent off-epoch DECam FITS image at the exact detection coordinate (including `+0.01σ` on `2019-01-24 z 120s` at the new `2019-01-26T01:39 r` coordinate and `-1.45σ` at the `2021-01-22 i` coordinate). Zero Gaia DR3/DR4 sources lie within `4.81"`, and zero multi-detection (`nDet >= 3`) Pan-STARRS1 DR2 sources lie within `3.78"` of any detection coordinate.
- **Blind hold-out tests (pure `W84` vs `W84 + F51`):** Adding the `2009–2014` Pan-STARRS1 precovery improves blind predictions at **all three** independently held-out DECam epochs simultaneously:
  - *Blind forward (drop all 4 `2025` DECam detections):* `W84`-only blind 2D RMS = `0.398"` (`max = 0.522"`, `a_bary = 734.95 ± 3.61 AU`) → **`W84 + F51` improves to `0.224"`** (`max = 0.342"`, `a_bary = 731.53 ± 1.59 AU`).
  - *Blind backward (drop all 3 `2019` DECam detections):* `W84`-only blind 2D RMS = `0.251"` (`max = 0.387"`) → **`W84 + F51` improves to `0.152"`** (`max = 0.234"`).
  - *Blind interior (drop `2021` DECam detection):* `W84`-only blind 2D RMS = `0.111"` → **`W84 + F51` improves to `0.096"`**.
  - *Visual edge confirmation (`2022-03-02 r`, excluded from fit):* Blindly predicted to `0.30"` on the CCD edge-padding strip, confirming all 7 consecutive DECam oppositions (`2019–2025`) and **12 total oppositions (`2009–2025`)**.
- **Interloper distance veto & 24-position offset-sky negative control:** Forcing topocentric distance to closer populations degrades 1D RMS by `2,600×` (30 AU) to `1.7 × 10^6×` (2 AU). Across 24 offset-sky DECam tracks (`±30"`..`±90"`), `0 / 24` reach 4+ oppositions (median local peak `+0.97σ`), versus `12 / 12` unblended moving detections across 6 locked DECam oppositions.

## Measured
- **Arc & Astrometry:**
  - **Pure-DECam (`W84`) MPC/ADES set:** 12 locked single-exposure detections from `2019-01-24` to `2025-02-16` (`6.064 yr`, 6 locked oppositions; weighted 1D RMS = `0.0966"`, unweighted = `0.0953"`, max 2D `|O−C| = 0.2399"`, `χ²/dof = 30.99 / 18 = 1.72`).
  - **Extended Multi-Observatory (`W84 + F51`) arc:** `15.134 yr` (`2009-12-29` to `2025-02-16`, 12 confirmed oppositions: 5 Pan-STARRS1 `F51` precovery oppositions `2009–2014` + 6 locked DECam `W84` oppositions `2019–2025` + visual `2022` edge confirmation).
- **Reference epoch position (`2025-02-06.176418 UTC`, `r`):** RA `09h 11m 34.790s` (`137.8949571 deg`), Dec `-12d 08' 38.02"` (`-12.1438944 deg`), heliocentric distance `r_h = 37.751 AU`, topocentric distance `Δ = 36.877 AU`.
- **9-body float64 orbit (Epoch `MJD 60000.0 UTC` = `JD 2460000.5`, `dt = 2.0d vs 0.5d` integrator difference = `0.005 mas`):**

| Solution (J2000 Ecliptic, Epoch MJD 60000.0) | `a` (AU) | `e` | `q` (AU) | `Q` (AU) | `i` (deg) | `Ω` (deg) | `ω` (deg) | `ϖ = Ω + ω` (deg) | `M` (deg) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Joint 15.13-yr Barycentric (`W84` 12 + `F51` 40 warps)** | `731.01 ± 0.82` | `0.95240 ± 0.00005` | `34.7929 ± 0.0003` | `1427.2 ± 1.6` | `29.04605 ± 0.00003` | `207.19381 ± 0.00019` | `327.0297 ± 0.0010` | `174.2235 ± 0.0009` | `359.70578 ± 0.00050` |
| **Joint 15.13-yr Heliocentric (`W84` 12 + `F51` 40 warps)** | `674.67 ± 0.70` | `0.94842 ± 0.00005` | `34.8015 ± 0.0003` | `1314.5 ± 1.4` | `29.07077 ± 0.00003` | `207.07299 ± 0.00019` | `327.0959 ± 0.0010` | `174.1689 ± 0.0009` | `359.66807 ± 0.00052` |
| **Pure-DECam `W84` 12-obs Barycentric (6.064 yr)** | `730.43 ± 1.89` | `0.95237 ± 0.00012` | `34.7934 ± 0.0013` | `1426.1 ± 3.8` | `29.04603 ± 0.00003` | `207.19393 ± 0.00020` | `327.0271 ± 0.0044` | `174.2210 ± 0.0043` | `359.70544 ± 0.00115` |
| **Pure-DECam `W84` 12-obs Heliocentric (6.064 yr)** | `674.17 ± 1.61` | `0.94838 ± 0.00012` | `34.8021 ± 0.0013` | `1313.5 ± 3.2` | `29.07075 ± 0.00003` | `207.07311 ± 0.00020` | `327.0933 ± 0.0044` | `174.1664 ± 0.0043` | `359.66772 ± 0.00120` |

*(An independent Method-2 normal-point fit combining the 12 `W84` observations with the 2D PSF-centroided `F51` `2009–2012` and `2013–2014` normal points yields `a_bary = 731.06 ± 1.44 AU`, agreeing to `0.05 AU`.)*

- **Per-observation astrometry, photometry & off-epoch controls (12 locked `W84` detections submitted to MPC):**

| Date (UTC) | Band | Exp | EXPNUM | `MJD_mid` | RA (deg, Gaia3) | Dec (deg, Gaia3) | Mag (PS1) | SNR (mf/ap) | `W84` O−C `(Δα*, Δδ)` | Gaia3 Stars (RMS) | Off-Epoch Null |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `2019-01-24` | `z` | 120s | `815150` | `58507.246036` | `126.101165` | `-10.594730` | 22.38 ± 0.17 | 5.4 / 6.3 | (+0.238", +0.026") | 109 (24,19 mas) | +1.00σ |
| `2019-01-26` | `r` | 83s | `815738` | `58509.068946` | `126.064909` | `-10.586658` | 23.71 ± 0.35 | 4.0 / 3.1 | (+0.027", -0.066") | 71 (17,19 mas) | +0.01σ |
| `2019-01-26` | `r` | 62s | `815761` | `58509.096438` | `126.064319` | `-10.586513` | 22.94 ± 0.14 | 5.6 / 8.1 | (-0.101", +0.001") | 106 (22,16 mas) | -0.83σ |
| `2020-02-01` | `g` | 90s | `928614` | `58880.286581` | `127.827014` | `-10.842182` | 23.67 ± 0.11 | 8.9 / 10.0 | (-0.017", +0.020") | 98 (26,24 mas) | +0.68σ |
| `2020-02-12` | `i` | 90s | `932707` | `58891.207084` | `127.614197` | `-10.766048` | 22.73 ± 0.17 | 6.8 / 6.6 | (-0.057", -0.019") | 99 (14,18 mas) | -0.21σ |
| `2021-01-22` | `i` | 90s | `958680` | `59236.122950` | `129.947945` | `-11.168715` | 23.36 ± 0.35 | 3.9 / 3.1 | (-0.060", +0.083") | 97 (17,17 mas) | -1.45σ |
| `2023-03-02` | `r` | 90s | `1178936` | `60005.248422` | `133.217205` | `-11.417965` | 23.36 ± 0.16 | 5.1 / 6.8 | (+0.099", -0.058") | 89 (26,14 mas) | +0.19σ |
| `2024-01-03` | `z` | 80s | `1264466` | `60312.300687` | `136.418948` | `-11.983582` | 22.69 ± 0.23 | 5.9 / 4.8 | (+0.026", -0.032") | 95 (15,17 mas) | +1.25σ |
| `2025-02-06` | `r` | 90s | `1364004` | `60712.176418` | `137.894957` | `-12.143894` | 23.20 ± 0.16 | 7.0 / 6.9 | (-0.039", -0.023") | 87 (16,14 mas) | -0.86σ |
| `2025-02-06` | `i` | 90s | `1364033` | `60712.218530` | `137.894028` | `-12.143638` | 22.73 ± 0.16 | 5.3 / 7.0 | (-0.212", -0.110") | 87 (17,17 mas) | +0.14σ |
| `2025-02-16` | `r` | 90s | `1365593` | `60722.129547` | `137.692683` | `-12.067018` | 22.94 ± 0.21 | 5.8 / 5.2 | (+0.198", +0.125") | 95 (18,16 mas) | +1.82σ |
| `2025-02-16` | `i` | 90s | `1365622` | `60722.171454` | `137.691758` | `-12.066669` | 23.09 ± 0.23 | 4.6 / 4.7 | (-0.056", +0.066") | 89 (16,18 mas) | +0.77σ |

- **Geometry-corrected multi-band absolute magnitudes (`G = 0.15` HG phase law) & colors:**
  - `H_g = 7.58 ± 0.11` (`N = 1`), `H_r = 7.15 ± 0.08` (`N = 5`), `H_i = 6.90 ± 0.10` (`N = 4`), `H_z = 6.42 ± 0.14` (`N = 2`)
  - Derived `H_V = 7.32 ± 0.07` (Lupton/SDSS transformation)
  - Colors: `g - r = +0.44 ± 0.14`, `r - i = +0.27 ± 0.13`, `i - z = +0.44 ± 0.17` (smooth moderately red outer-Solar-System reflectance slope).

## Inferred
- **Orbital period & perihelion passage:** Joint 15.13-yr barycentric orbital period **`P = 19,752 ± 33 yr`** (heliocentric `P = 17,525 ± 27 yr`), currently inbound from `r_h = 45.9 AU` (2009) and `40.5 AU` (2019) toward its next perihelion `q = 34.79 AU` at **`T_p = 2039.2922 ± 0.0003`**. Among all known `q > 30 AU` trans-Neptunian objects in JPL SBDB (only 14 currently have `a > 500 AU`), `PSDN01` would rank inside the top ~10 largest semi-major axes ever discovered (exceeding `90377 Sedna` at `544 AU` and `523622 (2007 TG422)` at `555 AU`) and possess the second-highest inclination (`29.05 deg`) among `a > 500 AU, q > 30 AU` bodies.
- **Physical size (albedo-dependent):** From `H_V = 7.32 ± 0.07`, inferred spherical equivalent diameter spans **`D = 91–228 km`** across geometric albedos `p_V = 0.25–0.04` (`118 km` at `p_V = 0.15`, nominal **`144 km`** at `p_V = 0.10`).
- **10-Myr multi-clone dynamical classification (Dual-GPU 201-clone symplectic integration):** Integrating the nominal orbit plus 200 covariance clones forward for `10.00 Myr` (`36,525,000` float64 KDK symplectic steps at `dt = 100.0 d` under Sun + 4 Giant Planets across 2× RTX 5070 Ti GPUs, bounded energy error `|ΔE/E| <= 4.52 × 10^-4`) yields:
  - **`100.0%` survival (`201 / 201` clones remain bound, `0%` ejected, `0%` crossing Neptune `q < 30.1 AU`).**
  - Perihelion remains tightly confined (`q` 5th–95th percentile = `34.80–34.95 AU`, nominal `i` in `29.05–29.41 deg`).
  - Weak distant Neptune kicks at perihelion induce steady semi-major axis diffusion (`median max |Δa|/a_0 = 3.71%` over 1 Myr and `15.32%` over 10 Myr; final `a` 16th–84th percentile = `646–848 AU`), placing `100%` of clones in the **Gladman et al. (2008) extreme scattering-disk / inner-Oort-cloud transition class** (analogous to `523622 (2007 TG422)` and `2014 FE72`). Galactic tides and passing stars (omitted in this 10-Myr giant-planet integration) operate over `~100 Myr–Gyr` timescales at `a ~ 731 AU`. Its apsidal longitude (`ϖ = 174.2 deg`) sits roughly opposite the nominal Planet Nine clustering direction (`ϖ ~ 60 deg`).
- **Updated 2026–2029 follow-up recovery ephemeris (topocentric `W84`, 1-sigma Joint 15.13-yr covariance uncertainty — `~2×` tighter than the 6-yr pure-DECam ephemeris):**

| Date (UTC) | RA (deg) | Dec (deg) | 1σ Sky Unc | `r_h` | `Δ` | Pred `r` | Pred `V` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `2026-12-15 05:00` | `143.19134` | `-12.59761` | ±0.11" | 37.061 AU | 36.706 AU | ~23.00 | ~23.18 |
| `2027-01-15 05:00` | `142.77430` | `-12.69637` | ±0.12" | 37.032 AU | 36.303 AU | ~22.94 | ~23.12 |
| `2027-02-15 05:00` | `142.15714` | `-12.55188` | ±0.13" | 37.002 AU | 36.113 AU | ~22.89 | ~23.07 |
| `2027-03-15 05:00` | `141.63180` | `-12.25113` | ±0.14" | 36.975 AU | 36.164 AU | ~22.91 | ~23.10 |
| `2028-02-15 05:00` | `144.45342` | `-12.77132` | ±0.17" | 36.666 AU | 35.776 AU | ~22.85 | ~23.03 |
| `2029-02-15 05:00` | `146.77376` | `-12.96743` | ±0.22" | 36.354 AU | 35.462 AU | ~22.79 | ~22.97 |

## Confidence
High (computed). Twelve Gaia-DR3-calibrated archival CTIO DECam (`W84`) detections spanning 6 locked oppositions (`2019–2025`, `0.0966"` 1D RMS, 12/12 off-epoch blank-sky null controls) plus an independent second-observatory Pan-STARRS1 (`F51`) 5-opposition precovery (`2009–2014`, 40 static-vetoed warps, `+4.87σ` global / `+5.08σ` in `2009–2012`, `31/36` positive warps `p = 1.0 × 10⁻⁵`) lock a single 15.134-year 9-body orbit across **12 confirmed oppositions**. Adding the `2009–2014` Pan-STARRS1 precovery cuts blind hold-out errors at all three tested DECam epochs (`2019`, `2021`, `2025`), tightens `a_bary` to `731.01 ± 0.82 AU`, and matches the `2019–2025` DECam multi-band flux scale.

## Left out
Several additional archival exposures covering the ephemeris path were audited visually and deliberately kept out of the MPC ADES/80-column submission:
- `2022-03-02 r` (90s, `EXPNUM 1084890`, `pix_y = 15.9`): Direct row-by-row pixel inspection confirmed the south wing of the PSF sits directly on DECam's `y <= 14` row-repeated edge-padding strip; the north core is clearly visible (`SNR = 9.2`, off-epoch null `-0.07σ`, blind `O−C = 0.30"`), so it is kept as a visual confirmation of the 2022 opposition only.
- `2019-02-14 i` (90s, `EXPNUM 823084`): Clearly detected (`SNR_mf = 5.7σ`, off-epoch null `-0.02σ`), but sits `4.8"` east of a bright `G ~ 19` field star whose halo biases its centroid eastward by `+0.371"`; kept as visual confirmation only.
- `2026-04-02 g & r` (40s each, `EXPNUM 1469474/5`, `CCD 53`, `PROPID 2025B-240381`): Public rapid-pipeline exposures located via focal-plane offset (`edge = 447 px`), but observed under bright Full-Moon sky (`sky = 1,524 ADU`, empirical `5σ` depth `g = 21.93`, `r = 22.23` vs `PSDN01` at `r = 23.1`), yielding only a marginal `+2.93σ` combined `g+r` excess.
- Three 2019 frames (`2019-01-25 z` 58s, `2019-01-26 r` 30s, `2019-01-27 r` 30s) were rejected because same-band off-epoch DECam null controls revealed static background stars (`+4.0σ` to `+92σ`) blended at those positions.
- Eight Pan-STARRS1 `2014-12-07 i` warps (`skycell 1084.068`) fell on an OTA chip gap (all NaN at target), and additional covering DECam frames (`2019-01-24T05:46 z`, `2023-12-22 g`, `2024-01-03T05:49 & 07:14 z`, `2024-01-11 g & r`, `2023-03-08T01:21 z`) fell in DECam CCD gaps.
- Multi-year Pan-STARRS1 (`F51`) shift-and-stack detections (`2009–2014`) are reported in the extended orbit analysis here and intentionally omitted from `PSDN01_ades.psv` in accordance with MPC single-exposure / same-night ADES submission policy.

## Open questions
- SARC archival `W84` review and official Minor Planet Center (MPC) provisional designation following accepted resubmission `2026-12-10T02:19:20.997_0000COS2`.
- Targeted 2026–2027 recovery (`r ~ 22.9`, `RA ~ 142.2 deg`, `Dec ~ -12.6 deg`, `±0.13"` predicted sky uncertainty) to extend the single-exposure `W84` arc to 8 years (and total multi-observatory arc past 17 years) and measure rotational lightcurve amplitude.
- Gyr-scale dynamical integration including the Galactic tide and stellar flybys to test whether `PSDN01` can transition between active Neptune scattering and a detached Sednoid orbit.

## Reproduce
- Run `python3 findings/code/decam-etno-psdn01/reproduce.py` (requires only `numpy`, `scipy`, `astropy`) to refit the 12-observation IAU ADES PSV file (`findings/code/decam-etno-psdn01/PSDN01_ades.psv`) with a 9-body float64 RK4 integrator and reproduce the pure-`W84` barycentric/heliocentric orbital elements (`RMS_1D = 0.0966"`), all 12 O−C residuals, and blind forward/backward hold-out tests.
- The byte-exact 12-line MPC 80-column block (`findings/code/decam-etno-psdn01/PSDN01_mpc80.txt`) can be loaded directly into `Find_Orb` or checked against MPC `MPChecker`.

## Corrections
- 2026-12-10: Resubmitted XSD-validated 12-observation `PSDN01_ades.psv` to the IAU MPC (**`2026-12-10T02:19:20.997_0000COS2`**; wrapped all `# comment` `! line` values to `<= 70` chars to resolve the `submit.xsd` 100-char `maxLength` bounce on initial receipt `2026-12-10T01:05:16.890_0000CORo`, validated with zero errors against official `IAU-ADES` `submit.xsd` and `general.xsd`), added 2 verified off-epoch-null-passed `W84` DECam detections (`2019-01-26T01:39 r 83s` and `2021-01-22T02:57 i 90s`, locking 6 oppositions and lowering 1D RMS from `0.1018"` to `0.0966"`), and added the independent 5-opposition Pan-STARRS1 (`F51`, `2009–2014`) precovery extending the verified arc to `15.134 yr` (`a_bary = 731.01 ± 0.82 AU`).
- 2026-12-09: Initial Skydex submission for `PSDN01` (`decam-etno-psdn01`) following initial IAU MPC ADES PSV submission (`2026-12-10T01:05:16.890_0000CORo`, later bounced on comment line length and superseded by `2026-12-10T02:19:20.997_0000COS2`).
