---
id: roman-commissioning-1061-readout-segment-level-steps
name: "Roman commissioning: per-amplifier readout-segment level steps in program 1061 - census and limits"
short_description: "Per-amplifier segment level steps in program 1061 masked-sky residuals: census and limits"
claim: "Per-amplifier readout-segment LEVEL STEPS are censused in Roman commissioning program 1061 (Abell 3128 field, single imaging night 2026-10-26/27 UTC, filters F062/F106/F146/F158/F213, 9 pointing steps of 205 arcsec per filter, roll span 0.182 deg) from masked L2 cal pixels, in rules frozen 2026-12-14T15:56Z before any segment statistic. The WFI readout segment geometry is SOURCED from on-disk project materials, not assumed: the romancal 1.2.0 refpix module vendored in the project (Const REF=4, CHAN_WIDTH=128, the number of columns in a channel (detector amplifier), N_DETECT_CHAN=32), the L2 data-product audit (border_ref_pix_left [nread,4096,4]; amp33 [nread,4096,128]), and the readout-geometry precedents frozen by the crosstalk agents including this field (muse_1061crosstalk, 32 readout outputs): each detector is read through 32 segments of 128 raw columns, segment c spanning science columns [128c-4, 128c+123], with 31 internal boundaries at x=128c+124. The frozen sample reuses the complete muse_1061skyflat grid set READ-ONLY (45 exposures, second exposure per pointing group, 810 detector-exposures, 90 (filter,detector) groups, 9 pointings each), after a pilot that reproduces muse_1061skyflat published values for F062 wfi06 exactly (A8 5.498502e-3, pointing-split r 0.744618; both differences 0.000000 to printed precision). Single-night limit stated throughout: the visit split IS the pointing split (early P01-P05 vs late P06-P09); there is no cross-night or cross-epoch test, and a night-long detector-frame drift cannot be separated from a static segment pattern. RESULT AT CENSUS LEVEL: a quantified null. 0 of 82 measurable groups pass all four frozen gates (STEP-PATTERN 0 of 90; 8 groups unmeasurable with fewer than 24 cross-pointing-valid boundaries). Gate singles among measurable: amplitude above 2x shuffle floor 2, pointing-split reproducibility r_split>=0.5 and above shuffle p95 28, column-over-row dominance 15, bright-dilation 0. Two near-misses pass gates 1+2+3 and fail only gate 4 (F213 wfi06, F213 wfi14), because the bright-mask variant grids are unmeasurable in every group under the all-9-pointings intersection (pre-freeze support inventory: 0 of 90 groups reach 24 cross-pointing-valid boundaries on Gb, median 0; the same collapse muse_1061skyflat recorded for its dilation gate). The frozen gate was NOT relaxed after seeing this. Median column-step amplitude 2.33x1e-3 fractional against a median shuffle floor 1.77x1e-3; median pointing-split r_split +0.403 vs shuffle p95 0.316; median adjacent-pointing r_adj +0.170; median column/row ratio 1.13; median per-boundary 1-sigma pointing-scatter SE 1.35x1e-3. Detection floors (2x shuffle median stepRMS) per filter, median over groups: F062 4.44x1e-3, F106 4.43x1e-3, F146 2.81x1e-3, F158 4.15x1e-3, F213 2.12x1e-3; overall range 1.06 to 10.02 x1e-3 (median 3.53); median per-boundary SE range across groups 0.28 to 3.46 x1e-3. These are the upper limits on any pointing-reproducible channel-pinned per-segment step in program 1061 at 128-px channel granularity on this night. 0 of 1640 block-shuffle realisations pass the amplitude gate (joint gate1+2 false-positive rate 0 on shuffles). Pooled per-boundary |step/sigma_shuffle| exceeds 3 in 104 of 2485 real boundary measurements vs 4.8 expected under block shuffles (real p99 3.98 vs shuffle p99 2.58): real fine-scale column texture exists in these residuals but, at census level, is neither reproducible across pointings jointly with the other frozen gates nor dilation-tested, because the bright variant collapsed. TARGETED PIXEL STAGE (frozen fallback rule, labelled targeted, NOT a census): because no group passed the census gates, the frozen fallback = the measurable group with the largest stepRMS/shuffle-floor ratio, F213 wfi14 (ratio 2.07x, one of the two near-misses; grid gates 1+2+3 pass, gate 4 unmeasurable), was measured at pixel level with exact segment geometry on fresh L2 range reads of its 9 pointing frames (identical muse_1061skyflat mask). It passes all four frozen PIXEL gates: grid reproduction corr 0.984 (>=0.5), boundary sharpness g/gshift 2.17 (>=1.5), column dominance pix/rot90 1.88 (>1.5), and true-vs-half-channel-shifted pix/fake64 1.24 (>1.10; fake32 reported with its predicted median degeneracy), with reversed-channel correlation r_rot180 0.188 (no reversed-geometry symmetry). Its census verdict nevertheless remains NO-STEP-PATTERN under the frozen rules, solely because gate 4 (bright-mask dilation) is unmeasurable in this field; it is therefore reported as a pixel-confirmed targeted near-miss and candidate readout-segment level offset, NOT as a census detection, and no frozen threshold was widened. Cross-filter coherence for this group is r_xfilt +0.560 and cross-detector r_xdet +0.097 (reported; the FILTER-COMMON flag standard is 0.5 and classification applies only to STEP-PATTERN groups, of which there are none). PLANTED recovery passes at both stages (grid: alternating channel pattern corr 1.000 ratio 0.998, single-channel pedestal corr 0.999 ratio 1.114, null plant 0.0; pixel, differential: alternating corr 1.000 ratio 0.999, isolated step recovered at 0.911 of planted at the correct boundary 15 with the predicted half-amplitude split under the Delta=64 fake grid (0.417, predicted 0.5) and the predicted Delta=32 median degeneracy (0.673); a pattern pinned to Delta=64 FAKE boundaries is suppressed to 0.047 of its amplitude by the true-geometry estimator, the frozen specificity test). Fake-boundary controls: shifted segment grids (Delta=32 reported, Delta=64 gated), +64-px shifted fine-profile windows (gshift), 90-degree-rotated row segments, and the 180-degree reversed-channel diagnostic are all computed and reported. muse_1061skyflat detector-level 2D pattern values (56 measurable maps by its rule, 0 reproducible patterns, median A8 3.71e-3 vs shuffle 2.59e-3) are QUOTED, not re-measured. No astrophysical source or object is claimed (UNKNOWN table empty); no cause (bias, reference-pixel correction, flat error) is attributed beyond the named controls; this is an instrument-product measurement and its stated single-night sensitivity."
claim_type: null-result
status: candidate
kind: readout-segment-level-step-census
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-1061-readout-segment-level-steps/fig_census.png
    label: "A: column-step amplitude vs block-shuffle floor by filter (90 groups). B: pointing-split r and adjacent-pointing r_adj vs shuffled p95."
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-commissioning-1061-readout-segment-level-steps/fig_census.png
  figure_caption: "(A) Segment-scale column-step amplitude stepRMS_seg vs the block-shuffle floor per measurable 1061 group, coloured by filter; the dashed line is the frozen 2x gate. (B) Pointing-split reproducibility r_split (P01-P05 vs P06-P09; the epoch-split equivalent on this single night) in grey and adjacent-pointing r_adj in orange against the shuffled p95; the dashed line is the frozen r>=0.5 gate. No group passes all four frozen census gates; the bright-dilation gate is unmeasurable in every group (Gb support 0 of 90)."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI 1061 F213 wfi14 readout-segment steps (targeted pixel fallback, census near-miss)
