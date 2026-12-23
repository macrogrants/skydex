---
parent: ngc300-c5-fading-source
id: spitzer-jwst-muse-xagb-audit
title: "16-yr Spitzer light curve, 7-band JWST, and VLT/MUSE refute failed SN: dusty x-AGB/Mira (L_bol ~ 9.7e3 Lsun)"
kind: follow-up
author: "Joshua Wolk (@WoshuaJolk)"
date: "2026-12-23"
summary: "Independent JWST PSF photometry confirms the 5.9x F150W drop, while 59 Spitzer mosaics (2003–2019), VLT/MUSE (2023), and full 0.6–24 um SED integration (L_bol = 9,653 Lsun, <=15,670 Lsun) refute a massive-star failed SN and identify a dusty x-AGB/Mira variable."
images:
  figure: findings/followups/ngc300-c5-fading-source/assets/spitzer-jwst-muse-xagb-audit/diagnostic.webp
  figure_caption: "Top-left: 2023 VLT/MUSE I and 2025/2026 JWST F150W & F360M cutouts (c5 red, 0.71\" SE C-AGB neighbor cyan). Top-right: 16-year Spitzer IRAC1/2 light curve (2003–2019) vs 2026 JWST F360M pair sum. Bottom-left: Frame-tied Spitzer centroid vs flux anti-correlation proving c5 drives the mid-IR variability since 2003. Bottom-right: Full 0.6–24 um SED vs CCSN RSG floor, M31-2014-DS1, and N6946-BH1."
evidence:
  - label: "16-yr Spitzer deblending (2003–2019)"
    value: "Across 59 IRSA SHA mosaics (SSTSL2 J005512.04-374405.0), frame-tied centroids sit at s = +0.237 ± 0.088\" (IRAC1, 67% c5) and +0.098 ± 0.075\" (IRAC2, 86% c5) along the 0.711\" c5→SE axis. Brighter flux pulls centroids onto c5 (IRAC1 rho = −0.714, p = 0.0004; IRAC2 rho = −0.564, p = 0.0147), proving c5 was already a bright dusty MIR variable in Nov 2003 (peaking 2011–2014, fading 2018–2019)."
  - label: "Independent 7-band JWST & 2023 VLT/MUSE"
    value: "Simultaneous empirical PSF photometry confirms the 5.90x F150W drop (1.989 → 0.337 uJy; 6 controls = 1.004 ± 0.020) and adds 2026 F187N (1.31 ± 0.24 uJy) and F335M (19.10 ± 0.10 uJy). The 2026 F360M pair sum (56.56 uJy) matches the 2003–2019 Spitzer IRAC1 median (55.35 uJy). Public 2023-08-19 VLT/MUSE IFU confirms c5 was already faint (V > 24.27 AB 3σ, I = 24.40 ± 0.35 AB)."
  - label: "Bolometric luminosity vs failed-SN floor"
    value: "At d = 1.93 Mpc, 2026 JWST fits an 809 ± 13 K dust shell (L_NIR = 3,246 Lsun) and full 0.6–24 um integration gives L_bol = 9,653 Lsun (M_bol = −5.22), with a strict 100%-Spitzer upper bound of <= 15,670 Lsun (M_bol >= −5.75) — 2.2–3.6x below the ~8 Msun CCSN RSG floor (35,000 Lsun) and 6–26x below M31-2014-DS1 / N6946-BH1."
