---
id: two-new-archival-cfht-megacam-tnos-wbl360-shift-and-stack
name: "CFHT J114915-034402 (WBL360A) and CFHT J114908-033239 (WBL360B): Two Uncatalogued Archival CFHT/MegaCam (568) Trans-Neptunian Objects in WBL 360"
batch_count: 2
short_description: "Two uncatalogued archival CFHT/MegaCam (568) TNOs found via shift-and-stack in WBL 360 (10AB05), 4 nights each"
claim: "Two previously uncatalogued archival Trans-Neptunian Objects discovered blindly via a 16-exposure digital shift-and-stack search (REV = 0, SHUF = 0 across 4.05e11 trials on 8 CCDs; 22-exposure empirical i_50 = 25.72) in public CFHT/MegaCam (mpcCode 568) CADC imaging of galaxy cluster WBL 360 (program 10AB05, PI Basilio Santiago), recalibrated to Gaia DR3 (deg=2/local WCS, 4–15 mas RMS) and Pan-STARRS DR2 photometry. CFHT J114915-034402 (WBL360A) is tracked across 4 nights (2010-03-18 to 2010-04-06, 18.98 d), 19 x 600 s i.MP9702 exposures, and 2 CCDs (ccd23 -> ccd26, 1,300″ west), with i_AB = 24.02 ± 0.06 (H_i = 7.75, Bowell IAU H_V = 8.45 [8.30–8.60], D = 57–145 km for p_V = 0.20–0.04), a 7-epoch 10-body JPL DE441 orbit at r_hel = 42.49 AU, Delta = 41.50 AU, a = 40.59 AU, e = 0.363, q = 25.87 AU, i = 5.11°, RMS_sky = 0.0376″ (RMS_1D = 0.0266″), cold-start LONO N1+N2+N3 -> +16 d N4 = 1.67″ (1.00σ), confirmed 10.81-min intra-night WNW motion on Night 4 (<0.08″ residual), and rejection of MBAs (>2,690σ), r <= 29 AU (>600σ), and extreme e = 0.88 aphelion Centaurs (a <= 25 AU) at 5.38σ (Delta-chi2 = 28.99). CFHT J114908-033239 (WBL360B) is tracked across 4 nights (2010-03-14 to 2010-03-21, 6.85 d), 19 x 600 s exposures (g.MP9401 + i.MP9702), and 3 CCDs (ccd22 -> ccd23 -> ccd15), including a blind Night-0 g-band recovery (0.206″ miss, SNR_ap = 10.45σ, g_AB = 25.14 ± 0.10) yielding direct KBO color g - i = +1.18 ± 0.14 (i_AB = 23.96 ± 0.09, H_i = 8.78, H_V = 9.43 [9.33–9.63], D = 35–91 km), 6-epoch DE441 RMS_sky = 0.0357″ (RMS_1D = 0.0252″), r_hel ~ 30.2–33.6 AU, i ~ 5.7°–8.2°, LONO N1+N2 -> N3 (ccd15) = 0.067″ (0.36σ), and MBA / r <= 29 AU rejection >270σ (while an extreme eccentric aphelion Centaur a <= 25 AU at r ~ 34–37 AU remains 1.0–2.1σ on the 6.85-d arc). Both objects have zero prior claims across live MPC/ITF/WAMO/SkyBoT/JPL/GCT-509/SkyDex checks and are archived openly here with archcheck 0E/0W ADES 2022 PSVs (not submitted live to MPC)."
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
  ra_deg: 177.3157180
  dec_deg: -3.7342000
  epoch_mjd: 55273.337481
identifiers:
  - "CFHT J114915-034402"
  - "WBL360A"
  - "CFHT J114908-033239"
  - "WBL360B"
