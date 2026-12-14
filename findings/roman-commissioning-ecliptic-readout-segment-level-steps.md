---
id: roman-commissioning-ecliptic-readout-segment-level-steps
name: "Roman commissioning: per-amplifier readout-segment level steps in the ecliptic fields 1020/1083 - census and limits"
short_description: "Per-amplifier segment level steps in ecliptic 1020/1083 masked-sky residuals - census and limits"
claim: "Per-amplifier readout-segment LEVEL STEPS are censused in the ecliptic commissioning fields (programs 1020 and 1083) from masked L2 sky residuals, in rules frozen 2026-12-14 before any segment statistic. Exposure-time classes are NEVER pooled: P1020_T307 (306.75962 s, 4 epochs), P1020_T120 (120.17387 s, single date 2026-11-29, 3 strip units) and P1083_T294 (294.10974 s, single date 2026-10-08, 3 strip units) are analysed and reported separately throughout. The readout geometry is SOURCED on disk (romancal 1.2.0 refpix module: REF=4, CHAN_WIDTH=128 = the number of columns in a channel or detector amplifier, N_DETECT_CHAN=32; the L2 audit border_ref_pix_left [nread,4096,4] and amp33 [nread,4096,128]; the crosstalk-family readout precedent for this field): segment c spans science columns [128c-4,128c+123] with 31 internal boundaries at x=128c+124. The frozen sample reuses the complete muse_eclipticskyflat grid set READ-ONLY (64 exposures, 1151 OK non-BADQ detector-exposures, 342 groups) after a pilot reproducing their published group values exactly (1020 P1020_T120 F062 wfi01 A8 1.065987e-2, r_split 0.955605). RESULT: a quantified NULL for unit-reproducible channel-pinned segment steps in every exposure-time class. 0 of 202 measurable groups pass all four frozen gates (amplitude above 2x the block-shuffle floor: 9 groups; unit-split reproducibility r_split>=0.5 and above shuffle p95: 55; column-axis dominance at least 1.5x the row-axis control: 44; bright-mask dilation consistency: 15); leave-one-detector-out count range 0-0; 0 of 4040 shuffle realisations pass the amplitude gate and the joint amplitude+reproducibility rate is 0. Per class (never pooled): P1020_T120 median stepRMS 1.841e-03 vs shuffle floor 1.745e-03, median r_split (strip split, single date) +0.275 vs p95 +0.306, detection floors 1.19 to 14.35 x1e-3, median per-boundary SE 1.183e-03; P1020_T307 (the only cross-epoch class) median stepRMS 1.138e-03 vs floor 1.251e-03, median epoch-split r_split +0.670 vs p95 +0.322 (fine texture repeats across epochs but its step amplitude sits at the shuffle floor), floors 1.17 to 5.13 x1e-3, median SE 3.808e-04; P1083_T294 median stepRMS 7.219e-03 vs floor 1.758e-02, median strip r_split +0.044 vs p95 +0.307, floors 9.95 to 97.71 x1e-3, median SE 4.726e-03. These floors and SEs are the upper limits on any unit-reproducible channel-pinned per-segment step at 128-px channel granularity in each class. One near-miss passes gates 1+2+3 but its bright variant is unmeasurable in this crowded field (1020 P1020_T120 F213 wfi06, stepRMS 2.38x floor, strip r_split +0.716) and is NOT claimed under the frozen rules. A targeted pixel-level measurement of the frozen fallback group (the top muse_eclipticskyflat near-pass, 1020 P1020_T120 F062 wfi18, whose published arcmin-pattern A8 9.69 x1e-3 is QUOTED not re-measured) with exact segment geometry shows channel-correlated fine structure (grid correlation 0.882, boundary sharpness g/gshift 1.92, true/fake64 1.11) but FAILS column-axis dominance (pix/rot90 0.31; row-direction steps are larger), so it is NOT PIXEL-CONFIRMED-CHANNEL-PINNED and is not claimed. Planted recovery passes at both stages (grid alternating corr 1.000 ratio 0.998 and pedestal corr 0.999; pixel differential alternating corr 1.000, isolated step 0.910 of planted at boundary 15, fake64 0.415 as predicted, fake-pinned plant suppressed to 0.060). Real fine-scale column texture above the shuffle floor exists (pooled descriptive |step/sigma_shuffle| > 3 in 145 of 5765 boundary measurements vs 10.7 expected under shuffles), consistent with the muse_eclipticskyflat detector-frame 2D patterns, but it is not channel-pinned or unit-reproducible at segment scale. No astrophysical source is claimed; no hardware cause is attributed. Cross-epoch reproducibility is claimable only for P1020_T307; the single-date classes are strip-position reproducibility on one date and are never described as cross-epoch."
claim_type: null-result
status: candidate
kind: readout-segment-level-step-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-ecliptic-readout-segment-level-steps/fig_census.png
    label: "A: column-step amplitude vs block-shuffle floor by texp class. B: unit-split r_split vs shuffled p95 by texp class."
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-commissioning-ecliptic-readout-segment-level-steps/fig_census.png
  figure_caption: "(A) Segment-scale column-step amplitude stepRMS_seg vs the block-shuffle floor per measurable group, coloured by exposure-time class (never pooled); dashed line is the frozen 2x gate. (B) Unit-split reproducibility r_split against the shuffled p95; for P1020_T307 the split is epoch vs epoch, for the single-date classes it is strip positions on one date. Dashed line is the frozen r>=0.5 gate. No group passes all four frozen gates in any class."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI 1020 P1020_T120 F062 wfi18 readout-segment steps (targeted pixel fallback; eclipticskyflat top near-pass)
