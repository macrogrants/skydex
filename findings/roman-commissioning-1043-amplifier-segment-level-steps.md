---
id: roman-commissioning-1043-amplifier-segment-level-steps
name: "Roman commissioning: per-amplifier readout-segment level steps in program 1043 (F062/F158) - census across three epochs"
short_description: "Per-amplifier segment level steps in program 1043 (F062/F158) across three epochs - census and limits"
claim: "Per-amplifier readout-segment LEVEL STEPS are censused in Roman commissioning program 1043 (filters F062 and F158; 24 sampled exposures in three epochs E1 2026-09-20/10-08, E2 2026-10-14/11-06, E3 2026-11-11/12-06; 432 detector-exposures; 36 (filter,detector) groups; 31 sourced readout boundaries per detector; 1116 per-boundary step measurements) from masked L2 cal pixels, in rules frozen 2026-12-14 before any segment statistic. The readout segment geometry is SOURCED from on-disk project materials, not assumed: the romancal 1.2.0 refpix module vendored in the project (Const REF=4, CHAN_WIDTH=128 'the number of columns in a channel (detector amplifier)', N_DETECT_CHAN=32), the L2 data-product audit (border_ref_pix_left [nread,4096,4]; amp33 [nread,4096,128]), and the readout geometry precedent frozen in this field's muse_1043crosstalk rules plus transients2 vetting code: each detector is read through 32 segments of 128 raw columns, segment c spanning science columns [128c-4, 128c+123], with 31 internal boundaries at x=128c+124. The frozen sample reuses this field's published sky-flat grid set READ-ONLY (muse_1043skyflat, PR1484; 2 exposures per date; primary mask bbox+2px with no discs, two 5-sigma clips) after a pilot that reproduces that entry's published F062 wfi01 values exactly (A8_pooled 1.247570e-02 vs quoted 12.476e-3; r_within_median 0.488303 vs 0.48830; r_cross_min -0.208633 vs -0.20863). RESULT: a quantified NULL for epoch-stable channel-pinned segment steps. 0 of 36 measurable groups pass all four frozen gates: amplitude above 2x the block-shuffle floor (17 groups); epoch stability (0 groups: cross-epoch r_cross_min>=0.5 and > shuffle p95 in 1, within-epoch median r_within>=0.5 and > shuffle p95 in 3); column-axis dominance stepRMS>=1.5x the row-axis control (6); bright-mask dilation consistency (0); 0 near-misses. STEP-PATTERN groups: none. The closest group (F158 wfi03: stepRMS 10.25 x1e-3 = 2.58x floor, r_cross_min +0.537, r_within_median +0.146, col/row 2.05, passes 2 of gates 1/2/3) fails the frozen gates as tabled; thresholds unchanged after results. LIMITS: the median segment-scale column-step amplitude is 7.41 x1e-3 fractional against a shuffle floor of 4.12 x1e-3; the per-group detection floor (2x shuffle median stepRMS) ranges 4.50 to 24.91 x1e-3 (median 8.24) and the median per-boundary 1-sigma date-scatter uncertainty 3.70 to 9.21 x1e-3; median r_cross_min -0.019 vs shuffle p95 0.053 and median r_within_median +0.222 vs p95 0.210 (median chronological split r +0.049 reported ungated); 0 of 720 shuffle realisations pass the amplitude gate and 0 pass joint gate1+gate2. Real masked-sky column profiles contain fine-scale structure above the shuffle floor (pooled per-boundary |step/sigma_shuffle| > 3 in 156 of 1116 boundary measurements vs 1.8 expected under block shuffles; real p99 6.14 vs shuffle p99 2.54) - consistent with the detector-frame large-scale residuals muse_1043skyflat already measured for this field (0 of 36 groups reproducible 2D patterns there; focal-plane detector level offsets coherent there), which this entry does NOT re-measure; its per-group A8 values are QUOTED in tables.txt. A pixel-level measurement of 2 Stage-B group(s) with exact segment geometry (fresh L2 range reads of the first exposure of each of the 6 dates, identical frozen mask; selection: targeted fallback) finds 1 PIXEL-CONFIRMED-CHANNEL-PINNED under the frozen kepgain pixel gates (grid corr>=0.5, sharpness g/gshift>=1.5, col/rot90>1.5, true/fake64>1.10): F062 wfi01: corr_grid 0.742, g/gshift 3.22, col/rot90 1.38, true/fake64 1.56, pixel r_cross_min -0.145, confirmed False; F158 wfi03: corr_grid 0.739, g/gshift 1.62, col/rot90 1.74, true/fake64 1.50, pixel r_cross_min -0.025, confirmed True. NOTE on that count: the pixel-confirmed group is a targeted-fallback group that is NO-STEP-PATTERN in the frozen census (it fails the within-epoch epoch-stability gate and its bright variant is unmeasurable there), and its pixel epoch-mean step vectors do not reproduce across epochs (r_cross_min_pix in tables.txt is negative), so it is NOT a detection and no segment step is claimed for it; the census verdict stands. PLANTED recovery passes at both stages (grid: alternating corr 1.000 ratio 0.999, pedestal corr 0.999 ratio 1.000, null 0.0e+00; pixel differential: alternating corr 1.000 ratio 1.003; isolated step 0.911 of planted at boundary 15 with fake64 0.378 (predicted 0.5) and fake32 0.635 (predicted degeneracy ~1.0); fake-boundary-pinned plant suppressed to 0.057 by true geometry). Fake-boundary controls: shifted segment grids (Delta=32 reported with its predicted median degeneracy, Delta=64 gated), +64-px shifted fine-profile windows gshift, 90-degree-rotated row segments, and the 180-degree reversed-channel diagnostic are all computed and reported; the block-grid channel mixing (124 of 128 px per block column in one channel) is calibrated by the plants to ~94-100 percent step recovery. Caveats stated in the entry: roll_ref is NaN in the sibling index and pointings repeat near-identically within and across dates, so detector-vs-sky attribution rests on tile/pointing changes and epoch stability, not roll; only F062/F158 are measured (other 1043 filters not checked). No astrophysical source or object is claimed (UNKNOWN table empty); no cause (bias, reference-pixel correction, flat error) is attributed beyond the named controls; this is an instrument-product measurement and its stated sensitivity."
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
  - src: findings/assets/roman-commissioning-1043-amplifier-segment-level-steps/fig_census.png
    label: "A: column-step amplitude vs block-shuffle floor (36 groups, by filter). B: cross-epoch r_cross_min and within-epoch r_within_median vs shuffled p95."
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-commissioning-1043-amplifier-segment-level-steps/fig_census.png
  figure_caption: "(A) Segment-scale column-step amplitude stepRMS_seg vs the block-shuffle floor per measurable 1043 F062/F158 group (blue F062, orange F158); the dashed line is the frozen 2x gate. (B) Epoch stability: cross-epoch minimum pairwise r_cross_min (blue) and median within-epoch r_within_median (orange) against their shuffled p95 values; the dashed line is the frozen r>=0.5 gate. No group passes all four frozen gates unless tabled as STEP-PATTERN in tables.txt."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI 1043 F062 wfi01 readout-segment steps (Stage-B pixel group, targeted fallback)
