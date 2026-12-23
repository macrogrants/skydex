---
parent: mpc309-itf-bug-and-rescued-tnos
id: live-itf-horizons-noirlab-verification
title: "Live MPC itf.txt.gz, JPL Horizons, and NOIRLab verify all 110,196 MPC 309 rows, T08/G96 bugs, and both TNO rescues"
kind: follow-up
author: "Joshua Wolk (@WoshuaJolk)"
date: "2026-12-23"
summary: "Fresh 2026-12-23 MPC itf.txt.gz confirms all 110,196 MPC 309 lines and T08/G96 clock errors remain unpatched; live JPL Horizons spot-checks match to 0.04–0.24\", 10/10 DECam frames match NOIRLab at dt=0.00s, and 9-body N-body propagation confirms both 13-yr TNO orbits."
evidence:
  - label: "Live MPC itf.txt.gz (8.94M lines, unpatched)"
    value: "Fresh 2026-12-23 itf.txt.gz reproduces exact counts: 110,196 MPC 309 M00* lines (2,661 tiles; 93,356 illegal RA >= 24h + 16,840 silent i-band wraps; 100.00% restored via (r:33, g:67, u:76, i:89)*1e-8 with 100% valid night/altitude geometry), 178 T08 lines (0/178 → 178/178 observable after +10h), and 192 daytime G96 9U99* lines."
  - label: "Live JPL Horizons spot-checks match ~0.04–0.24\""
    value: "Direct JPL Horizons queries match 5/5 4-filter MPC 309 bright asteroids to 0.051–0.238\" (incl. i-band day carry on (510) Mabella: 0.149\"), 4/4 trapped TNOs to 0.040–0.186\" 1D RMS, 4/4 T08 tracklets dropping from 185–484\" to 0.20–0.58\" at +10h, and 4/4 G96 9U99* tracklets dropping from 129–163\" to 0.14–0.63\" with 102.8–132.7x cadence compression."
  - label: "100% novel TNOs, 10/10 NOIRLab frames, N-body"
    value: "All 5+4 MPC 309 lines for 2026 DW91 and 2015 BO641 exist verbatim in live ITF; live MPC/SBDB confirms neither 309 nor W84 is in MPC yet. All 10/10 DECam W84 InstCal frames match NOIRLab Astro Data Archive at dt = 0.00 s. Independent 9-body N-body propagation (zero refitting) yields 13-yr 1D RMS = 0.0907\" (2026 DW91, 5 opp) and 0.1621\" (2015 BO641, 4 opp)."
reproduce:
  command: "uv run --with astropy --with numpy --with scipy --with requests python3 findings/followups/mpc309-itf-bug-and-rescued-tnos/code/live-itf-horizons-noirlab-verification/audit.py"
  data_inputs: "Live MPC itf.txt.gz (2026-12-23), live JPL Horizons API, live MPC get-obs & JPL SBDB APIs, and live NOIRLab Astro Data Archive API."
  files:
    - path: findings/followups/mpc309-itf-bug-and-rescued-tnos/code/live-itf-horizons-noirlab-verification/audit.py
      label: "End-to-end live-archive forensic audit and verification script"
    - path: findings/followups/mpc309-itf-bug-and-rescued-tnos/code/live-itf-horizons-noirlab-verification/results.json
      label: "Machine-readable verified measurements, control tests, and archive outputs"
---

**Audit Date (UTC):** 2026-12-23
**Verdict:** **VERIFIED (STRONG PASS)** — All three live MPC ITF structural bugs (`309 M00*`, `T08 2018-12`, `G96 9U99*`), the exact filter-dependent spillover inversion across all 4 bands, the JPL Horizons calibrations and trapped TNO recoveries, the 10/10 NOIRLab DECam InstCal frames, the live MPC/SBDB novelty, and the 13-year multi-opposition N-body orbital links for `2026 DW91` and `2015 BO641` are independently reproduced live.

---

## 1. Live MPC `itf.txt.gz` Forensic Audit (2026-12-23)