- Roman WFI 1020 P1020_T120 F213 wfi06 segment-step near-miss (passes gates 1+2+3, bright variant unmeasurable, not claimed)
- Roman WFI 1020 P1020_T120 F184 wfi03 segment-step top amplitude-ratio group (fails frozen reproducibility gate)
- Roman WFI ecliptic 1020/1083 per-amplifier segment-step census (342 groups, three texp classes measured separately)
summary_rows:
  - label: "Sample measured"
    value: "342 (program,texp-class,filter,detector) groups; 202 measurable, 140 unmeasurable"
    dim: "P1020_T120 115 of 126 measurable (strip units, single date 2026-11-29); P1020_T307 54 of 126 (4 epochs, cross-epoch); P1083_T294 33 of 90 (strip units, single date 2026-10-08); 1151 detector-exposures reused read-only from the muse_eclipticskyflat grids; texp classes never pooled"
  - label: "Groups passing ALL frozen gates"
    value: "0 of 202 measurable (0 in every texp class)"
    dim: "gates: amplitude 9 groups pass, reproducibility 55, column-dominance 44, bright-dilation 15 (descriptive totals only; verdicts are per class)"
  - label: "P1020_T120 sensitivity (strip, 1 date)"
    value: "median stepRMS 1.841e-03 vs floor 1.745e-03"
    dim: "median strip-split r_split +0.275 vs shuffle p95 +0.306; detection floors 1.19 to 14.35 x1e-3; median per-boundary SE 1.183e-03; 1 near-miss"
  - label: "P1020_T307 sensitivity (cross-epoch)"
    value: "median stepRMS 1.138e-03 vs floor 1.251e-03"
    dim: "median epoch-split r_split +0.670 vs shuffle p95 +0.322 (epoch-repeating texture at the shuffle floor in amplitude); floors 1.17 to 5.13 x1e-3; median SE 3.808e-04"
  - label: "P1083_T294 sensitivity (strip, 1 date)"
    value: "median stepRMS 7.219e-03 vs floor 1.758e-02"
    dim: "median strip-split r_split +0.044 vs shuffle p95 +0.307; floors 9.95 to 97.71 x1e-3; median SE 4.726e-03"
  - label: "Near-miss (not claimed)"
    value: "1020 P1020_T120 F213 wfi06 passes gates 1+2+3, bright variant unmeasurable"
    dim: "stepRMS 1.416e-3 = 2.38x floor, strip r_split +0.716 vs p95 +0.448, col/row 1.85; frozen gate 4 requires a measurable bright variant, so it fails and is tabled, not claimed"
  - label: "Top amplitude-ratio group"
    value: "1020_P1020_T120_F184_wfi03 at 2.86x floor but fails reproducibility"
    dim: "stepRMS 2.943e-03, r_split +0.357 vs p95 +0.266, col/row 2.22"
  - label: "Shuffle false positives"
    value: "0 of 4040 pass amplitude; 0 joint gate1+2"
    dim: "20 realisations per measurable group with plane refit; 41 of 4040 pass the reproducibility gate alone"
  - label: "Pixel-stage targeted fallback"
    value: "0 of 1 PIXEL-CONFIRMED (1020 P1020_T120 F062 wfi18)"
    dim: "corr_grid 0.882 PASS, g/gshift 1.92 PASS, true/fake64 1.11 PASS, col/rot90 0.31 FAIL (row steps larger); r_rot180 0.191"
  - label: "muse_eclipticskyflat comparison (quoted)"
    value: "fallback group A8 9.69 x1e-3 vs shuffle 2.96 x1e-3, r_split 0.824"
    dim: "their arcmin-scale 2D patterns are quoted, not re-measured; the segment decomposition shows no channel-pinned component passing the frozen gates"
  - label: "Planted recovery"
    value: "ALL PASS (grid + pixel)"
    dim: "grid alternating corr 1.000 ratio 0.998, pedestal corr 0.999 ratio 1.034, null 0.0; pixel differential alternating corr 1.000 ratio 0.999, isolated step 0.910 at boundary 15, fake-pinned plant suppressed to 0.060"
  - label: "Pilot (reuse validation)"
    value: "PASS (exact)"
    dim: "reproduces muse_eclipticskyflat published 1020 P1020_T120 F062 wfi01 A8 1.065987e-2 and r_split 0.955605 from the same grids"
  - label: "Segment geometry source"
    value: "romancal 1.2.0 refpix (REF=4, CHAN_WIDTH=128, N_DETECT_CHAN=32) + L2 audit + ecliptic crosstalk precedent"
    dim: "channel c = science columns [128c-4, 128c+123]; 31 boundaries at x=128c+124; block-column purity 96.875 percent"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1020 and 1083 (ecliptic fields); data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1020 and 1083 ecliptic fields
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Segment-scale column-step amplitude stepRMS (fractional x1e-3) with the 2x block-shuffle detection floor per measurable group, measured on the reused muse_eclipticskyflat grids (points in texp-class then filter then detector order)"
  plot:
    mode: points
    x_label: "measurable-group index (sorted by texp class, filter, detector)"
    y_label: "stepRMS_seg and 2x shuffle floor (fractional x1e-3)"
    series:
    - label: "stepRMS_seg (x1e-3)"
      color: "#2471a3"
      points:
        - [1, 1.504]
        - [2, 1.938]
        - [3, 1.644]
        - [4, 2.398]
        - [5, 1.86]
        - [6, 1.785]
        - [7, 1.689]
        - [8, 2.068]
        - [9, 1.886]
        - [10, 2.104]
        - [11, 1.836]
        - [12, 2.267]
        - [13, 2.069]
        - [14, 1.905]
        - [15, 1.64]
        - [16, 1.722]
        - [17, 2.1]
        - [18, 1.841]
        - [19, 1.925]
        - [20, 1.465]
        - [21, 1.884]
        - [22, 2.485]
        - [23, 1.619]
        - [24, 1.974]
        - [25, 1.876]
        - [26, 2.073]
        - [27, 2.42]
        - [28, 1.819]
        - [29, 1.963]
        - [30, 2.184]
        - [31, 1.993]
        - [32, 2.076]
        - [33, 1.741]
        - [34, 2.472]
        - [35, 2.187]
        - [36, 1.457]
        - [37, 1.619]
        - [38, 3.585]
        - [39, 1.898]
        - [40, 2.219]
        - [41, 1.231]
        - [42, 1.69]
        - [43, 1.811]
        - [44, 2.003]
        - [45, 2.043]
        - [46, 1.618]
        - [47, 2.709]
        - [48, 1.885]
        - [49, 1.817]
        - [50, 3.076]
        - [51, 1.479]
        - [52, 1.34]
        - [53, 1.366]
        - [54, 1.491]
        - [55, 2.495]
        - [56, 1.419]
        - [57, 1.719]
        - [58, 1.379]
        - [59, 1.763]
        - [60, 1.928]
        - [61, 1.735]
        - [62, 2.068]
        - [63, 1.768]
        - [64, 1.231]
        - [65, 1.31]
        - [66, 2.347]
        - [67, 1.766]
        - [68, 1.253]
        - [69, 1.581]
        - [70, 1.845]
        - [71, 1.705]
        - [72, 1.961]
        - [73, 1.412]
        - [74, 2.34]
        - [75, 1.276]
        - [76, 1.52]
        - [77, 1.496]
        - [78, 1.273]
        - [79, 1.612]
        - [80, 2.217]
        - [81, 2.474]
        - [82, 1.878]
        - [83, 2.943]
        - [84, 4.088]
        - [85, 3.045]
        - [86, 2.295]
        - [87, 2.291]
        - [88, 2.139]
        - [89, 2.219]
        - [90, 1.806]
        - [91, 3.006]
        - [92, 3.14]
        - [93, 3.571]
        - [94, 2.906]
        - [95, 2.414]
        - [96, 3.754]
        - [97, 2.21]
        - [98, 1.041]
        - [99, 0.851]
        - [100, 1.053]
        - [101, 1.544]
        - [102, 1.335]
        - [103, 1.416]
        - [104, 1.345]
        - [105, 1.968]
        - [106, 1.31]
        - [107, 1.683]
        - [108, 1.347]
        - [109, 1.069]
        - [110, 1.427]
        - [111, 1.588]
        - [112, 1.244]
        - [113, 0.99]
        - [114, 2.625]
        - [115, 1.343]
        - [116, 1.094]
        - [117, 0.969]
        - [118, 1.059]
        - [119, 1.79]
        - [120, 1.114]
        - [121, 1.208]
        - [122, 1.152]
        - [123, 1.674]
        - [124, 1.426]
        - [125, 1.745]
        - [126, 1.471]
        - [127, 1.327]
        - [128, 1.314]
        - [129, 0.982]
        - [130, 1.198]
        - [131, 1.231]
        - [132, 1.117]
        - [133, 0.903]
        - [134, 1.257]
        - [135, 1.135]
        - [136, 1.403]
        - [137, 1.313]
        - [138, 1.523]
        - [139, 1.164]
        - [140, 1.254]
        - [141, 0.764]
        - [142, 1.015]
        - [143, 1.576]
        - [144, 0.787]
        - [145, 0.808]
        - [146, 0.869]
        - [147, 1.226]
        - [148, 1.022]
        - [149, 1.566]
        - [150, 0.922]
        - [151, 0.753]
        - [152, 1.008]
        - [153, 0.904]
        - [154, 1.411]
        - [155, 0.999]
        - [156, 0.935]
        - [157, 1.074]
        - [158, 1.44]
        - [159, 1.141]
        - [160, 1.758]
        - [161, 0.938]
        - [162, 1.005]
        - [163, 1.528]
        - [164, 1.279]
        - [165, 1.42]
        - [166, 1.094]
        - [167, 1.03]
        - [168, 0.666]
        - [169, 0.885]
        - [170, 6.06]
        - [171, 2.838]
        - [172, 3.107]
        - [173, 3.523]
        - [174, 2.423]
        - [175, 5.073]
        - [176, 6.735]
        - [177, 2.958]
        - [178, 2.894]
        - [179, 6.106]
        - [180, 7.219]
        - [181, 6.845]
        - [182, 13.472]
        - [183, 7.832]
        - [184, 12.978]
        - [185, 1.95]
        - [186, 13.817]
        - [187, 9.056]
        - [188, 14.289]
        - [189, 8.609]
        - [190, 8.124]
        - [191, 9.201]
        - [192, 9.121]
        - [193, 4.943]
        - [194, 10.514]
        - [195, 7.788]
        - [196, 9.769]
        - [197, 18.717]
        - [198, 29.899]
        - [199, 20.322]
        - [200, 3.407]
        - [201, 3.357]
        - [202, 4.271]
    - label: "2x shuffle floor (x1e-3)"
      color: "#a5511b"
      points:
        - [1, 6.91]
        - [2, 6.979]
        - [3, 9.668]
        - [4, 6.25]
        - [5, 4.611]
        - [6, 8.489]
        - [7, 3.814]
        - [8, 4.031]
        - [9, 7.683]
        - [10, 3.342]
        - [11, 4.801]
        - [12, 10.68]
        - [13, 6.911]
        - [14, 7.057]
        - [15, 7.662]
        - [16, 4.074]
        - [17, 4.598]
        - [18, 6.02]
        - [19, 3.524]
        - [20, 3.101]
        - [21, 3.528]
        - [22, 4.173]
        - [23, 2.784]
        - [24, 3.422]
        - [25, 3.619]
        - [26, 2.21]
        - [27, 3.491]
        - [28, 3.813]
        - [29, 3.05]
        - [30, 3.815]
        - [31, 3.408]
        - [32, 3.354]
        - [33, 2.456]
        - [34, 4.858]
        - [35, 4.952]
        - [36, 2.358]
        - [37, 1.989]
        - [38, 3.844]
        - [39, 2.235]
        - [40, 2.084]
        - [41, 2.429]
        - [42, 2.067]
        - [43, 2.013]
        - [44, 3.599]
        - [45, 3.871]
        - [46, 3.828]
        - [47, 6.801]
        - [48, 2.357]
        - [49, 2.553]
        - [50, 11.029]
        - [51, 5.09]
        - [52, 3.275]
        - [53, 2.309]
        - [54, 2.266]
        - [55, 4.103]
        - [56, 2.031]
        - [57, 2.131]
        - [58, 2.364]
        - [59, 3.271]
        - [60, 3.483]
        - [61, 3.35]
        - [62, 3.121]
        - [63, 2.239]
        - [64, 2.741]
        - [65, 2.341]
        - [66, 4.965]
        - [67, 4.882]
        - [68, 3.525]
        - [69, 4.616]
        - [70, 4.885]
        - [71, 3.296]
        - [72, 4.208]
        - [73, 2.879]
        - [74, 4.093]
        - [75, 3.181]
        - [76, 4.084]
        - [77, 3.73]
        - [78, 4.812]
        - [79, 2.635]
        - [80, 5.632]
        - [81, 5.566]
        - [82, 2.522]
        - [83, 2.059]
        - [84, 4.658]
        - [85, 2.226]
        - [86, 2.141]
        - [87, 2.96]
        - [88, 2.438]
        - [89, 3.068]
        - [90, 4.783]
        - [91, 3.712]
        - [92, 3.763]
        - [93, 10.091]
        - [94, 2.716]
        - [95, 3.234]
        - [96, 14.354]
        - [97, 5.593]
        - [98, 2.13]
        - [99, 1.358]
        - [100, 1.588]
        - [101, 2.212]
        - [102, 1.266]
        - [103, 1.189]
        - [104, 5.02]
        - [105, 3.712]
        - [106, 3.859]
        - [107, 1.958]
        - [108, 1.235]
        - [109, 1.219]
        - [110, 2.478]
        - [111, 2.411]
        - [112, 1.322]
        - [113, 5.682]
        - [114, 7.781]
        - [115, 3.014]
        - [116, 4.776]
        - [117, 3.198]
        - [118, 2.484]
        - [119, 3.603]
        - [120, 3.013]
        - [121, 2.364]
        - [122, 5.135]
        - [123, 4.483]
        - [124, 4.368]
        - [125, 3.126]
        - [126, 3.868]
        - [127, 4.72]
        - [128, 2.816]
        - [129, 2.923]
        - [130, 2.328]
        - [131, 3.908]
        - [132, 5.047]
        - [133, 2.41]
        - [134, 2.482]
        - [135, 2.436]
        - [136, 1.96]
        - [137, 3.189]
        - [138, 3.064]
        - [139, 2.282]
        - [140, 2.31]
        - [141, 2.313]
        - [142, 1.56]
        - [143, 2.561]
        - [144, 2.82]
        - [145, 2.436]
        - [146, 2.221]
        - [147, 1.943]
        - [148, 1.828]
        - [149, 3.127]
        - [150, 2.375]
        - [151, 2.248]
        - [152, 2.053]
        - [153, 1.97]
        - [154, 3.494]
        - [155, 2.656]
        - [156, 2.041]
        - [157, 2.342]
        - [158, 1.874]
        - [159, 2.521]
        - [160, 2.862]
        - [161, 1.473]
        - [162, 1.172]
        - [163, 3.611]
        - [164, 3.517]
        - [165, 1.392]
        - [166, 1.424]
        - [167, 1.602]
        - [168, 4.507]
        - [169, 3.116]
        - [170, 48.171]
        - [171, 17.7]
        - [172, 22.518]
        - [173, 18.607]
        - [174, 16.574]
        - [175, 13.204]
        - [176, 42.094]
        - [177, 29.32]
        - [178, 24.104]
        - [179, 68.304]
        - [180, 31.463]
        - [181, 30.573]
        - [182, 63.661]
        - [183, 76.221]
        - [184, 44.448]
        - [185, 9.952]
        - [186, 77.648]
        - [187, 35.158]
        - [188, 61.425]
        - [189, 34.696]
        - [190, 40.952]
        - [191, 67.537]
        - [192, 26.447]
        - [193, 45.822]
        - [194, 51.145]
        - [195, 27.88]
        - [196, 46.769]
        - [197, 97.714]
        - [198, 76.672]
        - [199, 47.283]
        - [200, 17.348]
        - [201, 13.005]
        - [202, 15.804]