- Roman WFI 1061 F213 wfi06 readout-segment step near-miss (gates 1+2+3 pass, bright variant unmeasurable)
- Roman WFI 1061 F213 wfi14 readout-segment step near-miss (gates 1+2+3 pass, bright variant unmeasurable)
- Roman WFI 1061 five-filter per-amplifier segment-step census (90 groups, single night)
summary_rows:
  - label: "Sample measured"
    value: "90 (filter,detector) groups; 82 measurable, 8 unmeasurable"
    dim: "810 detector-exposures reused read-only from the muse_1061skyflat grids (45 exposures = 5 filters x 9 pointings, second exposure per pointing group, single night 2026-10-26/27 UTC, all 18 detectors, all OK); 0 new frames at census stage; 9 detector-frames range-read at the pixel stage for the one targeted-fallback group, in-memory only"
  - label: "Groups passing ALL frozen census gates"
    value: "0 of 82 measurable (STEP-PATTERN 0)"
    dim: "frozen gates: amplitude >2x shuffle floor; pointing-split r_split>=0.5 and >shuffle p95 (P01-P05 vs P06-P09, the epoch-split equivalent this single night); column stepRMS>=1.5x row control; bright-dilation consistency. Gate singles 2/28/15/0"
  - label: "Near-misses (pass gates 1+2+3, bright variant unmeasurable)"
    value: "F213 wfi06, F213 wfi14"
    dim: "Gb support inventory before freeze: 0 of 90 groups reach 24 cross-pointing-valid boundaries on the bright grids (median 0), so gate 4 is unsatisfiable in this sample as frozen; thresholds unchanged"
  - label: "Targeted pixel fallback"
    value: "F213 wfi14: PIXEL-CONFIRMED under all 4 pixel gates, census verdict near-miss"
    dim: "frozen fallback = max stepRMS/shuffle ratio measurable group (2.07x). Pixel: corr_grid 0.984, g/gshift 2.17, pix/rot90 1.88, pix/fake64 1.24, r_rot180 0.188. Labelled targeted, not a census detection"
  - label: "Median column-step amplitude"
    value: "2.327e-03 fractional (segment-scale post-plane step RMS)"
    dim: "vs block-shuffle floor 1.765e-03; median col/row 1.13; median r_split +0.403 vs shuffle p95 0.316; median r_adj +0.170; median per-boundary SE 1.350e-03"
  - label: "Detection floors (2x shuffle median)"
    value: "1.06 to 10.02 x1e-3 (median 3.53)"
    dim: "per filter medians: F062 4.44x1e-3, F106 4.43x1e-3, F146 2.81x1e-3, F158 4.15x1e-3, F213 2.12x1e-3; median per-boundary SE 0.28 to 3.46 x1e-3 across groups; upper limits on any pointing-reproducible channel-pinned step this night"
  - label: "Shuffle false positives"
    value: "0 of 1640 realisations pass the amplitude gate"
    dim: "20 realisations per measurable group, plane refitted, seed includes realisation index; 82 exceed their own r_split p95 (the 5 percent self-consistency rate)"
  - label: "Pooled per-boundary significance"
    value: "real |z|>3 in 104 of 2485 vs 4.8 expected"
    dim: "real p99 3.98 vs shuffle p99 2.58; fine-scale column texture exists but fails the joint frozen census gates"
  - label: "Planted recovery"
    value: "ALL PASS (grid + pixel)"
    dim: "grid alternating corr 1.000, pedestal corr 0.999; pixel alternating corr 1.000, isolated step 0.911 at boundary 15, fake-pinned plant suppressed to 0.047"
  - label: "Pilot (reuse validation)"
    value: "PASS"
    dim: "reproduces muse_1061skyflat published F062 wfi06 values from the same grids with their exact aggregation: A8 5.498502e-3, pointing-split r 0.744618 (exact to printed precision)"
  - label: "Segment geometry source"
    value: "romancal 1.2.0 refpix (REF=4, CHAN_WIDTH=128, N_DETECT_CHAN=32) + L2 product audit + crosstalk precedents incl. this field"
    dim: "channel c = science columns [128c-4, 128c+123]; 31 internal boundaries at x=128c+124; single night, pointing-split = epoch-split equivalent, stated"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1061; data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1061 (five filters, single night)
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Segment-scale column-step amplitude stepRMS (fractional x1e-3) with the 2x block-shuffle detection floor, per measurable group, measured on the reused muse_1061skyflat grids"
  plot:
    mode: points
    x_label: "group index (sorted by filter then detector; measurable groups only)"
    y_label: "stepRMS_seg and 2x shuffle floor (fractional x1e-3)"
    series:
    - label: "stepRMS_seg (x1e-3)"
      color: "#2471a3"
      points:
        - [1, 4.391]
        - [2, 4.172]
        - [3, 2.859]
        - [4, 5.252]
        - [5, 2.595]
        - [6, 2.476]
        - [7, 2.86]
        - [8, 2.709]
        - [9, 1.893]
        - [10, 3.68]
        - [11, 5.169]
        - [12, 4.158]
        - [13, 2.976]
        - [14, 2.034]
        - [15, 2.471]
        - [16, 1.797]
        - [17, 1.885]
        - [18, 1.84]
        - [19, 3.391]
        - [20, 4.25]
        - [21, 5.639]
        - [22, 2.364]
        - [23, 2.331]
        - [24, 2.906]
        - [25, 2.649]
        - [26, 1.868]
        - [27, 4.516]
        - [28, 4.778]
        - [29, 4.643]
        - [30, 3.222]
        - [31, 2.681]
        - [32, 2.118]
        - [33, 1.736]
        - [34, 1.71]
        - [35, 2.177]
        - [36, 2.324]
        - [37, 2.031]
        - [38, 2.274]
        - [39, 2.632]
        - [40, 1.543]
        - [41, 2.932]
        - [42, 3.633]
        - [43, 3.185]
        - [44, 2.329]
        - [45, 1.833]
        - [46, 1.486]
        - [47, 1.713]
        - [48, 1.531]
        - [49, 1.462]
        - [50, 4.695]
        - [51, 3.165]
        - [52, 3.062]
        - [53, 3.247]
        - [54, 2.877]
        - [55, 1.914]
        - [56, 4.701]
        - [57, 5.231]
        - [58, 4.349]
        - [59, 2.986]
        - [60, 2.692]
        - [61, 2.663]
        - [62, 1.89]
        - [63, 1.618]
        - [64, 1.717]
        - [65, 1.308]
        - [66, 1.19]
        - [67, 1.061]
        - [68, 1.312]
        - [69, 1.242]
        - [70, 1.187]
        - [71, 1.096]
        - [72, 1.707]
        - [73, 1.072]
        - [74, 1.617]
        - [75, 1.585]
        - [76, 1.656]
        - [77, 1.208]
        - [78, 1.091]
        - [79, 1.032]
        - [80, 0.831]
        - [81, 1.014]
        - [82, 1.159]
    - label: "2x shuffle floor (x1e-3)"
      color: "#a5511b"
      points:
        - [1, 6.898]
        - [2, 8.277]
        - [3, 6.307]
        - [4, 8.253]
        - [5, 4.351]
        - [6, 3.031]
        - [7, 3.734]
        - [8, 4.529]
        - [9, 3.014]
        - [10, 6.755]
        - [11, 8.637]
        - [12, 6.239]
        - [13, 5.284]
        - [14, 3.716]
        - [15, 3.322]
        - [16, 3.067]
        - [17, 3.17]
        - [18, 3.947]
        - [19, 7.451]
        - [20, 7.616]
        - [21, 7.756]
        - [22, 4.926]
        - [23, 3.051]
        - [24, 3.388]
        - [25, 3.323]
        - [26, 2.957]
        - [27, 7.138]
        - [28, 8.563]
        - [29, 6.864]
        - [30, 5.293]
        - [31, 3.924]
        - [32, 2.961]
        - [33, 2.774]
        - [34, 2.844]
        - [35, 4.429]
        - [36, 3.657]
        - [37, 2.612]
        - [38, 2.523]
        - [39, 2.687]
        - [40, 2.11]
        - [41, 5.275]
        - [42, 6.889]
        - [43, 5.436]
        - [44, 3.965]
        - [45, 3.071]
        - [46, 2.267]
        - [47, 2.075]
        - [48, 2.311]
        - [49, 2.93]
        - [50, 7.552]
        - [51, 5.122]
        - [52, 3.583]
        - [53, 3.58]
        - [54, 3.633]
        - [55, 3.247]
        - [56, 7.014]
        - [57, 10.021]
        - [58, 8.336]
        - [59, 5.572]
        - [60, 4.168]
        - [61, 3.497]
        - [62, 2.532]
        - [63, 3.22]
        - [64, 4.146]
        - [65, 1.809]
        - [66, 2.085]
        - [67, 2.152]
        - [68, 2.294]
        - [69, 1.53]
        - [70, 1.185]
        - [71, 3.822]
        - [72, 3.024]
        - [73, 2.646]
        - [74, 1.625]
        - [75, 2.153]
        - [76, 2.31]
        - [77, 1.744]
        - [78, 1.056]
        - [79, 1.482]
        - [80, 3.564]
        - [81, 2.771]
        - [82, 1.932]
