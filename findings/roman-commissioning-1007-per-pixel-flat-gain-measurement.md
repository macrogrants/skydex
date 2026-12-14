---
id: roman-commissioning-1007-per-pixel-flat-gain-measurement
name: "Roman commissioning: program 1007 per-pixel flat-gain residual reproducibility (single night)"
short_description: "Per-pixel flat residuals per (filter,detector) vs pointing-difference noise, split-half/shuffle controls in 1007"
claim: "Per-pixel flat-field gain residuals are measured in Roman commissioning program 1007 (single night 2026-11-14/15; 8 filters) from masked L2 pixels, in rules frozen 2026-12-14 before any per-pixel statistic. The program 1007 population is 544 exposures (136 visits = 17 pointings x 8 filters); the frozen sample pixel-reads the same 64 exposures (8 filters x pointings [0,5,11,16] x repeats 2,3; 1152 detector-exposures; 144 (filter,detector) groups, all 18 detectors) used for the published large-scale measurement, whose estimator this work extends to single pixels. Per detector-exposure the scalar level and plane are removed (128-px block-median plane, the published 1007 source mask: bbox+2 for every source, mag<19 discs in the bright variant only), a fractional residual is formed at every pixel, residuals are averaged per pixel in the detector frame, and the resulting map is high-passed against its own 128-px block medians so scales at and above 128 px — the observable of the published large-scale entry — are removed by construction. SINGLE-NIGHT LIMIT (stated wherever the result is quoted): 1007 sampled here is one night, so no cross-night or date-split reproducibility exists; the primary split is the POINTING split (early pointings [0,5] vs late [11,16]), the secondary split is a frozen stratified random split-half, the co-pointed repeat split (repeat 2 vs 3) is descriptive only and cannot by itself separate detector-fixed from sky-fixed structure, and detector-vs-sky attribution rests on the pointing changes (roll span 0.78 deg whole sample, about 0.34 deg per filter). Reproducibility is also tested against 20 spatial pixel-shuffle realisations per group, cross-detector and cross-filter controls, a 180-degree rotation control and a bright-mask variant; a white per-pixel pattern of RMS 5e-3 planted through a dedicated re-read pass tests recovery. RESULT: 0 of 144 groups meet the frozen measurable validity rule (at least 80 percent of pixels valid in both pointing halves with at least 3 of 4 exposures per half), so no group is classed reproducible or non-reproducible under the frozen gates; the per-group amplitudes, noise floors and correlations tabulated for all 144 groups are the measurement, and on their valid pixels no group approaches the frozen gates (largest excess groups: F184_wfi18 (excess 44.5e-3, r_point 0.045); F184_wfi15 (excess 41.9e-3, r_point 0.035); F184_wfi03 (excess 41.5e-3, r_point 0.031)). Median per-pixel high-pass RMS over all 144 groups (measurable subset empty) is 125e-3 against a median pointing-difference noise floor of 121e-3 (median excess 28.2e-3; per-group 2x floors 71.9 to 364e-3), with median pointing correlation 0.0283 and median random-split correlation 0.0515. Any passing group is reported as a CANDIDATE reproducible per-pixel flat residual (candidate residual pixel-sensitivity systematic; additive defect structure is not separated from multiplicative gain by this estimator); no astrophysical claim is made, no source is claimed, and no cause is attributed beyond the named controls. Scoped disjoint from the published large-scale sky-flat measurement for this program (128-px block and arcminute scales only) and from the per-amplifier segment-step census for this program (128-column channel steps from block grids); the sub-128-px per-pixel reproducibility in program 1007 was unmeasured in the index checked 2026-12-14."
claim_type: measurement
status: candidate
kind: per-pixel-flat-gain-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-1007-per-pixel-flat-gain-measurement/fig_rms_split.png
    label: "A amplitude vs noise floor. B pointing r vs shuffle. C random-split r vs pointing r."
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-commissioning-1007-per-pixel-flat-gain-measurement/fig_rms_split.png
  figure_caption: "(A) Real per-pixel high-pass RMS vs the pointing-difference noise floor per (filter,detector) group; stars mark groups passing all frozen gates. (B) Pointing early-vs-late correlation against its spatial-shuffle p95, with the frozen r>=0.5 line. (C) Stratified random-split correlation against pointing correlation. Program 1007 here is a single night, so the split is a pointing split, not a date split."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI 1007 per-pixel flat-gain measurement (144 groups, single night)