- Roman WFI 1043 F158 wfi03 readout-segment steps (Stage-B pixel group, targeted fallback)
- Roman WFI 1043 F062 wfi03 segment-step closest group (fails frozen gates as tabled)
- Roman WFI program 1043 F062/F158 per-amplifier segment-step census (36 groups, three epochs)
summary_rows:
  - label: "Sample measured"
    value: "36 (program,filter,detector) groups; 36 measurable, 0 unmeasurable"
    dim: "432 detector-exposures reused read-only from the muse_1043skyflat grids (24 exposures: F062/F158 x epochs E1/E2/E3 x 2 dates x 2 repeats; 6 dates; all 18 detectors, all OK); 0 new frames at census; pixel stage re-reads the first exposure of each date for Stage-B groups, in-memory only"
  - label: "Groups passing ALL frozen gates"
    value: "0 of 36 measurable"
    dim: "frozen gates: amplitude > 2x block-shuffle floor; epoch stability (r_cross_min and r_within_median each >=0.5 and > shuffle p95); column stepRMS >= 1.5x row control; bright-mask dilation consistency"
  - label: "Gate singles among measurable"
    value: "amplitude 17, cross-epoch 1, within-epoch 3, epoch-both 0, column-dominance 6, bright-dilation 0"
    dim: "0 near-misses (pass gates 1+2+3 with bright variant unmeasurable); STEP-PATTERN groups: none"
  - label: "Closest group"
    value: "F158 wfi03 (r_cross_min +0.537, r_within +0.146)"
    dim: "stepRMS 10.25 x1e-3 = 2.58x floor, col/row 2.05, passes 2 of gates 1/2/3; frozen thresholds unchanged after results"
  - label: "Median column-step amplitude"
    value: "7.410e-03 fractional (segment-scale post-plane step RMS)"
    dim: "vs block-shuffle floor 4.118e-03; median col/row 1.22; median r_cross_min -0.019 vs shuffle p95 0.053; median r_within_median +0.222 vs p95 0.210; median chronological r_split +0.049; median per-boundary SE 4.986e-03"
  - label: "Per-group detection floors"
    value: "2x shuffle median stepRMS 4.50 to 24.91 x1e-3 (median 8.24)"
    dim: "median per-boundary SE 3.70 to 9.21 x1e-3; upper limits on any epoch-stable channel-pinned per-segment step in program 1043 F062/F158 at 128-px channel granularity"
  - label: "Shuffle false positives"
    value: "0 of 720 realisations pass the amplitude gate; 0 pass joint gate1+gate2"
    dim: "20 realisations per measurable group, plane refitted; gate2a component 0, gate2b component 0 (p95 self-consistency components)"
  - label: "Pooled per-boundary significance"
    value: "real |z|>3 in 156 of 1116 vs 1.8 expected"
    dim: "z = date-mean step / shuffle sigma; real p99 6.14 vs shuffle p99 2.54; real fine-scale column texture exists (consistent with the PR1484 2D residuals) but is not channel-pinned or epoch-stable"
  - label: "Pixel-stage groups"
    value: "1 of 2 PIXEL-CONFIRMED (targeted fallback); census STEP-PATTERN 0"
    dim: "F062 wfi01: corr_grid 0.742, g/gshift 3.22, col/rot90 1.38, true/fake64 1.56, pixel r_cross_min -0.145, confirmed False; F158 wfi03: corr_grid 0.739, g/gshift 1.62, col/rot90 1.74, true/fake64 1.50, pixel r_cross_min -0.025, confirmed True The confirmed group is a targeted-fallback NO-STEP-PATTERN group whose pixel epoch-mean vectors do not reproduce across epochs (negative r_cross_min_pix) - not a detection."
  - label: "1043skyflat comparison (quoted, not re-measured)"
    value: "0 of 36 groups REPRODUCIBLE-PATTERN there (PR1484); pilot group F062 wfi01 A8 12.48 x1e-3 quoted"
    dim: "their focal-plane detector level offsets were coherent across epochs/filters; the segment decomposition here tests channel-scale steps specifically and finds none epoch-stable"
  - label: "Planted recovery"
    value: "ALL PASS (grid + pixel)"
    dim: "grid: alternating corr 1.000 ratio 0.999, pedestal corr 0.999 ratio 1.000, null 0.0e+00; pixel (differential): alternating corr 1.000 ratio 1.003, isolated step 0.911 at boundary 15, fake64 0.378, fake-boundary plant suppressed to 0.057"
  - label: "Pilot (reuse validation)"
    value: "PASS"
    dim: "reproduces muse_1043skyflat published F062 wfi01 statistics from the same grids with their exact aggregation: A8_pooled 12.475699e-3 vs recomputed (see pilot report), r_within_median 0.488303, r_cross_min -0.208633 - exact to printed precision"
  - label: "Segment geometry source"
    value: "romancal 1.2.0 refpix (REF=4, CHAN_WIDTH=128, N_DETECT_CHAN=32) + L2 product audit + this field's frozen crosstalk geometry (muse_1043crosstalk)"
    dim: "channel c = science columns [128c-4, 128c+123]; 31 internal boundaries at x=128c+124; 180-degree rotation maps channel c to 31-c (r_rot180 per Stage-B group in tables.txt)"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1043; data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1043, F062 and F158
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Per-group segment-scale column-step amplitude stepRMS (fractional x1e-3) with the 2x block-shuffle detection floor, groups indexed 1-18 = F062 wfi01-wfi18 and 19-36 = F158 wfi01-wfi18, measured on the reused muse_1043skyflat grids"
  plot:
    mode: points
    x_label: "group index (1-18 = F062 wfi01-wfi18; 19-36 = F158 wfi01-wfi18)"
    y_label: "stepRMS_seg and 2x shuffle floor (fractional x1e-3)"
    series:
    - label: "stepRMS_seg (x1e-3)"
      color: "#2471a3"
      points:
        - [1, 6.61]
        - [2, 5.076]
        - [3, 5.999]
        - [4, 8.288]
        - [5, 6.183]
        - [6, 7.036]
        - [7, 3.529]
        - [8, 5.692]
        - [9, 6.5]
        - [10, 6.837]
        - [11, 5.895]
        - [12, 9.193]
        - [13, 5.561]
        - [14, 5.049]
        - [15, 6.242]
        - [16, 7.481]
        - [17, 17.551]
        - [18, 10.06]
        - [19, 7.146]
        - [20, 9.924]
        - [21, 10.245]
        - [22, 10.965]
        - [23, 6.171]
        - [24, 7.435]
        - [25, 7.384]
        - [26, 9.25]
        - [27, 12.871]
        - [28, 13.123]
        - [29, 9.231]
        - [30, 15.051]
        - [31, 6.87]
        - [32, 7.045]
        - [33, 10.61]
        - [34, 12.729]
        - [35, 22.343]
        - [36, 17.737]
    - label: "2x shuffle floor (x1e-3)"
      color: "#a5511b"
      points:
        - [1, 7.23]
        - [2, 5.039]
        - [3, 5.228]
        - [4, 10.765]
        - [5, 4.502]
        - [6, 6.652]
        - [7, 4.789]
        - [8, 5.133]
        - [9, 5.883]
        - [10, 8.207]
        - [11, 5.126]
        - [12, 12.038]
        - [13, 5.281]
        - [14, 4.613]
        - [15, 5.952]
        - [16, 8.083]
        - [17, 19.511]
        - [18, 17.012]
        - [19, 9.218]
        - [20, 9.053]
        - [21, 7.932]
        - [22, 12.582]
        - [23, 5.641]
        - [24, 9.072]
        - [25, 8.403]
        - [26, 8.265]
        - [27, 10.03]
        - [28, 14.318]
        - [29, 8.787]
        - [30, 15.391]
        - [31, 7.145]
        - [32, 5.713]
        - [33, 12.929]
        - [34, 13.791]
        - [35, 24.914]
        - [36, 21.298]
