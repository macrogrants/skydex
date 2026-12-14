---
id: roman-commissioning-1007-amplifier-segment-level-steps
name: "Roman commissioning: per-amplifier readout-segment level steps in program 1007 (single night) - census and limits"
short_description: "Per-amplifier segment level steps in program 1007 single-night residuals - census and limits"
claim: "Per-amplifier readout-segment LEVEL STEPS are censused in Roman commissioning program 1007 (single night 2026-11-14/15; 64 sampled exposures = 8 filters x 4 pointings [0,5,11,16] of 17 x co-pointed repeats 2 and 3; 1152 detector-exposures; 144 (filter,detector) groups, all 18 WFI detectors) from masked L2 cal pixels, in rules frozen 2026-12-14 before any segment statistic. The WFI readout segment geometry is SOURCED from on-disk project materials, not assumed: the romancal 1.2.0 refpix module vendored in the project (REF=4, CHAN_WIDTH=128, the number of columns in a channel (detector amplifier), N_DETECT_CHAN=32), the L2 data-product audit (border_ref_pix_left [nread,4096,4]; amp33 [nread,4096,128]), and the readout-geometry precedent in the project vetting code: each detector is read through 32 segments of 128 raw columns, segment c spanning science columns [128c-4, 128c+123], with 31 internal boundaries at x=128c+124. The frozen sample reuses this field's published sky-flat grid set READ-ONLY (muse_1007skyflat) after a pilot that reproduces its published near-pass values for F062 wfi01 (A8 and r_split within frozen tolerances). SINGLE-NIGHT LIMIT (stated wherever the result is quoted): cross-night reproducibility cannot be tested; the primary split is the POINTING split (early pointings [0,5] vs late [11,16], the chronological half split), not a date split, and detector-vs-sky attribution rests on the pointing changes between visits (per-filter roll span about 0.34 deg; whole-sample roll span 0.78 deg), not on large roll changes; the co-pointed repeat split (repeat 2 vs repeat 3) is reported as a descriptive diagnostic only and cannot by itself separate detector-fixed from sky-fixed structure. RESULT: a quantified NULL for pointing-reproducible channel-pinned segment steps. 0 of 144 measurable groups pass all four frozen gates (amplitude above 2x the block-shuffle floor: 41 groups; pointing-split reproducibility r_split>=0.5 and > shuffle p95: 5; column-axis dominance stepRMS>=1.5x the row-axis control: 19; bright-mask dilation consistency: 0); 0 near-misses (pass gates 1+2+3 with the bright variant unmeasurable, failing gate 4). The highest-amplitude groups are F087 wfi09 (stepRMS 6.72 x1e-3 = 2.77x floor, r_split +0.333, r_repeat +0.316, col/row 1.33, gates 1000) and F062 wfi08 (2.75x floor, r_split +0.125, r_repeat +0.450). LIMITS: the median segment-scale column-step amplitude is 6.27 x1e-3 fractional against a shuffle floor of 3.26 x1e-3; the per-group detection floor (2x shuffle median stepRMS) ranges 1.33 to 25.25 x1e-3 (median 6.53) and the median per-boundary 1-sigma pointing-scatter uncertainty 1.02 to 12.69 x1e-3; 0 of 2880 shuffle realisations pass the amplitude gate. Real masked-sky column profiles DO contain fine-scale structure above the shuffle floor (pooled per-boundary |step/sigma_shuffle| > 3 in 548 of 4454 boundary measurements vs 9.2 expected under block shuffles; real p99 5.57 vs shuffle p99 2.56) - consistent with the detector-frame 2D residual patterns muse_1007skyflat already measured for this field (0 of 144 reproducible there), which this entry does NOT re-measure. Pixel-level verification with exact segment geometry (fresh L2 range reads of the first exposure of each pointing of the frozen Stage-B groups, identical frozen primary mask): F184 wfi18: corr_grid 0.850 (PASS), g/gshift 1.74 (PASS), pix/rot90 0.65 (FAIL), pix/fake64 1.25 (PASS), r_rot180 0.026, confirmed False. PIXEL-CONFIRMED-CHANNEL-PINNED groups: 0. PLANTED recovery passes at both stages (grid: alternating channel pattern and single-channel pedestal through the identical pipeline, null plant zero; pixel, differential: alternating, isolated-step at the correct boundary, and fake-boundary specificity - read the exact values in tables.txt; grid corr 1.000 ratio 0.999, pixel P1 corr 1.000 ratio 1.000, fake-pinned suppression 0.061). Fake-boundary controls: shifted segment grids (Delta=32 reported as a robustness diagnostic with its predicted median degeneracy, Delta=64 gated), +64-px shifted fine-profile windows (gshift), 90-degree-rotated row segments, and the 180-degree reversed-channel diagnostic are all computed and reported. No astrophysical source or object is claimed (UNKNOWN table empty); no cause (bias, reference-pixel correction, flat error) is attributed beyond the named controls; this is an instrument-product measurement and its stated sensitivity."
claim_type: measurement
status: candidate
kind: readout-segment-level-step-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-1007-amplifier-segment-level-steps/fig_census.png
    label: "A: segment-step amplitude vs block-shuffle floor (144 groups). B: pointing-split r and co-pointed repeat r vs shuffled p95."
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-commissioning-1007-amplifier-segment-level-steps/fig_census.png
  figure_caption: "(A) Segment-scale column-step amplitude stepRMS_seg vs the block-shuffle floor per measurable (filter,detector) group in program 1007; the dashed line is the frozen 2x gate. (B) Pointing-split reproducibility r_split (grey, early [0,5] vs late [11,16] pointings) and the co-pointed repeat diagnostic r_repeat (orange) against the shuffled p95; the dashed line is the frozen r>=0.5 gate. Program 1007 here is a single night, so the split is a pointing split, not a date split."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI 1007 F184 wfi18 readout-segment steps (pixel stage)
