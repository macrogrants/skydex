---
id: three-rubin-etno-highi-kbo-decam-recoveries
name: "2025 LJ2, 2026 EH143, and 2026 EV140"
short_description: "Archival DECam recoveries extend three Rubin distant TNOs to 3–4 oppositions over 4.3–7.2 years"
subtitle: "Two Extreme TNOs (a = 186.5, 222.2 AU) & One High-i Outer Classical KBO (q = 44.23 AU, i = 30.96°) · Gaia DR3 PM-Tied W84"
claim: "Eleven Gaia DR3 proper-motion-anchored archival NOIRLab DECam (W84) detections from 2019–2024 extend three single-opposition public Vera C. Rubin Observatory (X05) trans-Neptunian objects — extreme TNOs 2025 LJ2 (K25L02J; 3 opp, 4.333 yr, a = 186.4759 ± 0.1613 AU, q = 36.4033 ± 0.0024 AU) and 2026 EH143 (K26EE3H; 3 opp, 7.233 yr, a = 222.1959 ± 0.1396 AU, q = 34.0919 ± 0.0014 AU), and high-inclination outer classical KBO 2026 EV140 (K26EE0V; 4 opp, 5.336 yr, a = 45.2012 ± 0.0030 AU, q = 44.2272 ± 0.0098 AU, i = 30.9624 ± 0.0003 deg) — to multi-opposition cold-start 8-planet N-body orbits with W84 RMS_1D = 0.020\"–0.049\", 0.12σ–0.51σ cold-start LOOO blind consistency across all 10 holdouts, and 0/200 equalized shifted-orbit null false positives per target."
claim_type: precovery
status: candidate
kind: trans-neptunian-object
moving: true
batch_count: 3
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
discovered_date: "2026-12-16"
viewer: solar-orbit
coords:
  ra_deg: 220.4154833
  dec_deg: -3.5649889
  epoch_mjd: 61219.158039
identifiers:
  - "2025 LJ2"
  - "K25L02J"
  - "2026 EH143"
  - "K26EE3H"
  - "2026 EV140"
  - "K26EE0V"
images:
  cutout: findings/assets/three-rubin-etno-highi-kbo-decam-recoveries/three-rubin-etno-highi-kbo-decam-recoveries.webp
  cutout_label: "North-Up, East-Left (21\" × 21\") DECam W84 / Legacy DR10 / Diff blinkers for 2025 LJ2, 2026 EH143, and 2026 EV140"
  crosshair: false
  fov_arcsec: 21.0
  scale_label: '21" × 21" N-up E-left DECam W84 science, blank DR10 reference, and scaled difference stamps'
  figure: findings/assets/three-rubin-etno-highi-kbo-decam-recoveries/three-rubin-etno-highi-kbo-orbits-looo.webp
  figure_caption: "Gaia DR3 PM-propagated WCS remediation collapse on 2026 EV140 (3.3× W84 RMS & 4.0–5.7× LOOO reduction), all 89 Gaia-anchored 8-planet N-body O−C residuals (11 W84 + 78 X05), and the rapid 1.00 mag rotational lightcurve of 2026 EV140 in public Rubin X05."
summary_rows:
  - label: 2025 LJ2 (ETNO)
    value: "a 186.4759 ± 0.1613 AU · q 36.4033 ± 0.0024 AU · e 0.80478"
    dim: "3 opp (2021–2025, 4.333 yr, 45 obs) · i 22.2555° · W84 RMS 0.0493\" · LOOO 0.125\"–0.289\" · 0/200 null"
  - label: 2026 EH143 (ETNO)
    value: "a 222.1959 ± 0.1396 AU · q 34.0919 ± 0.0014 AU · e 0.84657"
    dim: "3 opp (2019–2026, 7.233 yr, 19 obs) · i 18.5943° · W84 RMS 0.0220\" · LOOO 0.540\"–1.130\" · 0/200 null"
  - label: 2026 EV140 (High-i KBO)
    value: "a 45.2012 ± 0.0030 AU · q 44.2272 ± 0.0098 AU · i 30.9624°"
    dim: "4 opp (2021–2026, 5.336 yr, 25 obs) · e 0.02155 · W84 RMS 0.0200\" · 3-pt→2026 LOOO 2.54\" (0.24σ) · 0/200 null"
  - label: Gaia WCS tie
    value: "PM-propagated Gaia DR3 (J2016.0 → epoch) on all 11 W84 CCDs"
    dim: "40–177 Gaia stars/CCD · 2026 EV140 2024i (+0.2160\", +0.1213\") collapses W84 RMS 0.0667\" → 0.0200\""
  - label: photometry & rotation
    value: "H_V(X05) 6.82 / 6.95 / 6.51 (H_MPC 6.64 / 6.74 / 6.30) · D ≈ 121–365 km (p_V = 0.20–0.04)"
    dim: "2026 EV140 shows ΔH_V = 1.00 mag ptp in X05 (+0.65 mag / 39.4 min Jun 8; −0.44 mag / 73.6 min Jun 27/28)"
