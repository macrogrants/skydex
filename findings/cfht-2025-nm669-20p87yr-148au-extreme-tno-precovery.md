---
id: cfht-2025-nm669-20p87yr-148au-extreme-tno-precovery
name: "2025 NM669 (_PN00Jw): 20.87-Year CFHT/MegaCam (568) Precovery Reclassifying a Rubin Classical KBO as a 148.58 AU Extreme TNO"
short_description: "20 CFHT/MegaCam (568) precoveries lock 2025 NM669 over 20.87 yr, upgrading it from 48 AU KBO to 148.58 AU Extreme TNO"
claim: "Twenty Gaia DR3-registered (deg=2 local WCS, LOO 0.0063″–0.0141″) archival CFHT/MegaCam (mpcCode 568) precovery detections across four CADC programs in 2004, 2013, and 2016 lock the 4-opposition, 20.87-year JPL DE441 10-body barycentric orbit of Vera C. Rubin Observatory discovery 2025 NM669 (_PN00Jw) at a = 148.584 ± 0.017 AU, e = 0.75794 ± 0.00003, q = 35.9660 ± 0.0004 AU, Q = 261.20 AU, i = 3.1574°, P = 1,810.0 yr, and RMS_1D = 0.0787″ (0.041″ on CFHT alone across 11.99 yr). This reclassifies 2025 NM669 from its corrupted 1-opposition MPC nominal classical KBO orbit (a = 48.43 AU, e = 0.103, U = 9)—skewed 4.44° in 2013 by a 2.832″ (8.4σ) outlier in its first 2025-07-11 Lz observation—into a low-inclination Extreme TNO, validated by 4/4 cold-start leave-one-opposition-out blind holdouts (0.070″–0.382″ median, including 9-year forward and backward predictions), exact Bowell IAU HG photometry (H_r = 6.500, H_i = 6.121, r − i = +0.38, H_V = 6.750, D = 132.8–296.9 km), and live MPC acceptance (Submission ID 2026-12-22T18:42:14.999_0000CRYT)."
claim_type: precovery
kind: trans-neptunian-object
uat:
  - "Trans-Neptunian objects"
  - "Detached objects"
  - "Scattered disk objects"
  - "Orbit determination"
  - "Astrometry"
moving: true
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
affiliation: "Independent Researcher"
orcid: "0009-0007-9457-0096"
discovered_date: "2026-12-22"
viewer: solar-orbit
coords:
  ra_deg: 348.6145158
  dec_deg: -8.0167226
  epoch_mjd: 60915.1605656
identifiers:
  - "2025 NM669"
  - "_PN00Jw"
images:
  crosshair: false
  fov_arcsec: 24.0
  scale_label: "24″ × 24″ and 22″ × 22″ North-up East-left CFHT/MegaCam (568) cutouts"
  cutout_label: "Multi-opposition CFHT/MegaCam (568) precovery blinkers across 2004–2016 vs blank Legacy DR10 sky, full 8-exposure 2013 13BF05 discovery grid, and 3-panel reclassification, outlier, and cold-start LOOO diagnostic figure"
  cutouts:
    - src: findings/assets/cfht-2025-nm669-20p87yr-148au-extreme-tno-precovery/2025_nm669_2004_2013_2016_cfht_blinkers.webp
      label: "Representative high-SNR CFHT/MegaCam (568) detections from all four archival programs (2004 04BL06, 2013-07 13BC01, 2013-08 13BF05, 2016-10 16BH42) plus marginal 2008 corroboration, paired with blank Legacy Survey DR10 static sky (24″ × 24″, N-up E-left)"
    - src: findings/assets/cfht-2025-nm669-20p87yr-148au-extreme-tno-precovery/2025_nm669_2013_13bf05_8exp_discovery_grid.webp
      label: "Full 8-exposure 2013 CFHT 13BF05 (PI J. Richard) discovery grid showing all four primaries, all four −2.8 min twins, and four off-epoch Legacy Survey DR10 static references (22″ × 22″, N-up E-left)"
    - src: findings/assets/cfht-2025-nm669-20p87yr-148au-extreme-tno-precovery/2025_nm669_orbit_outlier_and_looo.webp
      label: "Reclassification jump in (a, q) from 48.43 AU to 148.58 AU, 20.87-year O−C residuals exposing the 2.832″ (8.4σ) 2025-07-11 Lz outlier, and 4/4 cold-start LOOO blind holdouts (0.070″–0.382″ median)"