reproduce:
  command: "sh code/muse_eclipticgain/run_all.sh"
  files:
    - path: findings/code/roman-commissioning-ecliptic-readout-segment-level-steps/RULES.md
      label: "Frozen rules (dated 2026-12-14T15:57Z, before any segment statistic); gates identical to muse_kepgain; per-texp-class never pooled; kepgain/deepgain B1/B2/B3 mechanics adopted at freeze"
    - path: findings/code/roman-commissioning-ecliptic-readout-segment-level-steps/run_all.sh
      label: "Commands in order (load-gated)"
    - path: findings/code/roman-commissioning-ecliptic-readout-segment-level-steps/run_gated.sh
      label: "Load-gated single-worker launcher (start only below load 40, never at 48 or above, nice 19 ionice 3, thread vars 1)"
    - path: findings/code/roman-commissioning-ecliptic-readout-segment-level-steps/eclipticgain_lib.py
      label: "Frozen Stage-A pipeline library (profiles, cubic segment offsets, steps, shuffle null), shared by census and planted runs"
    - path: findings/code/roman-commissioning-ecliptic-readout-segment-level-steps/l3io.py
      label: "HTTP range-read helper for public-bucket ASDF arrays (copied read-only from muse_eclipticskyflat)"
    - path: findings/code/roman-commissioning-ecliptic-readout-segment-level-steps/00_pilot.py
      label: "Pilot reproducing muse_eclipticskyflat published group statistics from the same grids (frozen PASS rule)"
    - path: findings/code/roman-commissioning-ecliptic-readout-segment-level-steps/01_census.py
      label: "Stage A census on reused muse_eclipticskyflat grids: both axes, bright variant, C1 shuffle null (20 realisations per measurable group), r_xdet and r_xfilt within texp class, frozen gates, leave-one-detector-out"
    - path: findings/code/roman-commissioning-ecliptic-readout-segment-level-steps/02_planted_grid.py
      label: "Grid-stage planted recovery (alternating, single-pedestal, null) through the identical pipeline"
    - path: findings/code/roman-commissioning-ecliptic-readout-segment-level-steps/03_pixel.py
      label: "Stage B pixel verification: exact per-channel masked-pixel medians with the eclipticskyflat frozen mask, fine-profile g vs shifted gshift, fake grids Delta 32/64, rot90, rot180, differential plants P1/P2/P3"
    - path: findings/code/roman-commissioning-ecliptic-readout-segment-level-steps/04_summary.py
      label: "Headline tables and figures (figures viewed by the agent; sizes in work HANDOFF)"
    - path: findings/code/roman-commissioning-ecliptic-readout-segment-level-steps/05_make_entry.py
      label: "This entry generator"
    - path: findings/code/roman-commissioning-ecliptic-readout-segment-level-steps/tables.txt
      label: "Concatenated tables (per-group census for all 342 groups, per-texp-class sensitivity medians, per-boundary steps for Stage-B near-miss and top-ratio groups, pixel-stage gates and steps, planted grid and pixel, pooled descriptive significance, shuffle false-positive tally, pilot)"
    - path: findings/assets/roman-commissioning-ecliptic-readout-segment-level-steps/fig_census.png
      label: "Census overview by texp class - amplitude vs shuffle floor with the frozen 2x gate; unit-split r_split vs shuffled p95 with the 0.5 gate"
    - path: findings/assets/roman-commissioning-ecliptic-readout-segment-level-steps/fig_fallback.png
      label: "Targeted fallback 1020 P1020_T120 F062 wfi18 - pixel vs grid per-boundary steps with uncertainties; boundary steps g vs shifted fake windows gshift"
    - path: findings/assets/roman-commissioning-ecliptic-readout-segment-level-steps/fig_zdist.png
      label: "Pooled descriptive per-boundary significance step over shuffle sigma, real vs shuffle (not pooled for verdicts)"
  repo: "https://github.com/macrogrants/skydex"
  data_inputs: "Roman public bucket L2 _cal.asdf and L4 _cat.parquet (range reads, pixel stage only, 3 detector-frames); the muse_eclipticskyflat entry stored 128-px block grids (1151 OK non-BADQ detector-exposures of programs 1020/1083) reused read-only after an exact-reproduction pilot; grids are rebuilt by that entry staged scripts from the same public L2 frames"