images:
  crosshair: false
  fov_arcsec: 7.7
  scale_label: "7.7″ × 7.7″ North-up East-left native 0.187″/px CFHT/MegaCam (568) cutouts"
  cutout_label: "4-night CFHT/MegaCam cutouts, per-exposure lightcurves, and DE441 residuals for WBL360A and WBL360B, plus Gaia DR3 WCS calibration, completeness curves, and hypothesis rejection summary"
  cutouts:
    - src: findings/assets/two-new-archival-cfht-megacam-tnos-wbl360-shift-and-stack/cfht_wbl360a_4night_cutouts.webp
      label: "CFHT J114915-034402 (WBL360A): 4-night cutouts across ccd23 -> ccd26 (incl. 10.81-min N4a->N4b WNW motion and blank 9-exp static ref), 19-exposure i_AB lightcurve, and 7-epoch DE441 O-C residuals"
    - src: findings/assets/two-new-archival-cfht-megacam-tnos-wbl360-shift-and-stack/cfht_wbl360b_4night_cutouts.webp
      label: "CFHT J114908-033239 (WBL360B): 4-night cutouts across ccd22 (blind Night-0 g-band) -> ccd23 -> ccd15 plus static refs, 17-exposure i_AB lightcurve, and 6-epoch DE441 O-C residuals"
    - src: findings/assets/two-new-archival-cfht-megacam-tnos-wbl360-shift-and-stack/wbl360_wcs_completeness_and_orbits.webp
      label: "Per-CCD Gaia DR3 deg=2 WCS recalibration vs 2011 headers, empirical 40-700 AU shift-and-stack completeness curves (REV=0, SHUF=0), and dynamical/linkage hypothesis rejections"
summary_rows:
  - label: "CFHT J114915-034402 (WBL360A)"
    value: "4n (18.98 d) · r = 42.49 AU · a = 40.59 AU · i = 5.11°"
    dim: "19×600 s i (ccd23→ccd26) · i_AB = 24.02 ± 0.06 · H_V = 8.45 (57–145 km) · RMS_1D = 0.0266″ · Centaur rej = 5.38σ"
  - label: "CFHT J114908-033239 (WBL360B)"
    value: "4n (6.85 d) · r ≈ 30.2–33.6 AU · g − i = +1.18 ± 0.14"
    dim: "19×600 s g+i (ccd22→ccd23→ccd15) · i_AB = 23.96 ± 0.09 · H_V = 9.43 (35–91 km) · RMS_1D = 0.0252″ · MBA/r≤29 rej > 270σ"
  - label: "Cold-Start LONO & Motion"
    value: "WBL360A +16 d N4: 1.67″ (1.00σ) · WBL360B N3: 0.067″ (0.36σ)"
    dim: "WBL360A N4 10.81-min WNW motion <0.08″ resid · WBL360B blind N0 g-band hit 0.206″ (10.45σ, RefSNR = −0.85σ)"
  - label: "Blind Search & Prior Claims"
    value: "4.05×10¹¹ trials · REV = 0 · SHUF = 0 · 0 prior claims"
    dim: "Empirical 22-exp i_50 = 25.72 · 128 1-opp/2-opp MPC TNO joint DE441 tests (2026 EC127 rej 7.7σ) · 8.94M ITF + GCT-509 clear"
  - label: "Archival ADES 2022 Bundle"
    value: "2 CFHT (568) PSVs · 13 rows · archcheck 0E/0W"
    dim: "Gaia DR3 deg=2/local WCS + PS1 DR2 photometry · SkyDex open archival release (not submitted live to MPC)"
viewer_data:
  el:
    a: 40.592
    e: 0.3626
    i: 5.109
    node: 238.108
    peri: 58.803
    M0: 283.178
    n: 0.00381360
    epoch: 2455273.838247
  obs_jd:
    - 2455273.837481
    - 2455273.885214
    - 2455275.019334
    - 2455275.045716
    - 2455276.815416
    - 2455292.807683
    - 2455292.815192
  orbits_file: findings/code/two-new-archival-cfht-megacam-tnos-wbl360-shift-and-stack/orbits.csv
  orbits:
    - { label: "CFHT J114915-034402 (WBL360A)", a: 40.592, e: 0.3626, i: 5.109, node: 238.108, peri: 58.803, color: "#2563eb" }
    - { label: "CFHT J114908-033239 (WBL360B, rep. KBO)", a: 42.000, e: 0.3379, i: 7.014, node: 215.511, peri: 29.899, color: "#ea580c" }