summary_rows:
- label: Sample measured
  value: "144 (filter,detector) groups; 0 measurable, 144 unmeasurable"
  dim: "64 exposures pixel-read from the 544-exposure program 1007 population (8 filters x pointings [0,5,11,16] x repeats 2,3; single night 2026-11-14/15); 1152 detector-exposures range-read, all 18 detectors"
- label: Groups passing ALL frozen gates
  value: "0 of 144 groups measurable (frozen validity rule); 0 reproducible"
  dim: "candidate reproducible per-pixel flat residuals: none"
- label: Gate singles among measurable
  value: "n/a (no measurable groups; gate singles over all groups are in tables.txt)"
  dim: "frozen gates: A_pix > 2x pointing-difference floor; r_point >= 0.5 and > shuffle p95; r_rand >= 0.5; bright ratio >= 0.5 and r_point_bright >= 0.5"
- label: Pixel-level verification
  value: "no finalists (0 measurable groups)"
  dim: "independent per-pixel median estimator (different clip, 256-px plane, 64-px high-pass); n/a (no finalists or none passed)"
- label: Median per-pixel amplitude
  value: "125 x1e-3 fractional high-pass RMS"
  dim: "median pointing-difference noise floor 121 x1e-3; median excess 28.2 x1e-3; largest excess groups: F184_wfi18 (excess 44.5e-3, r_point 0.045); F184_wfi15 (excess 41.9e-3, r_point 0.035); F184_wfi03 (excess 41.5e-3, r_point 0.031)"
- label: Pointing split-half reproducibility
  value: "median r_point 0.0283"
  dim: "early pointings [0,5] vs late [11,16] per-pixel high-pass maps (single night; no date split exists), clipped at 5 robust sigma"
- label: Random split-half reproducibility
  value: "median r_rand 0.0515"
  dim: "stratified random halves (one repeat per pointing in each half, frozen seed 20261214); median co-pointed repeat correlation (descriptive, not a gate) 0.0515"
- label: Per-group detection floors
  value: "2x noise floor 71.9 to 364 x1e-3 (median 242)"
  dim: "these are the stated sensitivity limits on any pointing-reproducible per-pixel RMS in this single-night sample"
- label: Large-scale identity pilot
  value: "A8 14.75915e-3 (published 14.75915e-3), r_split 0.659358 (published 0.659358), cross-valid bins 64/64; identity PASS"
  dim: "recomputed from stored 32x32 block grids; published large-scale values are quoted, not re-measured as a headline"
- label: Planted recovery
  value: "corr 0.999 amplitude ratio 1 [PASS]"
  dim: "white per-pixel pattern RMS 5e-3 added to every frame of F146_wfi07 in a dedicated re-read pass"
- label: Shuffle calibration
  value: "20 spatial pixel-shuffle realisations per group"
  dim: "permuted pointing-early high-pass values vs pointing-late map; median and p95 tabulated per group"