reproduce:
  command: "sh code/muse_1061gain/run_all.sh"
  files:
    - path: findings/code/roman-commissioning-1061-readout-segment-level-steps/RULES.md
      label: "Frozen rules (dated 2026-12-14T15:56Z, before any segment statistic); muse_kepgain gates and muse_deepgain B1/B2/B3 mechanics adopted at freeze (dated in RULES); single-night pointing-split stated"
    - path: findings/code/roman-commissioning-1061-readout-segment-level-steps/run_all.sh
      label: "Commands in order (gated)"
    - path: findings/code/roman-commissioning-1061-readout-segment-level-steps/run_gated.sh
      label: "Load-gated single-worker launcher (start only below load 40, never at 48 or above, nice 19 ionice 3, thread vars =1)"
    - path: findings/code/roman-commissioning-1061-readout-segment-level-steps/gain1061_lib.py
      label: "Frozen Stage-A pipeline library (profiles, cubic segment offsets, steps, shuffle null) shared by census and planted runs"
    - path: findings/code/roman-commissioning-1061-readout-segment-level-steps/l3io.py
      label: "HTTP range-read helper for public-bucket ASDF arrays (copied read-only from muse_1061skyflat)"
    - path: findings/code/roman-commissioning-1061-readout-segment-level-steps/00_pilot.py
      label: "Pilot reproducing muse_1061skyflat published F062 wfi06 statistics from the same grids (frozen PASS rule)"
    - path: findings/code/roman-commissioning-1061-readout-segment-level-steps/01_census.py
      label: "Stage A census on reused muse_1061skyflat grids: both axes, bright variant, C1 shuffle null (20 per measurable group), cross-detector and cross-filter correlations, r_adj diagnostic, frozen gates, leave-one-detector-out"
    - path: findings/code/roman-commissioning-1061-readout-segment-level-steps/02_planted_grid.py
      label: "Grid-stage planted recovery (alternating, single-pedestal, null) through the identical pipeline"
    - path: findings/code/roman-commissioning-1061-readout-segment-level-steps/03_pixel.py
      label: "Stage B pixel verification for STEP-PATTERN groups or the frozen targeted fallback: exact per-channel masked-pixel medians, fine-profile g vs gshift, shifted fake grids Delta=32/64, rot90, rot180, differential plants P1/P2/P3"
    - path: findings/code/roman-commissioning-1061-readout-segment-level-steps/04_summary.py
      label: "Headline tables and figures (figures viewed by the agent via scp copies)"
    - path: findings/code/roman-commissioning-1061-readout-segment-level-steps/05_make_entry.py
      label: "This entry generator"
    - path: findings/code/roman-commissioning-1061-readout-segment-level-steps/tables.txt
      label: "Concatenated tables (per-group sensitivity and gates for all measurable groups, unmeasurable list, per-boundary grid steps with SE and sigma_shuffle, pixel-stage gates and per-boundary steps for the targeted fallback, planted grid+pixel, pooled z quantiles, shuffle false-positive tally)"
    - path: findings/assets/roman-commissioning-1061-readout-segment-level-steps/fig_census.png
      label: "Census overview by filter - amplitude vs shuffle floor with the 2x gate; pointing-split r and adjacent-pointing r_adj vs shuffled p95 with the 0.5 gate"
    - path: findings/assets/roman-commissioning-1061-readout-segment-level-steps/fig_fallback.png
      label: "Targeted fallback group - pixel vs grid per-boundary steps with uncertainties; boundary steps g vs +64-px shifted fake windows gshift"
    - path: findings/assets/roman-commissioning-1061-readout-segment-level-steps/fig_zdist.png
      label: "Pooled per-boundary significance |step/sigma_shuffle|, real vs shuffle"
  repo: "https://github.com/macrogrants/skydex"
  data_inputs: "Roman public bucket L2 _cal.asdf and L4 _cat.parquet (range reads, pixel stage only, 9 detector-frames in memory); the muse_1061skyflat stored 128-px block grids (810 detector-exposures of program 1061) reused read-only after an exact-reproduction pilot; grids are rebuilt by that entry staged scripts from the same public L2 frames"
