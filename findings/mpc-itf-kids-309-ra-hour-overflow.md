---
id: mpc-itf-kids-309-ra-hour-overflow
name: "MPC ITF KiDS/VST (MPC 309) RA Hour-Overflow & Silent -165° Wrap"
short_description: "110,196 KiDS (MPC 309) records in live MPC ITF have shifted RA hours (16,840 silently -165°), 100% reversible"
subtitle: "Live MPC ITF audit · 110,196 / 149,164 MPC 309 obs shifted by half-exposure · 25,826 / 25,826 (100.00%) recovered"
claim: "A full-catalog audit of all 8,932,813 lines (8,891,925 optical astrometric lines) in the Minor Planet Center Isolated Tracklet File (itf.txt.gz, 2026-12-19) reveals 93,371 syntactically impossible RA/Dec records across 8 stations, of which 93,356 (99.984%) belong to a single 2017 KiDS/VST submission at MPC station 309 (submission_id 2017-03-27T09:55:14.000_0000CruR, tags M000000-M002816) where adding filter-specific half-exposure times to fused DD.ddddddHH strings corrupted RA_h modulo 100 (+67h in g, +33h in r, +76h in u, +89h in i). Because +89 mod 100 = -11 wraps past 100 for true RA_h >= 11, an additional 16,840 i-band lines pass 00 <= RA_h <= 23 syntax checks while sitting -11h (-165 deg) from their true sky positions, bringing total corrupted station 309 records to 110,196 across 2,661 M###### tags (73.88% of station 309). Inverting the exact formula against 20,000 ESO/KiDS OmegaCAM exposure headers recovers 25,826 / 25,826 (100.00%) matched observations (including 16,600 / 16,600 silently wrapped i-band, vs 0 / 16,600 raw) inside the 1 deg x 1 deg VST field of view (median 0.40 deg, max 0.71 deg), and live MPC WAMO queries on 2026-12-21T08:52:54Z confirm the corrupted records remain active in status I."
claim_type: catalog-audit
status: candidate
kind: astrometric-calibration-audit
uat:
  - "Astrometry"
  - "Solar system astronomy"
  - "Catalogs"
  - "Minor planets"
moving: false
discoverer: "Brian Jordan (@bcjordan)"
discovered_date: "2026-12-21"
viewer: figure
identifiers:
  - "MPC 309 ITF KiDS"
  - "ITF M000065"
  - "ITF M000406"
  - "ITF M002728"
  - "ITF M002816"
images:
  figure: findings/assets/mpc-itf-kids-309-ra-hour-overflow/kids_309_ra_corruption_bands.png
  figure_caption: "Printed RA_h (00-99) for 110,196 MPC 309 KiDS lines by filter: g (+67h), r (+33h), u (+76h), i (+89h / -11h wrap)."
  crosshair: false
  scale_label: "MPC 309 (VST/KiDS) RA_h overflow audit and 100.00% ESO OmegaCAM inversion proof"
  cutout_label: "Filter-specific RA_h overflow bands (110,196 obs) and ESO OmegaCAM tile recovery (25,826 / 25,826)"
  cutouts:
    - src: findings/assets/mpc-itf-kids-309-ra-hour-overflow/kids_309_ra_corruption_bands.png
      label: "110,196 MPC 309 M###### observations shifted by filter half-exposure (93,356 overt RA_h >= 24; 16,840 silently wrapped -165° in i)"
    - src: findings/assets/mpc-itf-kids-309-ra-hour-overflow/kids_309_inversion_proof.png
      label: "Inversion proof vs ESO OmegaCAM headers: 25,826 / 25,826 (100.00%) recover inside 1° FoV (median 0.40°, max 0.71°)"
