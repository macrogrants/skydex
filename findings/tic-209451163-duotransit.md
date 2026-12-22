---
id: tic-209451163-duotransit
name: TIC 209451163 duotransit candidate
short_description: "Possible 2.5 Earth-radius planet around a red dwarf 43 pc away, seen as two matching dips five years apart"
subtitle: "~2.5 R⊕ candidate around an M dwarf (T = 10.5, 43 pc) · two 5-hour dips 1854.695 d apart (TESS sectors 30 and 97) · 13 periods allowed, 60 to 1855 d"
claim: "TIC 209451163, a red dwarf at 43 pc, shows two matching 1.7 ppt, 5-hour dips 1854.695 days apart in TESS sectors 30 and 97, consistent with an unconfirmed transiting planet of about 2.5 Earth radii on an orbit of about 60 days or longer."
claim_type: new discovery
status: candidate
kind: exoplanet-transit-candidate
uat:
  - Exoplanets
  - Transit photometry
  - M dwarf stars
  - Mini Neptunes
moving: false
discoverer: "Wentao Li (@VictorLiwentao)"
discovered_date: "2026-12-21"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 120
  survey: auto
  blink_surveys: ["dss2", "unwise"]
  scale_label: null
  figure: null
  figure_caption: null
coords:
  ra_deg: 45.690007
  dec_deg: -34.506678
  epoch_mjd: null
identifiers:
  - TIC 209451163
  - Gaia DR3 5050955383470408320
  - 2MASS J03024559-3430241
  - UCAC3 111-6851
summary_rows:
  - label: dips
    value: "BJD 2459124.784 (S30) · 2460979.479 (S97)"
    dim: "±0.007 d · ±0.009 d · 1854.695 ± 0.011 d apart"
  - label: depth · duration
    value: "1690 ± 120 ppm · about 5.1 h"
    dim: "S30 1562 ± 160 ppm · S97 1818 ± 181 ppm; red-noise-corrected S/N about 5 to 6 each"
  - label: size
    value: "~2.5 R⊕ (Rp/R★ ≈ 0.041)"
    dim: "for R★ = 0.564 R☉ (TIC v8.2), no limb-darkening correction"
  - label: allowed periods
    value: "59.8, 68.7, 74.2, 84.3, 109.1, 168.6, 185.5, 206.1, 370.9, 463.7, 618.2, 927.3 or 1854.7 d"
    dim: "59.8 d and 84.3 d are disfavoured at 2.1σ and about 2.6σ by poor-quality data; the 74.2 d test is inconclusive"
  - label: starlight received
    value: "0.84 to 0.45 of Earth's for 69 to 109 d"
    dim: "±22%; much less for longer periods"
  - label: host
    value: "M dwarf · Teff 3827 ± 157 K · T = 10.5 · 43 pc"
    dim: "Active: flares, ~13.8 d rotation · Gaia RUWE 1.16 (DR3) · DR4 RV scatter at noise level"
  - label: known check
    value: "Not a TOI, CTOI or confirmed-planet host"
    dim: "Both dips are in one raw, unvetted public signal table (see Discussion)"
