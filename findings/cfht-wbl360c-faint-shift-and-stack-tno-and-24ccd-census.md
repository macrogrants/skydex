---
id: cfht-wbl360c-faint-shift-and-stack-tno-and-24ccd-census
name: "CFHT J115040-032554 (WBL360C): Faint Archival CFHT/MegaCam (568) Trans-Neptunian Object and 24-CCD WBL 360 Shift-and-Stack Census"
short_description: "Faint archival CFHT/MegaCam (568) TNO in WBL 360 (10AB05), 4 nights g+i, plus 24-CCD outer Solar System census"
claim: "A previously uncatalogued faint archival Trans-Neptunian Object, CFHT J115040-032554 (WBL360C), discovered blindly via a 16-exposure (N1+N2) digital shift-and-stack expansion across 16 additional CCDs of public CFHT/MegaCam (mpcCode 568) CADC imaging of WBL 360 (program 10AB05, PI Basilio Santiago; bringing the combined WBL 360 census to 24/36 CCDs, 0.6117 deg^2 raw, 43,200 real-pixel MC trajectories, empirical 22-exposure i_50 = 25.70, 3 total new TNOs, and 0 detections in 150-1,000 AU yielding Sigma_95(700 AU, i=25.0) = 6.10 deg^-2). On the 16 discovery N1+N2 frames (ccd11), 0/16 single exposures reach 5 sigma in r=5 px (0.94″) forced aperture (median 3.25 sigma, max 4.46 sigma; combined 12.31 sigma, L2O_min = 10.70 sigma, drop_top3 = 9.89 sigma, chi2_red = 0.763; 2/16 reach 5.7-5.9 sigma in an optimal forced Gaussian matched filter), defeating standard >= 5 sigma 3-per-night single-frame linkers; once located, clear-sky exposures yield unambiguous single-frame recoveries on Night 3 (1173847, 8.05 sigma ap5) and Night 0 g-band (ccd10, 1172742, 7.03 sigma ap5). Recalibrating all 4 nights (6.844 d, 20 x 600 s g+i across ccd10 -> ccd11) with full-CCD deg=2 Gaia DR3 WCS (37-62 stars/CCD, 5.4-13.6 mas RMS) removes +97/+163 mas inter-CCD 2011 AstroGwyn drift, giving a 4-night 10-body DE441 1D RMS = 9.4 mas (13.3 mas sky; 6-epoch split 1D RMS = 56.4 mas, r_hel = 35.97 AU [MC 35.3-38.4 AU], i = 8.25 deg [MC 7.4-10.5 deg]) and cold-start blind LONO misses of 0.121″ (0.66 sigma) at unseen N0 (g, ccd10) and 0.121″ (1.31 sigma) at unseen N3 (ccd11). Transparency-corrected Pan-STARRS DR2 photometry gives i_AB = 24.41 ± 0.08, g_AB = 25.17 ± 0.19, g - i = +0.76 ± 0.21, Bowell IAU H_i = 8.87, H_V = 9.36 (V = 24.90), and D = 40-89 km (p_V = 0.20-0.04). Global a <= 5 AU orbits are rejected at 773.8 sigma (classical MBAs > 69,600 sigma) and present-day r <= 29 AU at 3,608 sigma, while an extreme aphelion Centaur (a <= 25 AU at r ~ 42-43 AU, 0.78-2.37 sigma) remains open (<3 sigma) on the 6.844-d arc. Zero prior claims exist across live SkyBoT, MPChecker, JPL sb_ident, 95/95 1-opp/2-opp MPC TNO joint DE441 fits (>= 88.5 sigma rejected), 8.94M-line MPC ITF + WAMO, GCT-509, and SkyDex; archived openly here with an archcheck 0E/0W ADES 2022 PSV (not submitted live to MPC)."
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
  ra_deg: 177.6694696
  dec_deg: -3.4319100
  epoch_mjd: 55273.341240
identifiers:
  - "CFHT J115040-032554"
  - "WBL360C"