- label: Single-night splits (stated limit)
  value: "pointing split [0,5] vs [11,16] primary; repeat split descriptive"
  dim: "program 1007 sampled here is one night (2026-11-14/15); cross-night reproducibility cannot be tested; roll span 0.78 deg whole sample, about 0.34 deg per filter"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1007; data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1007 (single night 2026-11-14/15)
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Per-group per-pixel high-pass flat RMS (fractional x1e-3) against the pointing-difference noise floor"
  plot:
    mode: points
    x_label: "group index in sorted (filter,detector) order among measurable groups"
    y_label: "A_pix (fractional x1e-3)"
    series:
    - label: "per-group per-pixel high-pass RMS A_pix (third value is the noise floor)"
      color: "#2471a3"
      points:
      - [1, 152.2, 148.6]
      - [2, 132.7, 129.1]
      - [3, 137.8, 133.7]
      - [4, 142, 138.9]
      - [5, 129.8, 126.1]
      - [6, 128.9, 125]
      - [7, 122.7, 119.2]
      - [8, 120, 115.9]
      - [9, 129.3, 125.1]
      - [10, 135, 131.4]
      - [11, 129.6, 125.7]
      - [12, 130.8, 127.6]
      - [13, 140.8, 137.5]
      - [14, 130.7, 126.7]
      - [15, 128.4, 124.2]
      - [16, 124.7, 120.8]
      - [17, 117.9, 114.9]
      - [18, 131.6, 125.7]
      - [19, 164.1, 160.3]
      - [20, 136.9, 133.3]
      - [21, 145.7, 141.6]
      - [22, 144.3, 141.5]
      - [23, 134.6, 130.9]
      - [24, 138.9, 134.8]
      - [25, 130.1, 126.4]
      - [26, 129.6, 125.2]
      - [27, 133.3, 129.3]
      - [28, 143.8, 140.2]
      - [29, 136.7, 132.7]
      - [30, 133.8, 130.9]
      - [31, 149.8, 146.4]
      - [32, 134, 130.1]
      - [33, 138.2, 133.7]
      - [34, 133.2, 129.1]
      - [35, 124.4, 121.3]
      - [36, 134.3, 128.4]
      - [37, 146.1, 143]
      - [38, 128.4, 125.3]
      - [39, 135.8, 132.1]
      - [40, 133.8, 131.3]
      - [41, 125.2, 122]
      - [42, 130.5, 126.7]
      - [43, 118.6, 115.5]
      - [44, 120.5, 116.5]
      - [45, 122.9, 119.3]
      - [46, 133.4, 130.2]
      - [47, 128.1, 124.6]
      - [48, 123.7, 121.1]
      - [49, 139.2, 136.2]
      - [50, 125, 121.5]
      - [51, 128.4, 124.5]
      - [52, 122.8, 119.1]
      - [53, 115.7, 112.9]
      - [54, 121.7, 116.7]
      - [55, 140.7, 137.9]
      - [56, 121.5, 118.7]
      - [57, 129.4, 126.1]
      - [58, 126.6, 124.3]
      - [59, 119.6, 116.7]
      - [60, 124.3, 120.8]
      - [61, 114.9, 112]
      - [62, 114.5, 110.9]
      - [63, 116.9, 113.7]
      - [64, 126.3, 123.5]
      - [65, 122.3, 119.1]
      - [66, 117.6, 115.2]
      - [67, 131.4, 128.7]
      - [68, 118.4, 115.3]
      - [69, 123.7, 120.1]
      - [70, 118.3, 115]
      - [71, 110.4, 107.9]
      - [72, 116.4, 111.9]
      - [73, 59.74, 58.77]
      - [74, 54.17, 53.31]
      - [75, 57.02, 55.88]
      - [76, 56.06, 55.35]
      - [77, 53.61, 52.63]
      - [78, 56.03, 54.91]
      - [79, 52.5, 51.63]
      - [80, 53.12, 51.96]
      - [81, 53.61, 52.52]
      - [82, 55.76, 54.8]
      - [83, 54.52, 53.46]
      - [84, 53.61, 52.88]
      - [85, 57.4, 56.48]
      - [86, 53.52, 52.5]
      - [87, 55.94, 54.62]
      - [88, 53.7, 52.59]
      - [89, 51.24, 50.41]
      - [90, 53.05, 51.64]
      - [91, 138.8, 136.2]
      - [92, 121.2, 118.7]
      - [93, 130.2, 126.9]
      - [94, 126.2, 124.1]
      - [95, 119.7, 116.9]
      - [96, 126.1, 122.8]
      - [97, 114.9, 112.2]
      - [98, 115.4, 112]
      - [99, 117.4, 114.3]
      - [100, 126.7, 124.1]
      - [101, 121.8, 118.8]
      - [102, 117.3, 115.1]
      - [103, 132.6, 130]
      - [104, 117.7, 114.7]
      - [105, 124.2, 120.6]
      - [106, 119.2, 115.9]
      - [107, 110.9, 108.5]
      - [108, 113.2, 109.2]
      - [109, 186.1, 182.1]
      - [110, 159.3, 155.4]
      - [111, 174.4, 169.3]
      - [112, 167.8, 164.6]
      - [113, 159.3, 155.1]
      - [114, 169.8, 164.7]
      - [115, 154.6, 150.5]
      - [116, 155.4, 150]
      - [117, 160.3, 155.2]
      - [118, 169.1, 165]
      - [119, 160.3, 155.8]
      - [120, 156.9, 153.3]
      - [121, 178.5, 174.6]
      - [122, 156, 151.4]
      - [123, 166.6, 161.3]
      - [124, 162.4, 157.3]
      - [125, 150.1, 146.3]
      - [126, 155.9, 149.4]
      - [127, 40.61, 39.59]
      - [128, 38.11, 37.24]
      - [129, 41.22, 40.19]
      - [130, 38.87, 38.05]
      - [131, 38.04, 37.05]
      - [132, 40.57, 39.62]
      - [133, 37.83, 36.97]
      - [134, 38.18, 37.1]
      - [135, 38.89, 37.9]
      - [136, 38.42, 37.28]
      - [137, 38.34, 37.34]
      - [138, 39.6, 38.81]
      - [139, 39.35, 38.3]
      - [140, 37.49, 36.55]
      - [141, 40.11, 39.03]
      - [142, 38.03, 37.07]
      - [143, 36.79, 35.97]
      - [144, 38.82, 37.53]
    - label: "frozen gate: twice the pointing-difference noise floor"
      color: "#b03a2e"
      points:
      - [1, 297.1, 0]
      - [2, 258.2, 0]
      - [3, 267.5, 0]
      - [4, 277.8, 0]
      - [5, 252.2, 0]
      - [6, 250.1, 0]
      - [7, 238.5, 0]
      - [8, 231.7, 0]
      - [9, 250.1, 0]
      - [10, 262.9, 0]
      - [11, 251.3, 0]
      - [12, 255.3, 0]
      - [13, 275, 0]
      - [14, 253.4, 0]
      - [15, 248.4, 0]
      - [16, 241.5, 0]
      - [17, 229.9, 0]
      - [18, 251.4, 0]
      - [19, 320.7, 0]
      - [20, 266.5, 0]
      - [21, 283.2, 0]
      - [22, 282.9, 0]
      - [23, 261.7, 0]
      - [24, 269.7, 0]
      - [25, 252.8, 0]
      - [26, 250.5, 0]
      - [27, 258.5, 0]
      - [28, 280.3, 0]
      - [29, 265.5, 0]
      - [30, 261.7, 0]
      - [31, 292.7, 0]
      - [32, 260.2, 0]
      - [33, 267.4, 0]
      - [34, 258.2, 0]
      - [35, 242.5, 0]
      - [36, 256.9, 0]
      - [37, 286, 0]
      - [38, 250.5, 0]
      - [39, 264.3, 0]
      - [40, 262.7, 0]
      - [41, 243.9, 0]
      - [42, 253.5, 0]
      - [43, 230.9, 0]
      - [44, 233.1, 0]
      - [45, 238.6, 0]
      - [46, 260.5, 0]
      - [47, 249.3, 0]
      - [48, 242.3, 0]
      - [49, 272.3, 0]
      - [50, 243, 0]
      - [51, 249, 0]
      - [52, 238.2, 0]
      - [53, 225.8, 0]
      - [54, 233.3, 0]
      - [55, 275.8, 0]
      - [56, 237.4, 0]
      - [57, 252.1, 0]
      - [58, 248.7, 0]
      - [59, 233.5, 0]
      - [60, 241.6, 0]
      - [61, 224, 0]
      - [62, 221.9, 0]
      - [63, 227.4, 0]
      - [64, 246.9, 0]
      - [65, 238.3, 0]
      - [66, 230.3, 0]
      - [67, 257.4, 0]
      - [68, 230.7, 0]
      - [69, 240.2, 0]
      - [70, 230, 0]
      - [71, 215.7, 0]
      - [72, 223.7, 0]
      - [73, 117.5, 0]
      - [74, 106.6, 0]
      - [75, 111.8, 0]
      - [76, 110.7, 0]
      - [77, 105.3, 0]
      - [78, 109.8, 0]
      - [79, 103.3, 0]
      - [80, 103.9, 0]
      - [81, 105, 0]
      - [82, 109.6, 0]
      - [83, 106.9, 0]
      - [84, 105.8, 0]
      - [85, 113, 0]
      - [86, 105, 0]
      - [87, 109.2, 0]
      - [88, 105.2, 0]
      - [89, 100.8, 0]
      - [90, 103.3, 0]
      - [91, 272.3, 0]
      - [92, 237.5, 0]
      - [93, 253.8, 0]
      - [94, 248.2, 0]
      - [95, 233.9, 0]
      - [96, 245.7, 0]
      - [97, 224.5, 0]
      - [98, 223.9, 0]
      - [99, 228.6, 0]
      - [100, 248.1, 0]
      - [101, 237.6, 0]
      - [102, 230.2, 0]
      - [103, 259.9, 0]
      - [104, 229.3, 0]
      - [105, 241.3, 0]
      - [106, 231.9, 0]
      - [107, 217, 0]
      - [108, 218.4, 0]
      - [109, 364.2, 0]
      - [110, 310.8, 0]
      - [111, 338.7, 0]
      - [112, 329.2, 0]
      - [113, 310.3, 0]
      - [114, 329.4, 0]
      - [115, 301, 0]
      - [116, 300, 0]
      - [117, 310.4, 0]
      - [118, 330.1, 0]
      - [119, 311.7, 0]
      - [120, 306.7, 0]
      - [121, 349.3, 0]
      - [122, 302.9, 0]
      - [123, 322.5, 0]
      - [124, 314.6, 0]
      - [125, 292.6, 0]
      - [126, 298.8, 0]
      - [127, 79.18, 0]
      - [128, 74.49, 0]
      - [129, 80.38, 0]
      - [130, 76.1, 0]
      - [131, 74.1, 0]
      - [132, 79.24, 0]
      - [133, 73.94, 0]
      - [134, 74.19, 0]
      - [135, 75.8, 0]
      - [136, 74.56, 0]
      - [137, 74.67, 0]
      - [138, 77.62, 0]
      - [139, 76.59, 0]
      - [140, 73.1, 0]
      - [141, 78.06, 0]
      - [142, 74.15, 0]
      - [143, 71.94, 0]
      - [144, 75.06, 0]
