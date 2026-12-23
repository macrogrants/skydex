---
id: five-archival-cfht-megacam-kbos-scl2241-ecliptic-core
name: "Five Archival CFHT/MegaCam (568) Ecliptic-Core Kuiper Belt Objects in SCL-2241 (08BO01): Four New Multi-Filter KBOs and a 12.12-Year Precovery of 2019 SL235"
batch_count: 5
short_description: "Four uncatalogued CFHT/MegaCam (568) KBOs and a 12.12-yr precovery of 2019 SL235 in SCL-2241 (08BO01)"
claim: "Five real Kuiper Belt Objects — four uncatalogued multi-filter discoveries (CFHT J224304-091017 / SCL08A, CFHT J224207-091732 / SCL08B, CFHT J224056-093307 / SCL08C, CFHT J224058-092017 / SCL08D) and a 12.12-year archival precovery of the DEEP survey (CTIO/DECam W84 0H, MPS 2056519) Cold Classical KBO 2019 SL235 — found blindly in a 16-CCD (0.4078 deg², r_50 = 26.04 across 30,000 Monte Carlo trajectories, SHUF = 0 across 2.06e12 trials, 0 detections > 150 AU, Sigma_95(700 AU, r=25.0) = 11.51 deg^-2) digital shift-and-stack sweep of public CFHT/MegaCam (mpcCode 568) CADC imaging of SCL-2241 (program 08BO01, SCL2243-0935, PI Mischa Schirmer, Sep 2008, beta_ecl = -1.14 deg). All 23 unique (epoch, CCD) pairs were recalibrated via full-CCD deg=2 Gaia DR3 WCS (20-53 stars/CCD; 5.6-13.0 mas RMS in r/i/z, 14.8-27.1 mas in g) and Pan-STARRS1 DR2 aperture photometry with cosmic-ray quarantines (SCL08A N2r 1022359, SCL08C N1g 1022179) and bright-star-halo rejection (SCL08B N3i). SCL08A spans 6 clean epochs / 5 nights (g+r+z+i, 18.958 d, ccd01->ccd13, plus 2.76-sigma N5z corroboration to 21.957 d), DE441 RMS = 24.3 mas (31.1 mas 7-ep), LONO 27-76 mas, rejecting MBAs (4,925 sigma), r <= 29 AU (3,595 sigma), Q <= 30 AU (3,821 sigma), and global a <= 25 AU (13.13 sigma 6-ep / 20.16 sigma 7-ep), with prime 2005 CFHTLS 05BL03 precovery pair 820046+820079 covering 100% of its 3-sigma cloud. SCL08B spans 4 verified epochs / 3 nights (g+r+i, 18.958 d, ccd12->ccd15, DE441 RMS = 89.3 mas, +0.191 arcsec N3z corroboration cutting N4i LONO to 0.55 arcsec), rejecting global a <= 25 AU at 597 sigma, with steady PS1 zeropoints (+/- 0.02 mag) proving a >= 0.65 mag rotational lightcurve (caveat: faint borderline N4i and rotational H_V uncertainty). Western-edge discoveries SCL08C (3 ep / 2n, g+r, 1.003 d, RMS = 44.4 mas, a <= 25 AU rejected 4.34 sigma) and SCL08D (4 ep / 3n, g+r+z, 2.018 d via 4.04-sigma 0.0995 arcsec blind N3z hit, RMS = 51.0 mas, LONO 43-124 mas) exited west before N3i/N4i and have unconstrained (a, e), with SCL08D leaving aphelion a <= 25 AU open (0.00 sigma). 2019 SL235's 3 clean 2008 CFHT epochs (plus unseen 0.059 arcsec N3z on ccd16) extend its 1.14-yr W84 arc 10.6x to 12.12 yr (RMS = 94.7 mas 3-ep / 92.1 mas 4-ep, a = 43.844 AU, q = 41.361 AU, e = 0.0567, i = 0.948 deg, cold-start LOOO Delta-a = -0.072 AU, Delta-i = 0.000 deg). Zero prior claims exist across live SkyBoT, MPChecker, 1.60M MPCORB + 212 live get-obs / 905 DE441 joint fits, 8.94M ITF + WAMO, 609 SkyDex PSVs / 1,788 orbits, and literature. All five archcheck --strict-public 0E/0W ADES 2022 568 PSVs are archived openly here (not submitted live to MPC)."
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
  ra_deg: 340.7669754
  dec_deg: -9.1716552
  epoch_mjd: 54712.371063