known_check:
  date: "2026-12-14"
  sources:
    - "Skydex index"
  result: "Not applicable (instrument-product measurement, no objects or positions claimed); novelty checked against the Skydex index (commit 6811e07d, 1003 findings), per-program query for 1061, the findings corpus and the whole project tree 2026-12-14"
reported_to: "not yet"
---

## Evidence
The observable frozen in RULES.md (2026-12-14T15:56Z, before any segment
statistic) is the per-boundary LEVEL STEP across the 31 internal
readout-channel boundaries of each WFI detector in program 1061 -
distinct from the whole-detector 2D patterns measured on the same grids
by muse_1061skyflat (quoted here, never re-measured), the noise
covariance of muse_1061readnoise (bands, explicitly never amplifiers),
the muse_1061crosstalk electrical ghost coefficients (same geometry,
pair coupling not level offsets), the plane and level terms (removed
before steps are formed), and the multiplicative star flat. The segment
geometry is SOURCED on disk (romancal 1.2.0 refpix module: REF=4,
CHAN_WIDTH=128, the number of columns in a channel (detector
amplifier), N_DETECT_CHAN=32; L2 product audit border_ref_pix_left
[nread,4096,4] and amp33 [nread,4096,128]; crosstalk precedents
including this field): segment c = science columns [128c-4, 128c+123],
boundaries at x=128c+124. A 128-px block column of the reused grids
contains 124 px of one channel and 4 px of the next (96.875 percent
purity); planted tests calibrate the resulting step recovery. Program
1061 is a single night (2026-10-26/27 UTC) with 9 pointing steps of
205 arcsec per filter and roll span 0.182 deg: the epoch-split IS the
pointing-split (P01-P05 vs P06-P09, stated everywhere), sky content
shifts by about 46 percent of a detector width between pointings, and
no cross-night reproducibility is tested - a night-long drift cannot
be separated from a static segment pattern. Stage A reuses all 810
muse_1061skyflat grids read-only; Stage B range-reads the 9 pointing
frames of the one targeted-fallback group (in-memory only). The
muse_kepgain frozen gates and the muse_deepgain Amendments B1 (exact
fake-grid medians), B2 (Delta=32 median degeneracy; gate on Delta=64)
and B3 (differential pixel plants) are adopted at freeze time; no
frozen threshold was widened after any result. The bright-mask variant
(Gb) is unmeasurable in all 90 groups under the all-9-pointings
intersection (pre-freeze support inventory), so census gate 4 cannot
be passed by any group in this sample; groups passing gates 1+2+3 are
reported as near-misses exactly as frozen.