summary_rows:
  - label: affected records
    value: "110,196 / 149,164 MPC 309 obs (73.88%)"
    dim: "2,661 M###### tags (1.239% of the 8.89M-line optical MPC ITF)"
  - label: silent corruption
    value: "16,840 i-band obs wrapped to 00-12h"
    dim: "Pass 00 <= RA_h <= 23 syntax checks while displaced -11h (-165°)"
  - label: root-cause formula
    value: "DD.ddddddHH + EXPTIME/(2*86400)"
    dim: "g: +67h (180s), r: +33h (360s), u: +76h (250s), i: +89h / -11h (240s)"
  - label: inversion proof
    value: "25,826 / 25,826 (100.00%) in 1° FoV"
    dim: "16,600 / 16,600 silent i-band recovered (0 / 16,600 raw); max 0.71°"
  - label: live status
    value: "Confirmed live in MPC WAMO (2026-12-21)"
    dim: "168/168 sampled 309 obs & 6/6 non-309 stations live in status I"
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: "Public MPC itf.txt.gz (https://www.minorplanetcenter.net/iau/ITF/itf.txt.gz, 2026-12-19), live MPC WAMO API (https://data.minorplanetcenter.net/api/wamo, 2026-12-21T08:52:54Z), and public ESO VST/OmegaCAM KiDS exposure headers."
credit:
  observed_by: "ESO VLT Survey Telescope (VST) / OmegaCAM — Kilo-Degree Survey (KiDS) Solar System Survey (Mahlke et al. 2018, A&A 610, A21)"
  measured_by: "KiDS Solar System Survey pipeline; Minor Planet Center (MPC ITF / WAMO)"
  found_by: "Brian Jordan (@bcjordan), with AI-assisted automated catalog-audit scripts"
data:
  survey: "Minor Planet Center Isolated Tracklet File (ITF) & ESO VST/OmegaCAM KiDS"
  release: "MPC itf.txt.gz (2026-12-19, 8,932,813 lines); live MPC WAMO API (2026-12-21T08:52:54Z); ESO KiDS exposure metadata"
  usage_rules: "Public archival astrometry (MPC ITF / WAMO) and public ESO/KiDS exposure metadata; no proprietary pixels republished."
known_check:
  date: "2026-12-21"
  sources:
    - "MPC Isolated Tracklet File (itf.txt.gz, 2026-12-19)"
    - "Live MPC WAMO API (2026-12-21T08:52:54Z)"
    - "ESO VST/OmegaCAM KiDS exposure headers (20,000 frames)"
    - "Skydex existing findings (mpc-itf-stripe82-ra-reflection)"
  result: "Confirmed live and unpatched in MPC WAMO (168/168 sampled station 309 observations in status I; 6/6 queried non-309 stations live in status I); distinct from the MPC 705 Stripe 82 RA reflection."
reported_to: "not yet"
---

## Plain-language summary

Over 110,000 asteroid observations from the Kilo-Degree Survey (KiDS, MPC station `309`) sitting in the Minor Planet Center's live Isolated Tracklet File have corrupted Right Ascension hours caused by a string-formatting bug when converting exposure start times to midpoints. Because the `i`-band shift wraps past 100, 16,840 observations look syntactically valid (`00–12h`) while sitting 165° away from their true sky positions—making the entire batch unlinkable, yet 100.00% reversible with a single closed-form formula.

## Introduction

The Minor Planet Center Isolated Tracklet File (ITF) aggregates nearly 9 million unlinked Solar System observations used by global orbit-linking pipelines. Following the discovery of systematic RA reflections in SDSS Stripe 82 (`MPC 705`), we audited every optical astrometric line in the live ITF for syntactically impossible and silently wrapped coordinates.

## Methods

We scanned all `8,932,813` lines (`8,891,925` optical astrometric lines after excluding `40,888` `s`/`v` continuation lines) of `itf.txt.gz` (2026-12-19) for invalid sexagesimal RA/Dec fields. For station `309` (`149,164` lines), we tested the exact midpoint-overflow hypothesis—adding `EXPTIME / (2 * 86400)` to the fused 11-character token `DD.ddddddHH` (cols 24–34, where a 6-decimal fractional day abuts the 2-digit RA hour with no space) and formatting as `%.8f`—by subtracting `EXPTIME / (2 * 86400)` and cross-matching `25,826` records against `20,000` public ESO/KiDS OmegaCAM exposure headers (`1° × 1°` FoV). Live database persistence was checked via a single batched query to the MPC WAMO API on `2026-12-21T08:52:54Z`.