viewer_data:
  export_pill: "3 Rubin TNO DECam Recoveries · 2025 LJ2 (186 AU), 2026 EH143 (222 AU), 2026 EV140 (4 opp, q=44.2 AU)"
  orbits:
    - label: "2025 LJ2 (ETNO, 3 opp)"
      a: 186.47589
      e: 0.80478
      i: 22.2555
      node: 148.8461
      peri: 195.7243
      color: "#0284c7"
    - label: "2026 EH143 (ETNO, 3 opp)"
      a: 222.19592
      e: 0.84657
      i: 18.5943
      node: 183.6829
      peri: 77.8891
      color: "#d97706"
    - label: "2026 EV140 (High-i KBO, 4 opp)"
      a: 45.20121
      e: 0.02155
      i: 30.9624
      node: 228.5872
      peri: 162.6052
      color: "#059669"
  el:
    a: 222.19592
    e: 0.84657
    i: 18.5943
    node: 183.6829
    peri: 77.8891
    M0: 358.0433
    n: 0.00029758
    epoch: 2461000.5
  obs_jd:
    - 2458577.684641
    - 2458578.669697
    - 2459297.805072
    - 2459301.772979
    - 2461100.865806
    - 2461129.780522
    - 2461129.807807
    - 2461138.910429
    - 2461138.910861
    - 2461174.675288
    - 2461177.635781
    - 2461180.610338
    - 2461182.631024
    - 2461185.650559
    - 2461191.577913
    - 2461196.578033
    - 2461203.583728
    - 2461219.629026
    - 2461219.658039
reproduce:
  command: "python3 -I findings/code/three-rubin-etno-highi-kbo-decam-recoveries/verify.py"
  repo: null
  data_inputs: "Public MPC X05 observations for 2025 LJ2 (41 obs, 2025), 2026 EH143 (15 obs, 2026), and 2026 EV140 (22 obs, 2026); 11 public NOIRLab Astro Data Archive DECam InstCal single-CCD FITS (W84; expnums 845862, 846158, 968263, 976700, 978325, 1000261, 1017548, 1072023, 1234832, 1234854, 1283847; exact MD5s in tno_decam_astrometry_gaia.csv); ESA Gaia DR3 reference stars propagated from J2016.0 to each exposure midpoint; Legacy Survey DR10 & Pan-STARRS1 static-sky cutouts."
  files:
    - path: findings/code/three-rubin-etno-highi-kbo-decam-recoveries/verify.py
      label: "Pure-stdlib offline verifier (python3 -I): independently recomputes arc spans, RMS_1D/RMS_2D/chi2, Gaia DR3 WCS transformations, Keplerian/Tisserand invariants, diameters, 2026 EV140 X05 lightcurve swings, 0/200 binomial bounds, LOOO ratios, and markdown parity"
    - path: findings/code/three-rubin-etno-highi-kbo-decam-recoveries/tno_recoveries_summary.csv
      label: "Gaia-remediated barycentric & heliocentric elements (MJD 61000.0 TDB), fixed-0.15\" & empirical uncertainties, branch-shift norms, photometry, and 0/200 null controls for all 3 TNOs"
    - path: findings/code/three-rubin-etno-highi-kbo-decam-recoveries/tno_decam_astrometry_gaia.csv
      label: "All 11 Gaia DR3 PM-anchored DECam W84 precovery measurements with expnum, CCD, PROPID, observer, MD5, WCS offsets, O-C residuals, PSF gates, and DR10 blankness metrics"
    - path: findings/code/three-rubin-etno-highi-kbo-decam-recoveries/tno_looo_verification.csv
      label: "All 10 true cold-start (init_state=None) Leave-One-Opposition-Out holdouts including 2026 EV140 3-pt archival-only blind prediction of 22 Rubin X05 2026 obs"
    - path: findings/code/three-rubin-etno-highi-kbo-decam-recoveries/tno_all89_obs_residuals.csv
      label: "All 89 chronologically sorted observations (78 public MPC X05 + 11 Gaia-anchored DECam W84) with exact UTC MJDs, magnitudes, heliocentric/topocentric distances, and N-body residuals"
credit:
  observed_by: "CTIO Blanco 4 m / DECam (NOIRLab archival W84 programs 2014B-0404 [Zenteno, Fuentes], 2019A-0305 [R. Munoz, J. Esteves], 2019A-0332 [S. Sheppard], 2021A-0124 [K. Vivas], 2021A-0148 [A. Palmese, K. Vivas, M. Graham], and 2021A-0149 [A. Zenteno]) and Vera C. Rubin Observatory (MPC X05)"
  measured_by: "Original 2025–2026 discovery astrometry by Vera C. Rubin Observatory (MPC X05); 2019–2024 archival DECam (W84) Gaia DR3 PM-anchored precovery measurements and multi-opposition 8-planet N-body orbit determinations by Nikhil Vinay Sharma (Independent Researcher, ORCID 0009-0007-9457-0096, https://x.com/nnnnvs)"
  found_by: "Nikhil Vinay Sharma (@nnnvs)"