summary_rows:
  - label: "Extreme TNO Reclassification"
    value: "a = 48.43 AU → 148.584 ± 0.017 AU (1 → 4 opp)"
    dim: "20.87 yr (2004–2025) · e = 0.75794 · q = 35.966 AU · Q = 261.20 AU · i = 3.1574° · P = 1,810.0 yr"
  - label: "Corrupted 2025 Outlier"
    value: "2025-07-11 Lz: O−C = 2.832″ (8.4σ)"
    dim: "+2.774″ RA, +0.571″ Dec · shifted 2013 MPC ephemeris by 4.44° · clean 28-obs RMS_1D = 0.0787″"
  - label: "Cold-Start LOOO Proof"
    value: "4/4 PASS · 0.070″–0.382″ med blind sky"
    dim: "9-yr blind CFHT→Rubin fwd: 0.258″ med (0.486″ max) · 9-yr blind back to 2004: 0.382″ med"
  - label: "Photometry & Size"
    value: "H_r = 6.500 · H_i = 6.121 · H_V = 6.750"
    dim: "r − i = +0.38 mag · D = 132.8–296.9 km (p_V = 0.20–0.04, Bowell G = 0.15) · MPC H = 6.38"
  - label: "Live MPC Acceptance"
    value: "20 CFHT (568) obs · 4 PI blocks · HTTP 200"
    dim: "Submission ID 2026-12-22T18:42:14.999_0000CRYT (obj_type=TNO) · 4/4 blocks archcheck 0E/0W"
viewer_data:
  el:
    a: 148.58427
    e: 0.75794
    i: 3.15743
    node: 102.85298
    peri: 171.42115
    M0: 5.96622
    n: 0.00054455
    epoch: 2456567.423045
  obs_jd:
    - 2453291.731458
    - 2453291.781799
    - 2453291.850152
    - 2456477.035454
    - 2456477.036530
    - 2456477.037611
    - 2456477.038689
    - 2456477.042960
    - 2456477.044074
    - 2456477.045151
    - 2456535.894131
    - 2456535.896075
    - 2456564.733756
    - 2456564.735704
    - 2456567.721634
    - 2456567.723582
    - 2456571.754601
    - 2456571.756546
    - 2457670.746398
    - 2457670.749284
    - 2460876.758897
    - 2460878.749722
    - 2460878.771336
    - 2460904.714035
    - 2460914.872313
    - 2460914.882850
    - 2460914.888319
    - 2460915.660566
  orbits_file: findings/code/cfht-2025-nm669-20p87yr-148au-extreme-tno-precovery/orbits.csv
  orbits:
    - { label: "2025 NM669", a: 148.58427, e: 0.75794, i: 3.15743, node: 102.85298, peri: 171.42115, color: "#16a34a" }
reproduce:
  command: "python3 -I -W error findings/code/cfht-2025-nm669-20p87yr-148au-extreme-tno-precovery/verify.py"
  repo: null
  data_inputs: "Public CADC CFHT/MegaCam (mpcCode 568) archival exposures from programs 04BL06, 13BC01, 13BF05, 16BH42 (plus 08BD96 corroboration), live IAU MPC astrometry and orbits (2025 NM669 / _PN00Jw, Vera C. Rubin Observatory X05), Legacy Survey DR10, ESA Gaia DR3, JPL DE441, and IMCCE SkyBoT."
  files:
    - path: findings/code/cfht-2025-nm669-20p87yr-148au-extreme-tno-precovery/verify.py
      label: "Zero-dependency stdlib verifier checking pure LF, 3 WebPs (<= 148 KB), live-submitted 4-block ADES 2022 PSV, Keplerian identities, Bowell HG diameters, viewer parity, and CSV/JSON/MD consistency"
    - path: findings/code/cfht-2025-nm669-20p87yr-148au-extreme-tno-precovery/orbits.csv
      label: "10-body JPL DE441 barycentric orbital elements and formal uncertainties for 2025 NM669"
    - path: findings/code/cfht-2025-nm669-20p87yr-148au-extreme-tno-precovery/catalog.csv
      label: "Consolidated summary of reclassification, 20.87-yr orbit, cold-start LOOOs, Bowell HG photometry, diameters, live MPC submission ID, and discovery attribution"
    - path: findings/code/cfht-2025-nm669-20p87yr-148au-extreme-tno-precovery/pixels.csv
      label: "All 20 submitted CFHT/MegaCam (568) astrometric and photometric measurements with deg=2 Gaia DR3 WCS, 24-offset nulls, DR10 limits, SkyBoT checks, and DE441 O-C residuals"
    - path: findings/code/cfht-2025-nm669-20p87yr-148au-extreme-tno-precovery/diagnostics.json
      label: "Full DE441 orbit suite (fit epoch, 2025-05-05, transparent 29-obs all-MPC), 8.4σ outlier forensics, cold-start LOOOs, 2008 marginal corroboration, Bowell HG breakdown, and prior-claim audit"
    - path: findings/code/cfht-2025-nm669-20p87yr-148au-extreme-tno-precovery/psvs/2025_NM669_568_cfht_multiblock_by_pi.psv
      label: "Exact live-submitted 4-block per-PI ADES 2022 PSV (20 CFHT 568 rows; 4/4 blocks archcheck 0E/0W; MPC Submission ID 2026-12-22T18:42:14.999_0000CRYT)"
