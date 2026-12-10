---
id: decam-etno-psdn01
name: PSDN01
short_description: "Extreme trans-Neptunian object candidate on a 19,700-year orbit reaching 1,426 AU from the Sun"
subtitle: "Extreme TNO Candidate · a_bary = 730.2 AU · q = 34.79 AU · i = 29.05 deg · 5 locked oppositions (2019–2025)"
claim: "Candidate extreme trans-Neptunian object (PSDN01) recovered in purely public archival CTIO DECam (W84) images across 10 high-SNR interior-CCD detections spanning 5 oppositions (2019–2025, 6.064 yr arc), with a 9-body float64 orbit of a_bary = 730.25 +/- 2.18 AU, q_bary = 34.7935 +/- 0.0015 AU, Q_bary = 1425.7 +/- 4.4 AU, e_bary = 0.95235, i_bary = 29.04603 deg, and 1D RMS = 0.1018 arcsec."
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
  cutouts:
    - src: findings/assets/decam-etno-psdn01/f01_2019_z.webp
      label: "DECam z (120s) · 2019-01-24 · z=22.38 · SNR 5.4"
    - src: findings/assets/decam-etno-psdn01/f02_2020_g.webp
      label: "DECam g (90s) · 2020-02-01 · g=23.67 · SNR 8.9"
    - src: findings/assets/decam-etno-psdn01/f03_2020_i.webp
      label: "DECam i (90s) · 2020-02-12 · i=22.73 · SNR 6.8"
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
  cutout_label: 'DECam (W84) raw archival FITS stamps · 12.0" FOV (N up, E left)'
  fov_arcsec: 12.0
  scale_label: '2" (~53,500 km at 36.9 AU)'
summary_rows:
  - label: orbit
    value: "a_bary 730.2 AU · e 0.9524 · i 29.05 deg"
    dim: "q 34.79 AU · Q 1426 AU · P ~ 19,721 yr"
  - label: arc
    value: "6.064 yr (2019-01-24 to 2025-02-16)"
    dim: '10 locked W84 obs (5 opps) + 2 held-out opps · RMS 0.1018"'
  - label: photometry
    value: "g=23.67, r~23.1, i~22.8, z~22.5 · H_V=7.32"
    dim: "g-r=+0.44, r-i=+0.27, i-z=+0.44 · D~91–228 km"
  - label: null & novelty
    value: "blank sky (-0.86 to +1.82 sigma) in 10/10 off-epoch controls"
    dim: "0 MPC/SkyBoT/SBDB/DES/OrbitSift/huangzs/Skydex matches"
viewer_data:
  export_pill: "a_bary = 730.2 AU · q = 34.79 AU · i = 29.05 deg · 6.06-yr pure-DECam arc"
  el:
    a: 730.249211
    e: 0.952354
    i: 29.046027
    node: 207.193938
    peri: 327.026682
    M0: 359.705340
    n: 0.0000499791
    epoch: 2460000.5
  obs_jd:
    - 2458507.746036
    - 2458509.596438
    - 2458880.786581
    - 2458891.707084
    - 2460005.748422
    - 2460312.800687
    - 2460712.676418
    - 2460712.718530
    - 2460722.629547
    - 2460722.671454
  nights:
    - [2458507.746036, 0, W84]
    - [2458509.596438, 0, W84]
    - [2458880.786581, 0, W84]
    - [2458891.707084, 0, W84]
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
      label: "IAU ADES 2022 PSV astrometry (10 locked pure-W84 archival DECam observations, Gaia3 WCS, PS1_DR2 photometry, exact MJD_mid UTC)"
    - path: findings/code/decam-etno-psdn01/PSDN01_mpc80.txt
      label: "MPC 80-column W84 astrometry (10 locked observations, 2019–2025, chronological, exact MJD_mid UTC)"
    - path: findings/code/decam-etno-psdn01/reproduce.py
      label: "Standalone 9-body float64 orbit fitter reproducing elements, O-C table, and blind forward/backward hold-out tests"
  repo: null
  data_inputs: "Public NOIRLab Astro Data Archive CTIO DECam (W84) instcal FITS exposures across 4 independent programs: PROPIDs 2018A-0386 (PI Zenteno), 2019A-0305 (DELVE, PI Drlica-Wagner), 2014B-0404 (DECaLS, PI Schlegel), and 2025A-227091 (PI Narayan-Rest / Shen), plus off-epoch archival null controls; ESA Gaia DR3/DR4 TAP; MAST Pan-STARRS1 DR2 TAP."