data:
  survey: "NOIRLab DECam Public Archive (W84) + Minor Planet Center Public Rubin Observatory Observations (X05) + ESA Gaia DR3 + Legacy Survey DR10 + Pan-STARRS1"
  release: "Public NOIRLab DECam InstCal single-CCD FITS (CP V4.1–V5.5.2), ESA Gaia DR3, Legacy Survey DR10, Pan-STARRS1 DR1/DR2, and live MPC get-obs / Distant.txt as of 2026-12-16"
  usage_rules: "100% public archival data (NOIRLab DECam, ESA Gaia DR3, Legacy Survey DR10, PS1, MPC X05)."
known_check:
  date: "2026-12-16"
  sources:
    - "Live MPC get-obs & fresh Distant.txt (2026-12-16): confirmed 2025 LJ2 (41 X05 obs, 2025 only), 2026 EH143 (15 X05 obs, 2026 only), and 2026 EV140 (22 X05 obs, 2026 only) are strictly 1-opposition objects with zero 2019–2024 archival observations"
    - "IMCCE SkyBoT 30\" conesearch & JPL Horizons ephemeris checks across all 11 archival epochs: 0 interlopers within 10\" (closest known mover is numbered outer MBA (800149) 2014 DR32 at 13.86\" / 208σ via JPL Horizons POS_3sigma = 0.200\" from 2025 LJ2 on 2021-05-23)"
    - "Full macrogrants/skydex main & PR scan, Cerati et al. (arXiv:2611.38833), rubin.community/latest, Belzedar94/rubin-fink-146-tno-recoveries, arXiv, and Zenodo: 0 prior archival recovery claims for 2025 LJ2, 2026 EH143, or 2026 EV140"
  result: "All three targets are strictly single-opposition Rubin (X05) objects in MPC with zero prior 2019–2024 archival recoveries across MPC, SkyBoT, arXiv, Zenodo, Cerati et al., Belzedar94, rubin.community, or Skydex as of 2026-12-16."
reported_to: "not yet"
---

## Evidence

**Three Gaia DR3-anchored multi-opposition archival DECam (`W84`) recoveries of single-opposition public Vera C. Rubin Observatory (`X05`) distant TNOs.** Starting from a screened pool of 153 unclaimed 1–2 opposition distant objects in the live Minor Planet Center `Distant.txt` catalog (`2026-12-16`, excluding 1,272 previously claimed designations across Skydex, Cerati et al. `arXiv:2611.38833`, `rubin.community`, and `Belzedar94/rubin-fink-146-tno-recoveries`), we recover **11 pristine archival NOIRLab CTIO 4 m / DECam (`W84`) detections** across **2019–2024** for two extreme trans-Neptunian objects (**`2025 LJ2`**, **`2026 EH143`**) and one high-inclination outer classical Kuiper Belt object (**`2026 EV140`**). Every single archival detection is tied directly to **proper-motion-propagated ESA Gaia DR3 (`J2016.0` → exact UTC mid-exposure)** using `40–177` unsaturated field stars per CCD (`ra_gaia = ra_wcs − ΔRA / (3600 cos δ)`, `dec_gaia = dec_wcs − ΔDec / 3600`), refit from a **true cold start (`init_state = None`)** with an 8-planet Solar-System-Barycentric `DOP853` N-body integrator (exact light-time iteration and MPC topocentric site vectors), and vetted against PSF, static-sky, orbital branch-shift, cold-start LOOO, and expanded `200`-trial shifted-orbit null controls.

![Gaia DR3 WCS remediation, N-body residuals, and 2026 EV140 rotational lightcurve](findings/assets/three-rubin-etno-highi-kbo-decam-recoveries/three-rubin-etno-highi-kbo-orbits-looo.webp)

### 1. Gaia DR3 Proper-Motion-Propagated WCS Tie (Critical Remediation on `2026 EV140`)

DECam Community Pipeline (`CP V4.1–V5.5.2`) headers carry `22–248 mas` per-CCD zero-point offsets relative to epoch-propagated Gaia DR3, largest on `2026 EV140`'s `2024-03-28 i` (`expnum 1283847`, CCD `N17`, `n = 80` Gaia DR3 stars) where `(ΔRA cos δ, ΔDec) = (+0.2160″, +0.1213″)` (`0.2477″` total). Applying the exact Gaia DR3 proper-motion-propagated WCS tie across all 11 primary `W84` exposures produces a dramatic empirical improvement on `2026 EV140` while preserving `22–49 mas` archival residuals across all three objects:
- **`2026 EV140` `W84_RMS_1D` collapses `3.3×` from `0.0667″` → `0.0200″`** (and all three archival cold-start LOOO errors shrink `4.0–5.7×`: hold `2021` `0.727″ → 0.127″`, hold `2022` `0.261″ → 0.050″`, hold `2024` `0.206″ → 0.051″`).
- **`2025 LJ2` `W84_RMS_1D` = `0.0493″`** (vs `0.0497″` raw; total 45-obs `RMS_1D = 0.1044″`, `X05_RMS_1D = 0.1083″`, `red_χ²(0.15″) = 0.5191`).
- **`2026 EH143` `W84_RMS_1D` = `0.0220″`** (vs `0.0213″` raw; total 19-obs `RMS_1D = 0.0598″`, `X05_RMS_1D = 0.0664″`, `red_χ²(0.15″) = 0.1890`).

