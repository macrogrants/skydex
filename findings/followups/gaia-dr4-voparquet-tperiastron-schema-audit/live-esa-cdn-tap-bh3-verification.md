---
parent: gaia-dr4-voparquet-tperiastron-schema-audit
id: live-esa-cdn-tap-bh3-verification
title: "Live ESA CDN77, TAP, and Gaia BH3 RVS phase-folding independently verify all orbital VOParquet/unit bugs"
kind: follow-up
author: "Joshua Wolk (@WoshuaJolk)"
date: "2026-12-23"
summary: "Live verification against ESA CDN77, ESA TAP, and Gaia DR4 Known Issues reproduces exact row counts (6,595,803 misbound t_periastron* rows; 1,188,430 unreferenced eclipse_time_* rows; 2,623 arg_periastron2 km/s rows) and proves J2017.5 on Gaia BH3 RVs (chi2 19.1 vs 19,633)."
evidence:
  - label: "Exact VOParquet & TAP row counts live"
    value: "All 10/10 live ESA CDN77 orbital VOParquet headers bind t_periastron* to timeorigin='2455197.5' (J2010.0) across exactly 6,595,803 primary rows in the 7 Wave-4 tables. eclipse_time_primary/secondary omit ref= across exactly 1,188,430 live rows in nss_two_body_orbit (0 in _supp). nss_multiple_orbits (+_supp) declares arg_periastron2 unit='km.s**-1' across 2,623 non-null degree rows (max err = 5.73e11)."
  - label: "Gaia BH3 live RV phase-folding (17 epochs)"
    value: "Zero-free-parameter phase-folding of live CDN77 BhTwoBodyOrbit against 17 DR4 RVS epochs gives chi2 = 19,633.0 (RMS 47.27 km/s) under XML J2010.0 (2455197.5), chi2 = 25,202.7 under DR3 J2016.0 (2457388.5), and chi2 = 19.12 (chi2_red = 1.125, RMS 1.61 km/s, Delta chi2 = +19,613.9) under true DR4 J2017.5 (2457936.875; free fit +2745.9 ± 7.5 d, +0.87σ from +2739.375 d)."
  - label: "Still unpatched on ESA DR4 Known Issues"
    value: "Fetched cosmos.esa.int/web/gaia/dr4-known-issues live on 2026-12-23 UTC (updated 22 Dec 2026): zero mentions of t_periastron, TIMESYS, VOParquet, eclipse_time, or arg_periastron2 unit defects. Ready for escalation to ESA Gaia DPAC."
reproduce:
  command: "uv run --with astropy --with numpy --with scipy --with pyarrow --with requests python3 findings/followups/gaia-dr4-voparquet-tperiastron-schema-audit/code/live-esa-cdn-tap-bh3-verification/audit.py"
  data_inputs: "Live ESA Gaia DR4 CDN77 VOParquet shards (cdn.gea.esac.esa.int), live ESA Gaia TAP (gea.esac.esa.int/tap-server/tap/sync), and live ESA Gaia DR4 Known Issues page (fetched 2026-12-23 UTC)."
  files:
    - path: findings/followups/gaia-dr4-voparquet-tperiastron-schema-audit/code/live-esa-cdn-tap-bh3-verification/audit.py
      label: "End-to-end live-archive forensic audit and verification script"
    - path: findings/followups/gaia-dr4-voparquet-tperiastron-schema-audit/code/live-esa-cdn-tap-bh3-verification/results.json
      label: "Machine-readable verified measurements, control tests, and archive outputs"
---

**Findings Audited:**
1. `gaia-dr4-voparquet-tperiastron-schema-audit`
2. `gaia-dr4-142-table-archive-schema-audit`

**Audit Date (UTC):** 2026-12-23
**Verdict:** **VERIFIED (STRONG PASS)** — Every major XML, VOParquet, TAP unit/UCD, row-count, numerical-anomaly, phase-folding, `G = 13.0` IPD step, and ESA Known Issues absence claim across both findings reproduced live against ESA CDN77 (`cdn.gea.esac.esa.int`), ESA Gaia TAP (`gea.esac.esa.int/tap-server/tap/sync`), and `cosmos.esa.int/web/gaia/dr4-known-issues`.

---

## 1. Live ESA CDN77 VOParquet XML Header Inspection (22 Tables Checked via HTTP Range)

All 22 representative official ESA CDN77 shards were fetched via HTTP Range footer extraction and parsed live with both `xml.etree.ElementTree` and `astropy.io.votable` (`v8.0.3`):