## Measured
UNKNOWN-OBJECTS: none - no astrophysical source or object is claimed;
this is an instrument-product measurement whose headline is the verdict
and sensitivity table plus one targeted pixel measurement. Over the 90
frozen (filter,detector) groups: 82 measurable, 0 STEP-PATTERN,
2 near-misses (F213 wfi06, F213 wfi14). Gate singles among measurable:
amplitude 2, pointing-reproducibility 28, column-dominance 15,
bright-dilation 0 (unmeasurable everywhere). Median column-step
amplitude 2.327e-03 fractional vs shuffle floor 1.765e-03;
median r_split +0.403 vs shuffle p95 0.316; median
r_adj +0.170; per-filter detection floors (2x shuffle median)
F062 4.44x1e-3, F106 4.43x1e-3, F146 2.81x1e-3, F158 4.15x1e-3, F213 2.12x1e-3; median per-boundary SE 1.350e-03. 0 of 1640 shuffle
realisations pass the amplitude gate. Real fine-scale column structure
above the shuffle floor exists (pooled |step/sigma_shuffle| > 3 in
104 of 2485 boundary measurements vs 4.8 expected), but no
group passes the joint frozen census gates. The targeted pixel fallback
(frozen max-ratio rule) is F213 wfi14:

| F213 wfi14 (x1e-3 unless stated) | value | frozen gate | verdict |
|---|---|---|---|
| stepRMS_pix | 1.13 | - | - |
| fake64 shifted grid | 0.91 | true > 1.10x fake64 (1.24x) | PASS |
| rot90 row segments | 0.60 | true > 1.5x rot90 (1.88x) | PASS |
| g (boundary +-32 px) | 1.17 | g >= 1.5x gshift (2.17x) | PASS |
| gshift (+64 px windows) | 0.54 | - | - |
| corr(pixel, grid steps) | 0.984 | >= 0.5 | PASS |
| r_rot180 (reversed channels) | 0.188 | diagnostic | no reversed symmetry |