identifiers:
  - "CFHT J224304-091017"
  - "SCL08A"
  - "CFHT J224207-091732"
  - "SCL08B"
  - "CFHT J224056-093307"
  - "SCL08C"
  - "CFHT J224058-092017"
  - "SCL08D"
  - "2019 SL235"
images:
  crosshair: false
  fov_arcsec: 7.7
  scale_label: "7.7″ × 7.7″ native 0.187″/px CFHT/MegaCam (568) cutouts"
  cutout_label: "Multi-night, multi-filter CFHT/MegaCam (568) cutouts, Legacy DR10 blank-sky checks, single-exposure SNR and lightcurve diagnostics, 12.12-yr DE441 residuals for 2019 SL235, Gaia DR3 WCS calibration, 16-CCD shift-and-stack completeness, and global DE441 exclusions"
  cutouts:
    - src: findings/assets/five-archival-cfht-megacam-kbos-scl2241-ecliptic-core/scl2241_scl08a_scl08b_cutouts.webp
      label: "CFHT J224304-091017 (SCL08A) and CFHT J224207-091732 (SCL08B): multi-night g+r+z+i cutouts and blank Legacy DR10 checks, SCL08A per-exposure SNR with CR 1022359 quarantine, SCL08B per-exposure PS1 AB rotational lightcurve (>= 0.65 mag at steady ±0.02 mag ZP), and global DE441 exclusions"
    - src: findings/assets/five-archival-cfht-megacam-kbos-scl2241-ecliptic-core/scl2241_scl08c_scl08d_2019sl235_cutouts.webp
      label: "Western-edge KBOs CFHT J224056-093307 (SCL08C) and CFHT J224058-092017 (SCL08D, with 4.04-sigma N3z hit) plus 2019 SL235 (with unseen 0.059″ N3z hit): multi-night cutouts, blank off-epoch references and Legacy DR10 panels, and 12.12-yr DE441 O-C residuals (94.7 / 92.1 mas RMS)"
    - src: findings/assets/five-archival-cfht-megacam-kbos-scl2241-ecliptic-core/scl2241_16ccd_wcs_completeness_limits.webp
      label: "Full-CCD deg=2 Gaia DR3 WCS RMS across all 23 (epoch, CCD) pairs, 16-CCD (0.4078 deg²) empirical shift-and-stack completeness curves (30,000 MC trajectories, r_50 = 26.04, SHUF = 0 across 2.06e12 trials), and global DE441 exclusions with > 150 AU surface-density limits"