images:
  crosshair: false
  fov_arcsec: 7.7
  scale_label: "7.7″ × 7.7″ North-up East-left native 0.187″/px CFHT/MegaCam (568) cutouts"
  cutout_label: "4-night CFHT/MegaCam cutouts, 20-exposure forced SNR audit, and DE441 O-C residuals for CFHT J115040-032554 (WBL360C), plus full-CCD Gaia DR3 WCS calibration, 24-CCD WBL 360 completeness curves, and dynamical/linkage rejections"
  cutouts:
    - src: findings/assets/cfht-wbl360c-faint-shift-and-stack-tno-and-24ccd-census/cfht_wbl360c_4night_cutouts_and_lightcurve.webp
      label: "CFHT J115040-032554 (WBL360C): 4-night cutouts across ccd10 (N0 g-band) -> ccd11 (N1-N3 i-band) plus blank 9-exp static refs, 20-exposure forced r=5 px aperture vs Gaussian matched-filter SNR, and 10-body DE441 O-C residuals with blind LONO summary"
    - src: findings/assets/cfht-wbl360c-faint-shift-and-stack-tno-and-24ccd-census/wbl360_24ccd_wcs_completeness_and_limits.webp
      label: "Full-CCD deg=2 Gaia DR3 WCS calibration vs 2011 headers across ccd10->ccd11, combined 24-CCD WBL 360 shift-and-stack completeness curves (43,200 MC trajectories, i_50=25.70, Sigma_95(700 AU, i=25.0)=6.10 deg^-2), and dynamical + 95/95 1-opp MPC TNO joint DE441 rejections"
summary_rows:
  - label: "CFHT J115040-032554 (WBL360C)"
    value: "4n (6.844 d) · r = 35.97 AU (MC 35.3–38.4) · i = 8.25°"
    dim: "20×600 s g+i (ccd10→ccd11) · i_AB = 24.41 ± 0.08 · g − i = +0.76 ± 0.21 · H_V = 9.36 (40–89 km)"
  - label: "Sub-Threshold Discovery & SNR"
    value: "N1+N2: 0/16 Ap5 ≥ 5σ (med 3.25σ) · Comb 12.31σ"
    dim: "16/16 positive (2/16 MF 5.7–5.9σ) · L2O_min = 10.70σ · drop_top3 = 9.89σ · χ²_red = 0.763 · N3 single 8.05σ"
  - label: "Gaia DR3 Orbit & Blind LONOs"
    value: "4n 1D RMS = 9.4 mas · N0 LONO: 0.121″ (0.66σ)"
    dim: "Full-CCD deg=2 Gaia3 WCS (5.4–13.6 mas RMS) · N3 LONO: 0.121″ (1.31σ) · a≤5 rej 773.8σ · r≤29 rej 3,608σ"
  - label: "24-CCD WBL 360 Census"
    value: "24/36 CCDs (0.6117 deg²) · i_50 = 25.70 · 3 New TNOs"
    dim: "43,200 MC trajectories · 0 det in 150–1,000 AU → Σ_95(700 AU, i=25.0) = 6.10 deg⁻² · 23.9′–27.9′ from WBL360A/B"
  - label: "Archival ADES 2022 Bundle"
    value: "1 CFHT (568) PSV · 6 rows · archcheck 0E/0W"
    dim: "0 prior claims (SkyBoT/MPChecker/JPL/95 1-opp DE441/8.94M ITF/GCT-509/SkyDex) · SkyDex-only release"
viewer_data:
  el:
    a: 42.000
    e: 0.10566
    i: 10.107
    node: 336.274
    peri: 234.791
    M0: 334.354
    n: 0.00362343
    epoch: 2455269.971990
  obs_jd:
    - 2455269.971224
    - 2455273.841239
    - 2455273.892448
    - 2455275.023107
    - 2455275.049479
    - 2455276.815416
  orbits_file: findings/code/cfht-wbl360c-faint-shift-and-stack-tno-and-24ccd-census/orbits.csv
  orbits:
    - { label: "CFHT J115040-032554 (WBL360C, rep. bound KBO)", a: 42.000, e: 0.10566, i: 10.107, node: 336.274, peri: 234.791, color: "#2563eb" }