credit:
  observed_by: "CTIO Blanco 4 m / DECam (MPC W84) via NOIRLab Public Archive (PROPIDs 2018A-0386, 2019A-0305, 2014B-0404, 2025A-227091)"
  measured_by: "Parker Tenney"
  found_by: "Parker Tenney (@parker-spec)"
data:
  survey: "CTIO DECam (NOIRLab Public Astro Data Archive)"
  release: "Public NOIRLab instcal FITS + ESA Gaia DR3/DR4 + Pan-STARRS1 DR2"
  usage_rules: "100% purely public archival CTIO DECam (W84) FITS data; zero proprietary or embargoed Rubin/LSST observations are used in any measurement, fit, cutout, or astrometry file."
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
reported_to: "MPC submission ID 2026-12-10T01:05:16.890_0000CORo (2026-12-10 UTC); SARC W84 archival review pending"
---

## Evidence
- **Standalone 6.064-year pure-DECam (`W84`) recovery across 5 locked oppositions (plus 2 independent held-out intermediate oppositions):** Candidate extreme trans-Neptunian object **PSDN01** is detected in 10 high-SNR (`4.6–10.0σ`), visually verified, interior-CCD archival CTIO DECam (`W84`) FITS images spanning **2019-01-24 to 2025-02-16** across 4 independent NOIRLab programs (`2018A-0386`, `2019A-0305`, `2014B-0404`, `2025A-227091`) and all four optical bands (`g, r, i, z`). All 10 detections are measured directly from public NOIRLab `instcal` FITS images using 2D elliptical Gaussian PSF centroiding, CCD-by-CCD ESA **Gaia DR3** WCS calibration (proper-motion-propagated `RUWE < 1.3` stars per CCD, cross-checked against Gaia DR4 with median `|DR3 − DR4| = 2.1 mas`), and empirical Pan-STARRS1 DR2 (`PS1_DR2`) aperture-corrected zero points (`174–225` stars/CCD, `0.001–0.003 mag` ZP error). Every timestamp is corrected to exact mid-exposure `MJD_mid = MJD-OBS + EXPTIME / (2 * 86400)`.
- **Off-epoch blank-sky null controls & static-catalog veto (10/10 verified moving):** For every single one of the 10 locked detections, an independent same-band off-epoch DECam FITS image covering the exact detection coordinate measures pure blank sky (`-0.86σ` to `+1.82σ`). At the `2020-02-12 i` (`+6.8σ`, `i = 22.73`) coordinate, an archival DECam `i` exposure taken 6 days earlier (`2020-02-06`, 90s) measures `-0.21σ` while preserving nearby static field stars identically; at the `2025-02-06 r` (`+7.0σ`) coordinate, an archival `2017-03-07 r` (120s) exposure measures `-0.86σ`. Zero Gaia DR3/DR4 sources lie within `4.81"`, and zero multi-detection (`nDet >= 3`) Pan-STARRS1 DR2 sources lie within `3.78"` of any detection coordinate.
- **Blind forward, backward, and leave-one-opposition-out hold-out tests:**
  - *Blind forward (drop all 4 `2025` detections):* Refitting only the 6 observations in `2019–2024` (`RMS = 0.075"`, `a_bary = 736.0 AU`) blindly predicts all 4 `2025` detections to **`0.453"` 2D RMS** (`max = 0.581"`).
  - *Blind backward (drop both `2019` detections):* Refitting only the 8 observations in `2020–2025` (`RMS = 0.086"`, `a_bary = 730.0 AU`) blindly predicts both `2019` detections to **`0.283"` 2D RMS** (`max = 0.396"`).
  - *Leave-one-opposition-out (intermediate oppositions):* Dropping `2020`, `2023`, or `2024` yields blind 2D predictions of **`0.155"`**, **`0.262"`**, and **`0.299"`**, respectively.
  - *Independent confirmation on 2 held-out intermediate oppositions (`2021`, `2022`):* The locked 10-observation orbit blindly predicts two lower-quality archival DECam frames excluded from the fit (see **Left out**): `2021-01-22 i` (`3.0σ`, null `-1.45σ`) at **`0.132"`** 2D O-C and the CCD-border-truncated `2022-03-02 r` (`9.7σ`, null `-0.07σ`) at **`0.325"`** 2D O-C, providing visual confirmation across all 7 consecutive oppositions (`2019–2025`).