reproduce:
  command: "sh code/muse_1007flatpix/run_all.sh"
  files:
    - path: findings/code/roman-commissioning-1007-per-pixel-flat-gain-measurement/RULES.md
      label: Frozen rules dated 2026-12-14 before any per-pixel statistic
    - path: findings/code/roman-commissioning-1007-per-pixel-flat-gain-measurement/run_all.sh
      label: Commands in order (gated load below 40, never at 48 or above)
    - path: findings/code/roman-commissioning-1007-per-pixel-flat-gain-measurement/run_gated.sh
      label: Load-gated single-worker launcher (nice 19, ionice 3, thread variables 1)
    - path: findings/code/roman-commissioning-1007-per-pixel-flat-gain-measurement/pixlib.py
      label: Shared per-frame library (range reads, 1007 mask, clip, block plane, per-pixel fractional residual, high-pass)
    - path: findings/code/roman-commissioning-1007-per-pixel-flat-gain-measurement/l3io.py
      label: HTTP range-read helper for public-bucket ASDF arrays (copied read-only from the large-scale measurement)
    - path: findings/code/roman-commissioning-1007-per-pixel-flat-gain-measurement/01_manifest.py
      label: Frozen 64-exposure sample and stratified random split (metadata only, sample copied read-only)
    - path: findings/code/roman-commissioning-1007-per-pixel-flat-gain-measurement/00_pilot.py
      label: Pilot determinism and plane-identity check vs the published large-scale frames
    - path: findings/code/roman-commissioning-1007-per-pixel-flat-gain-measurement/02_measure.py
      label: Per-pixel pointing/random/repeat/bright accumulators and frozen per-group statistics with spatial-shuffle nulls
    - path: findings/code/roman-commissioning-1007-per-pixel-flat-gain-measurement/03_analyze.py
      label: Frozen verdicts, cross-detector/cross-filter controls and block-grid identity pilot vs the published large-scale values
    - path: findings/code/roman-commissioning-1007-per-pixel-flat-gain-measurement/04_planted.py
      label: White per-pixel planted pattern through a dedicated re-read pass plus null plant
    - path: findings/code/roman-commissioning-1007-per-pixel-flat-gain-measurement/07_pixelcheck.py
      label: Finalist verification with an independent per-pixel median estimator on fresh range reads
    - path: findings/code/roman-commissioning-1007-per-pixel-flat-gain-measurement/05_figs.py
      label: Figures (per-group high-pass maps, amplitude and reproducibility vs controls, example crop)
    - path: findings/code/roman-commissioning-1007-per-pixel-flat-gain-measurement/06_make_entry.py
      label: This entry generator
    - path: findings/code/roman-commissioning-1007-per-pixel-flat-gain-measurement/tables.txt
      label: Concatenated tables (maps_summary, planted, pixelcheck, controls summary, pilot and manifest reports)
    - path: findings/assets/roman-commissioning-1007-per-pixel-flat-gain-measurement/fig_maps.png
      label: Per-pixel high-pass maps (16-px bins), common scale, subset of 4 detectors per filter (full values in tables.txt)
    - path: findings/assets/roman-commissioning-1007-per-pixel-flat-gain-measurement/fig_rms_split.png
      label: Amplitude vs noise floor, pointing r vs shuffle, random-split r vs pointing r
    - path: findings/assets/roman-commissioning-1007-per-pixel-flat-gain-measurement/fig_example.png
      label: Central 1024x1024 pixel crop of combined and per-half high-pass maps and their difference
  repo: "https://github.com/macrogrants/skydex"
  data_inputs: "Roman public bucket program 1007 L2 cal ASDF range reads and L4 catalogue parquets in memory; frozen 64-exposure sample copied read-only from the published large-scale measurement for this program"