known_check:
  date: "2026-12-14"
  sources:
    - "Skydex index"
  result: "Not applicable (instrument-product measurement, no objects or positions claimed); novelty checked against the Skydex findings corpus and the whole project tree on 2026-12-14 (no prior per-amplifier segment-step measurement in any field other than the disjoint COMPLETE siblings deepgain, bulgegain, kepgain and m13gain, quoted and not recounted)"
reported_to: "not yet"
---

## Evidence
The observable frozen in RULES.md (2026-12-14T15:57Z, before any segment
statistic) is the per-boundary LEVEL STEP across the 31 internal
readout-channel boundaries of each WFI detector in the ecliptic fields
1020/1083 - distinct from the muse_eclipticskyflat whole-detector 2D
arcmin patterns for this same field (quoted here, never re-measured),
the ecliptic read-noise covariance (spatial bands, explicitly never
amplifiers), the ecliptic crosstalk ghost coefficients (same geometry,
pair coupling not level offsets), and the disjoint COMPLETE segment-step
censuses in the deep fields, bulge, Kepler tile and M13 (their gates are
adopted verbatim; their fields are not recounted). Exposure-time classes
are never pooled: P1020_T307 (306.75962 s; 4 epochs) is the only class
where cross-epoch reproducibility is claimable; P1020_T120 (120.17387 s;
2026-11-29) and P1083_T294 (294.10974 s; 2026-10-08) are single-date
strip classes whose split-half is strip positions on one date. The
segment geometry is SOURCED on disk (romancal refpix REF=4,
CHAN_WIDTH=128, N_DETECT_CHAN=32; L2 audit border columns and amp33; this
field crosstalk precedent): segment c = science columns [128c-4,
128c+123], boundaries at x=128c+124. A 128-px block column of the reused
grids is 96.875 percent single-channel; planted tests calibrate recovery
to 99.8-103.4 percent. Stage A reuses all 1151 grids read-only; Stage B
range-reads 3 detector-frames in memory (0 retained). No frozen threshold
was widened after any result; a key-parsing mechanics fix in the summary
script (texp-class names contain an underscore) changed no gate or value.