- Roman WFI 1007 segment-step census (144 measurable groups, single night)
summary_rows:
  - label: "Sample measured"
    value: "144 (filter,detector) groups; 144 measurable, 0 unmeasurable"
    dim: "1152 detector-exposures reused read-only from the muse_1007skyflat grids (64 exposures = 8 filters x pointings [0,5,11,16] x repeats 2,3; single night 2026-11-14/15; all 18 detectors, all OK); 0 new frames at the census stage; Stage-B frames range-read in memory only"
  - label: "Groups passing ALL frozen gates"
    value: "0 of 144 measurable"
    dim: "frozen gates (identical numbers to muse_kepgain): amplitude > 2x block-shuffle floor; pointing-split r_split >= 0.5 and > shuffle p95; column stepRMS >= 1.5x row-axis control; bright-mask dilation consistency"
  - label: "Gate singles among measurable"
    value: "amplitude 41, pointing-reproducibility 5, column-dominance 19, bright-dilation 0"
    dim: "near-misses (pass 1+2+3, bright variant unmeasurable): 0"
  - label: "STEP-PATTERN groups"
    value: "none"
    dim: "classification (detector-specific vs field-common vs unresolved) and filter-common flag in tables.txt; frozen thresholds unchanged after results"
  - label: "Highest-amplitude groups"
    value: "F087 wfi09 (stepRMS 6.72 x1e-3 = 2.77x floor, r_split +0.333, r_repeat +0.316, col/row 1.33, gates 1000) and F062 wfi08 (2.75x floor, r_split +0.125, r_repeat +0.450)"
    dim: "closest groups fail at least one frozen gate as listed; no threshold widened after results"
  - label: "Median column-step amplitude"
    value: "6.273e-03 fractional (segment-scale post-plane step RMS)"
    dim: "vs block-shuffle floor 3.263e-03; median col/row ratio 1.12; median r_split +0.047 vs shuffle p95 0.313; median r_repeat (co-pointed diagnostic) +0.385; median per-boundary 1-sigma pointing-scatter SE 5.360e-03"
  - label: "Per-group detection floors"
    value: "2x shuffle median stepRMS 1.33 to 25.25 x1e-3 (median 6.53)"
    dim: "median per-boundary SE 1.02 to 12.69 x1e-3; these are the upper limits on any pointing-reproducible channel-pinned per-segment step in this single-night sample at 128-px channel granularity"
  - label: "Shuffle false positives"
    value: "0 of 2880 realisations pass the amplitude gate"
    dim: "20 realisations per measurable group, plane refitted per realisation; 144 of 2880 exceed their own r_split p95 (the 5 percent self-consistency rate of a p95)"
  - label: "Pooled per-boundary significance"
    value: "real |z|>3 in 548 of 4454 vs 9.2 expected"
    dim: "z = pointing-mean step / shuffle sigma; real p99 5.57 vs shuffle p99 2.56; real fine-scale column texture exists (consistent with the muse_1007skyflat 2D patterns) but is not shown to be channel-pinned"
  - label: "Pixel-stage groups"
    value: "0 PIXEL-CONFIRMED of 1 Stage-B groups"
    dim: "F184 wfi18: corr_grid 0.850 (PASS), g/gshift 1.74 (PASS), pix/rot90 0.65 (FAIL), pix/fake64 1.25 (PASS), r_rot180 0.026, confirmed False"
  - label: "muse_1007skyflat comparison (quoted, not re-measured)"
    value: "F062 wfi01 A8 14.76 x1e-3, r_split 0.659 (their near-pass; 0 of 144 reproducible there)"
    dim: "the segment decomposition measured here tests whether this field's detector-level structure is organized by readout segment; that entry's values are quoted, not re-measured (pilot mechanics only)"
  - label: "Planted recovery"
    value: "ALL PASS (grid + pixel; see tables.txt for exact values)"
    dim: "grid alternating corr 1.000 ratio 0.999; pixel differential alternating corr 1.000 ratio 1.000, isolated step 0.909 at boundary 15, fake-boundary-pinned plant suppressed to 0.061"
  - label: "Pilot (reuse validation)"
    value: "PASS (frozen tolerances)"
    dim: "reproduces muse_1007skyflat F062 wfi01 published A8 and r_split from the same stored grids with their exact aggregation (see pilot_report.txt via tables/code)"
  - label: "Segment geometry source"
    value: "romancal 1.2.0 refpix (REF=4, CHAN_WIDTH=128, N_DETECT_CHAN=32) + L2 product audit + project readout precedent"
    dim: "channel c = science columns [128c-4, 128c+123]; 31 internal boundaries at x=128c+124; 180-degree rotation maps channel c to 31-c (r_rot180 reported per Stage-B group)"
  - label: "Single-night splits (stated limit)"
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
  export_pill: "Per-group segment-scale column-step amplitude stepRMS (fractional x1e-3) with the 2x block-shuffle detection floor, measured on the reused muse_1007skyflat grids"
  plot:
    mode: points
    x_label: "group index in sorted (filter,detector) order (1 = F062 wfi01 ... 144 = last measurable group)"
    y_label: "stepRMS_seg and 2x shuffle floor (fractional x1e-3)"
    series:
    - label: "stepRMS_seg (x1e-3)"
      color: "#2471a3"
      points:
        - [1, 5.105]
        - [2, 6.864]
        - [3, 6.632]
        - [4, 6.859]
        - [5, 5.602]
        - [6, 5.602]
        - [7, 5.805]
        - [8, 6.434]
        - [9, 7.215]
        - [10, 6.936]
        - [11, 5.514]
        - [12, 10.022]
        - [13, 6.637]
        - [14, 5.392]
        - [15, 5.483]
        - [16, 4.582]
        - [17, 6.2]
        - [18, 6.923]
        - [19, 6.527]
        - [20, 7.485]
        - [21, 6.413]
        - [22, 7.275]
        - [23, 5.678]
        - [24, 9.263]
        - [25, 6.589]
        - [26, 6.074]
        - [27, 6.717]
        - [28, 7.566]
        - [29, 6.608]
        - [30, 16.13]
        - [31, 7.384]
        - [32, 7.584]
        - [33, 6.011]
        - [34, 7.259]
        - [35, 6.543]
        - [36, 9.335]
        - [37, 8.054]
        - [38, 5.895]
        - [39, 5.48]
        - [40, 7.435]
        - [41, 6.375]
        - [42, 6.522]
        - [43, 7.019]
        - [44, 5.461]
        - [45, 5.14]
        - [46, 8.735]
        - [47, 6.088]
        - [48, 15.182]
        - [49, 6.909]
        - [50, 5.662]
        - [51, 5.731]
        - [52, 5.183]
        - [53, 8.721]
        - [54, 8.626]
        - [55, 5.191]
        - [56, 6.347]
        - [57, 5.974]
        - [58, 9.094]
        - [59, 5.654]
        - [60, 5.355]
        - [61, 5.38]
        - [62, 5.999]
        - [63, 5.942]
        - [64, 6.738]
        - [65, 7.671]
        - [66, 18.051]
        - [67, 4.769]
        - [68, 5.561]
        - [69, 5.089]
        - [70, 5.972]
        - [71, 8.111]
        - [72, 11.85]
        - [73, 2.547]
        - [74, 3.573]
        - [75, 2.441]
        - [76, 5.521]
        - [77, 2.165]
        - [78, 4.631]
        - [79, 2.737]
        - [80, 2.692]
        - [81, 2.304]
        - [82, 4.72]
        - [83, 2.925]
        - [84, 7.534]
        - [85, 3.68]
        - [86, 2.7]
        - [87, 3.421]
        - [88, 2.875]
        - [89, 4.246]
        - [90, 5.872]
        - [91, 7.324]
        - [92, 7.958]
        - [93, 7.074]
        - [94, 9.141]
        - [95, 7.213]
        - [96, 6.076]
        - [97, 4.88]
        - [98, 7.175]
        - [99, 4.384]
        - [100, 8.077]
        - [101, 5.19]
        - [102, 13.737]
        - [103, 7.404]
        - [104, 5.538]
        - [105, 6.563]
        - [106, 5.327]
        - [107, 8.102]
        - [108, 10.402]
        - [109, 8.237]
        - [110, 7.854]
        - [111, 8.708]
        - [112, 10.089]
        - [113, 6.778]
        - [114, 9.418]
        - [115, 6.539]
        - [116, 8.022]
        - [117, 7.054]
        - [118, 10.736]
        - [119, 8.781]
        - [120, 19.504]
        - [121, 9.02]
        - [122, 7.402]
        - [123, 7.316]
        - [124, 7.547]
        - [125, 8.187]
        - [126, 14.684]
        - [127, 1.629]
        - [128, 1.999]
        - [129, 1.571]
        - [130, 1.976]
        - [131, 1.468]
        - [132, 1.878]
        - [133, 1.785]
        - [134, 2.166]
        - [135, 1.593]
        - [136, 2.431]
        - [137, 1.981]
        - [138, 3.335]
        - [139, 2.046]
        - [140, 1.576]
        - [141, 1.78]
        - [142, 1.947]
        - [143, 1.865]
        - [144, 3.771]
    - label: "2x shuffle floor (x1e-3)"
      color: "#a5511b"
      points:
        - [1, 6.562]
        - [2, 6.992]
        - [3, 7.754]
        - [4, 9.851]
        - [5, 5.119]
        - [6, 8.699]
        - [7, 4.944]
        - [8, 4.683]
        - [9, 5.435]
        - [10, 5.869]
        - [11, 5.676]
        - [12, 12.664]
        - [13, 6.976]
        - [14, 7.142]
        - [15, 5.973]
        - [16, 5.423]
        - [17, 10.658]
        - [18, 10.563]
        - [19, 5.789]
        - [20, 5.88]
        - [21, 4.954]
        - [22, 9.647]
        - [23, 4.801]
        - [24, 9.189]
        - [25, 4.799]
        - [26, 5.071]
        - [27, 4.856]
        - [28, 7.206]
        - [29, 7.004]
        - [30, 15.839]
        - [31, 6.303]
        - [32, 6.292]
        - [33, 6.753]
        - [34, 6.157]
        - [35, 11.806]
        - [36, 14.491]
        - [37, 7.118]
        - [38, 6.52]
        - [39, 5.113]
        - [40, 9.452]
        - [41, 4.966]
        - [42, 8.299]
        - [43, 5.597]
        - [44, 5.773]
        - [45, 4.928]
        - [46, 6.869]
        - [47, 6.171]
        - [48, 19.173]
        - [49, 6.644]
        - [50, 6.261]
        - [51, 5.765]
        - [52, 5.328]
        - [53, 11.281]
        - [54, 11.792]
        - [55, 7.4]
        - [56, 7.112]
        - [57, 5.313]
        - [58, 9.103]
        - [59, 5.742]
        - [60, 7.854]
        - [61, 5.219]
        - [62, 6.233]
        - [63, 5.09]
        - [64, 7.783]
        - [65, 6.879]
        - [66, 22.311]
        - [67, 6.202]
        - [68, 6.857]
        - [69, 6.763]
        - [70, 5.646]
        - [71, 11.246]
        - [72, 13.617]
        - [73, 4.133]
        - [74, 4.588]
        - [75, 3.337]
        - [76, 7.55]
        - [77, 3.098]
        - [78, 5.792]
        - [79, 3.781]
        - [80, 3.763]
        - [81, 2.957]
        - [82, 5.019]
        - [83, 5.417]
        - [84, 15.203]
        - [85, 4.547]
        - [86, 4.42]
        - [87, 4.704]
        - [88, 3.185]
        - [89, 6.96]
        - [90, 8.627]
        - [91, 7.35]
        - [92, 8.63]
        - [93, 6.402]
        - [94, 10.122]
        - [95, 6.039]
        - [96, 9.319]
        - [97, 5.873]
        - [98, 6.532]
        - [99, 5.556]
        - [100, 8.948]
        - [101, 7.855]
        - [102, 22.611]
        - [103, 7.209]
        - [104, 7.701]
        - [105, 7.69]
        - [106, 5.722]
        - [107, 12.534]
        - [108, 15.389]
        - [109, 9.374]
        - [110, 9.765]
        - [111, 7.745]
        - [112, 12.788]
        - [113, 7.427]
        - [114, 10.724]
        - [115, 8.093]
        - [116, 8.251]
        - [117, 7.746]
        - [118, 10.192]
        - [119, 9.803]
        - [120, 25.254]
        - [121, 9.595]
        - [122, 8.591]
        - [123, 11.298]
        - [124, 8.446]
        - [125, 13.311]
        - [126, 14.081]
        - [127, 1.814]
        - [128, 1.985]
        - [129, 1.331]
        - [130, 2.33]
        - [131, 1.591]
        - [132, 2.413]
        - [133, 3.453]
        - [134, 2.727]
        - [135, 2.509]
        - [136, 2.465]
        - [137, 2.089]
        - [138, 3.812]
        - [139, 2.09]
        - [140, 1.682]
        - [141, 1.725]
        - [142, 4.067]
        - [143, 2.758]
        - [144, 3.235]