known_check:
  date: "2026-12-22"
  sources:
    - "IAU MPC live Distant.txt, Unusual.txt, MPCORB.DAT.gz, get-obs, get-orb, and Isolated Tracklet File (itf.txt.gz)"
    - "IMCCE SkyBoT (-loc=568 -filter=0) and JPL sb_ident.api across all archival nights"
    - "VizieR OSSOS/CFEPS (J/ApJS/236/18), DES Y6 (J/ApJS/258/41), Mahlke et al. 2018 KiDS (J/A+A/610/A21), Sergeyev et al. 2021/2022 SDSS/SkyMapper (J/A+A/652/A59, J/A+A/658/A109)"
    - "GCT-495 catalog and PSVs, arXiv:2611.38833v1, SkyDex origin/main and PRs, OpenAlex, Zenodo, and community.lsst.org"
  result: "2025 NM669 (_PN00Jw) is a known 1-opp Rubin discovery (MPEC 2026-Y46) with zero prior precoveries, zero ITF matches, and zero hits in OSSOS, DES Y6, GCT-495, SkyDex, or literature."
credit:
  observed_by: "Discovery by Vera C. Rubin Observatory / LSST (X05, Program 2, tracklet RL025gJ; MPEC 2026-Y46); archival CFHT/MegaCam (568) CADC imaging from programs 04BL06 (CFHTLS Very Wide, PI J. J. Kavelaars), 13BC01 (PI W. Fraser), 13BF05 (PI J. Richard), and 16BH42 (PI K. Meech), plus 08BD96 (PI L. Albert)"
  measured_by: "Proper-motion-propagated Gaia DR3 deg=2 local WCS astrometry and Riello et al. (2021) aperture photometry on public CADC CFHT/MegaCam exposures by Nikhil Vinay Sharma"
  found_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent Researcher)"
data:
  survey: "CFHT/MegaCam (568, CADC), Vera C. Rubin Observatory / LSST (X05), IAU MPC, Legacy Survey DR10, ESA Gaia DR3, JPL DE441, and IMCCE SkyBoT"
  release: "Public CADC CFHT archive (2004–2016), live MPC catalogs through 2026-12-22 UTC, Gaia DR3, and Legacy Survey DR10"
---

## Summary

We report twenty archival CFHT/MegaCam (`568`) precovery detections across four CADC programs (`2004`, `2013`, `2016`) that lock the **4-opposition, `20.87-year`** orbit of Vera C. Rubin Observatory (`X05`) discovery **`2025 NM669`** (`_PN00Jw`). This upgrades it from a nominal `48.43 AU` classical Kuiper belt object into a low-inclination **Extreme Trans-Neptunian Object** (`a = 148.584 ± 0.017 AU`, `e = 0.75794 ± 0.00003`, `q = 35.9660 ± 0.0004 AU`, `Q = 261.20 AU`, `i = 3.1574°`, `P = 1,810.0 yr`). Its 1-opposition, 48-day (`U = 9`) MPC orbit was shifted **`4.44°`** in 2013 by a **`2.832″` (`8.4σ`) outlier** in its first observation (`2025-07-11T06:50:20Z`, `Lz = 22.25`). Combining the `20` CFHT detections with the `8` clean Rubin observations yields a 10-body JPL DE441 `RMS_1D = 0.0787″` (`0.041″` on CFHT alone across `11.99 yr`), validated by `4/4` cold-start LOOO blind predictions (`0.070″–0.382″` median) and accepted live by MPC (`Submission ID 2026-12-22T18:42:14.999_0000CRYT`).

## Archival Data and Methods

Public CFHT/MegaCam (`568`) CADC exposures were recovered across four independent programs: **`2004-10-13`** (`04BL06`, PI J. J. Kavelaars, `3 × 180 s i.MP9701`), **`2013-07-03`** (`13BC01`, PI W. Fraser, `7 × 45 s r.MP9601`), **`2013-08-31..10-06`** (`13BF05`, PI J. Richard, `8 × 120 s r.MP9601`, four `-2.8 min` pairs), and **`2016-10-09`** (`16BH42`, PI K. Meech, `2 × 200 s r.MP9602`). Every frame was calibrated against proper-motion-propagated ESA Gaia DR3 stars (`N = 38–93`) using a `deg = 2` local polynomial WCS (`LOO = 0.0063″–0.0141″`) and Riello et al. (2021) aperture-matched AB photometry. For `16BH42` (non-sidereally tracked on comet `C/2015 A1`), all `72–79` Gaia DR3 stars on `ccd27` were centroided with a rotated 2D elliptical Gaussian (`LOO = 0.0066″–0.0068″`).

