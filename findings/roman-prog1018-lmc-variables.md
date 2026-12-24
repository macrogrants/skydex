---
id: roman-prog1018-lmc-variables
name: "Roman Program 1018 LMC Variables: Two Short-Period Pulsator Candidates and Two Eclipsing-Binary Period Refinements"
short_description: "Two unconfirmed Roman LMC delta Scuti candidates and two Program 1006 eclipsing-binary period refinements"
claim: "Combined archival Roman WFI (Programs 1018 and 1006) analysis reporting two unconfirmed amplitude-modulated LMC short-period pulsator candidates seen in three Roman epochs (WFI13-083136 at 52.20 min; WFI08-060166 at 62.75 min) and two eclipsing-binary period refinements crediting Prashanth BN (WFI05-017523 constrained to P = 19.760 d / N; WFI08-039894 doubled from 8.73 h to 17.41 h via 22 sigma L2 depth alternation)."
claim_type: "archival candidate"
kind: "variable-star-candidate"
batch_count: 4
uat:
  - "Delta Scuti variable stars"
  - "Eclipsing binary stars"
  - "Large Magellanic Cloud"
  - "Time series analysis"
moving: false
discoverer: "Rohan Bhatt (@risingmoonscholar)"
discovered_date: "2026-12-22"
viewer: "figure"
images:
  cutout: "findings/assets/roman-prog1018-lmc-variables/cutout.webp"
  cutout_label: "2x2 Roman WFI F146 L2 stack mosaic (2.75 arcsec per tile, detector orientation)"
  crosshair: false
  fov_arcsec: 5.5
  survey: "auto"
  scale_label: "0.5 arcsec"
  figure: "findings/assets/roman-prog1018-lmc-variables/hero.webp"
  figure_caption: "Quad-panel verification figure for two unconfirmed LMC delta Scuti candidates (WFI13-083136, WFI08-060166) and two Program 1006 eclipsing-binary period refinements (WFI05-017523, WFI08-039894)."
coords:
  ra_deg: 80.448659
  dec_deg: -69.375858
  epoch_mjd: 61374.0
identifiers:
  - "Roman WFI13-083136 (Program 1018)"
  - "Roman WFI08-060166 (Program 1018)"
  - "Roman WFI05-017523 / Zenodo 10.5281/zenodo.25406915 star_id 302"
  - "Roman WFI08-039894 / Zenodo 10.5281/zenodo.25322565 star_id 1562"
  - "Gaia DR4 4658270646812932992"
  - "OGLE-III lmc100.2-46182"
summary_rows:
  - label: "WFI13-083136"
    value: "52.20 min"
    dim: "Unconfirmed candidate; 3.15% +/- 0.11% (S/N 28.4), 3 Roman epochs"
  - label: "WFI08-060166"
    value: "62.75 min"
    dim: "Unconfirmed candidate; 2.19% +/- 0.10% (S/N 22.0), 3 Roman epochs"
  - label: "WFI05-017523"
    value: "19.760 d / N"
    dim: "Refinement of Prashanth BN (Zenodo 25406915 star 302); 17 allowed N"
  - label: "WFI08-039894"
    value: "17.41 +/- 0.02 h"
    dim: "Refinement of Prashanth BN (Zenodo 25322565 star 1562); 2x 8.73 h (22 sigma L2)"
  - label: "SIMBAD status"
    value: "No match within 8.2 arcsec (4/4)"
    dim: "IDIA TAP 10 arcsec cone (2026-12-23T04:06:59Z); 3 unrelated OGLE long-period variables at 8.20 to 9.65 arcsec"
reproduce:
  command: "python3 -I findings/code/roman-prog1018-lmc-variables/verify_roman_lmc.py"
  files:
    - path: "findings/code/roman-prog1018-lmc-variables/verify_roman_lmc.py"
      label: "Standalone pure-stdlib verification script (all 4 targets)"
    - path: "findings/code/roman-prog1018-lmc-variables/results.json"
      label: "Self-contained light curves, phase folds, and metrics for all 4 targets"
    - path: "findings/code/roman-prog1018-lmc-variables/owed_checks.json"
      label: "External catalog check log (SIMBAD cone results, completed checks and deferred notes)"
  data_inputs: "NASA/STScI Roman Space Telescope public commissioning Programs 1018 (F146) and 1006 (8 filters) via MAST; prior catalogs Zenodo 10.5281/zenodo.25378230, 10.5281/zenodo.25406915, and 10.5281/zenodo.25322565."
credit:
  observed_by: "NASA/STScI Nancy Grace Roman Space Telescope Commissioning Programs 1018 and 1006"
  measured_by: "Rohan Bhatt (@risingmoonscholar)"
  found_by: "Rohan Bhatt (@risingmoonscholar); prior binary discoveries by Prashanth BN (Zenodo 25406915, 25322565); P-L reference by Wilson Ching Wai Fung (Zenodo 25378230)"