- **Interloper distance veto:** Forcing the mid-arc topocentric distance to closer Solar System populations degrades the 1D astrometric RMS from `0.1018"` to `172,453.9"` at `2.0 AU` (MBA, `1.7 × 10^6×` worse), `69,634.8"` at `5.2 AU` (Trojan, `6.9 × 10^5×` worse), `2,193.3"` at `12.0 AU` (Centaur, `2.2 × 10^4×` worse), `882.5"` at `20.0 AU` (`8.7 × 10^3×` worse), and `264.3"` at `30.0 AU` (Neptune distance, `2.6 × 10^3×` worse).
- **24-position offset-sky negative control test:** Shifting the locked ephemeris by 24 fixed sky offsets (`±30"` to `±90"`) across the exact same archival DECam CCDs yields a median local peak of `+0.97σ` and a mean of `0.75` coincidental `>= 4.5σ` hits (`0 / 24` reach 4+ oppositions), versus `10 / 10` unblended moving detections across 5 locked oppositions (`13 / 13 >= 3.0σ` across 7 oppositions) for the true ephemeris.

## Measured
- **Arc & Astrometry:** 10 locked CTIO DECam (`W84`) detections from `2019-01-24` to `2025-02-16` (`6.064 yr`, 5 locked oppositions; 2012–2018 had zero covering DECam exposures >= 40s, and both 2026-04-02 DECam exposures fell in chip gaps).
- **Reference epoch position (`2025-02-06.176418 UTC`, `r`):** RA `09h 11m 34.790s` (`137.8949571 deg`), Dec `-12d 08' 38.02"` (`-12.1438944 deg`), heliocentric distance `r_h = 37.751 AU`, topocentric distance `Δ = 36.877 AU`.
- **9-body float64 orbit (Epoch `MJD 60000.0 UTC` = `JD 2460000.5`, weighted 1D RMS = `0.1018"`, unweighted 1D RMS = `0.1003"`, max 2D `|O-C| = 0.2438"`, `dt = 2.0d vs 0.5d` integrator difference = `0.0052 mas`):**

| Frame (J2000 Ecliptic, Epoch MJD 60000.0) | `a` (AU) | `e` | `q` (AU) | `Q` (AU) | `i` (deg) | `Ω` (deg) | `ω` (deg) | `ϖ = Ω + ω` (deg) | `M` (deg) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Barycentric (canonical ETNO)** | `730.25 ± 2.18` | `0.95235 ± 0.00014` | `34.7935 ± 0.0015` | `1425.7 ± 4.4` | `29.04603 ± 0.00004` | `207.19394 ± 0.00022` | `327.0267 ± 0.0051` | `174.2206 ± 0.0050` | `359.70534 ± 0.00132` |
| **Heliocentric** | `674.03 ± 1.86` | `0.94837 ± 0.00014` | `34.8022 ± 0.0015` | `1313.2 ± 3.7` | `29.07075 ± 0.00004` | `207.07312 ± 0.00022` | `327.0929 ± 0.0051` | `174.1660 ± 0.0050` | `359.66761 ± 0.00138` |