## Measured
UNKNOWN-OBJECTS: none - no astrophysical source or object is claimed.
Over 342 frozen groups: 202 measurable (T120 115, T307 54, T294 33), 0
STEP-PATTERN in any class, 1 near-miss (1020 P1020_T120 F213 wfi06:
stepRMS 1.416e-03 = 2.38x floor,
strip r_split +0.716, col/row 1.85, bright variant unmeasurable). Gate
singles (descriptive totals across classes; verdicts are per class):
amplitude 9, reproducibility
55, column-dominance
44, bright-dilation
15. Per-class sensitivities are in the
summary rows and tables.txt; the T307 median epoch-split r_split
+0.670 shows epoch-repeating fine texture exists in this
field, but its segment-step amplitude sits at the shuffle floor
(1.138e-03 vs 1.251e-03) so no group passes the
amplitude gate jointly. The targeted pixel measurement of the fallback
group (1020 P1020_T120 F062 wfi18) is NOT PIXEL-CONFIRMED: it passes
grid reproduction, boundary sharpness and the shifted-grid test but fails
column-axis dominance (row steps larger = 2D texture). 0 of 4040 shuffle
realisations pass the amplitude gate (joint gate1+2 false-positive rate
0). Real fine-scale column structure above the shuffle floor exists
(pooled descriptive |step/sigma_shuffle| > 3 in
145 of 5765 boundary measurements vs
10.7 expected), consistent with the
muse_eclipticskyflat 2D patterns; it is not channel-pinned. Figures were
generated on kurn and VIEWED by the agent (fig_census 68 KB, fig_fallback
42 KB, fig_zdist 19 KB; all at most 150 KB and legible, with the texp-class
legend and gate lines as captioned).