reproduce:
  command: "python3 -I -W error findings/code/two-new-archival-cfht-megacam-tnos-wbl360-shift-and-stack/verify.py"
  repo: null
  data_inputs: "Public CADC CFHT/MegaCam (mpcCode 568) archival exposures from program 10AB05 (field WBL 360, PI Basilio Santiago, March–April 2010), ESA Gaia DR3, Pan-STARRS1 DR2, Legacy Survey DR10, JPL DE441, IMCCE SkyBoT, JPL sb_ident, and live IAU MPC catalogs (Distant.txt, Unusual.txt, MPCORB.DAT.gz, get-obs, itf.txt.gz, WAMO)."
  files:
    - path: findings/code/two-new-archival-cfht-megacam-tnos-wbl360-shift-and-stack/verify.py
      label: "Zero-dependency stdlib verifier checking pure LF, 3 WebPs (<= 148 KB), both archcheck 0E/0W ADES 2022 PSVs, Keplerian identities, Bowell HG diameters, viewer parity, and CSV/JSON/MD consistency"
    - path: findings/code/two-new-archival-cfht-megacam-tnos-wbl360-shift-and-stack/orbits.csv
      label: "10-body JPL DE441 barycentric orbital elements for WBL360A (7-epoch fit) and representative bound KBO orbit for short-arc WBL360B"
    - path: findings/code/two-new-archival-cfht-megacam-tnos-wbl360-shift-and-stack/catalog.csv
      label: "Consolidated summary of arcs, CCD bridges, PS1 DR2 photometry, DE441 orbits, LONO blind misses, hypothesis rejections, and Bowell IAU HG diameters"
    - path: findings/code/two-new-archival-cfht-megacam-tnos-wbl360-shift-and-stack/pixels.csv
      label: "All 13 Gaia DR3-calibrated CFHT/MegaCam (568) astrometric and photometric rows across WBL360A (7) and WBL360B (6) with DE441 O-C residuals"
    - path: findings/code/two-new-archival-cfht-megacam-tnos-wbl360-shift-and-stack/diagnostics.json
      label: "Complete verification ledger: shift-and-stack completeness, per-CCD Gaia DR3 WCS calibration, per-exposure lightcurve stats, cold-start LONOs, Night-4 motion, Night-0 g-band recovery, Night-5 mosaic exit, and live anti-scoop clearance"
    - path: findings/code/two-new-archival-cfht-megacam-tnos-wbl360-shift-and-stack/psvs/WBL360A_568_ades2022.psv
      label: "Clean ADES 2022 PSV for CFHT J114915-034402 (WBL360A; 7 CFHT 568 rows, 4 nights, 18.98 d; archcheck --strict-public 0E/0W; SkyDex-only)"
    - path: findings/code/two-new-archival-cfht-megacam-tnos-wbl360-shift-and-stack/psvs/WBL360B_568_ades2022.psv
      label: "Clean ADES 2022 PSV for CFHT J114908-033239 (WBL360B; 6 CFHT 568 rows, 4 nights, 6.85 d, g+i; archcheck --strict-public 0E/0W; SkyDex-only)"
known_check:
  date: "2026-12-22"
  sources:
    - "IMCCE SkyBoT (-loc=568 -filter=0, r = 10'-15'), live MPC MPChecker (oc=568, V <= 26.5), and JPL sb_ident.api (20' x 20')"
    - "Live IAU MPC Distant.txt (10,376), Unusual.txt (43,543), streamed MPCORB.DAT.gz (1,598,843), plus 128 live single-designation get-obs joint DE441 N-body linkage fits on 2010–2026 1-opp/2-opp TNOs"
    - "Streamed 8,940,523-line MPC Isolated Tracklet File (itf.txt.gz) and live MPC WAMO API"
    - "Live GCT-509 catalog (509 rows + 45 PSV files), SkyDex origin/main and PRs, and CFHT 10AB05 / TNO survey literature"
  result: "Zero prior claims for either object across all live ephemeris services, MPC catalogs, 128 joint 1-opp/2-opp DE441 tests (closest near-misses 2026 EC127 rejected at 7.7 sigma and 2026 EP129 rejected at 47 sigma), MPC ITF/WAMO, GCT-509, SkyDex, and literature."
credit:
  observed_by: "Archival CFHT/MegaCam (mpcCode 568) CADC imaging from program 10AB05 (field WBL 360, PI Basilio Santiago, UFRGS/LIneA)"
  measured_by: "Blind digital shift-and-stack discovery, per-CCD proper-motion-propagated Gaia DR3 deg=2/local WCS astrometry, Pan-STARRS DR2 aperture photometry, and 10-body DE441 orbit determination by Nikhil Vinay Sharma"
  found_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent Researcher)"