known_check:
  date: "2026-12-14"
  sources:
    - "Skydex index"
  result: "Not applicable (instrument measurement, no objects or positions claimed); novelty checked against the Skydex index and repo findings 2026-12-14, including the published program 1007 large-scale sky-flat and segment-step entries"
reported_to: "not yet"
---

## Evidence
Rules frozen in RULES.md (2026-12-14) before any per-pixel statistic was
computed. The sample frame (64 of 544 exposures, pointings [0,5,11,16] x
repeats 2,3) and the mask/plane estimator are those of the published
large-scale program 1007 measurement, extended from 128-px block medians
to single pixels; the high-pass step against 128-px block medians removes
that entry's observable by construction, and the block-grid identity
pilot (tables.txt) verifies the shared estimator stage against its
published F062 wfi01 values. Per group the frozen gates are: per-pixel
high-pass RMS above twice the pointing-difference noise floor; pointing
correlation at least 0.5 and above its spatial-shuffle p95; stratified
random-split correlation at least 0.5; bright-mask amplitude ratio at
least 0.5 with bright pointing correlation at least 0.5. Detector-specific
iff pointing correlation minus cross-detector correlation is at least 0.2.
Program 1007 is a single night: the primary split is by pointing
(early [0,5] vs late [11,16]), the repeat split is descriptive only, and
no cross-night reproducibility is tested or claimed.