This group is PIXEL-CONFIRMED under the frozen pixel standard but its
census verdict remains a near-miss (gate 4 unmeasurable), so it is
reported as a candidate targeted measurement, not a census detection.
Full per-group and per-boundary tables in tables.txt.

## Controls
C1 block-shuffle null per measurable group (20 realisations, plane
refitted, seed includes the realisation index; 0/1640 pass the
amplitude gate, 82/1640 exceed their own r_split p95); fake
boundaries - shifted grids Delta=32 (reported, predicted median
degeneracy) and Delta=64 (gated), +64-px shifted fine-profile windows
gshift vs g, 90-degree-rotated row segments, 180-degree
reversed-channel diagnostic; detector-split (r_xdet per group;
leave-one-detector-out STEP-PATTERN count range 0-0); filter-split
(r_xfilt per group, FILTER-COMMON flag at 0.5 reported); pointing-split
(r_split P01-P05 vs P06-P09 = epoch-split equivalent this single night,
stated) plus r_adj and per-pointing step vectors in step_store;
bright-mask dilation variant (Gb) - unmeasurable in all groups, stated;
planted recovery at both stages including fake-boundary specificity
(suppressed to 0.047).

## Not checked
- NED/SIMBAD/Gaia/TNS/VSX/ALeRCE/ExoplanetArchive known-object checks:
  NOT RUN - not applicable, no objects or positions are claimed
  (offline validator only by this agent).
- Direct preceding-exposure latent (persistence) pixel pairing: NOT RUN
  (multi-pointing aggregate; bounded by block medians over >=1000 px,
  two 5-sigma clips and the bright variant; no single-pointing feature
  claimed).
- Satellite trails: not explicitly masked (inherited limitation).
- Figures viewed by the agent via scp copies before delivery: the census
  scatter (82 measurable groups, no group above the 2x gate line except
  the two labelled F213 near-misses at the gate), the fallback
  pixel-vs-grid step panels, and the real-vs-shuffle z histogram are
  all non-empty and consistent with the numeric tables; sizes
  20-63 KB, all <=150 KB.
- Cross-night/cross-epoch reproducibility: NOT TESTED by design
  (single night; pointing-split stated). Only the frozen 45-exposure
  muse_1061skyflat sample is analysed (of 108 imaging exposures in the
  population); sensitivity is for this sample. L3 coadds not measured.
- Live validator: coordinator check. git/PR/publishing: not done.