reproduce:
  command: "sh code/muse_1007gain/run_all.sh"
  files:
    - path: findings/code/roman-commissioning-1007-amplifier-segment-level-steps/RULES.md
      label: "Frozen rules (dated 2026-12-14T15:57Z, before any segment statistic); gates identical to muse_kepgain; single-night pointing splits stated"
    - path: findings/code/roman-commissioning-1007-amplifier-segment-level-steps/run_all.sh
      label: "Commands in order (gated)"
    - path: findings/code/roman-commissioning-1007-amplifier-segment-level-steps/run_gated.sh
      label: "Load-gated single-worker launcher (load<40, never >=48, nice19 ionice3, thread vars=1)"
    - path: findings/code/roman-commissioning-1007-amplifier-segment-level-steps/gain1007_lib.py
      label: "Frozen Stage-A pipeline library (profiles, cubic segment offsets, steps, shuffle null) shared by census and planted runs"
    - path: findings/code/roman-commissioning-1007-amplifier-segment-level-steps/l3io.py
      label: "HTTP range-read helper for public-bucket ASDF arrays (copy)"
    - path: findings/code/roman-commissioning-1007-amplifier-segment-level-steps/00_pilot.py
      label: "Pilot reproducing muse_1007skyflat F062 wfi01 published statistics from the same grids (frozen PASS rule)"
    - path: findings/code/roman-commissioning-1007-amplifier-segment-level-steps/01_census.py
      label: "Stage A census on the reused muse_1007skyflat grids: both axes, bright variant, C1 shuffle null (20 realisations per measurable group), cross-detector and cross-filter correlations, r_repeat diagnostic, frozen gates, leave-one-detector-out"
    - path: findings/code/roman-commissioning-1007-amplifier-segment-level-steps/02_planted_grid.py
      label: "Grid-stage planted recovery (alternating, single-pedestal, null) through the identical pipeline"
    - path: findings/code/roman-commissioning-1007-amplifier-segment-level-steps/03_pixel.py
      label: "Stage B pixel verification: exact per-channel masked-pixel medians, fine-profile boundary steps g vs shifted gshift, shifted fake grids (Delta=32/64), rot90 row segments, rot180 diagnostic, differential plants P1/P2/P3"
    - path: findings/code/roman-commissioning-1007-amplifier-segment-level-steps/04_summary.py
      label: "Headline tables and figures"
    - path: findings/code/roman-commissioning-1007-amplifier-segment-level-steps/05_make_entry.py
      label: "This entry generator"
    - path: findings/code/roman-commissioning-1007-amplifier-segment-level-steps/tables.txt
      label: "Concatenated tables (per-group sensitivity, per-boundary steps with SE and sigma_shuffle for all measurable groups, pixel-stage rows and per-boundary steps, planted grid+pixel, pooled z quantiles, shuffle false-positive tally, controls summary)"
    - path: findings/assets/roman-commissioning-1007-amplifier-segment-level-steps/fig_census.png
      label: "Census overview - amplitude vs shuffle floor with the 2x gate; pointing-split r and co-pointed repeat r vs shuffled p95 with the 0.5 gate"
    - path: findings/assets/roman-commissioning-1007-amplifier-segment-level-steps/fig_fallback.png
      label: "Stage-B groups - pixel vs grid per-boundary steps with uncertainties; boundary steps g vs the +64-px shifted (fake) windows gshift"
    - path: findings/assets/roman-commissioning-1007-amplifier-segment-level-steps/fig_zdist.png
      label: "Pooled per-boundary significance |step/sigma_shuffle|, real vs shuffle"
  repo: "https://github.com/macrogrants/skydex"
  data_inputs: "Roman public bucket L2 _cal.asdf and L4 _cat.parquet (range reads, pixel stage only); the muse_1007skyflat entry stored 128-px block grids (1152 detector-exposures of program 1007) reused read-only after an exact-reproduction pilot; grids are rebuilt by that entry staged scripts from the same public L2 frames"