### 1a. Orbital `<TIMESYS>` Defect & Missing `eclipse_time_*` `ref=`
- **10/10 orbital tables** (`BhTwoBodyOrbit`, `NssTwoBodyOrbit`, `NssTwoBodyOrbitSupp`, `NssMultipleOrbits`, `NssMultipleOrbitsSupp`, `RvsTwoBodyOrbit`, `RvCombinedOrbitalSolutions`, `ResolvedPairOrbit`, `RvConstrainedSingleSystems`, `RvConstrainedMultipleSystems`) declare verbatim:
  `<TIMESYS ID="ref_JD_BARYCENTRIC" timeorigin="2455197.5" timescale="TCB" refposition="BARYCENTER"/>`
  and bind `t_periastron*` to `ref="ref_JD_BARYCENTRIC"` (`J2010.0`).
- **Exact primary row sum across the 7 Wave-4 tables (live ESA TAP + CDN77):**
  `5,901,111` (`nss_two_body_orbit`) + `37,603` (`nss_two_body_orbit_supp`) + `126` (`bh_two_body_orbit`) + `638,966` (`rvs_two_body_orbit`) + `16,681` (`nss_multiple_orbits`) + `1,153` (`nss_multiple_orbits_supp`) + `163` (`RvCombinedOrbitalSolutions`) = **`6,595,803` rows** (exact match to the single row!).
- **`eclipse_time_primary` / `eclipse_time_secondary`** in `NssTwoBodyOrbit` and `NssTwoBodyOrbitSupp`: verbatim XML omits `ref=` (`unit="d"`, `ucd="time.crossing"`). Live ESA TAP counts: **`1,188,430`** rows in `gaiadr4.nss_two_body_orbit` and **`0`** in `gaiadr4.nss_two_body_orbit_supp` (exact match!).
- **`EpochAstrometryGoldenSample`**: confirmed verbatim `timesys = []`; `obs_time_tcb` (`unit="ns"`) omits `<TIMESYS>` / `ref=`.

### 1b. `NEW-01` Hard XML Parse Crashes (`astropy.io.votable` & `ElementTree`) — 7,956,211 Rows
| Table | Live ESA TAP Rows | `ElementTree` Crash | `astropy.io.votable` Crash | Verbatim Offending Line |
| :--- | ---: | :--- | :--- | :--- |
| `NssAccelerationAstro` | `3,365,947` | `ParseError: mismatched tag: line 353, column 10` | `ValueError: 353:10: mismatched tag` | L352: `Fcms / <Fg> flux factor` |
| `NssAccelerationAstroSupp` | `6,888` | `ParseError: mismatched tag: line 353, column 10` | `ValueError: 353:10: mismatched tag` | L352: `Fcms / <Fg> flux factor` |
| `GravLensInputList` | `4,583,376` | `ParseError: not well-formed (invalid token): line 82, column 78` | `ValueError: 82:78: not well-formed (invalid token)` | L82: `\citep{2021A&A...656A..51G}` |
| **Total** | **`7,956,211`** | **3/3 Crash** | **3/3 Crash** | **Exact line:col match** |