- **Per-observation astrometry, photometry & off-epoch controls (10 locked `W84` detections):**

| Date (UTC) | Band | Exp | EXPNUM | `MJD_mid` | RA (deg, Gaia3) | Dec (deg, Gaia3) | Mag (PS1) | SNR (mf/ap) | O−C `(Δα*, Δδ)` | Gaia3 Stars (RMS) | Off-Epoch Null |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `2019-01-24` | `z` | 120s | `815150` | `58507.246036` | `126.101165` | `-10.594730` | 22.38 ± 0.17 | 5.4 / 6.3 | (+0.242", +0.025") | 109 (24,19 mas) | +1.00σ |
| `2019-01-26` | `r` | 62s | `815761` | `58509.096438` | `126.064319` | `-10.586513` | 22.94 ± 0.14 | 5.6 / 8.1 | (-0.096", -0.000") | 106 (22,16 mas) | -0.83σ |
| `2020-02-01` | `g` | 90s | `928614` | `58880.286581` | `127.827014` | `-10.842182` | 23.67 ± 0.11 | 8.9 / 10.0 | (-0.019", +0.021") | 98 (26,24 mas) | +0.68σ |
| `2020-02-12` | `i` | 90s | `932707` | `58891.207084` | `127.614197` | `-10.766048` | 22.73 ± 0.17 | 6.8 / 6.6 | (-0.058", -0.019") | 99 (14,18 mas) | -0.21σ |
| `2023-03-02` | `r` | 90s | `1178936` | `60005.248422` | `133.217205` | `-11.417965` | 23.36 ± 0.16 | 5.1 / 6.8 | (+0.093", -0.057") | 89 (26,14 mas) | +0.19σ |
| `2024-01-03` | `z` | 80s | `1264466` | `60312.300687` | `136.418948` | `-11.983582` | 22.69 ± 0.23 | 5.9 / 4.8 | (+0.019", -0.030") | 95 (15,17 mas) | +1.25σ |
| `2025-02-06` | `r` | 90s | `1364004` | `60712.176418` | `137.894957` | `-12.143894` | 23.20 ± 0.16 | 7.0 / 6.9 | (-0.036", -0.021") | 87 (16,14 mas) | -0.86σ |
| `2025-02-06` | `i` | 90s | `1364033` | `60712.218530` | `137.894028` | `-12.143638` | 22.73 ± 0.16 | 5.3 / 7.0 | (-0.209", -0.109") | 87 (17,17 mas) | +0.14σ |
| `2025-02-16` | `r` | 90s | `1365593` | `60722.129547` | `137.692683` | `-12.067018` | 22.94 ± 0.21 | 5.8 / 5.2 | (+0.202", +0.126") | 95 (18,16 mas) | +1.82σ |
| `2025-02-16` | `i` | 90s | `1365622` | `60722.171454` | `137.691758` | `-12.066669` | 23.09 ± 0.23 | 4.6 / 4.7 | (-0.052", +0.067") | 89 (16,18 mas) | +0.77σ |

- **Geometry-corrected multi-band absolute magnitudes (`G = 0.15` HG phase law) & colors:**
  - `H_g = 7.58 ± 0.11` (`N = 1`), `H_r = 7.13 ± 0.08` (`N = 4`), `H_i = 6.86 ± 0.10` (`N = 3`), `H_z = 6.42 ± 0.14` (`N = 2`)
  - Derived `H_V = 7.32 ± 0.07` (Lupton/SDSS transformation)
  - Colors: `g - r = +0.44 ± 0.14`, `r - i = +0.27 ± 0.13`, `i - z = +0.44 ± 0.17` (smooth moderately red outer-Solar-System reflectance slope).