known_check:
  date: "2026-12-14"
  sources:
    - "Skydex index"
  result: "Not applicable (instrument-product measurement, no objects or positions claimed); novelty checked against the Skydex index on disk (1003 findings, commit 6811e07d), per-program query for 1007, the findings corpus and the project tree 2026-12-14"
reported_to: "not yet"
---

## Evidence
The observable frozen in RULES.md (2026-12-14T15:57Z, before any segment
statistic) is the per-boundary LEVEL STEP across the 31 internal
readout-channel boundaries of each WFI detector in program 1007 -
distinct from this field's whole-detector 2D patterns
(muse_1007skyflat; arcmin-scale maps; quoted here, never re-measured
for any claim), the noise covariance of the readnoise family
(spatial bands, explicitly never amplifiers), the crosstalk electrical
ghost coefficients (same channel geometry, pair coupling not level
offsets), the PR1054/PR921 plane and level terms (removed before the
steps are formed), and the PR1076 multiplicative star flat. The segment
geometry is SOURCED on disk (romancal 1.2.0 refpix module: REF=4,
CHAN_WIDTH=128; the L2 product audit border_ref_pix_left
[nread,4096,4] and amp33 [nread,4096,128]; project readout precedent):
segment c = science columns [128c-4, 128c+123], boundaries at
x=128c+124. A 128-px block column of the reused grids contains 124 px
of one channel and 4 px of the next (96.875 percent purity); the
planted tests calibrate the resulting step recovery. SINGLE-NIGHT
SPLITS (stated): program 1007 in this sample is one night
(2026-11-14/15); the primary reproducibility split is therefore the
pointing split (early pointings [0,5] vs late [11,16] of the 4 selected
pointings per filter), the co-pointed repeat split (repeat 2 vs
repeat 3, sky and detector both fixed) is a descriptive diagnostic
only, roll span is 0.78 deg over the whole sample (about 0.34 deg per
filter) so detector-vs-sky separation rests on pointing changes, and
cross-night reproducibility cannot be tested. Stage A reuses all 1152
muse_1007skyflat grids read-only; Stage B range-reads the first
exposure of each pointing of the Stage-B groups (in-memory only). The
frozen gates are identical in number to muse_kepgain (Kepler tile
1087); the muse_deepgain Amendments B1/B2/B3 mechanics (exact fake-grid
medians, Delta=32 median degeneracy with gate 4 on Delta=64,
differential pixel plants) are adopted and dated in RULES.md; no
frozen threshold was widened after any result.