reproduce:
  command: "sh code/muse_1043gain/run_all.sh"
  files:
    - path: findings/code/roman-commissioning-1043-amplifier-segment-level-steps/RULES.md
      label: "Frozen rules (dated 2026-12-14T15:56Z, before any segment statistic); kepgain gate numbers adopted verbatim, gate 2 as the two epoch-stability statistics"
    - path: findings/code/roman-commissioning-1043-amplifier-segment-level-steps/run_all.sh
      label: "Commands in order (gated)"
    - path: findings/code/roman-commissioning-1043-amplifier-segment-level-steps/run_gated.sh
      label: "Load-gated single-worker launcher (wait while load>=40, never start >=48, nice19 ionice3, thread vars=1)"
    - path: findings/code/roman-commissioning-1043-amplifier-segment-level-steps/gain1043_lib.py
      label: "Frozen Stage-A pipeline library (profiles, cubic segment offsets, steps, epoch vectors, shuffle null) shared by census and planted runs"
    - path: findings/code/roman-commissioning-1043-amplifier-segment-level-steps/l3io.py
      label: "HTTP range-read helper for public-bucket ASDF arrays (copied read-only from muse_kepgain)"
    - path: findings/code/roman-commissioning-1043-amplifier-segment-level-steps/00_pilot.py
      label: "Pilot reproducing muse_1043skyflat published F062 wfi01 statistics from the same grids (frozen PASS rule)"
    - path: findings/code/roman-commissioning-1043-amplifier-segment-level-steps/01_census.py
      label: "Stage A census on the reused muse_1043skyflat grids: both axes, bright variant, epoch stability, C1 shuffle null (20 realisations per measurable group), cross-detector/filter correlations, frozen gates, leave-one-detector-out"
    - path: findings/code/roman-commissioning-1043-amplifier-segment-level-steps/02_planted_grid.py
      label: "Grid-stage planted recovery (alternating, single-pedestal, null) through the identical pipeline"
    - path: findings/code/roman-commissioning-1043-amplifier-segment-level-steps/03_pixel.py
      label: "Stage B pixel verification: exact per-channel masked-pixel medians, fine-profile boundary steps g vs shifted gshift, shifted fake grids (Delta=32/64), rot90 row segments, rot180 and pixel-epoch diagnostics, differential plants P1/P2/P3"
    - path: findings/code/roman-commissioning-1043-amplifier-segment-level-steps/04_summary.py
      label: "Headline tables and figures (figures viewed by the agent after generation)"
    - path: findings/code/roman-commissioning-1043-amplifier-segment-level-steps/05_make_entry.py
      label: "This entry generator"
    - path: findings/code/roman-commissioning-1043-amplifier-segment-level-steps/tables.txt
      label: "Concatenated tables (per-group sensitivity with quoted PR1484 A8, epoch stability details, per-boundary steps with SE and sigma_shuffle for all measurable groups, pixel-stage gates and per-boundary steps, planted grid+pixel, pooled z quantiles, shuffle false-positive tally, closest groups)"
    - path: findings/assets/roman-commissioning-1043-amplifier-segment-level-steps/fig_census.png
      label: "Census overview - amplitude vs shuffle floor with the 2x gate by filter; cross-epoch r_cross_min and within-epoch r_within_median vs shuffled p95 with the 0.5 gate"
    - path: findings/assets/roman-commissioning-1043-amplifier-segment-level-steps/fig_fallback.png
      label: "Stage-B groups - pixel vs grid per-boundary steps with uncertainties; boundary steps g vs the +64-px shifted (fake) windows gshift"
    - path: findings/assets/roman-commissioning-1043-amplifier-segment-level-steps/fig_zdist.png
      label: "Pooled per-boundary significance |step/sigma_shuffle|, real vs shuffle"
  repo: "https://github.com/macrogrants/skydex"
  data_inputs: "Roman public bucket L2 _cal.asdf and L4 _cat.parquet (range reads, pixel stage only, in-memory; first exposure of each date for Stage-B groups); the muse_1043skyflat entry's stored 128-px block grids (432 detector-exposures of program 1043 F062/F158) reused read-only after an exact-reproduction pilot; grids are rebuilt by that entry's staged scripts from the same public L2 frames"