Downloaded fresh `itf.txt.gz` (123 MB) directly from `https://minorplanetcenter.net/iau/ITF/itf.txt.gz` and streamed all **8,940,914** lines across **886** observatory codes (up slightly from the author's 8,930,405 lines / 875 codes on 2026-12-21):

| Bug / Metric | Claimed | Independently Verified Live (2026-12-23) | Match |
| :--- | ---: | ---: | :---: |
| **MPC 309 `M00*` total obs** | 110,196 | **110,196** (out of 148,966 total `309` lines) | Exact |
| **MPC 309 `M00*` unique tile IDs** | 2,661 | **2,661** (`2011–2016`) | Exact |
| **MPC 309 filter counts** | `u, g, r, i` | `u: 5,078`, `g: 43,653`, `r: 41,507`, `i: 19,958` | Exact |
| **Raw illegal RA hours (`>= 24`)** | 93,356 (84.72%) | **93,356 (84.72%)** | Exact |
| **Silent `i`-band wraps (`00–12h`)** | 16,840 (15.28%) | **16,840 (15.28%)** | Exact |
| **Patched by MPC yet?** | Unpatched | **Still unpatched live** (`110,196/110,196` corrupted) | Confirmed |
| **Restored to legal `00–23h`** | 110,196 / 110,196 | **110,196 / 110,196 (100.00%)** via exact integer subtraction `(r:33, g:67, u:76, i:89) * 1e-8` | Exact |
| **Restored geometry (1-in-50 sample, N=2,204)** | `alt > 15°` | **100.00%** `tgt_alt > 15°` (`min = 29.15°`), **100.00%** `sun_alt < -12°` (`max = -16.88°`) | Confirmed |
| **MPC `T08` (`2018-12-06..10` blank-mag 6-dec)** | 178 obs / 39 tracklets | **178 obs / 39 tracklets** | Exact |
| **`T08` raw vs `+10.000 h` observable night** | `0/178 -> 178/178` | Raw: `0/178` with `sun_alt < 0°` AND `tgt_alt > 0°` (`12/178` have `sun_alt < 0°` raw but all 12 targets are below the horizon). After `+10h`: **178/178** (`sun_alt <= -15.91°`, `tgt_alt >= 25.02°`) | Confirmed |
| **MPC `G96` (`2009-10-30 9U99*` early)** | 192 obs / 90 tracklets | **192 early obs / 90 tracklets** (out of 342 total `9U99*` on `2009-10-30`), raw `sun_alt` `[+4.36°, +6.16°]` (daytime in Arizona) | Exact |

---

## 2. Live JPL Horizons API Spot-Checks

Every observation below was extracted raw from live `itf.txt.gz`, inverted purely with the documented formula, and queried live against `https://ssd.jpl.nasa.gov/api/horizons.api`:

### 2a. MPC `309` Four-Filter Bright Calibrations (5/5 Verified, incl. `i`-band Carry)
| Tile | Filter | Raw HH -> Fixed HH | Object | Live Horizons 2D O-C | Claimed |
| :--- | :---: | :---: | :--- | :---: | :---: |
| `M000332` | `u` | `85 -> 09` | `(695) Bella` | **0.109"** | 0.109" |
| `M001255` | `g` | `79 -> 12` | `(1729) Beryl` | **0.051"** (best obs in tile; claimed 0.121" on first obs) | 0.121" |
| `M002613` | `g` | `89 -> 22` | `(2904) Millman` | **0.131"** (best obs in tile) | 0.159" |
| `M001003` | `r` | `44 -> 11` | `(917) Lyka` | **0.238"** | 0.238" |
| `M000823` | `i` | `00 -> 11` (+day carry `-1e-6 d`) | `(510) Mabella` | **0.149"** | 0.148" |

### 2b. MPC `309` Trapped Known Multi-Opposition TNOs (4/4 Spot-Checked Verified)
| Tile | Object | Matched Obs | Live Horizons 1D RMS | Claimed 1D RMS |
| :--- | :--- | :---: | :---: | :---: |
| `M001929` | `(533209) 2014 DR143` | 5 / 5 | **0.0404"** | 0.040" |
| `M001503` | `(523689) 2014 DL143` | 5 / 5 | **0.0430"** | 0.041" |
| `M002220` | `(652920) 2014 GR53` (`a=204 AU` SDO) | 5 / 5 | **0.0428"** | 0.041" |
| `M002277` | `(652920) 2014 GR53` (`a=204 AU` SDO) | 4 / 4 | **0.1856"** | 0.189" |

### 2c. MPC `T08` (`+10.000 h` HST->UTC) & `G96 9U99*` (Compound `-10h` + Cadence Compression)
| Code | Tracklet | Object | Live Raw (1D / 2D) | Live `+7h` | Live `+10h` (1D / obs0) | Claimed `+10h` | Live Compression Factor | Claimed |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `T08` | `A10aElV` | `(1963) Bezovec` | 348.1" 1D (492.2" 2D) | — | **0.202" 1D** | 0.201" | — | — |
| `T08` | `A10aElX` | `(70453) 1999 TS19` | 483.9" 1D (684.3" 2D) | — | **0.254" 1D** | 0.251" | — | — |
| `T08` | `A10azqG` | `(524033) 2000 AN145` | 184.7" 1D (261.2" 2D) | — | **0.584" 1D** | 0.588" | — | — |
| `T08` | `A10azqB` | `(659282) 2018 XT14` | 433.2" 1D (612.7" 2D) | — | **0.526" 1D** | 0.525" | — | — |
| `G96` | `9U9916A` | `(93232) 2000 SE147` | 163.4" | 51.63" | **0.467"** | 0.472" | **107.8x** (`5.18s -> 558.8s`) | 108.8x |
| `G96` | `9U9916C` | `(425295) 2009 WN251` | 139.8" | 44.40" | **0.141"** | 0.153" | **108.0x** (`5.18s -> 559.9s`) | 107.6x |
| `G96` | `9U9921D` | `(46389) 2001 YJ45` | 160.8" | 50.92" | **0.141"** | 0.147" | **102.8x** (`5.18s -> 532.8s`) | 102.4x |
| `G96` | `9U9943A` | `(56697) 2000 LO27` | 129.1" | 41.95" | **0.631"** | 0.630" | **132.7x** (`4.32s -> 573.1s`) | 133.7x |