### 2. True Cold-Start Leave-One-Opposition-Out (LOOO) & 3-Point Archival-Only Prediction

Every single opposition of all three objects — **all 10 holdouts**, including holding out the entire 2025/2026 Rubin discovery opposition and refitting strictly from a cold start (`init_state = None`) on the remaining data — lands within **`0.12σ–0.51σ`** of the formal fixed-`0.15″` N-body clone-propagated `1σ` ephemeris uncertainty (`n = 80` clones per holdout):
- **Highlight (`2026 EV140` 3-point archival-only blind prediction):** Fitting **ONLY the 3 Gaia-anchored DECam `W84` detections (`2021-02-25 i`, `2022-01-14 z`, `2024-03-28 i`; ZERO 2026 data, `6` scalar coords for `6` orbital elements)** from a cold start and integrating forward `2+` years blindly predicts all **22 public Rubin `X05` 2026 observations** to **`2.542″` median / `4.096″` max (`0.239σ` of the `10.626″` formal fixed-`0.15″` `1σ` ephemeris uncertainty)**!

| Object | Held-Out Year | Type | `n_train` (`dof`) | `n_held_out` | Train `RMS_1D` | Blind Med Err | Blind Max Err | Formal `1σ` (`0.15″` fix) | Ratio (`fix`) | Formal `1σ` (`emp`) | Ratio (`emp`) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `2025 LJ2` | `2021` | Archival `W84` | `43` (`80`) | `2` | `0.1065″` | **`0.289″`** | `0.330″` | `2.333″` | `0.124σ` | `1.718″` | `0.168σ` |
| `2025 LJ2` | `2023` | Archival `W84` | `43` (`80`) | `2` | `0.1060″` | **`0.125″`** | `0.174″` | `0.469″` | `0.268σ` | `0.343″` | `0.365σ` |
| `2025 LJ2` | `2025` | Seed `X05` | `4` (`2`) | `41` | `0.0417″` | **`11.143″`** | `12.059″` | `21.884″` | `0.509σ` | `12.169″` | `0.916σ` |
| `2026 EH143` | `2019` | Archival `W84` | `17` (`28`) | `2` | `0.0626″` | **`1.130″`** | `1.149″` | `3.593″` | `0.315σ` | `1.653″` | `0.684σ` |
| `2026 EH143` | `2021` | Archival `W84` | `17` (`28`) | `2` | `0.0621″` | **`0.540″`** | `0.567″` | `1.984″` | `0.272σ` | `0.906″` | `0.596σ` |
| `2026 EH143` | `2026` | Seed `X05` | `4` (`2`) | `15` | `0.0007″` | **`135.615″`** | `144.282″` | `480.018″` | `0.283σ` | `4.670″`\* | `29.04σ`\* |
| `2026 EV140` | `2021` | Archival `W84` | `24` (`42`) | `1` | `0.1242″` | **`0.127″`** | `0.127″` | `0.629″` | `0.201σ` | `0.557″` | `0.228σ` |
| `2026 EV140` | `2022` | Archival `W84` | `24` (`42`) | `1` | `0.1242″` | **`0.050″`** | `0.050″` | `0.219″` | `0.227σ` | `0.194″` | `0.256σ` |
| `2026 EV140` | `2024` | Archival `W84` | `24` (`42`) | `1` | `0.1242″` | **`0.051″`** | `0.051″` | `0.169″` | `0.302σ` | `0.150″` | `0.342σ` |
| `2026 EV140` | `2026` | Seed `X05` | `3` (`0`) | `22` | `0.0000″` | **`2.542″`** | `4.096″` | `10.626″` | `0.239σ` | — (`dof=0`)\* | — |

*\*Note on low-DOF archival-only seed holdouts (`dof = 0` for `2026 EV140` 3-point fit; `dof = 2` for `2026 EH143` 4-point fit across two short pairs): empirical `red_χ²` scaling is undefined at `dof = 0` and artificially collapses by `~100×` at `dof = 2` (`train_RMS = 0.0007″`). The fixed-`0.15″` covariance provides the physically meaningful formal ephemeris uncertainty (`0.509σ`, `0.283σ`, and `0.239σ` across all three seed-opposition holdouts).*

### 3. Expanded `0/200` Equalized Shifted-Orbit Null Controls & Object-Specific Forensics

- **Expanded `200`-trial shifted-orbit null controls (strictly inside DR10 static footprint & unmasked CCDs):**
  - `2025 LJ2`: **`0/200`** multi-frame false positives at equalized threshold `SNR >= 6.50` (`1` single-frame hit) AND **`0/200`** at `SNR >= 5.0` (`2` single-frame hits); Clopper–Pearson 95% upper bound `1.49%`.
  - `2026 EH143`: **`0/200`** multi-frame false positives at equalized threshold `SNR >= 5.63` (`6` single-frame hits) AND **`0/200`** at `SNR >= 5.0` (`7` single-frame hits); 95% upper bound `1.49%`.
  - `2026 EV140`: **`0/200`** multi-frame false positives at equalized threshold `SNR >= 5.58` (`0` single-frame hits) AND **`0/200`** at `SNR >= 5.0` (`0` single-frame hits); 95% upper bound `1.49%`.