## Measured
UNKNOWN-OBJECTS: none - no astrophysical source or object is claimed;
this is an instrument-product measurement whose headline is the verdict
and sensitivity table. Over the 144 frozen (filter,detector) groups:
144 measurable, 0 STEP-PATTERN (pass all four frozen gates),
0 near-misses. Gate singles among measurable: amplitude 41,
pointing-reproducibility 5, column-dominance 19, bright-dilation
0. Median column-step amplitude 6.273e-03 fractional vs shuffle
floor 3.263e-03; median col/row ratio 1.12; median
r_split +0.047 vs shuffle p95 0.313; median
r_repeat +0.385; per-group detection floors (2x shuffle
median) 1.33 x1e-3 to 25.25 x1e-3 (median
6.53) and median per-boundary 1-sigma pointing-scatter
SE 1.02 x1e-3 to 12.69 x1e-3 are the upper limits
on any pointing-reproducible channel-pinned per-segment step at
128-px channel granularity in this single-night sample. 0 of 2880
shuffle realisations pass the amplitude gate. Real fine-scale column
structure above the shuffle floor exists (pooled
|step/sigma_shuffle| > 3 in 548 of 4454 boundary
measurements vs 9.2 expected under shuffles),
consistent with the muse_1007skyflat 2D patterns; the targeted
pixel-level measurements with exact geometry are: F184 wfi18: corr_grid 0.850 (PASS), g/gshift 1.74 (PASS), pix/rot90 0.65 (FAIL), pix/fake64 1.25 (PASS), r_rot180 0.026, confirmed False. Full
per-group and per-boundary tables are in tables.txt; muse_1007skyflat's
F062 wfi01 near-pass A8 14.76 x1e-3 and r_split
0.659 are QUOTED, not re-measured (pilot mechanics
only: that entry had 0 of 144 reproducible patterns).