reproduce:
  command: "uv run --with astropy --with numpy --with scipy --with matplotlib --with pillow --with requests python3 findings/followups/ngc300-c5-fading-source/code/spitzer-jwst-muse-xagb-audit/audit.py"
  data_inputs: "IRSA Spitzer SHA (59 IRAC1–4 & MIPS24 maic.fits mosaics, 2003–2019), MAST JWST/NIRCam PID 9320 & 10046 mosaics (7 bands incl. F187N & F335M), ESO VLT/MUSE datacube ADP.2023-08-31T16:17:32.584, VISTA/VHS, HST HSC v3, and SEIP/VizieR catalogs."
  files:
    - path: findings/followups/ngc300-c5-fading-source/code/spitzer-jwst-muse-xagb-audit/audit.py
      label: "End-to-end live-archive forensic audit and verification script"
    - path: findings/followups/ngc300-c5-fading-source/code/spitzer-jwst-muse-xagb-audit/results.json
      label: "Machine-readable verified measurements, control tests, and archive outputs"
---

- **Target:** `c5` (`RA = 13.8001418°`, `Dec = -37.7346935°`, ICRS), projected on NGC 300 (`d = 1.93 Mpc`, `DM = 26.43 mag`), paired at `0.711″` SE (`PA = 135.6°`) with a red neighbor (`13.8003166°, -37.7348382°`).
- **Overall Forensic Verdict:** **WEAKENED**
  - **Observational fading measurements:** **CONFIRMED** (JWST F150W 5.90× drop independently verified against 6 local controls at `1.004 ± 0.020`; optical faintness independently extended to 2023-08-19 VLT/MUSE).
  - **Failed supernova / direct-collapse black hole candidacy:** **REFUTED** (bolometric luminosity is 2.2–3.6× below the ~8 $M_\odot$ core-collapse threshold and 6–26× below M31-2014-DS1 / N6946-BH1; source was already heavily dust-enshrouded and variable in Spitzer 2003–2019 with no bolometric collapse).
  - **Resolved physical classification:** **Luminous dusty extreme-AGB (x-AGB) / carbon-Mira or R CrB-like dust-obscuration variable star in NGC 300**, paired `0.71″` (~6.7 pc projected) from a second variable carbon-rich AGB star.

---

## 1. Catalog Novelty & Archival Inventory

- **Mid-IR prior catalog ID:** Unresolved pair is cataloged in NED and IRSA SEIP (`slphotdr4`) as **`SSTSL2 J005512.04-374405.0`** (`0.245″` from `c5`, `0.479″` from the SE neighbor; `I1 = 53.27 ± 0.41 µJy`, `I2 = 55.19 ± 0.73 µJy`, `I3 = 80.20 ± 2.48 µJy`, `I4 = 179.18 ± 3.80 µJy`) and in Khan et al. (2015, `J/ApJS/219/42/psc`) as source `#112233` (`0.41″`).
- **Optical / NIR prior catalogs:**
  - **HST HSC v3:** `MatchID 64020960` (`0.01″`; `F606W = 23.585 AB`, `F814W = 22.445 AB`, Vega `I = 22.02`, `M_I = -4.41`, just `0.36 mag` above the NGC 300 TRGB).
  - **VISTA VHS (2013-12-12, 6 months pre-HST):** Detected in ESO Phase 3 catalogs (`ADP.2016-10-06T13:39:47.380` / `.352`) at `13.800279°, -37.734808°` (`0.57″` from `c5`, `0.15″` from SE neighbor) with `J = 19.84 ± 0.14` Vega and `Ks = 17.95 ± 0.15` Vega (`J - Ks = +1.89`), confirming the SE neighbor already dominated `J/Ks` (~80%) 6 months before HST 2014.
  - **Foreground & transient checks:** **Gaia DR3** clear to `5.27″` (`G = 20.37`); **AllWISE** clear to `6.64″`; **SIMBAD, AAVSO VSX, TNS** have no individual variable/transient entry at `c5`.