reproduce:
  command: "python3 -I -W error findings/code/cfht-wbl360c-faint-shift-and-stack-tno-and-24ccd-census/verify.py"
  repo: null
  data_inputs: "Public CADC CFHT/MegaCam (mpcCode 568) archival exposures from program 10AB05 (field WBL 360, PI Basilio Santiago, March–April 2010), ESA Gaia DR3, Pan-STARRS1 DR2, Legacy Survey DR10, JPL DE441, IMCCE SkyBoT, JPL sb_ident, and live IAU MPC catalogs (Distant.txt, Unusual.txt, MPCORB.DAT.gz, get-obs, itf.txt.gz, WAMO)."
  files:
    - path: findings/code/cfht-wbl360c-faint-shift-and-stack-tno-and-24ccd-census/verify.py
      label: "Zero-dependency stdlib verifier checking pure LF, 2 WebPs (<= 148 KB), archcheck 0E/0W ADES 2022 PSV, Keplerian identities, Bowell HG diameters, 24-CCD Sigma_95 limit, and CSV/JSON/MD consistency"
    - path: findings/code/cfht-wbl360c-faint-shift-and-stack-tno-and-24ccd-census/orbits.csv
      label: "Representative bound KBO 10-body DE441 barycentric orbit (a=42.0 AU, RMS_1D=0.0544″) transparently labeled for the 6.844-d arc of CFHT J115040-032554 (WBL360C)"
    - path: findings/code/cfht-wbl360c-faint-shift-and-stack-tno-and-24ccd-census/catalog.csv
      label: "Consolidated discovery summary of arc, photometry, DE441 orbits, blind LONO misses, dynamical rejections, and Bowell IAU HG diameters"
    - path: findings/code/cfht-wbl360c-faint-shift-and-stack-tno-and-24ccd-census/pixels.csv
      label: "All 6 full-CCD deg=2 Gaia DR3-calibrated CFHT/MegaCam (568) astrometric and PS1 DR2 photometric epochs with DE441 O-C residuals"
    - path: findings/code/cfht-wbl360c-faint-shift-and-stack-tno-and-24ccd-census/diagnostics.json
      label: "Complete verification ledger: 20-exposure sub-threshold SNR audit, full-CCD Gaia DR3 WCS table, PS1 photometry, DE441 orbits, LONOs, Night-4 chip gap & Night-5 noise limit, 24-CCD completeness/Sigma_95 limits, and live anti-scoop clearance"
    - path: findings/code/cfht-wbl360c-faint-shift-and-stack-tno-and-24ccd-census/psvs/WBL360C_568_ades2022.psv
      label: "Clean ADES 2022 PSV for CFHT J115040-032554 (WBL360C; 6 CFHT 568 rows, 4 nights, 6.844 d, g+i; archcheck --strict-public 0E/0W; SkyDex-only)"
known_check:
  date: "2026-12-23"
  sources:
    - "IMCCE SkyBoT (-loc=568 -filter=0, r = 10'-15'), live MPC MPChecker (oc=568, V <= 26.5), and JPL sb_ident.api (20'x20'-30'x30') across all 5 epochs (N0-N4_pred)"
    - "Live IAU MPC Distant.txt (10,376), Unusual.txt (43,543), streamed MPCORB.DAT.gz (1,598,843), plus 95/95 live single-designation get-obs joint DE441 N-body linkage fits on 1-opp/2-opp TNOs"
    - "Live-streamed 8,938,048-line MPC Isolated Tracklet File (itf.txt.gz) and live MPC WAMO API"
    - "Live GCT-509 catalog (509 rows + 45 PSVs + 25 corridor joint DE441 fits) and SkyDex origin/main + open PRs"
  result: "Zero prior claims across all 5 epochs on SkyBoT, MPChecker, and JPL sb_ident, live MPC catalogs, 95/95 joint 1-opp/2-opp DE441 tests (closest suspect 2026 ET128 rejected at 88.5 sigma, RMS = 2.77 arcsec), 8.94M-line ITF + WAMO, GCT-509, and SkyDex (strictly distinct from WBL360A/WBL360B by 23.9-27.9 arcmin)."
credit:
  observed_by: "Archival CFHT/MegaCam (mpcCode 568) CADC imaging from program 10AB05 (field WBL 360, PI Basilio Santiago, UFRGS/LIneA)"
  measured_by: "Blind digital shift-and-stack discovery, full-CCD proper-motion-propagated Gaia DR3 deg=2 WCS astrometry, transparency-corrected Pan-STARRS DR2 aperture photometry, and 10-body DE441 orbit determination by Nikhil Vinay Sharma"
  found_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent Researcher)"
data:
  survey: "CFHT/MegaCam (568, CADC program 10AB05), ESA Gaia DR3, Pan-STARRS1 DR2, Legacy Survey DR10, JPL DE441, IAU MPC, and IMCCE SkyBoT"
  release: "Public CADC CFHT archive (March–April 2010), live MPC catalogs through 2026-12-23 UTC, Gaia DR3, PS1 DR2, and Legacy Survey DR10"