- **Orbital branch-shift kill test (explicit 6D Mahalanobis formula):** Propagating the Gaia-remediated multi-opposition state to the seed MPC epoch and computing `χ² = Δxᵀ C_seed⁻¹ Δx` yields BOTH the full 6D Mahalanobis norm `√χ²` AND the per-DOF norm `√(χ²/6)`:
  - `2025 LJ2`: fixed-`0.15″` `√χ² = 0.729σ` (`√(χ²/6) = 0.298σ`, `χ² = 0.5319`); empirical `√χ² = 0.979σ` (`√(χ²/6) = 0.399σ`, `χ² = 0.9575`).
  - `2026 EH143`: fixed-`0.15″` `√χ² = 0.740σ` (`√(χ²/6) = 0.302σ`, `χ² = 0.5480`); empirical `√χ² = 1.571σ` (`√(χ²/6) = 0.641σ`, `χ² = 2.4688`).
  - `2026 EV140`: fixed-`0.15″` `√χ² = 2.003σ` (`√(χ²/6) = 0.818σ`, `χ² = 4.0134`); empirical `√χ² = 2.299σ` (`√(χ²/6) = 0.939σ`, `χ² = 5.2853`) — modest 6D shift driven by refining `e = 0.02098 → 0.02155` and `ω = 105.4° → 162.6°` on a nearly circular (`e ≈ 0.02`) 1-opp seed arc.
- **`2025 LJ2` static-sky & SkyBoT/Horizons forensics:**
  - On `2021-07-19` (`expnum 1017548`, `i 90 s`), Legacy Survey DR10 shows `0` Tractor catalog sources within `5.51″` and completely blank `g/r/z` bands, with only a faint `nobs_i = 2` coadd self-ghost (`m ~ 24.43`, `apSNR = +2.91`) from the `2021-07-19` exposure itself entering the DR10 `i`-band stack. Independent **Pan-STARRS1 (`2010–2014`) `i`-band** imaging at the exact coordinates is **100% blank (`ap2.5 = -0.92σ`, `ap4.0 = -0.44σ`)**, ruling out any static background source.
  - On `2021-05-23` (`expnum 1000261`), IMCCE SkyBoT flags numbered outer main-belt asteroid `(800149) 2014 DR32` as the nearest known mover; exact JPL Horizons topocentric ephemeris places `(800149) 2014 DR32` **`13.86″` (`208σ` given `POS_3sigma = 0.200″`)** away, with **`0` interlopers within `10″`**.
- **`2026 EH143` opposite-night `VR` cross-blanking & 4th-opp corroboration:**
  - The consecutive-night `2019-04-04` (`600 s VR`, `SNR = 22.68`) and `2019-04-05` (`430 s VR`, `SNR = 16.18`) detections on CCD `N5` (`2.3×` deeper than DR10) move **`67.85″` in 23.6 h** (matching the N-body ephemeris to `0.02″`) and mutually blank each other's exact sky position: the `2019-04-04` position on `2019-04-05` measures **`ap4 = -0.45σ`**, and the `2019-04-05` position on `2019-04-04` measures **`ap4 = -1.24σ`**.
  - Integrating the 3-opposition Gaia-anchored orbit blindly to an independent 4th-opposition DECam frame on `2023-05-30` (`r 70 s`, CCD `N6`, `md5 ddea526d7a...`) recovers a faint corroborating signal at **`+3.56σ` forced `ap4` flux** (`0.207″` Gaussian offset on blank DR10 sky `apSNR = -0.44σ`; excluded from the primary orbit fit to maintain a strict `SNR >= 5.5` primary astrometry cut).
- **`2026 EV140` rapid rotational lightcurve & same-night `g`-band corroboration:**
  - Public Rubin `X05` photometry (`22` measurements across March–June 2026) directly exhibits a **high-amplitude rapid rotational lightcurve (`ΔH_V = 1.00 mag` peak-to-peak, `σ = 0.35 mag`, `H_V(X05) = 6.51` vs `H_MPC = 6.30`)** with large same-band intra-night swings over `~1 hr`: on **`2026-06-08`**, `r`-band fades **`+0.65 mag` in `39.4 min`** (`22.79 → 23.44`) followed immediately by `i`-band fading **`+0.30 mag` in `40.2 min`** (`22.94 → 23.24`); on **`2026-06-27/28`**, `i`-band brightens **`-0.44 mag` in `73.6 min`** (`22.91 → 22.47`).
  - This rapid rotational modulation is independently corroborated by a quarantined bad-seeing (`FWHM = 8.2–9.2 px`) DECam `i`-band pair on `2024-05-10` (`55.2 min` apart, CCD `S2`), where forced flux jumps from `ap4 = +0.04σ` (`gSNR = 1.38`) to `ap4 = +4.80σ` (`gSNR = 6.58`, `m_i = 22.22`), and explains why the 3 primary archival DECam detections (`H_V(DECam) = 6.12`) cluster near rotational maximum. A same-night `2024-03-28 g`-band exposure (`3.6 min` before `i`-band on `N17`) independently corroborates the object at `gSNR = 3.37`, `sep = 0.296″`, `m_g = 23.21` (`g − i = +0.95`; excluded from primary fit because `SNR < 5.5`).