- **Newly audited public datasets missed in the original finding:**
  1. **59 Spitzer/IRAC1–4 & MIPS24 `maic.fits` mosaics (2003–2019)** via IRSA SHA SIA.
  2. **2023-08-19 VLT/MUSE optical IFU datacube** (`ADP.2023-08-31T16:17:32.584`, `2542 s`, `4750–9350 Å`) via ESO SODA cutout.
  3. **2026-11-30 JWST/NIRCam `F187N` and `F335M`** (PID 10046 public mosaics) via MAST HTTP byte-range extraction.
  4. **2026-11-25 JWST/MIRI `F770W/F1000W/F1130W/F2100W`** (PID 10046) verified via MAST byte-range reads: `c5` falls just outside the rotated MIRI footprint (`valid_frac = 0.00`).

---

## 2. Independent Photometry Verification (JWST + VLT/MUSE)

### 2.1 Seven-Band JWST/NIRCam Multi-Source Empirical PSF Photometry

Using empirical PSFs built from 7–15 isolated field stars per cutout and simultaneous 4-source linear PSF fitting (`c5`, `0.71″` SE neighbor, `0.78″` NE star, `0.78″` W star) on MAST `i2d` mosaics:

| Epoch & Band | $\lambda$ (µm) | `c5` PSF (µJy) | `c5` AB | SE Neigh PSF (µJy) | SE Neigh AB | Pair Sum (µJy) | Original `c5` (µJy) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2025-11-18 F150W | 1.50 | `1.989 ± 0.022` | 23.15 | `11.287 ± 0.023` | 21.27 | 13.28 | 1.908 |
| 2025-11-18 F277W | 2.77 | `19.207 ± 0.073` | 20.69 | `22.170 ± 0.074` | 20.54 | 41.38 | 18.17 |
| 2026-11-30 F150W | 1.50 | `0.337 ± 0.026` | 25.08 | `17.472 ± 0.026` | 20.79 | 17.81 | 0.313 |
| **2026-11-30 F187N** *(new)* | 1.87 | `1.314 ± 0.240` | 23.60 | `28.374 ± 0.241` | 20.27 | 29.69 | — |
| 2026-11-30 F300M | 3.00 | `13.339 ± 0.117` | 21.09 | `21.952 ± 0.118` | 20.55 | 35.29 | 11.89 |
| **2026-11-30 F335M** *(new)* | 3.35 | `19.104 ± 0.104` | 20.70 | `32.280 ± 0.105` | 20.13 | 51.38 | — |
| 2026-11-30 F360M | 3.60 | `23.541 ± 0.138` | 20.47 | `33.018 ± 0.138` | 20.10 | **56.56** | 20.67 |

Key findings from JWST:
- **F150W 5.90× fade verified:** `F(2026)/F(2025) = 0.1696` (`Δm = +1.93 mag`), while **6 local field control stars** give `1.0040 ± 0.0203`.
- **SE neighbor is ALSO a variable carbon-rich AGB star:** It brightened by **+55%** (`1.548×`) in `F150W` over the same year and displays a deep `3.0 µm` `C₂H₂ + HCN` absorption dip (`F300M = 22.0` vs `F335M = 32.3` and `F360M = 33.0 µJy`).
- **`c5` F187N & F335M:** `F187N = 1.31 ± 0.24 µJy` matches the power-law continuum (`1.09 µJy`) with no strong Pa$\alpha$ emission excess; `F300M -> F335M -> F360M` rises smoothly (`13.3 -> 19.1 -> 23.5 µJy`), and `2026 F300M (13.3 µJy) < 2025 F277W (19.2 µJy)` indicates either ~3 µm fading or a 3.1 µm molecular band.
- **Pair sum at 3.6 µm (`56.56 µJy`)** matches the 2003–2019 Spitzer IRAC1 median (`55.35 µJy`) to within 2%.

### 2.2 2023-08-19 VLT/MUSE Optical IFU Photometry