known_check:
  date: "2026-12-14"
  sources:
    - "Skydex index"
  result: "Not applicable (instrument-product measurement, no objects or positions claimed); novelty checked against the on-disk Skydex index (1003 findings), whole-corpus amplifier/segment-step greps and the whole project tree 2026-12-14"
reported_to: "not yet"
---

## Evidence
The observable frozen in RULES.md (2026-12-14T15:56Z, before any segment
statistic) is the per-boundary LEVEL STEP across the 31 internal
readout-channel boundaries of each WFI detector in program 1043
(F062/F158) - distinct from this field's published whole-detector 2D
patterns and focal-plane level offsets (muse_1043skyflat PR1484; quoted
here, never re-measured except the pilot mechanics check), the noise
covariance of the muse_1043readnoise census (spatial bands, explicitly
'never amplifiers'), the muse_1043crosstalk electrical ghost coefficients
(same channel geometry, pair coupling not level offsets), and the
plane/level terms removed before the steps are formed. The segment
geometry is SOURCED on disk (romancal 1.2.0 refpix module: REF=4,
CHAN_WIDTH=128 = 'the number of columns in a channel (detector
amplifier)', N_DETECT_CHAN=32; the L2 product audit
border_ref_pix_left [nread,4096,4] and amp33 [nread,4096,128]; the readout
precedent frozen by this field's muse_1043crosstalk and the transients2
vetting code): segment c = science columns [128c-4, 128c+123], boundaries
at x=128c+124. A 128-px block column of the reused grids contains 124 px
of one channel and 4 px of the next (96.875 percent purity); the planted
tests calibrate the resulting step recovery. Attribution caveats frozen
in RULES: within-date repeats are same-pointing (median displacement
<=2.5 px) and cross-date tile returns <=~1 px, roll_ref is NaN in the
sibling index, so detector-frame attribution rests on tile/pointing
changes and epoch stability, not roll. The frozen gates are the kepgain
gate numbers verbatim (2x shuffle floor; r>=0.5 and > shuffle p95;
1.5x column dominance; bright-dilation consistency), with gate 2 applied
to the two epoch-stability statistics of the 1043skyflat design
(r_cross_min over the three epoch pairs and r_within_median over the
three epochs). The muse_deepgain/kepgain Amendments B1 (exact fake-grid
medians), B2 (Delta=32 median degeneracy; pixel gate 4 on Delta=64) and
B3 (differential pixel plants) are adopted at freeze time; no frozen
threshold was widened after any result. Stage A reuses all 432
muse_1043skyflat grids read-only; Stage B range-reads the first exposure
of each date for the Stage-B groups (in-memory only).