---

## Summary

We report **`CFHT J115040-032554` (`WBL360C`)**, an uncatalogued faint archival Trans-Neptunian Object discovered blindly via a 16-exposure (`N1+N2`) digital shift-and-stack sweep across `16` additional MegaCam CCDs of public `CFHT/MegaCam` (`568`) CADC imaging of `WBL 360` (program `10AB05`, PI Basilio Santiago; March–April 2010). Tracked across **4 nights (`6.844 d`)**, `20 × 600 s` `g + i` exposures, and `2` CCDs (`ccd10 → ccd11`), `WBL360C` has transparency-corrected Pan-STARRS DR2 photometry **`i_AB = 24.41 ± 0.08`**, **`g_AB = 25.17 ± 0.19`**, **`g − i = +0.76 ± 0.21`** (`H_i = 8.87`, Bowell IAU `H_V = 9.36`, `V = 24.90`, `D = 40–89 km` for `p_V = 0.20–0.04`), and a full-CCD `deg = 2` Gaia DR3 10-body DE441 orbit (`4n` `1D RMS = 9.4 mas`; `6`-ep `r_hel = 35.97 AU` [MC `35.3–38.4 AU`], `i = 8.25°` [MC `7.4°–10.5°`]). Combined with our prior 8-CCD search (`two-new-archival-cfht-megacam-tnos-wbl360-shift-and-stack`), `WBL 360` now spans **`24/36` CCDs (`0.6117 deg²`, `i_50 = 25.70`, `3` new TNOs total, `Σ_95(700 AU, i = 25.0) = 6.10 deg⁻²`)**. This is a **SkyDex-only** archival release (`archcheck --strict-public` `0E/0W` ADES 2022 `568` PSV bundled openly; not submitted live to MPC).

## Archival Data and Methods

We extended our blind `WBL 360` (`10AB05`, `22 × 600 s` `i.MP9702`, `0.5″–0.7″` seeing, `β = −4.26°`, elongation `175.5°`) shift-and-stack search across `16` untouched CCDs (`0.4078 deg²`), bringing the combined non-overlapping census to **`24/36` CCDs (`0.6117 deg²` raw, `0.5248 deg²` unmasked; `1.21 × 10¹²` Track A `35–190 AU` and `4.99 × 10¹¹` Track B `190–1,000 AU` trials)**. Injection-recovery across `43,200` real-pixel MC trajectories gives empirical `i_50 = 25.54` (`16`-exp, `40–80 AU`) and **`i_50 = 25.70`** (`22`-exp, `700–1,000 AU`).

Re-solving full-CCD `deg = 2` Gaia DR3 WCS (`37–62` `ruwe <= 1.4` stars/CCD, epoch `2010.22`) eliminates `+97/+163 mas` `2011 AstroGwyn` inter-CCD drift across `ccd10 → ccd11`, achieving **`5.4–13.6 mas` 1D RMS (`8.4–16.1 mas` sky)**. Photometry applies per-exposure `PhotGwyn` transparency scaling anchored to Pan-STARRS DR2 `r = 5 px` (`0.94″`) stars; orbits use pure-stdlib 10-body JPL DE441 (`Sun + 8 planets + Pluto`, 1PN GR, station `568` parallax) and Bowell et al. (1989) IAU `HG` (`G = 0.15`) sizes.

## Results

`CFHT J115040-032554` (`WBL360C`) is positive in all `20` exposures (`N0–N3`) on blank static sky (`pixels.csv`).

| Metric | Value (`CFHT J115040-032554` / `WBL360C`) | Notes |
| :--- | :--- | :--- |
| **Arc / CCDs / Bands** | `4n` (`6.844 d`), `20×600 s`, `ccd10→ccd11`, `g+i` | `2010-03-14.471` to `2010-03-21.315 UTC` |
| **N1+N2 Discovery SNR** | `0/16` Ap5 `≥ 5σ` (`med 3.25σ`, `max 4.46σ`); **Comb `12.31σ`** | `16/16` pos; `2/16` MF `5.7–5.9σ`; `L2O_min = 10.70σ`, `drop_top3 = 9.89σ`, `χ²_red = 0.763` |
| **Photometry & Size** | `i_AB = 24.41 ± 0.08`, `g_AB = 25.17 ± 0.19`, `g − i = +0.76 ± 0.21` | `H_i = 8.87`, `H_V = 9.36` (`V = 24.90`), `D = 40–89 km` (`p_V = 0.20–0.04`) |
| **10-Body DE441 Orbit** | `4n` **`1D RMS = 9.4 mas`** (`13.3 mas` sky); `6`-ep `56.4 mas` | `r_hel = 35.97 AU` (`MC 35.3–38.4`), `i = 8.25°` (`MC 7.4°–10.5°`); rep. KBO `a = 42 AU` |
| **Cold-Start LONOs** | `N1+N2+N3 → N0` (`g`, `ccd10`): **`0.121″` (`0.66σ`)** | `N0+N1+N2 → N3` (`i`, `ccd11`): **`0.121″` (`1.31σ`)** |