A fifth archival epoch on **`2008-11-03`** (`08BD96`, PI L. Albert, `1 × 200 s i.MP9702`, `1039030`, `SNR = 6.09`, `i = 22.37`, `1.49″` seeing) shows a marginal point source `0.321″` from the blind 4-opposition orbit on blank Legacy DR10 sky; as a single-exposure night, it is reported solely as corroboration and excluded from the submitted ADES PSV.

## Orbit Reclassification and Photometry

Cold-start (`init_state = None`) 10-body JPL DE441 fits show how the `2025-07-11 Lz` outlier (`+2.774″` RA, `+0.571″` Dec; `~1.1 mag` brighter than neighboring `Li` epochs) drove MPC's 1-opposition solution to `a = 48.43 AU, e = 0.103` (`RMS = 0.76″`). Excluding that outlier collapses the 28-observation 4-opposition fit to `RMS_1D = 0.0787″` (`max = 0.306″`; all `20/20` CFHT rows `<= 0.107″`). Retaining all `29` observations transparently (`RMS_1D = 0.356″`) still locks `a = 148.51 AU`.

| Solution (DE441) | Arc / Obs | Bary. `a` (AU) | `e` | `q` / `Q` (AU) | `i` | `RMS_1D` / `max` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| MPC 1-opp (`U=9`) | `48 d` / `9` | `48.43` | `0.103` | `43.46` / `53.41` | `3.506°` | `0.76″` / — |
| **4-opp clean (fit)** | **`20.87 yr` / `28`** | **`148.584 ± 0.017`** | **`0.75794`** | **`35.966` / `261.20`** | **`3.1574°`** | **`0.0787″` / `0.306″`** |
| 4-opp all-MPC | `20.87 yr` / `29` | `148.511 ± 0.077` | `0.75783` | `35.965` / `261.06` | `3.1575°` | `0.3562″` / `2.477″` |

Exact Bowell et al. (1989) IAU HG (`G = 0.15`) photometry across `21` CFHT `r` + Rubin `Lr` epochs yields **`H_r = 6.500`** (`σ = 0.203 mag`; `0.000 mag` CFHT–Rubin median offset), while `6` `i`-band epochs yield **`H_i = 6.121`** (`r − i = +0.38 mag`). Adopting `V − r = +0.25` gives **`H_V = 6.750`** (official MPC `H = 6.38`), or **`D = 132.8–296.9 km`** (`p_V = 0.20–0.04`).

## Validation and Prior-Claim Audit

- **Cold-start LOOOs (`4/4` pass, `init_state = None`):** Hold `2004` (`9-yr` blind back-prediction): **`0.382″`** med (`0.391″` max). Hold `2013` (`15` obs): **`0.337″`** med (`0.711″` max). Hold `2016` (`2` obs): **`0.070″`** med (`0.077″` max). Hold `2025` (`9-yr` blind CFHT-only forward prediction, `RMS_1D = 0.041″`): **`0.258″`** med (`0.486″` max) across all eight clean Rubin detections.
- **Nulls, DR10, and SkyBoT:** All `20` submitted CFHT epochs show point sources (`SNR = 6.22–12.85`) on blank Legacy Survey DR10 sky (`3σ > 24.65–25.66`), pass `24`-offset local null tests (`0/478` clean blank-sky offsets `> 5σ`, `max <= 4.01σ`; the `2` raw offsets on `2016-10-09` hit the static DR10 star north-east of the target), and return `0` IMCCE SkyBoT (`-loc=568 -filter=0`) TNO matches.
- **Live prior-claim audit (`2026-12-22`):** Checks across live MPC catalogs, `itf.txt.gz`, OSSOS/CFEPS, DES Y6, KiDS/SDSS/SkyMapper, `GCT-495`, `arXiv:2611.38833v1`, SkyDex, OpenAlex, and Zenodo confirm zero prior precoveries of `2025 NM669`.

## Attribution and MPC Submission

Prior discovery credit belongs exclusively to **Vera C. Rubin Observatory / LSST (`X05`, Program `2`, tracklet `RL025gJ`; MPEC 2026-Y46)**. Archival imaging originates from **CFHT/MegaCam (`568`)** CADC programs `04BL06` (PI J. J. Kavelaars), `13BC01` (PI W. Fraser), `13BF05` (PI J. Richard), `16BH42` (PI K. Meech), and `08BD96` (PI L. Albert). The 4-block per-PI ADES 2022 PSV (`20` rows; `4/4` blocks passing `archcheck --strict-public` `0E/0W`) was accepted live by MPC on `2026-12-22 UTC` (`obj_type = TNO`, `HTTP 200`, Submission ID **`2026-12-22T18:42:14.999_0000CRYT`**) and is bundled verbatim alongside `verify.py`.