## Inferred
- **Orbital period & perihelion passage:** Barycentric orbital period `P = 19,721 ± 88 yr` (heliocentric `P = 17,499 ± 72 yr`), currently inbound from `r_h = 40.5 AU` (2019) toward its next perihelion `q = 34.79 AU` at **`T_p = 2039.291 ± 0.002`**. Among all known `q > 30 AU` trans-Neptunian objects in JPL SBDB (only 14 currently have `a > 500 AU`), `PSDN01` would rank inside the top ~10 largest semi-major axes ever discovered (exceeding `90377 Sedna` at `544 AU` and `523622 (2007 TG422)` at `555 AU`) and possess the second-highest inclination (`29.05 deg`) among `a > 500 AU, q > 30 AU` bodies.
- **Physical size (albedo-dependent):** From `H_V = 7.32 ± 0.07`, inferred spherical equivalent diameter spans **`D = 91–228 km`** across geometric albedos `p_V = 0.25–0.04` (`118 km` at `p_V = 0.15`, nominal **`144 km`** at `p_V = 0.10`).
- **10-Myr multi-clone dynamical classification (Dual-GPU 201-clone symplectic integration):** Integrating the nominal orbit plus 200 covariance clones forward for `10.00 Myr` (`36,525,000` float64 KDK symplectic steps at `dt = 100.0 d` under Sun + 4 Giant Planets across 2× RTX 5070 Ti GPUs, bounded energy error `|ΔE/E| <= 4.52 × 10^-4`) yields:
  - **`100.0%` survival (`201 / 201` clones remain bound, `0%` ejected, `0%` crossing Neptune `q < 30.1 AU`).**
  - Perihelion remains tightly confined (`q` 5th–95th percentile = `34.80–34.95 AU`, nominal `i` in `29.05–29.41 deg`).
  - Weak distant Neptune kicks at perihelion induce steady semi-major axis diffusion (`median max |Δa|/a_0 = 3.71%` over 1 Myr and `15.32%` over 10 Myr; final `a` 16th–84th percentile = `646–848 AU`), placing `100%` of clones in the **Gladman et al. (2008) extreme scattering-disk / inner-Oort-cloud transition class** (analogous to `523622 (2007 TG422)` and `2014 FE72`). Galactic tides and passing stars (omitted in this 10-Myr giant-planet integration) operate over `~100 Myr–Gyr` timescales at `a ~ 730 AU`. Its apsidal longitude (`ϖ = 174.2 deg`) sits roughly opposite the nominal Planet Nine clustering direction (`ϖ ~ 60 deg`).
- **2026–2028 follow-up recovery ephemeris (topocentric `W84`, 1-sigma covariance uncertainty):**

| Date (UTC) | RA (deg) | Dec (deg) | 1σ Sky Unc | `r_h` | `Δ` | Pred `r` | Pred `V` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `2026-12-15 05:00` | `143.19130` | `-12.59761` | ±0.24" | 37.061 AU | 36.707 AU | ~23.00 | ~23.18 |
| `2027-01-15 05:00` | `142.77425` | `-12.69637` | ±0.22" | 37.032 AU | 36.303 AU | ~22.94 | ~23.12 |
| `2027-02-15 05:00` | `142.15709` | `-12.55188` | ±0.22" | 37.002 AU | 36.113 AU | ~22.89 | ~23.07 |
| `2027-03-15 05:00` | `141.63176` | `-12.25113` | ±0.23" | 36.976 AU | 36.164 AU | ~22.91 | ~23.10 |
| `2028-02-15 05:00` | `144.45334` | `-12.77133` | ±0.34" | 36.667 AU | 35.776 AU | ~22.85 | ~23.03 |