viewer_data:
  export_pill: "~2.5 R⊕ · two dips 1855 d apart · P 60 to 1855 d"
  plot:
    mode: scatter
    title: "Both dips, baseline-divided TESS 2-minute flux, 20-minute bins"
    x_label: "Hours from mid-dip"
    y_label: "Relative flux (ppt)"
    y_ref: 0
    series: [{"label": "Sector 30 (Oct 2020)", "color": "#64748b", "style": "points", "points": [[-12.83, 0.6, 0.48], [-12.5, -0.05, 0.26], [-12.17, 0.09, 0.37], [-11.83, -0.34, 0.58], [-11.5, -0.12, 0.35], [-11.17, -0.15, 0.42], [-10.83, 0.01, 0.47], [-10.5, 0.42, 0.41], [-10.17, 0.59, 0.32], [-9.83, 0.79, 0.36], [-9.5, -0.11, 0.31], [-9.17, -0.17, 0.45], [-8.83, 0.26, 0.65], [-8.5, 0.05, 0.42], [-8.17, 0.3, 0.63], [-7.83, 0.39, 0.3], [-7.5, -0.25, 0.36], [-7.17, -0.93, 0.42], [-6.83, -0.55, 0.48], [-6.5, -0.59, 0.48], [-6.17, 0.1, 0.43], [-5.83, 0.05, 0.41], [-5.5, -0.02, 0.35], [-5.17, -0.4, 0.38], [-4.83, -0.53, 0.18], [-4.5, -0.59, 0.49], [-4.17, 0.38, 0.36], [-3.83, 0.41, 0.32], [-3.5, -0.04, 0.31], [-3.17, 0.35, 0.36], [-2.83, 0.95, 0.28], [-2.5, 0.4, 0.53], [-2.17, -1.08, 0.44], [-1.83, -0.27, 0.34], [-1.5, -1.97, 0.38], [-1.17, -1.66, 0.53], [-0.83, -1.02, 0.41], [-0.5, -1.17, 0.59], [-0.17, -1.91, 0.45], [0.17, -1.52, 0.31], [0.5, -1.79, 0.36], [0.83, -1.18, 0.54], [1.17, -1.35, 0.33], [1.5, -0.92, 0.43], [1.83, -1.66, 0.6], [2.17, -0.81, 0.51], [2.5, 0.57, 0.46], [2.83, -0.56, 0.54], [3.17, -0.28, 0.38], [3.5, -0.53, 0.34], [3.83, 0.37, 0.36], [4.17, 0.42, 0.39], [4.5, -0.1, 0.49], [4.83, -0.17, 0.33], [5.17, 0.38, 0.48], [5.5, -0.22, 0.54], [5.83, 0.88, 0.39], [6.17, 0.68, 0.44], [6.5, -0.08, 0.29], [6.83, 0.36, 0.46], [7.17, 0.44, 0.64], [7.5, 0.35, 0.33], [7.83, -0.17, 0.46], [8.17, -0.2, 0.38], [8.5, 0.21, 0.43], [8.83, -0.19, 0.5], [9.17, -0.86, 0.34], [9.5, -0.26, 0.34], [9.83, -0.22, 0.36], [10.17, 0.07, 0.35], [10.5, -0.62, 0.49], [10.83, -0.71, 0.29], [11.17, -0.21, 0.48], [11.5, 0.44, 0.36], [11.83, 0.62, 0.37], [12.17, 0.21, 0.32], [12.5, -0.1, 0.65], [12.83, 0.16, 0.47]]}, {"label": "Sector 97 (Oct 2025)", "color": "#2563eb", "style": "points", "points": [[-12.83, 0.02, 0.37], [-12.5, -0.24, 0.53], [-12.17, -0.06, 0.5], [-11.83, 0.24, 0.43], [-11.5, 0.25, 0.52], [-11.17, 0.0, 0.5], [-10.83, 0.24, 0.5], [-10.5, -0.26, 0.31], [-10.17, 0.71, 0.4], [-9.83, -0.47, 0.58], [-9.5, 0.15, 0.52], [-9.17, 0.33, 0.43], [-8.83, 0.32, 0.46], [-8.5, 0.45, 0.72], [-8.17, 0.16, 0.44], [-7.83, 0.44, 0.45], [-7.5, 0.12, 0.49], [-7.17, -1.26, 0.49], [-6.83, -0.17, 0.48], [-6.5, 0.46, 0.32], [-6.17, -0.45, 0.5], [-5.83, 0.22, 0.33], [-5.5, 0.81, 0.46], [-5.17, 0.51, 0.48], [-4.83, -0.15, 0.47], [-4.5, -0.2, 0.36], [-4.17, 0.1, 0.61], [-3.83, 0.94, 0.56], [-3.5, 0.46, 0.67], [-3.17, 0.24, 0.41], [-2.83, -0.19, 0.6], [-2.5, 0.16, 0.5], [-2.17, -0.86, 0.36], [-1.83, -1.11, 0.36], [-1.5, -1.56, 0.48], [-1.17, -1.84, 0.49], [-0.83, -1.24, 0.35], [-0.5, -0.83, 0.42], [-0.17, -2.04, 0.43], [0.17, -2.24, 0.34], [0.5, -1.74, 0.43], [0.83, -2.49, 0.52], [1.17, -1.88, 0.4], [1.5, -2.13, 0.41], [1.83, -0.54, 0.37], [2.17, -0.84, 0.62], [2.5, 0.45, 0.67], [2.83, -1.05, 0.36], [3.17, -0.14, 0.43], [3.5, -0.21, 0.64], [3.83, -0.46, 0.46], [4.17, -0.15, 0.53], [4.5, 0.76, 0.28], [4.83, -0.73, 0.62], [5.17, -0.49, 0.45], [5.5, -0.6, 0.36], [5.83, 0.22, 0.72], [6.17, -0.15, 0.64], [6.5, -0.12, 0.37], [6.83, -0.27, 0.5], [7.17, -0.18, 0.56], [7.5, -0.42, 0.4], [7.83, -0.56, 0.41], [8.17, 0.15, 0.49], [8.5, -0.17, 0.61], [8.83, 0.84, 0.48], [9.17, 0.73, 0.36], [9.5, 0.04, 0.44], [9.83, 0.31, 0.35], [10.17, -0.54, 0.41], [10.5, -0.03, 0.39], [10.83, 0.48, 0.37], [11.17, 0.12, 0.55], [11.5, -0.82, 0.37], [11.83, 0.24, 0.48], [12.17, 0.55, 0.47], [12.5, -0.3, 0.54], [12.83, -0.36, 0.35]]}]