## Measured

### Gaia DR3-Anchored 8-Planet N-Body Orbital Elements (`Epoch MJD 61000.0 TDB` / `JD 2461000.5`)

Both **barycentric** (primary) and **heliocentric** J2000 ecliptic osculating elements are reported at standard epoch `MJD 61000.0 TDB`, with BOTH **fixed-`0.15″`** and **empirical (`red_χ²`-scaled)** `1σ` Monte Carlo uncertainties (`400` N-body clones).

| Parameter | `2025 LJ2` (`K25L02J`) | `2026 EH143` (`K26EE3H`) | `2026 EV140` (`K26EE0V`) |
| --- | --- | --- | --- |
| Dynamical class | Extreme TNO (ETNO / SDO) | Extreme TNO (ETNO / SDO) | High-Inclination Outer Classical KBO |
| Oppositions & arc | **3 opp** (`2021, 2023, 2025`, `4.333 yr`, `1,582.67 d`) | **3 opp** (`2019, 2021, 2026`, `7.233 yr`, `2,641.97 d`) | **4 opp** (`2021, 2022, 2024, 2026`, `5.336 yr`, `1,948.87 d`) |
| Observations (`X05 + W84`) | `45` (`41 X05 + 4 W84`, `84 dof`) | `19` (`15 X05 + 4 W84`, `32 dof`) | `25` (`22 X05 + 3 W84`, `44 dof`) |
| `a` barycentric (AU) (`fix / emp 1σ`) | **`186.47589`** (`±0.16125 / ±0.11568`) | **`222.19592`** (`±0.13959 / ±0.06069`) | **`45.20121`** (`±0.00298 / ±0.00258`) |
| `e` barycentric (`fix / emp 1σ`) | **`0.80478`** (`±0.000180 / ±0.000129`) | **`0.84657`** (`±0.000099 / ±0.000043`) | **`0.02155`** (`±0.000177 / ±0.000154`) |
| `q` barycentric (AU) (`fix / emp 1σ`) | **`36.40334`** (`±0.00242 / ±0.00173`) | **`34.09193`** (`±0.00142 / ±0.00062`) | **`44.22717`** (`±0.00975 / ±0.00844`) |
| `Q` barycentric (AU) (`fix / emp 1σ`) | **`336.548`** (`±0.325 / ±0.233`) | **`410.300`** (`±0.280 / ±0.122`) | **`46.175`** (`±0.007 / ±0.006`) |
| `i` barycentric (deg) (`fix / emp 1σ`) | **`22.2555`** (`±0.00021 / ±0.00015`) | **`18.5943`** (`±0.00010 / ±0.00005`) | **`30.9624`** (`±0.00026 / ±0.00022`) |
| `Ω / ω / M` barycentric (deg, `61000.0`) | `148.8461` / `195.7243` / `358.1802` | `183.6829` / `77.8891` / `358.0433` | `228.5872` / `162.6052` / `149.4252` |
| Heliocentric (`a, q, Q, e, i`) (`61000.0`) | `185.7186, 36.3735, 335.064 AU; e=0.80415; i=22.2744°` | `217.1255, 34.0995, 400.152 AU; e=0.84295; i=18.6008°` | `45.2604, 44.2747, 46.246 AU; e=0.02178; i=31.0089°` |
| `RMS_1D` total / `X05` / `W84` | `0.1044″` / `0.1083″` / **`0.0493″`** | `0.0598″` / `0.0664″` / **`0.0220″`** | `0.1218″` / `0.1297″` / **`0.0200″`** (pre-Gaia `0.0667″`) |
| `χ²` / `red_χ²` (`0.15″` fixed) | `43.6062` / `0.5191` (`max 0.7252″` on `X05`) | `6.0483` / `0.1890` (`max 0.2358″` on `X05`) | `32.9784` / `0.7495` (`max 0.5200″` on `X05`) |
| 6D Branch shift `√χ²` (`√(χ²/6)`) fix / emp | `0.729σ` (`0.298σ`) / `0.979σ` (`0.399σ`) | `0.740σ` (`0.302σ`) / `1.571σ` (`0.641σ`) | `2.003σ` (`0.818σ`) / `2.299σ` (`0.939σ`) |
| Photometry `H_MPC` / `H_V(X05)` / `H_V(W84)` | `6.64` / `6.82` / `6.85` | `6.74` / `6.95` / `6.98` | `6.30` / `6.51` / `6.12` (rapid rotator) |
| Equalized Null Control (`200` trials) | **`0/200`** (`SNR >= 6.50` & `5.0`) | **`0/200`** (`SNR >= 5.63` & `5.0`) | **`0/200`** (`SNR >= 5.58` & `5.0`) |

### All 11 Gaia DR3 Proper-Motion-Anchored Archival DECam (`W84`) Detections