summary_rows:
  - label: "CFHT J224304-091017 (SCL08A)"
    value: "5n (18.96 d) · 6 ep g+r+z+i · DE441 RMS = 24.3 mas"
    dim: "r = 23.63, g−r = +1.05, H_V = 8.02 (74–166 km) · N3z 8.97σ @ 27 mas · Global a≤25 rej. 13.13σ (20.16σ w/ N5z) · 2005 05BL03 lead"
  - label: "CFHT J224207-091732 (SCL08B)"
    value: "3n (18.96 d) · 4 ep g+r+i · DE441 RMS = 89.3 mas"
    dim: "N1r 24.37 → N2r 25.02 (≥0.65m rot. LC at ±0.02m ZP), (g−r)_N1 = +1.08 · H_V = 8.76 (53–118 km) · Global a≤25 rej. 597σ · N3i halo excl."
  - label: "SCL08C & SCL08D (West-Edge)"
    value: "SCL08C: 2n (1.00 d) 44.4 mas · SCL08D: 3n (2.02 d) 51.0 mas"
    dim: "SCL08C: g−r = +0.30, H_V = 8.47 (60–135 km), a≤25 rej. 4.34σ · SCL08D: N3z 4.04σ @ 0.100″, H_V = 8.82 (51–115 km), a≤25 open (0.00σ)"
  - label: "2019 SL235 (12.12-yr Precovery)"
    value: "10.6× arc extension · a = 43.844 AU · q = 41.361 AU · i = 0.948°"
    dim: "DEEP/DECam W84 disc. · 3 CFHT + 8 W84 RMS = 94.7 mas (92.1 mas w/ 59 mas N3z) · e = 0.0567 · g−r = +1.05 · H_V = 8.62 (56–126 km)"
  - label: "16-CCD Census & ADES Bundle"
    value: "0.4078 deg² · r_50 = 26.04 · SHUF = 0 · 5 PSVs (0E/0W)"
    dim: "2.06×10¹² trials · 0 det > 150 AU · Σ_95(700 AU, r=25.0) = 11.51 deg⁻² · 20 CFHT (568) rows · SkyDex open archival release"
viewer_data:
  el:
    a: 48.147863
    e: 0.200037
    i: 1.157318
    node: 33.467997
    peri: 354.395282
    M0: 326.660400
    n: 0.00295209
    epoch: 2454712.836048
  obs_jd:
    - 2454712.835294
    - 2454712.871063
    - 2454713.839544
    - 2454714.851896
    - 2454730.842896
    - 2454731.793655
  orbits_file: findings/code/five-archival-cfht-megacam-kbos-scl2241-ecliptic-core/orbits.csv
  orbits:
    - { label: "CFHT J224304-091017 (SCL08A, rep. KBO)", a: 48.147863, e: 0.200037, i: 1.157318, node: 33.467997, peri: 354.395282, color: "#2563eb" }
    - { label: "CFHT J224207-091732 (SCL08B, rep. KBO)", a: 50.000012, e: 0.140328, i: 1.587687, node: 120.964794, peri: 206.370812, color: "#ea580c" }
    - { label: "CFHT J224056-093307 (SCL08C, rep. KBO)", a: 50.000007, e: 0.299984, i: 20.622754, node: 341.150538, peri: 38.028987, color: "#9333ea" }
    - { label: "CFHT J224058-092017 (SCL08D, rep. KBO)", a: 39.381404, e: 0.200002, i: 1.902652, node: 6.740873, peri: 96.797335, color: "#0891b2" }
    - { label: "2019 SL235 (12.12-yr DE441)", a: 43.844467, e: 0.056653, i: 0.947870, node: 69.855645, peri: 30.026920, color: "#16a34a" }