- **Single-frame threshold nuance:** Across the `16` discovery `N1+N2` exposures, **`0/16` reach `5σ` in `r = 5 px` forced aperture** (`med = 3.25σ`, `max = 4.46σ`, `Even/Odd = 8.93σ / 8.47σ`, `max pk_frac = 0.146`), defeating standard `>= 5σ` 3-per-night single-frame linkers. Honestly, `2/16` `N1+N2` frames reach `5.74–5.93σ` in an optimal forced Gaussian matched filter, and clear-sky exposures yield direct single-frame detections on Night 3 (`1173847`, **`8.05σ` ap5 / `7.16σ` MF**, `FWHM = 0.70″`) and Night 0 `g`-band (`1172742`, **`7.03σ` ap5 / `8.82σ` MF**).
- **Night-4/5 & 24-CCD outer limits:** On Night 4, `120/120` MC clones land inside the MegaCam inter-row chip gap (`20.9″–25.4″` south of `ccd14`, `>38σ`). On Night 5 (`1183378–1183380`), `120/120` clones fall on `ccd06`, where `2×` sky noise (`58.4 ADU`) and `1.06″` seeing prevent recovery (`<4σ`, max 3-frame median `3.93σ`). Zero detections in `150–1,000 AU` across `24/36` CCDs (`0.6117 deg²`, `η = 0.803` at `700 AU, i = 25.0`) yield **`Σ_95(700 AU, i = 25.0) = 6.10 deg⁻²`**.

## Validation and Prior-Claim Audit

- **Dynamical bounds & caveat:** Global `a <= 5 AU` orbits are rejected at **`773.8σ`** (`classical MBAs > 69,600σ`) and present-day `r <= 29 AU` at **`3,608σ`**. **Caveat:** on a `6.844 d` arc, `(a, e)` is unconstrained and an extreme eccentric aphelion Centaur (`a <= 25 AU` at `r ≈ 42–43 AU`, `0.78–2.37σ`) remains open (`< 3σ`); `orbits.csv` and the 3D viewer display a transparently labeled representative bound KBO orbit (`a = 42.00 AU`, `e = 0.106`, `q = 37.56 AU`, `i = 10.11°`, `RMS_1D = 0.0544″`).
- **Static sky & live anti-scoop (`2026-12-23`):** Deep other-night static references confirm blank sky (`N0 = −0.16σ`, `N1 = −0.71σ`, `N2 = +0.21σ`, `N3 = −1.01σ`; Legacy DR10, PS1 DR2, Gaia DR3 clear). Zero prior claims exist across `5/5` SkyBoT, `5/5` MPChecker, `5/5` JPL `sb_ident`, live MPC `Distant.txt` (`10,376`), `Unusual.txt` (`43,543`), `MPCORB.DAT.gz` (`1,598,843`), **`95/95` live 1-opp/2-opp MPC TNO joint DE441 tests (`>= 88.5σ` killed; closest `2026 ET128` `RMS = 2.77″`)**, `8.94M`-line MPC ITF + WAMO, `GCT-509`, and SkyDex (`27.89′` from `WBL360A`, `23.91′` from `WBL360B`).

## Discussion and Attribution

Archival exposures originate from **CFHT/MegaCam (`568`)** CADC program **`10AB05`** (PI **Basilio Santiago**, UFRGS/LIneA; field `WBL 360`), calibrated to **Gaia DR3** and **Pan-STARRS1 DR2**. Because this is a single-opposition `6.844 d` track without second-opposition coverage, it was **not submitted live to MPC**; its `archcheck --strict-public` `0E/0W` ADES 2022 `568` PSV (`WBL360C`, `6` rows) is archived openly here alongside `verify.py` for future multi-opposition linkage.