## Controls
C1 block-shuffle null per measurable group (20 realisations, plane
refitted, seed includes the realisation index; false-positive tally for
gate1, gate2 and joint gate1+2); fake boundaries - shifted segment grids
Delta 32 (reported with its predicted median degeneracy) and Delta 64
(gated), +64-pixel shifted fine-profile windows, 90-degree-rotated row
segments, 180-degree reversed-channel diagnostic; cross-detector
correlations within (program, texp class, filter) and cross-filter
within (program, texp class, detector), never across texp classes;
leave-one-detector-out (0-0); visit split (epoch split for T307, strip
split for the single-date classes, labelled as such in every table);
bright-mask dilation variant per group; planted recovery at both stages
including fake-boundary specificity (suppressed to
0.060 of planted amplitude).

## Not checked
- NED/SIMBAD/Gaia/TNS/VSX/ALeRCE/ExoplanetArchive known-object checks:
  NOT RUN - not applicable, no objects or positions are claimed.
- Direct preceding-exposure latent (persistence) pixel pairing: NOT RUN
  (multi-unit aggregate; bounded by block medians over at least 1000
  pixels, two 5-sigma clips and the bright-mask variant; no single-unit
  feature is claimed; the latent term for these programs is the separate
  muse_eclipticpersistence measurement).
- Satellite trails: not explicitly masked (stated limitation; row-like
  structure must survive the unit-split and column-dominance gates).
- The 1083 stare segments are not measured (inherited frozen sample;
  single pointing confounds sky-fixed and detector-fixed structure).
- Only the frozen 64-exposure eclipticskyflat sample is analysed; the
  full 1020/1083 populations (420/240 exposures in the inventory) are the
  sampling frame and the stated sensitivity is for this sample. L3 coadd
  pixels not measured. Live validator on the real corpus is the
  coordinator check; this agent ran the offline validator in a scratch
  copy only. git/PR/publishing: not done by this agent, per rules.