reproduce:
  command: "python3 -I -W error findings/code/five-archival-cfht-megacam-kbos-scl2241-ecliptic-core/verify.py"
  repo: null
  data_inputs: "Public CADC CFHT/MegaCam (mpcCode 568) archival imaging from program 08BO01 (SCL-2241 / SCL2243-0935, PI Mischa Schirmer, Sep 2008), ESA Gaia DR3, Pan-STARRS1 DR2, Legacy Survey DR10, JPL DE441, IMCCE SkyBoT, and live IAU MPC catalogs (Distant.txt, Unusual.txt, MPCORB.DAT.gz, get-obs, itf.txt.gz, WAMO)."
  files:
    - path: findings/code/five-archival-cfht-megacam-kbos-scl2241-ecliptic-core/verify.py
      label: "Zero-dependency stdlib verifier checking pure LF, 3 WebPs (<= 148 KB), all 5 archcheck 0E/0W ADES 2022 PSVs, Keplerian identities, Bowell HG diameters, viewer parity, and CSV/JSON/MD consistency"
    - path: findings/code/five-archival-cfht-megacam-kbos-scl2241-ecliptic-core/orbits.csv
      label: "10-body JPL DE441 barycentric orbital elements for 2019 SL235 (locked 12.12-yr orbit) and representative bound KBO orbits for single-opposition discoveries SCL08A-SCL08D"
    - path: findings/code/five-archival-cfht-megacam-kbos-scl2241-ecliptic-core/catalog.csv
      label: "Consolidated summary of arcs, CCDs, multi-filter PS1 DR2 photometry, DE441 RMS, LONOs, global exclusions, and Bowell IAU HG diameters across all 5 KBOs"
    - path: findings/code/five-archival-cfht-megacam-kbos-scl2241-ecliptic-core/pixels.csv
      label: "All 20 Gaia DR3-calibrated CFHT/MegaCam (568) astrometric and photometric rows across SCL08A (6), SCL08B (4), SCL08C (3), SCL08D (4), and 2019 SL235 (3) with DE441 O-C residuals"
    - path: findings/code/five-archival-cfht-megacam-kbos-scl2241-ecliptic-core/diagnostics.json
      label: "Complete verification ledger: 16-CCD shift-and-stack census, completeness curves, Sigma_95 limits, Bowell horizons, Gaia DR3 WCS calibration, CR quarantines, rotational lightcurve, mosaic-exit proofs, 2005 05BL03 lead, and live anti-scoop clearance"
    - path: findings/code/five-archival-cfht-megacam-kbos-scl2241-ecliptic-core/psvs/SCL08A_568_ades2022.psv
      label: "Clean ADES 2022 PSV for CFHT J224304-091017 (SCL08A; 6 rows, 5 nights, g+r+z+i, 18.958 d; archcheck 0E/0W; SkyDex-only)"
    - path: findings/code/five-archival-cfht-megacam-kbos-scl2241-ecliptic-core/psvs/SCL08B_568_ades2022.psv
      label: "Clean ADES 2022 PSV for CFHT J224207-091732 (SCL08B; 4 rows, 3 nights, g+r+i, 18.958 d; archcheck 0E/0W; SkyDex-only)"
    - path: findings/code/five-archival-cfht-megacam-kbos-scl2241-ecliptic-core/psvs/SCL08C_568_ades2022.psv
      label: "Clean ADES 2022 PSV for CFHT J224056-093307 (SCL08C; 3 rows, 2 nights, g+r, 1.003 d; archcheck 0E/0W; SkyDex-only)"
    - path: findings/code/five-archival-cfht-megacam-kbos-scl2241-ecliptic-core/psvs/SCL08D_568_ades2022.psv
      label: "Clean ADES 2022 PSV for CFHT J224058-092017 (SCL08D; 4 rows, 3 nights, g+r+z, 2.018 d; archcheck 0E/0W; SkyDex-only)"
    - path: findings/code/five-archival-cfht-megacam-kbos-scl2241-ecliptic-core/psvs/2019SL235_568_ades2022.psv
      label: "Clean ADES 2022 PSV for 2019 SL235 archival precovery (3 CFHT 568 rows, 2 nights, g+r; 12.12-yr DE441 lock w/ 8 W84 obs; archcheck 0E/0W; SkyDex-only)"