## Controls
C1 block-shuffle null per measurable group (20 realisations, plane
refitted, seed includes the realisation index; 0/2880 pass the
amplitude gate, 144/2880 exceed their own r_split p95 = the expected
p95 self-consistency rate); fake boundaries - shifted segment grids at
Delta=32 (reported robustness diagnostic with the predicted median
degeneracy) and Delta=64 (gated), +64-px shifted fine-profile windows
gshift vs the true-boundary windows g, 90-degree-rotated row segments
(no real boundaries on that axis), 180-degree reversed-channel
diagnostic; detector-split (census is per (filter,detector);
cross-detector step-vector correlations r_xdet per group;
leave-one-detector-out count range in tables.txt); filter-split
(r_xfilt per group, reported; single-night sample spans 8 filters);
pointing-split (r_split primary: early [0,5] vs late [11,16] pointings)
+ co-pointed repeat-split diagnostic r_repeat (repeat 2 vs repeat 3;
sky and detector both fixed, descriptive only) + per-pointing step
vectors in the step store; bright-mask dilation variant (Gb) per
group; planted recovery at both stages including the fake-boundary
specificity plant.

## Not checked
- NED/SIMBAD/Gaia/TNS/VSX/ALeRCE/ExoplanetArchive known-object checks:
  NOT RUN - not applicable, no objects or positions are claimed
  (recorded as such in known_check; the offline validator is the only
  one run by this agent).