## Confidence
High (computed). Five locked archival CTIO DECam oppositions spanning `6.064 yr` across 4 independent observing programs (plus independent blind confirmation on both intermediate oppositions `2021` and `2022`) fit a single 9-body orbit to `0.1018"` 1D RMS (`max |O-C| = 0.2438"`) with 10/10 off-epoch blank-sky null controls, Gaia DR3 CCD-level WCS calibration (verified against Gaia DR4 to `2.1 mas` median), smooth multi-band `g, r, i, z` TNO colors, sub-0.45" blind forward/backward hold-out recovery, `> 2,600×` interloper distance rejection, and zero matches across all checked catalogs.

## Left out
Six archival DECam frames covering the ephemeris path were deliberately excluded from the locked 10-observation fit and ADES/MPC files after visual PSF and off-epoch control vetting:
- `2022-03-02 r` (90s, `pix_y = 15.9`): Visual stamp inspection showed the right half of the PSF lies directly on the DECam `instcal` `y <= 15` border-padding edge; the unclipped left half is clearly visible (`SNR = 9.7`, off-epoch null `-0.07σ`, blind 2D O-C = `0.325"` from the locked 10-obs orbit), so it is retained as a visual confirmation only.
- `2021-01-22 i` (90s): Sub-4-sigma (`SNR = 3.0`, off-epoch null `-1.45σ`); lands blindly at `0.132"` from the locked orbit.
- `2019-02-14 i` (90s): Sub-4-sigma (`SNR = 3.0`, off-epoch null `-0.02σ`, `4.8"` south of a `G ~ 19` field star); lands blindly at `0.458"` from the locked orbit.
- Three 2019 frames (`2019-01-25 z` 58s, `2019-01-26 r` 30s, `2019-01-27 r` 30s) were rejected because their same-band off-epoch DECam null controls revealed static background sources (`+4.0σ` to `+92σ`) blended at those positions.
- Additional covering exposures with poor seeing or shallow depth (`2019-02-13 g` at `1.96"` seeing, `2019-01-25 z` 67s, `2019-01-26 r` 83s, `2020-02-06 i` 90s, `2020-02-13 i` adjacent to a `594σ` bright star, `2021-02-28 i` 143s, `2021-05-02 g` 30s, `2023-03-08 z` 80s) yielded sub-2.5σ non-detections consistent with their per-frame limiting magnitudes.

## Open questions
- SARC archival `W84` review, official Minor Planet Center (MPC) provisional designation, and external archival precovery check (e.g., deeper Pan-STARRS/HSC/CFHT stacks in 2010–2018 where DECam had no sky coverage).
- Targeted 2026–2027 recovery (`r ~ 22.9`, `RA ~ 142.2 deg`, `Dec ~ -12.6 deg`, `±0.22"` predicted sky uncertainty) to extend the arc to 8 years, measure rotational lightcurve amplitude, and tighten `a_bary` below `±1 AU`.
- Gyr-scale dynamical integration including the Galactic tide and stellar flybys to test whether `PSDN01` can transition between active Neptune scattering and a detached Sednoid orbit.

## Reproduce
- Run `python3 findings/code/decam-etno-psdn01/reproduce.py` (requires only `numpy`, `scipy`, `astropy`) to refit the 10-observation IAU ADES PSV file (`findings/code/decam-etno-psdn01/PSDN01_ades.psv`) with a 9-body float64 RK4 integrator and reproduce the barycentric/heliocentric orbital elements, all 10 O-C residuals, and blind forward/backward hold-out tests.
- The byte-exact 10-line MPC 80-column block (`findings/code/decam-etno-psdn01/PSDN01_mpc80.txt`) can be loaded directly into `Find_Orb` or checked against MPC `MPChecker`.

## Corrections
- 2026-12-09: Initial Skydex submission for `PSDN01` (`decam-etno-psdn01`) following IAU Minor Planet Center ADES PSV submission (`2026-12-10T01:05:16.890_0000CORo`; `Gaia3`, `PS1_DR2`, `Sg/Sr/Si/Sz`, archival `notes=Z`, full FITS header `PROPID`/`EXPNUM`/`OBSERVER` provenance).