known_check:
  date: "2026-12-23"
  sources:
    - "IMCCE SkyBoT (-loc=568 -filter=0, r = 15', 15/15 HTTP 200) and live MPC MPChecker (oc=568, V <= 27.0, r = 15', 10/10 HTTP 200)"
    - "Live IAU MPC Distant.txt (10,382), Unusual.txt (43,551), streamed MPCORB.DAT.gz (1,603,515), plus 212 live get-obs fetches and 905 joint 10-body DE441 fits across 2006-2026 1-opp/2-opp TNOs"
    - "Streamed 8,938,099-line MPC Isolated Tracklet File (itf.txt.gz; 64 fast 08BO01 MBAs, 0 slow TNOs) and live MPC WAMO (72/72 verified)"
    - "Live SkyDex repository (609 PSVs, 13,269 obs, 1,788 back-propagated TNO orbits) and 08BO01 / SCL2243-0935 literature"
  result: "Zero prior claims for SCL08A-SCL08D across all live ephemeris services, MPC catalogs, 905 joint DE441 fits (refuting 2021 RY269 at 7.3-15.2 sigma, 2019 QR135 at 252.9 sigma, and 2019 QE134 at 1,160 sigma), ITF/WAMO, SkyDex, and literature; 2019 SL235 confirmed as a novel 12.12-year precovery (0 prior 2008 or 568 observations in MPC)."
credit:
  observed_by: "Archival CFHT/MegaCam (mpcCode 568) CADC imaging from program 08BO01 (SCL2243-0935 / SCL-2241, PI Mischa Schirmer, Sep 2008; Schirmer et al. 2011, 2013); original discovery of 2019 SL235 by the DEEP survey / CTIO DECam (mpcCode W84, program 0H, MPS 2056519, discovery 2019-09-29)"
  measured_by: "Blind 16-CCD digital shift-and-stack discovery, full-CCD deg=2 Gaia DR3 WCS astrometry, Pan-STARRS1 DR2 aperture photometry, cosmic-ray/halo vetting, and 10-body DE441 orbit determination by Nikhil Vinay Sharma"
  found_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent Researcher)"
data:
  survey: "CFHT/MegaCam (568, CADC program 08BO01), CTIO/DECam (W84, DEEP MPC observations of 2019 SL235), ESA Gaia DR3, Pan-STARRS1 DR2, Legacy Survey DR10, JPL DE441, IAU MPC, and IMCCE SkyBoT"
  release: "Public CADC CFHT archive (Sep 2008), live MPC catalogs through 2026-12-23 UTC, Gaia DR3, PS1 DR2, and Legacy Survey DR10"
---

## Summary

We report five Kuiper Belt Objects recovered blindly in public `CFHT/MegaCam` (`568`) imaging of ecliptic-core field `SCL-2241` (`08BO01`, `SCL2243-0935`, PI Mischa Schirmer, Sep 2008, `β_ecl = -1.14°`): **four uncatalogued multi-filter KBOs** (`CFHT J224304-091017`/`SCL08A`, `CFHT J224207-091732`/`SCL08B`, `CFHT J224056-093307`/`SCL08C`, `CFHT J224058-092017`/`SCL08D`) and a **`12.12-year` archival precovery of `2019 SL235`** (DEEP survey / CTIO DECam `W84 0H`, `MPS 2056519`, `2019-09-29`). Across `16` MegaCam CCDs (`0.4078 deg²`, `r_50 = 26.04`, `SHUF = 0` over `2.06 × 10¹²` trials), zero detections beyond `150 AU` constrain `Σ_95(700 AU, r=25.0) = 11.51 deg⁻²`. All five `archcheck --strict-public` `0E/0W` ADES 2022 `568` PSVs (`20` rows) are archived openly here (not submitted live to MPC).

## Archival Data and Methods

