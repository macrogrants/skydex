---
id: tess-northern-equatorial-kilonova-limit
name: "TESS 22-Sector Northern & Equatorial Kilonova Null Search (234,845 GLADE+ Galaxy-Sectors)"
short_description: "22 untouched Northern/Equatorial TESS sectors (234,845 galaxy-sectors, 4,000 inj): 0 KNe, R_KN < 8.08e3 Gpc^-3 yr^-1"
subtitle: "22 untouched TESS sectors (S14–26, S40–48) · 234,845 GLADE+ galaxy-sectors · 4,000 real-pixel injections · R_KN < 8.08×10^3 Gpc^-3 yr^-1"
claim: "A GPU whole-CCD TESS full-frame-image kilonova search across 22 untouched Northern and Equatorial sectors (S14–S26 and S40–S48; 345 OK CCDs, 100% sector-disjoint from the 18-sector 79k-galaxy Southern search and Cycle 7–8 / South CVZ searches) covering 234,845 on-chip GLADE+ galaxy-sectors (166,287 unique galaxies at 3 <= d_L <= 150 Mpc; 16,297.6 raw galaxy-years; 3,307.4 efficiency-weighted galaxy-years) finds zero surviving kilonova candidates after automated GPU/2D-cutout vetting, external catalog cross-matching, and forensic audit of all 5 catalog-clean automated survivors. Calibrated end-to-end with 4,000 real-pixel AT2017gfo injections (71.4% all-veto recovery at 40 Mpc and 20.4% at 80 Mpc in the 10x sweep) while blindly recovering 30 contemporaneous ZTF transients/variables, 29 AAVSO VSX variables, 5 moving asteroids, and 3 known 2020 supernovae (SN 2020fqv, SN 2020ftl, SN 2020cxd), the combined null bounds the AT2017gfo-like volumetric kilonova rate at 90% C.L. to R_KN < 8.08×10^3 Gpc^-3 yr^-1 (galaxy-weighted MWEG normalization) and R_KN < 1.95×10^4 Gpc^-3 yr^-1 (direct sky-volume integration)."
claim_type: null-result
status: candidate
kind: kilonova-search
hunt: kilonovae-in-tess
uat:
  - "Transient sources"
  - "Transient detection"
  - "Neutron stars"
  - "Time domain astronomy"
  - "Supernovae"
moving: false
discoverer: "Brian Jordan (@bcjordan)"
discovered_date: "2026-12-21"
viewer: figure
images:
  figure: findings/assets/tess-northern-equatorial-kilonova-limit/figure.webp
  figure_caption: "(a) End-to-end recovery efficiency for 4,000 real-pixel AT2017gfo injections across 40–160 Mpc (71.4% all-veto at 40 Mpc in the 10x sweep). (b) 20-sector 10x vetting funnel reducing 207,791 GLADE+ galaxy-sectors and 90,004 raw triggers to 59 automated survivors, 5 catalog-clean triggers, and 0 kilonovae. (c) Positive astrophysical controls blindly recovered across the 22 sectors (30 ZTF transients/variables, 29 VSX variables, 5 asteroids, 3 known 2020 SNe). (d) Combined 22-sector 90% C.L. AT2017gfo-like rate limits (< 8.08×10^3 galaxy-weighted, < 1.95×10^4 direct Gpc^-3 yr^-1) compared with prior TESS limits, ZTF, and GWTC-4.0."
  crosshair: false
  scale_label: "TESS 22-sector Northern/Equatorial kilonova search efficiency, funnel, controls, and rate bounds"
coords: null
identifiers:
  - "SN 2020ftl"
  - "SN 2020cxd"
  - "ZTF21abkoccb"
  - "ZTF20aaesjgj"
  - "ZTF20aakkscg"
  - "ZTF18aawncji"