## Measured
UNKNOWN-OBJECTS: none - no astrophysical source or object is claimed;
this is an instrument-product measurement whose headline is the verdict
and sensitivity table. Over the 36 frozen (filter,detector) groups:
36 measurable, 0 STEP-PATTERN (pass all four frozen gates),
0 near-misses. Gate singles among measurable: amplitude 17,
cross-epoch stability 1, within-epoch stability 3 (both 0),
column-dominance 6, bright-dilation 0. The closest group is
F158 wfi03 (passes 2 of gates 1/2/3; full values in
tables.txt). Median column-step amplitude 7.410e-03 fractional vs
shuffle floor 4.118e-03; median r_cross_min -0.019 vs
shuffle p95 0.053; median r_within_median +0.222 vs p95
0.210; median col/row 1.22; per-group detection
floors (2x shuffle median) 4.50 x1e-3 to 24.91
x1e-3 (median 8.24) and median per-boundary 1-sigma
date-scatter SE 3.70 x1e-3 to 9.21 x1e-3 are the
upper limits on any epoch-stable channel-pinned per-segment step at
128-px channel granularity in this field/filter set. 0 of 720
shuffle realisations pass the amplitude gate; 0 pass joint
gate1+gate2. Stage-B pixel groups (targeted fallback): F062 wfi01: corr_grid 0.742, g/gshift 3.22, col/rot90 1.38, true/fake64 1.56, pixel r_cross_min -0.145, confirmed False; F158 wfi03: corr_grid 0.739, g/gshift 1.62, col/rot90 1.74, true/fake64 1.50, pixel r_cross_min -0.025, confirmed True. Full
per-group, per-boundary and per-epoch tables in tables.txt.