data:
  survey: "Nancy Grace Roman Space Telescope WFI"
  release: "MAST Public Commissioning Data (Programs 1018 and 1006)"
  usage_rules: "Public non-embargoed MAST archive data."
known_check:
  date: "2026-12-23"
  sources:
    - "SIMBAD (IDIA TAP mirror, 10 arcsec cone)"
    - "NED (10 arcsec cone, 2026-12-24)"
    - "Gaia DR4 vari_summary (2026-12-24)"
    - "MAST CAOM HST and JWST images (2 arcsec cone, 2026-12-24)"
    - "VizieR (CfA mirror)"
    - "AAVSO VSX"
    - "OGLE-III and OGLE-IV"
    - "MACHO and EROS-2"
    - "Gaia DR3 and DR4"
    - "HST HSC v3"
    - "Skydex"
    - "Zenodo"
  result: "Live SIMBAD 10 arcsec cone search via IDIA TAP mirror (2026-12-23T04:06:59Z): no SIMBAD match within 8.2 arcsec of any of the 4 targets. Three unrelated OGLE long-period variables lie inside the cones: LMC-LPV-45948 (8.88 arcsec) and LMC-LPV-46075 (9.65 arcsec) from WFI13-083136, and LMC-LPV-43967 (8.20 arcsec) from WFI05-017523. WFI08-060166 and WFI08-039894 have no SIMBAD object within 10 arcsec. WFI05-017523 matches Prashanth BN Zenodo 25406915 star 302 at 0.010 arcsec and WFI08-039894 matches Prashanth BN Zenodo 25322565 star 1562 at 0.008 arcsec. Gaia DR4 vari_summary (2026-12-24): no row for the Gaia source of WFI05-017523, and no Gaia source within 1.6 arcsec of the other three targets. NED (2026-12-24): only unclassified infrared survey sources within 10 arcsec, the nearest 2.5 arcsec away. MAST CAOM (2026-12-24): no HST or JWST image within 2 arcsec of any target."
reported_to: "not yet"
---

## Plain-language summary
We present a unified archival analysis of four faint Large Magellanic Cloud (LMC) variable stars in NASA Roman Space Telescope Programs 1018 (F146) and 1006 (8 filters): two unconfirmed amplitude-modulated short-period pulsator candidates seen in three Roman epochs (`WFI13-083136`, `WFI08-060166`) and two eclipsing-binary period refinements (`WFI05-017523`, `WFI08-039894`) building on discoveries by Prashanth BN. Live 10 arcsec IDIA TAP cone queries show no SIMBAD match within 8.2 arcsec of any target.

## Summary of Targets