summary_rows:
  - label: untouched footprint
    value: "22 sectors (S14–26, S40–48) · 345 OK CCDs"
    dim: "234,845 GLADE+ galaxy-sectors (166,287 unique galaxies, 3–150 Mpc; 0% overlap with S1–12/27–30/67–69/96)"
  - label: exposure
    value: "16,297.6 raw · 3,307.4 eff. gal-yr"
    dim: "40,251 galaxy-sectors <= 60 Mpc; 100,090 <= 100 Mpc (2-hr stacked cadence)"
  - label: real-pixel injections
    value: "4,000 AT2017gfo (71.4% at 40 Mpc)"
    dim: "3,040 in 10x sweep (20.4% at 80 Mpc, 1.1% at 120 Mpc) + 960 in S22–23 pilot"
  - label: positive controls
    value: "30 ZTF · 29 VSX · 5 asteroids · 3 SNe"
    dim: "Includes SN 2020fqv (SNR 182.9), SN 2020ftl (49.3), SN 2020cxd (19.6), ZTF21abkoccb (14.6)"
  - label: R_KN (90% C.L.)
    value: "< 8.08×10^3 (MWEG) · < 1.95×10^4 (direct)"
    dim: "Gpc^-3 yr^-1 (0 kilonovae; 5/5 catalog-clean survivors rejected on gap/drift/variable forensics)"
reproduce:
  command: "python3 findings/code/tess-northern-equatorial-kilonova-limit/reproduce.py"
  files:
    - path: findings/code/tess-northern-equatorial-kilonova-limit/reproduce.py
      label: "Pure-stdlib verification of 22-sector coverage, 4,000-injection curve, funnel, and R_KN bounds"
    - path: findings/code/tess-northern-equatorial-kilonova-limit/summary.json
      label: "22-sector footprint, exposure, positive control counts, and combined 90% C.L. rate limits"
    - path: findings/code/tess-northern-equatorial-kilonova-limit/injection_efficiency.csv
      label: "End-to-end real-pixel AT2017gfo recovery at 40, 80, 120, and 160 Mpc"
    - path: findings/code/tess-northern-equatorial-kilonova-limit/vetting_funnel.csv
      label: "Stage-by-stage 20-sector 10x automated and forensic rejection counts"
    - path: findings/code/tess-northern-equatorial-kilonova-limit/clean_survivors_audit.csv
      label: "Forensic rejection ledger for all 5 catalog-clean automated survivors"
    - path: findings/code/tess-northern-equatorial-kilonova-limit/rate_limits.csv
      label: "Pilot (S22–23), 10x (20 sectors), and combined 22-sector <VT> and R_KN bounds"
  repo: null
  data_inputs: "Public NASA TESS calibrated FFIs (_ffic.fits) streamed ephemerally from AWS S3 stpubdata across Sectors 14–26 and 40–48 (345 OK CCDs), GLADE+ (VizieR VII/291/gladep, 3 <= d_L <= 150 Mpc, dec >= -20 deg), ZTF ALeRCE, AAVSO VSX, Gaia DR3, and IMCCE SkyBoT."
credit:
  observed_by: "NASA TESS Mission (MAST / AWS S3 stpubdata calibrated FFIs); GLADE+ catalog"
  measured_by: "Brian Jordan (@bcjordan), with AI-assisted GPU FFI pipeline and forensic vetting"
  found_by: "Brian Jordan (@bcjordan), with AI-assisted analysis"
data:
  survey: "TESS FFIs; GLADE+"
  release: "TESS Cycle 2 (S14–S26, 30-min) and Cycle 4 (S40–S48, 10-min) FFIs; GLADE+ v1"
  usage_rules: "Public archival NASA TESS FFIs and GLADE+ catalog; derived summary tables and figures only."