data:
  survey: "CFHT/MegaCam (568, CADC program 10AB05), ESA Gaia DR3, Pan-STARRS1 DR2, Legacy Survey DR10, JPL DE441, IAU MPC, and IMCCE SkyBoT"
  release: "Public CADC CFHT archive (March–April 2010), live MPC catalogs through 2026-12-22 UTC, Gaia DR3, PS1 DR2, and Legacy Survey DR10"
---

## Summary

We report two uncatalogued archival Trans-Neptunian Objects discovered blindly in public `CFHT/MegaCam` (`568`) imaging of `WBL 360` (program `10AB05`, PI Basilio Santiago; March–April 2010). **`CFHT J114915-034402` (`WBL360A`)** spans **4 nights (`18.98 d`)**, `19 × 600 s` `i.MP9702` frames, and `2` CCDs (`ccd23→ccd26`, `1,300″` west; `i_AB = 24.02 ± 0.06`, `H_V = 8.45`, `D = 57–145 km`), locking a 7-epoch DE441 orbit (`r_hel = 42.49 AU`, `a = 40.59 AU`, `e = 0.363`, `q = 25.87 AU`, `i = 5.11°`, `RMS_1D = 0.0266″`) that excludes extreme aphelion Centaurs (`a <= 25 AU`) at `5.38σ`. **`CFHT J114908-033239` (`WBL360B`)** spans **4 nights (`6.85 d`)**, `19 × 600 s` `g+i` frames, and `3` CCDs (`ccd22→ccd23→ccd15`), with a blind Night-0 `g`-band recovery (`0.206″` miss, `10.45σ`, `g − i = +1.18 ± 0.14`, `i_AB = 23.96 ± 0.09`, `H_V = 9.43`, `D = 35–91 km`, `r_hel ≈ 30.2–33.6 AU`, `RMS_1D = 0.0252″`). Both `archcheck --strict-public` `0E/0W` ADES 2022 PSVs are archived openly here (not submitted live to MPC).

## Archival Data and Methods

We searched `8` MegaCam CCDs (`0.204 deg²` raw, `0.177 deg²` unmasked) of `WBL 360` (`10AB05`, `22 × 600 s` `i.MP9702`, `0.5″–0.7″` seeing, `β = -4.26°`, elongation `175.5°`) using blind digital shift-and-stack (`16`-exposure `35–190 AU` grid: `4.05 × 10¹¹` trials, `REV = 0`, `SHUF = 0`; `22`-exposure `190–1,000 AU` grid: `1.66 × 10¹¹` trials, empirical `i_50 = 25.72`). Re-calibrating `0.187″/px` `r = 5 px` (`0.94″`) apertures against Pan-STARRS DR2 (`i_CFHT = i_PS1 − 0.04(r − i)`) and per-exposure `PhotGwyn` zeropoints yields `i_AB ≈ 24.0`, bright enough for individual measurement in `15–16/16` native `600 s` frames and blind recovery on unseen nights and adjacent CCDs.