## Results

Across the entire ITF, `93,371` lines (`1.050%`) have syntactically impossible RA/Dec across `8` observatories; `93,356` (`99.984%`) come from one KiDS submission at station `309` (`2017-03-27T09:55:14.000_0000CruR`, `M000000`–`M002816`, observed `2011-08-26` to `2016-07-20`, associated with Mahlke et al. 2018), while all `38,968` non-`M######` station `309` lines are clean. Including `16,840` silently wrapped `i`-band lines (`+89 mod 100 ≡ -11h = -165°`), **100% of all `110,196` `M######` lines** (`2,661` tags; `73.88%` of station `309`) are corrupted. Inverting `DD.ddddddHH - EXPTIME / (2 * 86400)` recovers **`25,826 / 25,826` (`100.00%`)** matched observations inside `1°` of the OmegaCAM tile center (median `0.40°`, max `0.71°`—the exact `1° × 1°` FoV corner), including **`16,600 / 16,600`** silently wrapped `i`-band lines (`0 / 16,600` raw).

| KiDS Filter | `EXPTIME` | Half-Exp (days) | `ΔRA_h (mod 100)` | Total Lines | Overt (`RA_h >= 24`) | Silent (`00–12h`, `-165°`) | Printed `RA_h` |
| :---: | ---: | :---: | :---: | ---: | ---: | ---: | :---: |
| `g` | 180 s | `0.00104167` | `+67` | 43,653 | 43,653 | 0 | `67..90` |
| `r` | 360 s | `0.00208333` | `+33` | 41,507 | 41,507 | 0 | `33..56` |
| `i` | 240 s | `0.00138889` | `+89` (`-11`) | 19,958 | 3,118 | **16,840** | `00..12`, `89..99` |
| `u` | 250 s | `0.00144676` | `+76` | 5,078 | 5,078 | 0 | `78..99` |
| **Total** | — | — | — | **110,196** | **93,356** | **16,840** | `00..12`, `33..99` |

Live MPC WAMO queries (`2026-12-21T08:52:54Z`) confirmed `168 / 168` sampled station `309` observations across all four bands remain active in status `I`. Only `15` other syntax-corrupted lines exist in the entire remaining `8.74M`-line ITF across `7` stations: 8-decimal day overflows into `RA_h` at `470` (`5` lines, `/9230`) and `381` (`2` lines, `TMG0026`), uncarried `Dec_s = 60.0` at `T09` (`4`), `F51` (`1`), and `N57` (`1`), `Dec_m = 81` at `T14` (`1`, `JMRDS32`), and a missing decimal point (`39 8`) at `947` (`1`, `BCH0108`, stranded since `2004-03-29`). All `6 / 6` WAMO-queryable non-`309` stations remain live in status `I` (`/9230 470` was rejected by WAMO's `trkSub` parser due to its leading `/`).

## Discussion

Two caveats govern downstream repair. First, on wrapped `i`-band lines, the carry past `100` also incremented the 6th decimal place of the day by `+1e-6` (`+0.0864 s`), which is automatically corrected by subtracting `EXPTIME / (2 * 86400)` from the full fused `DD.ddddddHH` token before restoring the midpoint time. Second, each `M######` tag contains `15–50` lines (median `42`, cap `50`) bundling multiple distinct moving objects observed at identical epochs (e.g., `M000065` mixes `10` distinct sources at `2012 02 15.148055`), so full recovery into linkable tracklets requires object-level splitting after `RA_h` restoration. A clean next step is verifying the repaired astrometry directly against KiDS single-epoch catalogs or raw OmegaCAM WCS headers before submitting any correction to the MPC.