Registered to 83 HST DOLPHOT stars (`FWHM = 1.28″–1.35″`), with all field stars other than `c5` and the SE neighbor subtracted prior to joint linear PSF fitting:
- **MUSE V (4900–7000 Å, nebular lines masked):** `c5 = -0.65 ± 0.24 µJy` (non-detection, 3σ limit `> 24.27 AB`, ≥ 0.7 mag fainter than 2014 HST `23.59 AB`); SE neighbor detected at `2.04 ± 0.24 µJy` (`23.12 AB`, brightened from 2014 `24.79 AB`).
- **MUSE I (7150–9200 Å):** `c5 = +0.63 ± 0.22 µJy` (`24.40 AB`, **~2.0 mag / 6× fainter** than 2014 HST `3.82 µJy / 22.45 AB`); SE neighbor bright at `3.96 ± 0.22 µJy` (`22.41 AB`).
- Confirms `c5` was optically faint in **Aug 2023**, bridging the 2018–2019 FORS2 and 2026 Roman/JWST epochs.

---

## 3. 16-Year Spitzer Mid-IR History (2003–2019) & Astrometric Deblending

Differential aperture photometry (normalized to 4 unsaturated local control stars with `2.8–6.7%` RMS) and frame-tied astrometric centroiding across all 59 valid `maic.fits` mosaics (`25 IRAC1, 25 IRAC2, 3 IRAC3, 3 IRAC4, 3 MIPS24`) decisively resolve the Spitzer attribution question:

1. **Static centroid proves `c5` dominates at 4.5 µm:** Projecting the frame-tied Spitzer centroid onto the unit vector from `c5` (`s = 0.00″`) to the SE neighbor (`s = +0.711″`):
   - **IRAC1 (3.6 µm):** `s = +0.237 ± 0.088″`, `orth = -0.044″` $\implies$ **`c5` contributes ~67%** of the 3.6 µm flux.
   - **IRAC2 (4.5 µm):** `s = +0.098 ± 0.075″`, `orth = -0.002″` $\implies$ **`c5` contributes ~86%** of the 4.5 µm flux (already locked within `0.12″` of `c5` in **Nov 2003**!).
2. **Flux-vs-centroid anti-correlation proves `c5` drives the 2003–2019 mid-IR variability:**
   - **IRAC1 (`n = 20` clean astrometric epochs):** Spearman $\rho = -0.714$ ($p = 0.0004$), Pearson $r = -0.654$ ($p = 0.0017$).
   - **IRAC2 (`n = 18` clean astrometric epochs):** Spearman $\rho = -0.564$ ($p = 0.0147$), Pearson $r = -0.548$ ($p = 0.0187$).
   - Whenever the total flux brightens, the centroid pulls onto `c5`; whenever it fades, the centroid shifts back toward the SE neighbor.
3. **16-year mid-IR light curve:**
   - **2003–2007 (pre-HST, 7–11 yr earlier):** Already bright and steeply rising into the MIR: `I1 = 54.1 µJy`, `I2 = 53.2 µJy`, `I3 = 69–91 µJy`, `I4 = 120–166 µJy`, `MIPS24 ≈ 310 ± 65 µJy`.
   - **2011–2014 (peak):** Brightened to `I1 = 65.3 µJy` (max `70.2 µJy`), `I2 = 59.8–67.1 µJy`, **coinciding with the 2014-06-30 HST bright optical state**.
   - **2015–2019 (decline + 2017 bump):** Declined to `I1 = 54.2 µJy`, `I2 = 44.5 µJy` (min `40.2 µJy` in Nov 2019, with a bump to `57.3 µJy` in Sep 2017), **coinciding with the 2018–2019 FORS2 optical faint state**.
   - Lomb-Scargle shows broad multi-year/long-period power (`~410–1030 d`, FAP `~0.02–0.10`), consistent with long-period Mira / episodic dust-shell modulation, though sparse pre-2014 sampling precludes a unique period.

---

## 4. Astrophysical Verdict: Why Failed SN Is Refuted and Dusty x-AGB / Mira Fits Completely