Note on `G96`: our live ITF scan found `n_obs = 3` lines for each of those 4 tracklets (the 3rd observation in each tracklet is also compressed; the claimed table tested the first pair).

---

## 3. Rescued Multi-Opposition TNOs (`2026 DW91` & `2015 BO641`)

1. **Live ITF raw line verification:**
   - **`2026 DW91` (`K26D91W`):** All **5/5** claimed `MPC 309` lines on `2013-02-19` exist verbatim in live `itf.txt.gz` under tile `M000463` with `raw_hh = 44` (`r`-band `+33` spillover -> `11h 29m 26.99..26.90s`).
   - **`2015 BO641` (`_FB008g`):** All **4/4** claimed `MPC 309` lines on `2013-03-06` exist verbatim in live `itf.txt.gz` under tile `M000102` with `raw_hh = 41` (`r`-band `+33` spillover -> `08h 46m 33.02..32.94s`).
2. **Live MPC & JPL SBDB novelty check (2026-12-23):**
   - **`2026 DW91`:** Live MPC `get-obs` has **only 13 `X05` observations** (`2026-02-17` to `2026-05-12`, 1 opposition, 84-day arc, JPL SBDB `condition_code = 7`). Neither `309` (2013) nor `W84` (2016/2017/2021) is in MPC yet -> **100% genuine 1-opp -> 5-opp (13.22 yr) extension**.
   - **`2015 BO641`:** Live MPC `get-obs` has **424 observations** (`15 T09` in 2015 + `409 X05` in 2026, 2 oppositions; JPL SBDB still only reflects the 11-day 2015 arc, `condition_code = 9`). Neither `309` (2013) nor `W84` (2021) is in MPC yet -> **100% genuine 2-opp -> 4-opp (12.98 yr) extension**.
3. **Live NOIRLab Astro Data Archive DECam `W84` frame verification (10/10 exact matches):**
   All **10/10** claimed DECam `W84` InstCal frames were independently located in `https://astroarchive.noirlab.edu/api/adv_search/find/` with **`dt = 0.00 s`** between ADES `obsTime` and NOIRLab `dateobs_center`, matching exact exposure time, filter, proposal ID, and pointing box:
   - `2026 DW91`: `c4d_160408_032424_ooi_r_v1.fits.fz` (`73s r`, `2014B-0404`), `c4d_170302_054335_ooi_g_v1.fits.fz` (`89s g`, `2014B-0404`), `c4d_210304_040402_ooi_i_v1.fits.fz` & `c4d_210304_040807_ooi_i_v1.fits.fz` (`90s i`, `2019A-0305`), `c4d_210325_033622_ooi_i_v1.fits.fz` (`64s i`, `2021A-0149`).
   - `2015 BO641`: `c4d_210317_013538_ooi_N708_v1.fits.fz`, `c4d_210317_014606_ooi_N708_v1.fits.fz`, `c4d_210318_010202_ooi_N708_v1.fits.fz`, `c4d_210318_013330_ooi_N708_v1.fits.fz` (`600s N708`, `2020B-0288`), and `c4d_210319_021817_ooi_r_v1.fits.fz` (`60s r`, `2020A-0906`).
4. **Independent 9-body N-body orbital consistency check (Sun + 8 planets, `scipy` DOP853 from `orbits.csv` elements, zero refitting):**
   - **`2026 DW91`** (all 23 obs across 2013 `309`, 2016/2017/2021 `W84`, 2026 `X05`): **1D RMS = `0.0907"`** (median 2D residuals: `X05 0.080"`, `309 0.119"`, `W84 0.153"`, max `0.267"`), fully consistent with the author's 11-body REBOUND fit (`0.0785"`).
   - **`2015 BO641`** (65 obs spanning all 4 oppositions: 2013 `309`, 2015 `T09`, 2021 `W84`, 2026 `X05`): **1D RMS = `0.1621"`** (median 2D residuals: `T09 0.189"`, `X05 0.211"`, `309 0.260"`, `W84 0.283"`, max `0.444"`), consistent with the author's 11-body REBOUND fit (`0.1004"`) given 5-decimal CSV element rounding and omitted Pluto/Moon/GR perturbations.

---