Full machine-readable astrometry (including all `78` public MPC `X05` rows and FITS MD5 checksums) is bundled in `tno_decam_astrometry_gaia.csv` and `tno_all89_obs_residuals.csv`.

| Target | UTC Mid-Exposure | `mjd_utc` | Band / Exp | `expnum` / CCD (`PROPID`) | Gaia Stars / `(ΔRA, ΔDec)` | Gaia `RA, Dec` (deg) | N-Body `O−C` (`ΔRA cos δ, ΔDec`) | SNR / `m` (`exp`) | `FWHM/st` · `pkF/st` | DR10 (`pk, ap`) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `2025 LJ2` | `2021-05-23T10:24:08.4` | `59357.433431` | `i` `90 s` | `1000261` / `N22` (`2019A-0305`) | `159` / `(+0.002″, +0.042″)` | `311.6750620, -10.0473136` | `(+0.011″, -0.054″)` | `6.63` / `22.44` (`22.25`) | `0.955` · `1.583` | `1.72, -0.87` |
| `2025 LJ2` | `2021-07-19T03:17:49.8` | `59414.137383` | `i` `90 s` | `1017548` / `N17` (`2019A-0305`) | `177` / `(+0.034″, +0.051″)` | `310.9518039, -10.2274882` | `(-0.015″, +0.046″)` | `8.93` / `22.22` (`22.10`) | `1.367` · `1.148` | `3.20, +2.91`\* |
| `2025 LJ2` | `2023-08-26T02:02:50.6` | `60182.085308` | `z` `132 s` | `1234832` / `S11` (`2014B-0404`) | `170` / `(-0.033″, +0.060″)` | `314.1584918, -10.8709863` | `(+0.072″, +0.051″)` | `9.54` / `22.08` (`21.84`) | `0.950` · `1.298` | `1.82, +2.23` |
| `2025 LJ2` | `2023-08-26T02:45:09.6` | `60182.114695` | `z` `80 s` | `1234854` / `S2` (`2014B-0404`) | `106` / `(-0.020″, +0.059″)` | `314.1579184, -10.8712530` | `(-0.061″, -0.051″)` | `6.50` / `22.10` (`21.84`) | `0.854` · `1.409` | `1.80, +0.69` |
| `2026 EH143` | `2019-04-04T04:25:52.9` | `58577.184641` | `VR` `600 s` | `845862` / `N5` (`2019A-0332`) | `68` / `(+0.043″, +0.035″)` | `208.8954838, -3.3153897` | `(-0.015″, +0.008″)` | `22.68` / `23.21` (`22.82`) | `0.933` · `1.194` | `2.94, +0.80` |
| `2026 EH143` | `2019-04-05T04:04:21.8` | `58578.169697` | `VR` `430 s` | `846158` / `N5` (`2019A-0332`) | `75` / `(+0.048″, +0.053″)` | `208.8786934, -3.3067754` | `(+0.017″, -0.009″)` | `16.18` / `23.41` (`22.81`) | `0.853` · `1.188` | `0.83, -1.51` |
| `2026 EH143` | `2021-03-24T07:19:18.1` | `59297.305072` | `z` `180 s` | `976700` / `N16` (`2021A-0148`) | `40` / `(+0.051″, +0.047″)` | `212.5415587, -3.6237048` | `(+0.026″, -0.029″)` | `11.68` / `22.18` (`22.15`) | `0.800` · `1.422` | `1.53, -1.85` |
| `2026 EH143` | `2021-03-28T06:33:05.3` | `59301.272979` | `z` `180 s` | `978325` / `N15` (`2021A-0148`) | `60` / `(+0.051″, +0.039″)` | `212.4803518, -3.5884244` | `(-0.030″, +0.028″)` | `5.63` / `22.23` (`22.14`) | `0.792` · `1.399` | `2.10, +0.40` |
| `2026 EV140` | `2021-02-25T03:24:02.5` | `59270.141696` | `i` `156 s` | `968263` / `S13` (`2021A-0149`) | `100` / `(+0.084″, +0.023″)` | `170.9441173, -22.8327167` | `(+0.007″, -0.011″)` | `5.58` / `22.58` (`22.46`) | `0.796` · `1.634` | `1.66, -0.14` |
| `2026 EV140` | `2022-01-14T08:43:40.5` | `59593.363664` | `z` `233 s` | `1072023` / `N7` (`2021A-0149`) | `99` / `(+0.022″, -0.002″)` | `172.7758238, -22.9349743` | `(-0.012″, +0.025″)` | `9.08` / `22.06` (`22.33`) | `0.983` · `1.231` | `1.78, -0.32` |
| `2026 EV140` | `2024-03-28T00:33:41.2` | `60397.023394` | `i` `180 s` | `1283847` / `N17` (`2021A-0124`) | `80` / `(+0.216″, +0.121″)` | `174.1505343, -22.8756182` | `(-0.014″, -0.036″)` | `8.38` / `22.26` (`22.44`) | `0.988` · `1.350` | `2.84, +0.18` |