At `d = 1.93 Mpc`:
- **2026 JWST 5-band warm-dust blackbody fit (`1.50–3.60 µm`):** $T_{\rm dust} = 809 \pm 13\text{ K}$, $L_{\rm NIR} = 3{,}246\,L_\odot$ ($\log L = 3.51$, $M_{\rm bol} = -4.04$).
- **Realistic full `0.6–24 µm` SED integration** (2026 JWST + 80% Spitzer 4.5–8 µm + 50% MIPS24 + cold tail): **$L_{\rm bol} = 9{,}653\,L_\odot$ ($\log L/L_\odot = 3.98$, $M_{\rm bol} = -5.22$)**.
- **Strict upper bound** (simultaneously attributing 2014 optical + 2025 NIR + **100%** of Spitzer 4.5–24 µm to `c5`): **$L_{\rm bol} \le 15{,}670\,L_\odot$ ($\log L/L_\odot \le 4.20$, $M_{\rm bol} \ge -5.75$)**.

| Source / Population | $L_{\rm bol}$ ($L_\odot$) | $\log(L/L_\odot)$ | $M_{\rm bol}$ | Match to `c5`? |
|---|---:|---:|---:|---|
| **`c5` realistic full SED (`d = 1.93 Mpc`)** | **9,650** | **3.98** | **-5.22** | — |
| **`c5` strict upper bound (100% Spitzer)** | **$\le$ 15,670** | **$\le$ 4.20** | **$\ge$ -5.75** | — |
| LMC / NGC 300 dusty x-AGB / C-Mira stars | 4,000–25,000 | 3.6–4.4 | -4.3 to -6.2 | **Exact match** ($T_{\rm d} \sim 800\text{ K}$, $M_{[3.6]} = -8.74$) |
| Paczyński AGB luminosity limit | 55,000 | 4.74 | -7.10 | 3.5–5.7× brighter than `c5` |
| Minimum CCSN RSG progenitor (~8 $M_\odot$) | 35,000 | 4.54 | -6.60 | **2.2–3.6× brighter than `c5` max** |
| M31-2014-DS1 (failed SN candidate) | 100,000 | 5.00 | -7.76 | **6–10× brighter than `c5`** |
| N6946-BH1 (failed SN candidate) | 250,000 | 5.40 | -8.76 | **16–26× brighter than `c5`** |

**Conclusion:** Every single observable—`2014` optical brightness just `0.36 mag` above the TRGB, a pre-existing `2003–2007` rising mid-IR dust shell (`[3.6]-[8.0] ~ +2.8`), `16-year` Spitzer mid-IR variability (`±27%` at 4.5 µm) correlated with the `2014` optical peak and `2018–2019` fading, a `2025–2026` 5.9× `F150W` drop with a persistent `809 K` `23.5 µJy` 3.6 µm counterpart, a bolometric luminosity of `~1.0 × 10⁴ L_sun` (`≤ 1.57 × 10⁴ L_sun`), and a twin variable C-rich AGB neighbor `0.71″` away—identifies `c5` as a **normal dusty extreme-AGB / carbon-Mira or R CrB-like variable star in NGC 300**, **not** a massive-star failed supernova or direct-collapse black hole.

---

## 5. Follow-Up Readiness & Recommendation

- **Not recommended** for failed-supernova or high-priority exotic-transient follow-up; the finding's score/ceiling (`ceiling 96`) should be revised downward to reflect a resolved dusty AGB variable rather than a failed-SN candidate.
- If spectroscopic confirmation of carbon- vs oxygen-rich dust chemistry is desired, the **already-scheduled proprietary JWST/NIRCam epochs from GO-9320** (4 epochs in MJD 61208–61211, `F150W/F277W`) will automatically populate the 2026 light curve upon public release and test for Mira periodicity; a single JWST NIRSpec Prism (`1–5 µm`) spectrum would directly separate `3.1 µm C₂H₂+HCN` (C-Mira / R CrB) from `H₂O/CO` (O-rich OH/IR).