Cross-matching `14–20` Gaia DR3 stars/CCD (`ruwe <= 1.4`, epoch `2010.22`) revealed `+94` to `+171 mas` bias and up to `226 mas` RMS (`ccd26`) in archival `2011 AstroGwyn` `.head` headers (`−187, −231 mas` at `WBL360A`'s Night-4 position). All published positions therefore use fresh Gaia DR3 `deg = 2` (or local-offset) WCS (`4–15 mas` RMS), with 10-body DE441 orbits (`Sun + 8 planets + Pluto`, 1PN GR, station `568` parallax) and Bowell et al. (1989) IAU `HG` (`G = 0.15`) sizes.

## Results

Both discoveries are high-SNR point sources on blank static sky across all four nights (`pixels.csv`).

| Designation (`trkSub`) | Arc / Exp / CCDs | Mag (`AB`) | `r_hel` / `Δ` (AU) | `a` / `e` / `q` / `i` | `RMS_sky` / `RMS_1D` | Cold-Start LONO | `H_V` (`D` km) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`CFHT J114915-034402`** (`WBL360A`) | `4n`, `18.98 d`, `19×600 s`, `ccd23→26` | `i = 24.02 ± 0.06` | `42.49` / `41.50` | `40.59` / `0.363` / `25.87` / `5.11°` | `0.0376″` / `0.0266″` | `+16 d N4`: `1.67″` (`1.00σ`) | `8.45` (`57–145`) |
| **`CFHT J114908-033239`** (`WBL360B`) | `4n`, `6.85 d`, `19×600 s`, `ccd22→23→15` | `i = 23.96 ± 0.09`, `g = 25.14 ± 0.10` | `30.2–33.6` / `29.3–32.6` | `(a,e)` open; `i = 5.7°–8.2°` | `0.0357″` / `0.0252″` | `N1+N2→N3`: `0.067″` (`0.36σ`) | `9.43` (`35–91`) |

- **`WBL360A`:** `16/16` `N1+N2` frames positive (`SNR_ap16 = 29.90`, `L2O_min = 25.94σ`, `drop_top3 = 24.22σ`, `N1` vs `N2` `-0.19σ`); individually detected on `N3` (`1173847`, `10.77σ`, `FWHM = 0.56″`) and both `N4` frames (`1182949`, `8.06σ`; `1182950`, `12.06σ`), whose `10.81-min` WNW shift `(-0.471″, +0.302″)` matches DE441 `(-0.495″, +0.228″)` (`< 0.08″` residual). On Night 5 (`MJD 55295.27`), the orbit lies `20.5″–40.0″` (`> 100σ`) west of `ccd26`.
- **`WBL360B`:** `16/16` `N1+N2` frames positive (`4.8–13.4σ` each, `SNR_ap16 = 32.89`, `L2O_min = 28.02σ`, `drop_top3 = 28.34σ`, median `pk_frac = 0.062`, zero cosmic rays); flux scatter traces cloud extinction (`1173575`) plus `~0.4 mag` rotational modulation. Blind backward recovery (`-3.90 d`) in unseen `g.MP9401` frames (`1172742+1172743`, `ccd22`) hits `0.206″` from prediction (`10.45σ`, `RefSNR = -0.85σ`), measuring `g − i = +1.18 ± 0.14` (`H_i = 8.78`, `H_V = 9.43` [`9.33–9.63`]).

## Validation and Prior-Claim Audit

- **Dynamical bounds & caveat:** `WBL360A` rejects MBAs (`a <= 5 AU`) `> 2,690σ`, `r <= 29 AU` `> 600σ`, and extreme `e = 0.88` aphelion Centaurs (`a <= 25 AU`) at **`5.38σ` (`Δχ² = 28.99`)**. `WBL360B` rejects MBAs and `r <= 29 AU` `> 270σ`, **but its `6.85 d` arc leaves `(a, e)` open and cannot yet exclude an extreme aphelion Centaur (`a <= 25 AU` near `r ≈ 34–37 AU`, `1.0–2.1σ`) at `> 3σ`**.
- **Static sky & archives:** Deep `9`-exposure other-night `Sci − Ref` stacks, Legacy DR10, Gaia DR3, and PS1 DR2 confirm blank sky everywhere (`WBL360B` `N3` cleanly subtracts a `i = 19.9` galaxy `4.4″` SW). CADC CAOM2 and ESO ObsCore (`2007–2013`) return `0` deep second-opposition frames (`24` shallow `90–120 s` ESO ATLAS exposures reach `~22.0–22.5`).
- **Live anti-scoop (`2026-12-22`):** Zero matches across SkyBoT (`568`, `r = 10′–15′`), MPChecker, JPL `sb_ident`, MPC `Distant.txt` (`10,376`), `Unusual.txt` (`43,543`), `MPCORB.DAT.gz` (`1,598,843`), `128` `get-obs` joint DE441 fits on `1-opp/2-opp` TNOs (**`2026 EC127`** rejected `7.7σ`, `Δχ² = +59.24` from `0.66″` Dec drift and `0.68″` quadratic RA bow; **`2026 EP129`** rejected `47σ`), `8.94M`-line ITF + WAMO, `GCT-509` (`509` orbits + `45` PSVs), SkyDex, and `10AB05` literature.

## Discussion and Attribution

Archival imaging originates from **CFHT/MegaCam (`568`)** CADC program **`10AB05`** (PI **Basilio Santiago**, UFRGS/LIneA; field `WBL 360`), calibrated to **Gaia DR3** and **Pan-STARRS1 DR2**. Because both are single-opposition archival tracks without deep `2007–2013` second-opposition coverage, neither was submitted live to MPC; both Gaia DR3 ADES 2022 `568` PSVs (`WBL360A`, 7 rows; `WBL360B`, 6 rows; `archcheck --strict-public` `0E/0W`) are bundled openly alongside `verify.py` for future multi-opposition linkage.