*\*`2025 LJ2` `2021-07-19`: `0` DR10 Tractor sources within `5.51″`, DR10 `g/r/z` blank, `nobs_i = 2` coadd self-ghost (`m ~ 24.43`), and independent Pan-STARRS1 (`2010–2014`) `i`-band completely blank (`ap2.5 = -0.92σ`, `ap4.0 = -0.44σ`).*

## Inferred

- **Dynamical populations & resonance caution:**
  - **`2025 LJ2` (`a = 186.4759 AU`, `q = 36.4033 AU`, `Q = 336.55 AU`, `e = 0.80478`, `i = 22.2555°`, `P = 2,546.4 yr`, `T_N = 2.8973`):** An extreme trans-Neptunian object (`a > 150 AU`, `q > 30 AU`) on a moderately inclined scattered/extreme orbit.
  - **`2026 EH143` (`a = 222.1959 AU`, `q = 34.0919 AU`, `Q = 410.30 AU`, `e = 0.84657`, `i = 18.5943°`, `P = 3,312.1 yr`, `T_N = 2.8781`):** An extreme trans-Neptunian object with `7.233 yr` arc precision (`σ_a = 0.14 AU` fixed / `0.06 AU` emp). Its period ratio `P / P_N = 20.09` lies near Neptune's high-order `20:1` commensurability (`a_20:1 ≈ 221.55 AU`), **but resonant libration is NOT claimed** without long-term multi-Myr N-body integration.
  - **`2026 EV140` (`a = 45.2012 AU`, `q = 44.2272 AU`, `Q = 46.18 AU`, `e = 0.02155`, `i = 30.9624°`, `P = 303.9 yr`, `T_N = 2.7674`):** A high-inclination (`i > 30°`) dynamically hot outer classical Kuiper Belt object with near-circular `q > 44 AU` orbit.
- **Absolute magnitudes and size ranges (`p_V = 0.20–0.04`, `D = 1329 / √p_V · 10^(-0.2 H_V)`):**
  - **`2025 LJ2`:** `H_MPC = 6.64` (`D = 139.6–312.2 km`), `H_V(X05) = 6.82` (`D = 128.5–287.4 km`), `H_V(W84) = 6.85` (`D = 126.8–283.5 km`).
  - **`2026 EH143`:** `H_MPC = 6.74` (`D = 133.4–298.2 km`), `H_V(X05) = 6.95` (`D = 121.1–270.7 km`), `H_V(W84) = 6.98` (`D = 119.4–267.0 km`).
  - **`2026 EV140`:** Phase-averaged `H_V ≈ 6.4–6.5` (`H_MPC = 6.30` → `D = 163.3–365.2 km`; `H_V(X05) = 6.51` → `D = 148.3–331.5 km`, spanning `D ≈ 148–365 km` for `p_V = 0.20–0.04`). The `1.00 mag` peak-to-peak lightcurve amplitude with `~0.44–0.65 mag` swings in `39–74 min` indicates either a strongly elongated triaxial ellipsoid or a contact binary (e.g., Haumea-family/Arrokoth-like shape) rotating rapidly.

## Left out

- **12 unclaimed bright `H <= 5.5` (Priority 1) targets yielded zero verified recoveries** after deep archival DECam CCD sweeps and strict kill tests (`2026 GC24`: 0 clean DR10-blank cross-locks across 7 CCDs; `2026 EG146`: candidate detections killed as static galaxy / passing MBA on consecutive `2022-04-25/26` frames; `2025 NF549` & `2026 HZ22`: outside DR10 static reference footprint; `2026 EW147`: killed by DR10 static `apSNR = 15.6–16.3`; `2026 HC23`: 0 blind cross-locks).
- **Sub-threshold / bad-seeing corroborating frames excluded from primary orbit fits:** `2026 EH143` `2016-07-06 g` (blended DR10 static source `apSNR = 9.97`) and `2023-05-30 r 70 s` (`ap4 = +3.56σ`, below our strict `SNR >= 5.5` primary astrometry threshold); `2026 EV140` `2024-03-28 g 180 s` (`gSNR = 3.37`, below `5.5`) and `2024-05-10 i 300 s` pair (poor `2.2″–2.4″` seeing, `FWHM = 8.2–9.2 px`).

## Open questions

- **MPC ADES archival submission:** All 11 Gaia DR3-anchored `W84` measurements carry exact UTC mid-exposure times, Gaia DR3 astrometry (`astCat = Gaia3`), `PHOTREF = PS1` (`PS1_DR1`) photometry, and original observing program credits, and are ready for downstream MPC ADES 2022 submission (`reported_to: "not yet"`).
- **Multi-Myr dynamical classification:** Integrating clones from the Gaia-anchored 3-opposition covariance matrices of `2025 LJ2` and `2026 EH143` over `10–100 Myr` under the giant planets will test whether `2026 EH143` experiences temporary `20:1` resonance sticking or pure scattered-disk diffusion.
- **Rotational period & shape of `2026 EV140`:** Dense `1–2` night time-series photometry in `r/i` can pin down the rotation period (likely `~3–6 hr` double-peaked) and distinguish between a Jacobi ellipsoid, contact binary, or synchronous equal-mass binary.