## Measured
UNKNOWN-OBJECTS: none — no astrophysical source or object is claimed; the
headline is the per-group verdict table (an instrument-product
measurement). Verdict counts over the 144 (filter,detector) groups:
0 measurable, 0 REPRODUCIBLE-PER-PIXEL-FLAT, 0
NO-REPRODUCIBLE-PER-PIXEL-FLAT, 144 UNMEASURABLE.
1152 detector-exposures OK (0 BADQ), 0 ERROR,
range-read in this pass; BADQ frames are listed in the work tables
(frames.csv, summarised in tables.txt).

| grp | A_pix | noise | excess | r_point | shuf p95 | r_rand | r_point_bright | r_xdet | classification |
|---|---|---|---|---|---|---|---|---|---|
| none | | | | | | | | | |

Median measurable A_pix 125e-3 against median noise floor
121e-3 (median excess 28.2e-3); median r_point 0.0283,
median r_rand 0.0515, median descriptive r_repeat
0.0515. Full per-group quantities, including unclipped RMS,
robust sigma, raw (un-high-passed) descriptive values, cross-filter
correlations and hot-pixel tail fractions, are in tables.txt. The raw
descriptive map retains the large-scale component measured in the
published entry and is not gated here.

## Controls
Pointing early-vs-late split (primary, single night); stratified random
split-half; co-pointed repeat split (descriptive only); 20 spatial
pixel-shuffle realisations per group (correlation null; the amplitude
null is the pointing-difference floor, since permuting pixels cannot
change an RMS); cross-detector correlations on a frozen common subsample;
cross-filter correlations; 180-degree rotation; bright-mask variant
(mag<19 discs added); planted white per-pixel pattern (RMS 5e-3) through
a dedicated re-read pass; pilot determinism and plane identity; finalist
verification with an independent per-pixel median estimator
(0 of 0 PASS).

## Confidence
Statements are limited to the frozen 64-exposure sample (1152
detector-exposures; 8 per group, single night 2026-11-14/15) — the other
480 population exposures were not pixel-read, so the per-group noise
floors are the stated sensitivity limits for this sample. A sky-built
per-pixel map measures sky times pixel sensitivity plus additive
defect/dark terms with the plane removed; additive hot-pixel structure
and multiplicative gain structure are not separated, and the clipped
(5 robust sigma) headline statistics bound the influence of extreme tail
pixels, whose census is tabulated. Persistence/latent contributions are
bounded only by DQ masking, per-frame clipping and the bright variant; a
direct preceding-exposure pairing was NOT RUN (no single-exposure
feature is claimed). Satellite trails are not explicitly masked.
Cross-night reproducibility is impossible in this single-night sample,
and detector-vs-sky separation rests on pointing changes only (roll span
0.78 deg whole sample, about 0.34 deg per filter).

## Left out
L3 coadd pixels are not measured (detector attribution is lost in
resampled coadds). Sky-frame stacking is not attempted. Live validator
on the real corpus is the coordinator check. No objects and no
candidates outside the instrument verdicts.