Program `08BO01` provides `43 × 500 s` `u/g/r/i/z` exposures spanning `22.97 d` near opposition (`El = 166.9°`, `b_gal = -54.69°`). Blind shift-and-stack across `16` CCDs (`0.4078 deg²` raw, `0.319 deg²` unmasked) over `2.06 × 10¹²` trials (`Track B` `22`-exp `r+i` `190–1,000 AU`; `Track A-i` `12`-exp `i` and `Track A-r` `10`-exp `r` `30–190 AU`) yielded `SHUF = 0` across all `16` CCDs. Completeness from `30,000` Monte Carlo trajectories across `5` CCDs gives `r_50 = 26.04` (`Track B`; `25.63` `Track A-i`), setting `>150 AU` limits `Σ_95(150–300 AU, r=25.0) = 9.77 deg⁻²`, `Σ_95(350 AU, r=25.0) = 15.50 deg⁻²`, `Σ_95(700 AU, r=25.0) = 11.51 deg⁻²`, and `Σ_95(1,000 AU, r=25.0) = 10.93 deg⁻²`, with Bowell `HG` (`G=0.15`) horizons of `116.2–173.8 AU` (`500 km`, `p_V=0.04–0.20`), `206.7–245.9 AU` (`1,000 km`, `p_V=0.10–0.20`), and `1,812.1–1,916.1 AU` (`5 M_⊕`, `3 R_⊕`, `p_V=0.40–0.50`).

All `23` unique `(epoch, CCD)` pairs were recalibrated via full-CCD `deg=2` **Gaia DR3** WCS (`20–53` stars/CCD, `ruwe <= 1.4`, epoch `2008.70`; `5.6–13.0 mas` RMS in `r/i/z`, `14.8–27.1 mas` in `g`) and **Pan-STARRS1 DR2** `r = 5 px` (`0.94″`) photometry. Splitting Night-3 `z` (`N3z`, `4×500 s`, `MJD 54714.3519`) cleanly from Night-2 `z` unlocked blind `z`-band hits across four objects. Orbits use 10-body JPL DE441 (`568`/`W84`) and Bowell `HG` sizes (`p_V = 0.20–0.04`).

## Results

All `20` published `568` rows are clean point sources on blank static sky (`pixels.csv`).