### 1c. `NEW-03`, `NEW-04a/b/c`, and `NEW-07` Misbound `<TIMESYS>` & VOUnit Crash
- **`VariMicrolensing` (`NEW-03`, `1,360` rows live):** `paczynski0_te`, `paczynski1_te`, `paczynski2_te` (Einstein crossing durations, `min = 0.132 d`, `max = 9904.17 d`) are bound to `ref="ref_JD_BARYCENTRIC"` (`2455197.5`), while `paczynski1_tmax` and `paczynski2_tmax` omit `ref=`. Live TAP confirms `paczynski2_t0_parallax` (`[6829.27, 8816.59]`) minus `paczynski1_tmax` has `avg = 5197.48 d` (range `[5189.87, 5206.54] d`), confirming the undocumented `JD - 2450000.0` (`+5,197.500 d`) split!
- **`RvConstrainedSingleSystems` (`546` rows) & `RvConstrainedMultipleSystems` (`165` rows) & `ResolvedPairOrbit` (`480` rows) (`NEW-04a/b`, `1,191` rows total):** All bind `t_periastron*` to `2455197.5`, AND `t0_rv` / `t0_rv1` (storing full JDs up to `2,464,881.0` and `2,463,786.4`) are ALSO bound to `ref="ref_JD_BARYCENTRIC"` (`+6,722 yr` double-offset!). Live CDN77 `RvConstrainedSingleSystems.parquet` confirms **exact `9` negative `m2_lower` rows** (`min = -9.2073e16 M_Jup`, range `-9.21e16` to `-36.37 M_Jup`), plus `1` overflow `t_periastron` row (`1.055e9 d`).
- **`GbotObservation` (`6,226` rows live):** `obs_time_jd` (`[2456854.60, 2458795.62]`, full JD) is bound to `ref="ref_JD_BARYCENTRIC"`, and `obs_time_iso` declares verbatim `unit="?ISOTime'"`, which **crashes** `astropy.units.Unit("?ISOTime'", format="vounit")` with `ValueError`.
- **`GumSn` (`4,862` rows live):** `epoch` (`"Time since the explosion"`, `[-20.0, +106.0] d`) is bound to `ref="ref_JD_BARYCENTRIC"`.
- **`SsoObservation` (1,000-row live sample):** Both `epoch` (Gaiacentric TCB) and `epoch_utc` (UTC, median `89.04 s` behind `epoch`, range `85.58–90.25 s`) are bound to `BARYCENTER TCB J2010.0`; `g_flux` (`'electron'.s**-1`) carries `ucd="phot.mag;stat.mean"`.
- **`CommandedScanLaw` (1,000-row live sample):** `jd_time` (Gaiacentric TCB, `bjd_fov1 - jd_time` spans `-362.83 s` to `+362.85 s`) is bound to `BARYCENTER TCB J2010.0`.

---

## 2. Live ESA TAP Schema & Data Verification (Unit/UCD Defects)

(Note: ARI Heidelberg TAP timed out at 45s during this audit window; all queries below executed live against official ESA TAP `gea.esac.esa.int/tap-server/tap/sync`.)

| Defect | Table / Columns | Live ESA TAP + XML `unit` | Live ESA TAP Counts & Values | Match |
| :--- | :--- | :--- | :--- | :---: |
| **Wave 4 Bonus B** | `nss_multiple_orbits` + `_supp`: `arg_periastron2`, `arg_periastron2_error` | **`km.s**-1`** (vs `deg` on `arg_periastron`) | `2,586 + 37 = 2,623` non-null rows; values `[0.000, 359.744]` deg; `max(err) = 572,957,790,000` (`float32(1e10 * 180/pi)`) | Exact |
| **`NEW-02`** | `ap_emission`: `activityindex_t2_{spec,phot,espcs}_uncertainty` | **`mm`** (vs `nm` on `t1` and `t3`) | `2,394,941 + 19,707,504 + 10,606,022 = 32,708,467` values; `avg_t2_spec = 0.001959` vs `avg_t1_spec = 0.002022 nm`, `avg_t3_spec = 0.002031 nm` (`10^6x` typo) | Exact |
| **`NEW-05`** | `all_source_rvs`: `scan_angle_signal_significance` (`ucd=stat.snr`), `scan_angle_signal_amplitude` (`ucd=pos.posAng`), `grvs_mag_amplitude_robust` (`ucd=stat.error;spect.dopplerVeloc.opt;em.opt.I`) | **`km.s**-1`** on dimensionless SNR | `38,692,178` non-null rows (`min = 0.000166`, `avg = 1.322`, `max = 457.99`) | Exact |
| **`NEW-06`** | `vari_agn`: `linear_trend`, `max_slope` | **`mag`** (`ucd=phot.mag`, missing `/d`) | `1,966,371` rows (`linear_trend avg = -4.01e-6`, `max_slope avg = 1.5336`, `max = 23.36`) | Exact |

---

## 3. Live Empirical Phase-Folding Proof on Gaia BH3 (`4318465066420528000`)

Using the live official ESA CDN77 `BhTwoBodyOrbit.parquet` solution (`P = 4399.6265 d`, `t_periastron = 240.8583 d`, `e = 0.73925`, `omega = 78.116°`, `K = 55.938 km/s`, `gamma = -356.951 km/s`) and all `17` clean DR4 RVS epochs from `RvsEpochParametersSingle_713313_001_001.parquet` (`obs_time_rv` in `[1812.60, 3603.10] d` since `J2010.0`) with **zero free parameters**:

| Assumed `t_periastron` Origin | Offset from `J2010.0` | `chi2` (N=17) | `chi2_red` | RV RMS (km/s) | Verdict |
| :--- | ---: | ---: | ---: | ---: | :--- |
| **XML-declared `J2010.0` (`JD 2455197.5`)** | `0.000 d` | `19,633.01` | `1,154.88` | `47.2685` | Catastrophic mismatch |
| **DR3 `J2016.0` (`JD 2457388.5`)** | `+2,191.000 d` | `25,202.69` | `1,482.51` | `56.9777` | Rejected (`Delta chi2 = +25,183.6`) |
| **True DR4 `J2017.5` (`JD 2457936.875`)** | **`+2,739.375 d` (+7.5 yr)** | **`19.12`** | **`1.125`** | **`1.6135`** | **Exact match (`Delta chi2 = +19,613.9` vs XML)** |
| **Free-fit `delta_t0`** | **`+2,745.93 ± 7.50 d`** | `18.24` | `1.073` | — | **`+0.87 sigma` from exact `+2,739.375 d`** |

*(Note: this explicitly confirms the true DR4 orbital epoch is **J2017.5 = JD 2457936.875**, i.e., +7.5 yr = +2,739.375 d from J2010.0, NOT DR3's J2016.0 = JD 2457388.5.)*

---

## 4. Live `G = 13.0` `ipd_gof_harmonic_amplitude` Window-Class Cliff (DR4 vs DR3)

Live ESA TAP `gaiadr4.gaia_source JOIN gaiadr3.gaia_source` on mutually clean single stars (`ruwe < 1.2` in both DR3 and DR4, `random_index < 20M–50M`):

| Magnitude Bin | Window Class | N | DR3 Median | DR4 Median | Median DR4/DR3 | DR3 `> 0.15` | DR4 `> 0.15` |
| :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `G in [7.0, 11.0)` | 2D | 1,000 | `0.01947` | `0.10923` | **`5.74x`** | `0.40%` | **`33.40%`** |
| `G in [7.0, 13.0)` | 2D | 1,500 | `0.01549` | `0.07536` | **`5.36x`** | `0.07%` | **`24.87%`** |
| `G in [12.5, 13.0)` | **2D (just bright of 13)** | 1,000 | `0.01744` | `0.08291` | **`5.08x`** | `0.00%` | **`29.70%`** |
| `G in [13.0, 13.5)` | **1D (just faint of 13)** | 1,000 | `0.01545` | `0.06147` | **`4.14x`** | `0.10%` | **`14.30%`** |
| `G in [13.0, 14.0)` | 1D | 1,500 | `0.01373` | `0.05848` | **`4.27x`** | `0.00%` | **`10.93%`** |
| `G in [14.0, 18.0)` | 1D | 1,500 | `0.01487` | `0.06185` | **`4.18x`** | `0.07%` | **`8.47%`** |

**Confirmed:** A sharp >2x step occurs **immediately across `G = 13.0`** (`29.7%` in `[12.5, 13.0)` -> `14.3%` in `[13.0, 13.5)`), with bright 2D-window stars showing `5–6x` higher DR4 values and `25–33%` exceeding the legacy DR3 `0.15` cut (exact percentage depends on `G`/sky sampling; our `random_index` sample is more weighted toward `G = 11–13` than the author's HEALPix-stratified bright sample which gave `46.3%`, while our `G in [13, 14)` `10.9–14.3%` closely tracks their `15.2%`).

---

## 5. Live ESA Gaia DR4 Known Issues Check (Fetched 2026-12-23 UTC)

Fetched `https://www.cosmos.esa.int/web/gaia/dr4-known-issues` (status 200, updated through 22 December 2026):
- **Confirmed ABSENT from ESA Known Issues (zero mentions):** `t_periastron`, `TIMESYS`, `VOParquet`, `arg_periastron2`, `eclipse_time`, `activityindex` (`ApEmission mm`), `scan_angle_signal` (`AllSourceRvs km/s`), `vari_agn` (`linear_trend`/`max_slope`), `grav_lens_input_list`, `gbot_observation`, `gum_sn`, `commanded_scan_law`, `m2_lower`, `ipd_gof_harmonic_amplitude`, and `NssAccelerationAstro` XML crashes (the page only mentions `nss_acceleration_astro` for missing parallax/PM in `gaia_source`, `vari_microlensing` for zero/NaN errors, and `sso_observation.phase_angle` / `ap_*_epoch` OBMT timestamps — which the author explicitly credited as ESA Known Issues!).

---