known_check:
  date: "2026-12-21"
  sources:
    - "Prior Skydex kilonovae-in-tess entries (tess-ffi-79k-glade-galaxies-kilonova-null S1–6/9–12/27–30/67–69/96; tess-cycle78-228gal S87–109; tess-cvz-extended S56–98; tess-1230-uncovered-galaxies)"
    - "ZTF ALeRCE broker (60 arcsec), AAVSO VSX (60 arcsec), VizieR B/sn, Gaia DR3 (G < 13.5, 42 arcsec), IMCCE SkyBoT (5 arcmin)"
  result: "100% sector-disjoint from the 18-sector 79k-galaxy Southern search and Cycle 7–8 / South CVZ searches. Zero kilonovae survive; 30 ZTF transients/variables, 29 VSX variables, 5 asteroids, and 3 known 2020 SNe are recovered as positive controls."
reported_to: "not yet"
---

## Plain-language summary

Merging neutron stars produce brief optical glows called kilonovae that fade within days and could appear in NASA TESS full-frame images even when gravitational-wave detectors are offline. Searching 22 untouched Northern and Equatorial TESS sectors spanning 234,845 galaxy-sectors recovers 30 ZTF transients and 3 known supernovae as controls but finds zero kilonovae, tightening the TESS-only AT2017gfo-like rate bound below 8,080 events per cubic gigaparsec per year.

## Introduction

Prior entries in the `kilonovae-in-tess` hunt searched either small targeted galaxy lists (`25–1,230` galaxies) or Southern/Cycle 7–8 sectors (`tess-ffi-79k-glade-galaxies-kilonova-null` covered `S1–6, S9–12, S27–30, S67–69, S96`). Here we execute a complementary whole-CCD GPU search across 22 untouched Northern and Equatorial sectors (`S14–S26` in Cycle 2 and `S40–S48` in Cycle 4), calibrated end-to-end with 4,000 real-pixel AT2017gfo synthetic injections.

## Methods

We projected `166,287` unique GLADE+ galaxies (`VII/291/gladep`, $3 \le d_L \le 150\text{ Mpc}$, $\delta \ge -20^\circ$) onto exact mid-sector WCS footprints across `352` CCDs (`345` OK CCDs + `7` empty/southern-edge CCDs in `S42–S44`), deduplicating per `2×2` pixel cell to yield `234,845` galaxy-sectors (`27,054` in the `S22–S23` pilot + `207,791` in the 20-sector 10× sweep; `16,297.6` raw galaxy-years). Approximately `97,000` calibrated FFIs (`_ffic.fits`) were streamed ephemerally via AWS S3 HTTP Range requests, stacked to `2 hr` cadence (`stride=4` for 30-min Cycle 2; `stride=12` for 10-min Cycle 4), and matched-filtered on NVIDIA T4 GPUs (`6,632 LC/s`).

In the 20-sector 10× sweep, built-in automated GPU and `9×9` 2D-cutout vetoes (`ccd_cluster < 8`, `nb4/peak >= 0.35` RTS hot-pixel gate, `dip <= 0.45` dipole gate, `cutout_snr >= 4.0`, `pos/rev >= 1.05` Earthshine-ramp gate, `pos/neg >= 1.5`, flare/FWHM, pixel motion `< 0.85 px`) were applied identically to real targets, inverted/time-reversed negative controls, and `3,040` real-pixel AT2017gfo injections ($M_{T,\text{peak}} = -15.85$, Villar et al. 2017 two-component decay, $\sigma = 0.85\text{ px}$ PSF; plus `960` injections in `S22–S23`). Surviving triggers were cross-matched against `B/sn`, AAVSO VSX (`60"`), Gaia DR3 $G < 13.5$ (`42"`), ZTF ALeRCE (`60"`), and IMCCE SkyBoT (`5'`), followed by forensic light-curve and `9×9` pixel-cutout inspection of all catalog-clean survivors.

## Results