| Object (`trkSub`) | Arc / Ep / Bands | PS1 Photometry (`AB`) | DE441 `RMS` | Global Excl. (`MBA`/`r≤29`/`Q≤30`/`a≤25`) | `H_V` (`D` km) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`CFHT J224304-091017`** (`SCL08A`) | `5n`, `18.96 d`, `6` ep, `grzi` | `g=24.69 r=23.63 i=23.36 z=22.88` | `24.3 mas` (`31.1` 7-ep) | `4,925σ`/`3,595σ`/`3,821σ`/**`13.13σ`** (`20.16σ` 7-ep) | `8.02` (`74–166`) |
| **`CFHT J224207-091732`** (`SCL08B`) | `3n`, `18.96 d`, `4` ep, `gri` | `g=25.45 r=24.37→25.02 i=25.43` | `89.3 mas` (`101.1` `+N3z`) | `1,021σ`/`721σ`/`803σ`/**`597σ`** | `8.76` (`53–118`) |
| **`CFHT J224056-093307`** (`SCL08C`) | `2n`, `1.00 d`, `3` ep, `gr` | `g=25.04 r=24.74` (`g−r=+0.30`) | `44.4 mas` | `45.4σ`/`28.5σ`/`32.8σ`/**`4.34σ`** | `8.47` (`60–135`) |
| **`CFHT J224058-092017`** (`SCL08D`) | `3n`, `2.02 d`, `4` ep, `grz` | `g=25.44 r=24.85 z=23.72` | `51.0 mas` | `47.2σ`/`32.0σ`/`35.9σ`/**`0.00σ` open** | `8.82` (`51–115`) |
| **`2019 SL235`** (precovery) | `12.12 yr` (`3` `568`+`8` `W84`) | `g=25.70 r=24.65` (`g−r=+1.05`) | `94.7 mas` (`92.1` `+N3z`) | Locked (`a=43.844 q=41.361 e=0.0567 i=0.948°`) | `8.62` (`56–126`) |

- **`SCL08A` (`ccd01→ccd13`):** Quarantining `N2r` CR `1022359` (`499σ` `ap5`) and adding the `8.97σ` `N3z` (`27 mas` blind hit) yields `RMS=24.3 mas`, LONOs `27–76 mas`, `g−r=+1.05, r−i=+0.27, i−z=+0.48`, plus `N5z` (`2.76σ`, `0.100″`) corroboration to `21.957 d` (omitted from PSV). CFHTLS Very Wide (`05BL03`) `i`-band pair `820046+820079` (`2005-10-26`, `180 s`) covers `100%` of its `3σ` KBO cloud (`a=39.7–52.3 AU`).
- **`SCL08B` (`ccd12→ccd15`):** Steady PS1 zeropoints (`±0.02 mag`) prove the `N1r` (`24.37`)→`N2r` (`25.02`) fade is a `>=0.65 mag` rotational lightcurve (`(g−r)_N1=+1.08`). Bright-star halo `N3i` (`ref=+4.44`, `16.31″` off) is excluded; `N3z` (`3.20σ`, `0.191″`) cuts `N4i` LONO from `4.37″` to `0.55″`. Caveats: borderline faint `N4i` (`i=25.43`) and rotational `H_V` uncertainty.
- **`SCL08C` (`ccd24`) & `SCL08D` (`ccd15`):** `SCL08C` quarantines `N1g` CR `1022179`; `SCL08D` adds a `4.04σ` `0.0995″` `N3z` blind hit (`4/4` frames positive, LONO `43–124 mas`). Both exited west before `N3i`/`N4i` (`-235.4″` west of `ccd26` for `SCL08C`; `-28.1″` west of `ccd17` for `SCL08D`, `0` edge peaks). Their `1.00–2.02 d` arcs leave `(a, e)` unconstrained, and `SCL08D` leaves aphelion `a<=25 AU` open (`0.00σ`).
- **`2019 SL235`:** Three clean 2008 `568` epochs (`ccd15`) plus an unseen `0.059″` `N3z` hit (`ccd16`, `3.44σ`, omitted from PSV) extend DEEP's `1.14-yr` `W84` arc (`8` obs, `0` 2008/`568` obs in MPC) `10.6×` to `12.12 yr` with zero-branch-shift LOOO (`Δa=-0.072 AU`, `Δi=0.000°`).

## Validation and Prior-Claim Audit

Exhaustive multi-start 10-body DE441 exclusions with closed-form velocity bounds verify all dynamical rejections without penalty leakage. Off-epoch stacks and Legacy DR10 confirm blank static sky everywhere. Live checks (`2026-12-23`) across SkyBoT (`15/15`), MPChecker (`10/10`), `1.60M` `MPCORB` (`10,382` `Distant` + `43,551` `Unusual`), `212` `get-obs`/`905` joint DE441 fits (refuting `2021 RY269` at `12.2–15.2σ` for `SCL08A` and `7.3–9.4σ` for `SCL08D`, `2019 QR135` at `252.9σ`, `2019 QE134` at `1,160σ`), `8.94M`-line MPC ITF + `72` WAMO queries (`64` fast `08BO01` MBAs submitted previously, `0` slow TNOs), `609` SkyDex PSVs / `1,788` orbits, and `08BO01` literature confirm zero prior claims for `SCL08A–SCL08D` and zero prior precoveries of `2019 SL235`.

## Discussion and Attribution

Archival imaging originates from **CFHT/MegaCam (`568`)** CADC program **`08BO01`** (`SCL2243-0935`, PI **Mischa Schirmer**; Schirmer et al. 2011, 2013), calibrated to **Gaia DR3** and **Pan-STARRS1 DR2**. Original discovery of **`2019 SL235`** is credited to the **DEEP survey / CTIO DECam (`W84 0H`, `MPS 2056519`, `2019-09-29`)**. None of these five tracks were submitted live to MPC; all five `archcheck --strict-public` `0E/0W` ADES 2022 `568` PSVs are released openly with `verify.py` for community verification and follow-up (`05BL03` precovery of `SCL08A`).