- Direct preceding-exposure latent (persistence) pixel pairing: NOT RUN
  (multi-pointing aggregate measurement; bounded by 128-px block
  medians over >=1000 px, two 5-sigma clips and the bright-mask
  dilation variant; no single-exposure feature is claimed).
- Satellite trails: not explicitly masked (inherited limitation;
  trail-driven structure is row-like and must survive the
  pointing-split and column-dominance gates to affect the claim).
- Cross-night reproducibility: CANNOT be tested - the sampled program
  1007 exposures are a single night (2026-11-14/15). Detector-vs-sky
  separation rests on pointing changes only (roll span 0.78 deg whole
  sample); the repeat split alone cannot separate them.
- Only 64 of the 544 population exposures are analysed (the frozen
  muse_1007skyflat sample: pointings [0,5,11,16] x repeats 2,3 per
  filter); the population is the sampling frame and the stated
  sensitivity is for this sample. L3 coadd pixels not measured
  (detector attribution is lost in resampled coadds); other fields
  (deep fields, bulge, Kepler tile, M13 - covered by the COMPLETE
  gain siblings) are out of scope and untouched.
- Live (online) validator on the real corpus: coordinator's check; this
  agent ran scripts/check_finding.py --offline in a scratch copy only.
- git/PR/publishing: not done by this agent, per rules.