## Controls
C1 block-shuffle null per measurable group (20 realisations, plane
refitted, seed includes the realisation index; false-positive tally in
tables.txt); fake boundaries - shifted segment grids at Delta=32
(reported robustness diagnostic with the predicted median degeneracy)
and Delta=64 (gated), +64-px shifted fine-profile windows gshift vs true
-boundary windows g, 90-degree-rotated row segments (no real boundaries
on that axis, both stages), 180-degree reversed-channel diagnostic;
detector-split (census is per detector; cross-detector step-vector
correlations r_xdet and leave-one-detector-out count range reported);
filter-split (r_xfilt between F062 and F158 per detector, FILTER-COMMON
flag at >=0.5 reported); epoch splits (r_cross_min minimum pairwise,
r_within_median, per-epoch and pairwise rs tabled, chronological split
r_split reported ungated); bright-mask dilation variant (Gb, the
1043skyflat bright discs) per group; planted recovery at both stages
including the fake-boundary specificity plant.

## Not checked
- Figures: generated on the analysis host, copied to the synced tree and
  VIEWED by this agent before finishing (file sizes in tables/reports;
  all <=150 KB); the coordinator should still view them at publish time.
- NED/SIMBAD/Gaia/TNS/VSX/ALeRCE/ExoplanetArchive known-object checks:
  NOT RUN - not applicable, no objects or positions are claimed
  (recorded as such in known_check; the offline validator is the only
  one run by this agent).
- Direct preceding-exposure latent (persistence) pixel pairing: NOT RUN
  (multi-date/multi-epoch aggregate measurement; bounded by 128-px block
  medians over >=1000 px, two 5-sigma clips and the bright-mask dilation
  variant; sibling 1043 persistence work brackets latents on this
  program; no single-date feature is claimed).
- Satellite trails: not explicitly masked (inherited limitation;
  row-like structure must survive epoch-stability and column-dominance
  gates to affect the claim).
- Only F062/F158 of the program-1043 filter set are measured (the reused
  PR1484 sample); other filters (F087/F106/F129/F146/F184/F213) NOT
  CHECKED. Roll-based attribution NOT CHECKED (roll_ref NaN in the
  sibling index; stated limit). L3 coadd pixels not measured.
- Live (online) validator on the real corpus: coordinator's check; this
  agent ran scripts/check_finding.py --offline in a scratch copy only.
- git/PR/publishing: not done by this agent, per rules.