reproduce:
  command: "python3 findings/code/tic-209451163-duotransit/analyze.py"
  files:
    - path: findings/code/tic-209451163-duotransit/analyze.py
      label: "Downloads the public data, measures both dips, lists allowed periods, writes results.json"
    - path: findings/code/tic-209451163-duotransit/results.json
      label: "Dip measurements, allowed periods and plotted points"
    - path: findings/code/tic-209451163-duotransit/flagged.py
      label: "Tests 63.955 d and 59.829 d in flagged data, with comparison stars on the same detector"
    - path: findings/code/tic-209451163-duotransit/flagged_results.json
      label: "Results of the flagged-data tests"
  repo: null
  data_inputs: "Public MAST SPOC 2-minute light curves (sectors 30, 31, 97, 105, 106, 107) and TESScut full-frame cutouts (sectors 3, 4)"
credit:
  observed_by: "NASA TESS (SPOC pipeline, via MAST)"
  measured_by: "Wentao Li, with AI assistance from Claude Opus 5.6 (Anthropic)"
  found_by: "Wentao Li (@VictorLiwentao), with AI assistance from Claude Opus 5.6 (Anthropic)"
data:
  survey: NASA TESS
  release: "SPOC 2-minute light curves, sectors 30, 31, 97, 105, 106, 107; full-frame images, sectors 3 and 4"
  usage_rules: "Public NASA archive data, no restriction on republication"
known_check:
  date: "2026-12-21"
  sources:
    - "ExoFOP-TESS TOI and CTOI lists and the target's ExoFOP page"
    - "NASA Exoplanet Archive confirmed-planet table"
    - "SPOC threshold-crossing events (none for this star)"
    - "AAVSO VSX (known rotating variable, no eclipses listed)"
    - "Skydex findings (repository checked 2026-12-21)"
    - "arXiv 2607.23781 and Zenodo community signal lists; GitHub exofinder and eumemic/exoplanets tables"
  result: "No planet or candidate claim found. Both dips do sit in eumemic/exoplanets all_signals.csv.gz as one raw entry at 29.914672 d, which fails that project's own cuts; TESS data rule that period out. VSX lists the star as a rotating variable (ASASSN-V J030245.62-343023.6, 13.802 d). SIMBAD did not answer, and the literature search was not exhaustive."
reported_to: "not yet"
---

## Plain-language summary

A red dwarf 43 parsecs away dimmed by the same small amount, for the same five hours, once in 2020 and once in 2025. That is what a planet about 2.5 times Earth's width on a long orbit would do, but two dips are not enough to prove it is there.

## Introduction

Few transiting planets with orbits longer than 60 days are known around nearby red dwarfs, because TESS usually sees them cross only once or twice. This star is bright enough for a third dip to be looked for from the ground.

## Methods

Single dips were searched for in TESS 2-minute light curves of 3,964 nearby red dwarfs, and matching dips on the same star were paired. The same search was run on upside-down light curves as a control. The pair on this star was then remeasured in corrected and raw flux, located on the pixels, and tested against every other TESS sector to see which periods survive. Two predicted dips fall in data flagged for scattered light, so those were tested against stars on the same detector.

## Results

| Quantity | Sector 30 | Sector 97 |
|---|---|---|
| Mid-time (BJD) | 2459124.784 ± 0.007 | 2460979.479 ± 0.009 |
| Depth, corrected flux | 1562 ± 160 ppm | 1818 ± 181 ppm |
| Depth, raw flux | 1649 ± 156 ppm | 1666 ± 185 ppm |
| Best-fit duration | 5.25 h | 5.0 h |

- **On the star.** Both dips fall within about 0.3 pixel of the target, and every Gaia neighbour within 4 pixels is rejected as the source.
- **Not shared.** The 46 to 48 comparison stars on the same detector show no matching dip, and there is no quality flag, pointing shift or background change.
- **No sign of a companion star** in Gaia astrometry or radial-velocity scatter.
- **Periods.** Thirteen remain. A 63.955-day orbit is ruled out at 4.1σ by the flagged sector 106 data. Those from 69 to 109 days would place the planet in the star's conservative habitable zone (about 0.26 to 0.94 of Earth's starlight), but at this size it is probably gas-rich rather than rocky.

## Discussion

- **The control was not empty.** For pairs lasting at least 2.8 hours without flares, the search found 1 real pair and 5 upside-down pairs (on 4 stars). Those 4 stars flare, ramp or are much noisier, but that judgement was made after seeing them.
- **Chance.** The estimated probability of two such dips by chance is 0.8 to 13% in corrected flux and 0.02 to 2% in raw flux. That is for this star alone and does not allow for picking it out of 3,964.
- **Star activity.** The star flares, and the sector 30 dip in corrected flux fits a single downward step almost as well as a transit.
- **Not done.** No high-resolution imaging, spectra, limb-darkened fit or false-positive probability exists yet.
- **Decisive test.** A third dip of 1.7 ppt at a predicted time. Mid-dip predictions (±16 min) include 26 December 2026 11:59 UT (84.3 d), 10 January 2027 09:02 UT (109.1 d), 19 January 02:31 UT (74.2 d) and 23 February 19:48 UT (68.7 d).

## Corrections

2026-12-22 — Named the AI model in the credit. The analysis and results are unchanged.