| Target | ICRS (RA, Dec) | F146 | Period / Constraint | Amplitude / Depth | Credit & Status | SIMBAD (10" cone) |
|---|---|---|---|---|---|---|
| WFI13-083136 | 80.4591165, -69.7727845 | 22.39 | 52.20 min (0.870 h); Nov 17 52.33 min; P1006 52.26 min | 3.15% +/- 0.11% (S/N 28.4) | Unconfirmed candidate; P-L ref Wilson Ching Wai Fung (`10.5281/zenodo.25378230`) | None within 8.8"; OGLE LPVs at 8.88" and 9.65" |
| WFI08-060166 | 80.5134963, -69.1721922 | 22.35 | 62.75 min (1.046 h); Nov 17 64.20 min; P1006 61.79 min | 2.19% +/- 0.10% (S/N 22.0); P1006 0.013 +/- 0.002 (S/N 5.9) | Unconfirmed candidate; refs Fung (`roman-1018-lmc-dsct`) & `roman-lmc-short-period-variable-candidates` | None within 10" |
| WFI05-017523 | 80.2092650, -69.3389595 | 20.73 | P = 19.760 d / N (17 allowed N; baseline 19.7599 d) | L4 5.91% +/- 0.09% (L2 5.76%); T14 4.87 h, T23 1.94 h | Refinement of Prashanth BN (`10.5281/zenodo.25406915`, star 302) | None within 8.2"; OGLE LPV at 8.20" |
| WFI08-039894 | 80.6127588, -69.2194973 | 21.86 | 17.41 +/- 0.02 h (0.7254 d; 2x published 8.73 h) | L4 40.32%, 35.42%, 39.89% (L2 diff 22 sigma) | Refinement of Prashanth BN (`10.5281/zenodo.25322565`, star 1562) | None within 10" |

## Methods and Verification
We analyzed Program 1018 L4 PSF light curves (2026-11-29 to 2026-11-30, 21.206 h, N = 638 to 646; 2026-11-17, N = 171 to 214), independent L2 aperture photometry, pixel-level centroid regression, and 8-filter Program 1006 L2 photometry (2026-11-09 to 2026-11-10). Variable flux localizes on-star within 0.5 to 6.0 mas (0.004 to 0.055 px) with zero response at Gaia DR4 neighbors. Live SIMBAD 10 arcsec queries via IDIA TAP (2026-12-23T04:06:59Z) show no SIMBAD match within 8.2 arcsec of any target; three unrelated OGLE long-period variables lie 8.20 to 9.65 arcsec away. All checks are logged in `owed_checks.json`.

Three owed checks were run on 2026-12-24. Gaia DR4 `vari_summary` has no row for the Gaia source of WFI05-017523 (4658270646812932992), and no Gaia source lies within 1.6 arcsec of the other targets. NED lists only unclassified infrared survey sources within 10 arcsec, the nearest 2.5 arcsec away. MAST holds no HST or JWST image within 2 arcsec of any target.

## Unconfirmed Multi-Epoch Pulsator Candidates
- **WFI13-083136** (`80.4591165, -69.7727845`, F062 - F158 = -0.63): Seen in three Roman epochs at 52.20 min (0.870 h; Nov 17 52.33 min; P1006 52.26 min), with amplitude declining across visit thirds (4.17%, 3.74%, 1.50%; L2 doublet 53.21 and 51.70 min) and surviving a free mod-108 dither model. A Gaia DR4 VARIABLE star (G = 17.76, LPV probability 0.58) lies 2.49 arcsec away with zero template response. Its color and F146 magnitude sit between the fundamental and first-overtone LMC delta Scuti P-L ridges of Wilson Ching Wai Fung (`10.5281/zenodo.25378230`, Skydex `roman-1018-lmc-dsct`), noting 0.870 h lies slightly below its 0.92 h limit. It is a probable multi-mode LMC delta Scuti or SX Phoenicis candidate (an AM CVn or ultracompact binary reading is not supported). Nearest Skydex neighbor: distinct star `RLMCV 13-066389` (1.107 h, 3.36 arcsec away).
- **WFI08-060166** (`80.5134963, -69.1721922`, F062 - F158 = -0.52): Seen in three Roman epochs at 62.75 min (1.046 h; Nov 17 64.20 min; Program 1006 61.79 min, semi-amplitude 0.013 +/- 0.002 at S/N 5.9). Its amplitude triples across the main visit (1.00% to 3.31%), explaining its omission from fixed-coherence cuts in `roman-lmc-short-period-variable-candidates`, while Fung's `roman-1018-lmc-dsct` did not scan WFI08; observed F146 = 22.35 matches Fung's 22.36 fundamental P-L prediction. A brighter Gaia DR4 VARIABLE star (G = 18.71, ellipsoidal probability 0.82 in one classifier) lies 1.65 arcsec away; pixel regression places the variable flux on WFI08-060166 with zero response at the neighbor, but the 0.091 px x-centroid uncertainty is the weakest point of this case. Follow-up is needed to confirm both candidates.

## Program 1006 Eclipsing-Binary Period Refinements
- **WFI05-017523** (`80.2092650, -69.3389595`): Credits Prashanth BN (`10.5281/zenodo.25406915`, star 302). A second eclipse in Program 1006 (MJD 61354.3280, depth 5.27% +/- 0.17%) 19.7599 +/- 0.0020 d before Program 1018 (MJD 61374.0879) constrains P = 19.760 d / N across 17 allowed N. Some exclusions are soft, and 2026-11-17 exclusions rely on Prashanth BN's Zenodo light curve; future epochs would further prune N.
- **WFI08-039894** (`80.6127588, -69.2194973`): Credits Prashanth BN (`10.5281/zenodo.25322565`, star 1562). Alternating eclipse depths (L4: 40.32% +/- 0.24%, 35.42% +/- 0.23%, 39.89% +/- 0.25%, 16.5 sigma; L2: 22 sigma) plus Program 1006 (28 orbits) resolve the half/double ambiguity from 8.73 h to 17.41 +/- 0.02 h (0.7254 d; spacings 8.706 and 8.713 h in Prog 1018, 8.46 and 8.88 h in sparser Prog 1006). Multi-band colors (3 exposures per filter) are scattered by eclipses.

## Corrections

- **2026-12-24.** The first version called all four targets SIMBAD "CLEAR" within 10 arcsec, but three unrelated OGLE long-period variables lie 8.20 to 9.65 arcsec away. The page, check log and verifier now say "no SIMBAD match within 8.2 arcsec". Added Gaia DR4 `vari_summary`, NED and MAST results. No measurement changed.