Negative controls confirmed symmetric instrumental background (`91,150` inverted-flux and `90,542` time-reversed raw triggers vs. `90,004` forward triggers in the 20-sector sweep), of which automated vetoes removed `99.934%` — leaving just `59` automated survivors (`0.028%` survivor rate, `15×` cleaner than the pilot). Cross-matching blindly recovered **30 contemporaneous ZTF transients/variables** (including SN Ia candidate `ZTF21abkoccb` at `SNR = 14.55`, `ZTF20aaesjgj` at `19.40`, `ZTF20aakkscg` at `17.66`, dwarf nova `ZTF18aawncji` at `15.67`), **29 VSX variables**, and **5 moving asteroids**, alongside **SN 2020fqv** (`SNR = 182.9`), **SN 2020ftl** (`49.3`), and **SN 2020cxd** (`19.6`) in `S22–S23`. All **5 catalog-clean survivors** failed forensic light-curve/cutout audit: three straddled or ramped into mid-sector downlink gaps (`s0026-4-2 / 1028650`, `s0016-3-2 / 1260`, `s0024-1-3 / 1058159`), one was a 9-day monotonic background drift (`s0014-4-4 / 2306280`), and one was a periodic `1.25–1.5 d` foreground variable near a $G=15.17$ star (`s0048-4-1 / 1031392`).

| Sample | OK CCDs | Galaxy-Sectors | Raw Gal-Yr | Eff. Gal-Yr | Direct $\langle VT \rangle_{\text{eff}}$ ($\text{Gpc}^3\,\text{yr}$) | $R_{\text{KN}}$ 90% C.L. Direct ($\text{Gpc}^{-3}\,\text{yr}^{-1}$) | $R_{\text{KN}}$ 90% C.L. MWEG ($\text{Gpc}^{-3}\,\text{yr}^{-1}$) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S22–23 Pilot (2 sectors) | 32 | 27,054 | 1,868.1 | 643.7 | $2.055 \times 10^{-5}$ | $< 1.12 \times 10^{5}$ | $< 4.15 \times 10^{4}$ |
| 10× Sweep (20 sectors) | 313 | 207,791 | 14,429.5 | 2,663.7 | $9.760 \times 10^{-5}$ | $< 2.36 \times 10^{4}$ | $< 1.00 \times 10^{4}$ |
| **Combined 22 Sectors** | **345** | **234,845** | **16,297.6** | **3,307.4** | **$1.181 \times 10^{-4}$** | **$< 1.95 \times 10^{4}$** | **$< 8.08 \times 10^{3}$** |

End-to-end 10× real-pixel AT2017gfo recovery (all automated vetoes applied) is **71.4%** (`543/760`) at `40 Mpc` ($m_T = 17.16$), **20.4%** (`155/760`) at `80 Mpc` ($18.67$), **1.1%** (`8/760`) at `120 Mpc` ($19.55$), and **0.0%** (`0/760`) at `160 Mpc` ($20.17$).

## Discussion

Three caveats bound the interpretation. First, tightening the automated 2D cutout-SNR ($\ge 4$) and dipole/ramp gates cut false positives by `15×` while lowering `80 Mpc` recovery from `59.2%` (pilot) to `20.4%` (10×); both curves are folded explicitly into the efficiency-weighted galaxy-years (`3,307.4 gal-yr`). Second, external catalog-matching losses (e.g., an unassociated kilonova projected within `42"` of a $G < 13.5$ star) and human visual losses on the final 5-object audit are small compared to the ~10× distance-dependent photometric roll-off, though unmodeled in the automated injection curve. Third, the MWEG normalization (`< 8.08×10^3 Gpc^-3 yr^-1`) accounts for local galaxy overdensity within `100 Mpc`, whereas direct sky-volume integration gives a conservative `< 1.95×10^4 Gpc^-3 yr^-1`; both remain roughly an order of magnitude above untriggered ZTF bounds (`< 900 Gpc^-3 yr^-1`) and the GWTC-4.0 BNS rate (`7.6–250 Gpc^-3 yr^-1`). Combining our 22 Northern/Equatorial sectors with the disjoint 18 Southern sectors (`tess-ffi-79k-glade-galaxies-kilonova-null`) and Cycle 5–8 sectors would push TESS-only kilonova constraints toward $\sim 3\times 10^3\text{ Gpc}^{-3}\,\text{yr}^{-1}$.
