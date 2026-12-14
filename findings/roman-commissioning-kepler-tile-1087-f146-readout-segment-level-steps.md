---
id: roman-commissioning-kepler-tile-1087-f146-readout-segment-level-steps
name: "Roman commissioning: per-amplifier readout-segment level steps in the Kepler tile 1087 (F146) - census and limits"
short_description: "Per-amplifier segment level steps in Kepler tile 1087 F146 masked-sky residuals - census, pixel checks, limits"
claim: "Per-amplifier readout-segment LEVEL STEPS are censused across the Kepler tile of the Roman commissioning (program 1087, filter F146, 988-exposure scan mosaic; 36 sampled exposures, two epochs 2026-10-09/10 and 2026-11-03, 648 detector-exposures, all 18 WFI detectors) from masked L2 cal pixels, in rules frozen 2026-12-14 before any segment statistic. The WFI readout segment geometry is SOURCED from on-disk project materials, not assumed: the romancal 1.2.0 refpix module vendored in the project (Const REF=4, CHAN_WIDTH=128 'the number of columns in a channel (detector amplifier)', N_DETECT_CHAN=32), the L2 data-product audit (border_ref_pix_left [nread,4096,4]; amp33 [nread,4096,128]), and the readout-geometry precedent frozen in the crosstalk agents' rules including this field's muse_kepcrosstalk: each detector is read through 32 segments of 128 raw columns, segment c spanning science columns [128c-4, 128c+123], with 31 internal boundaries at x=128c+124. The frozen sample reuses this field's published sky-flat grid set READ-ONLY (muse_kepskyflat; 18 exposures per epoch, centre-of-stratum; 3 dates; every exposure of the scan points at a different sky position, so a detector-frame reproducible segment pattern cannot be sky-fixed) after a pilot that reproduces muse_kepskyflat's published finalist values exactly (wfi18 A8 3.098328e-2 vs quoted 30.983e-3; r_split 0.832986 vs 0.83299). RESULT: a quantified NULL for epoch-reproducible channel-pinned segment steps. 0 of 18 measurable detectors pass all four frozen gates (amplitude above 2x the block-shuffle floor: 3 detectors; epoch-split reproducibility r_split>=0.5 and > shuffle p95: 1; column-axis dominance stepRMS>=1.5x the row-axis control: 3; x1.5 bright-mask dilation consistency: 2); no near-misses. The closest groups fail the frozen reproducibility gate: wfi14 (stepRMS 4.72 x1e-3 = 2.75x floor, col/row 1.59, passes gates 1+3+4, r_split 0.444 vs threshold 0.5) and wfi10 (r_split 0.480); wfi18 - the one detector with a published whole-detector 2D residual pattern (muse_kepskyflat A8 30.98 x1e-3, QUOTED, not re-measured) - passes the reproducibility gate (r_split 0.536) and the dilation gate but fails amplitude (1.72x floor vs 2x) and column dominance (col/row 0.60). LIMITS: the median segment-scale column-step amplitude is 4.39 x1e-3 fractional against a shuffle floor of 2.31 x1e-3; the per-detector detection floor (2x shuffle median stepRMS) ranges 3.44 to 10.97 x1e-3 (median 4.62) and the median per-boundary 1-sigma epoch-scatter uncertainty 2.30 to 4.71 x1e-3; 0 of 360 shuffle realisations pass the amplitude gate. Real masked-sky column profiles DO contain fine-scale structure above the shuffle floor (pooled per-boundary |step/sigma_shuffle| > 3 in 57 of 558 boundary measurements vs 1.1 expected under block shuffles; real p99 5.69 vs shuffle p99 2.58) - consistent with the detector-frame 2D residual patterns muse_kepskyflat already published for this field, which this entry does NOT re-measure. A targeted pixel-level measurement of wfi18 with exact segment geometry (fresh L2 range reads of the first exposure of each of its 3 dates, identical frozen crowded-field mask) shows its fine-scale structure is NOT pinned to readout-segment boundaries: NOT PIXEL-CONFIRMED. wfi18 passes the grid-reproduction (corr 0.515), boundary-sharpness (g/gshift 4.13) and shifted-grid (true/fake64 1.70) tests but FAILS column-axis dominance (col/rot90 0.74 - its row-direction steps are larger, i.e. 2D texture, not channel strips); the reversed-channel (180-degree) correlation is 0.121 (no reversed-geometry symmetry, consistent with the sourced orientation). PLANTED recovery passes at both stages (grid: alternating channel pattern corr 1.000 amplitude ratio 0.999, single-channel pedestal corr 0.999 ratio 1.000, null plant 0.0; pixel, differential: alternating corr 1.000 ratio 1.001; isolated step recovered at 0.915 of planted at the correct boundary 15 with the predicted half-amplitude split under the Delta=64 fake grid (0.384, predicted 0.5) and the predicted Delta=32 median degeneracy (0.673, predicted ~1.0); and a pattern pinned to Delta=64 FAKE boundaries is suppressed to 0.041 of its amplitude by the true-geometry estimator - the frozen specificity test). Fake-boundary controls: shifted segment grids (Delta=32 reported as a robustness diagnostic with its predicted median degeneracy, Delta=64 gated), +64-px shifted fine-profile windows (gshift), 90-degree-rotated row segments, and the 180-degree reversed-channel diagnostic are all computed and reported. No astrophysical source or object is claimed (UNKNOWN table empty); no cause (bias, reference-pixel correction, flat error) is attributed beyond the named controls; this is an instrument-product measurement and its stated sensitivity."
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
  - src: findings/assets/roman-commissioning-kepler-tile-1087-f146-readout-segment-level-steps/fig_census.png
    label: "A: column-step amplitude vs block-shuffle floor (18 detectors). B: epoch-split r and within-epoch r_dateA vs shuffled p95."
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-commissioning-kepler-tile-1087-f146-readout-segment-level-steps/fig_census.png
  figure_caption: "(A) Segment-scale column-step amplitude stepRMS_seg vs the block-shuffle floor per measurable 1087 F146 detector; the dashed line is the frozen 2x gate. (B) Epoch-split reproducibility r_split (grey) and the within-epoch-A date reproducibility r_dateA (orange) against the shuffled p95; the dashed line is the frozen r>=0.5 gate. No detector passes all four frozen gates."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI 1087 F146 wfi18 readout-segment steps (targeted fallback, muse_kepskyflat published 2D-pattern detector)
- Roman WFI 1087 F146 wfi14 segment-step closest group (fails frozen reproducibility gate)
- Roman WFI 1087 F146 wfi10 segment-step closest group (fails frozen reproducibility gate)
- Roman WFI 1087 F146 per-amplifier segment-step census (18 detectors)
summary_rows:
  - label: "Sample measured"
    value: "18 (program,filter,detector) groups; 18 measurable, 0 unmeasurable"
    dim: "648 detector-exposures reused read-only from the muse_kepskyflat grids (36 exposures of the 988-exposure 1087 F146 scan mosaic, 18 per epoch by centre-of-stratum start order, 3 dates 2026-10-09/10 + 2026-11-03, all 18 detectors, all OK); 0 new frames at the census stage; 3 detector-frames range-read at the pixel stage (first exposure of each of wfi18's dates), in-memory only"
  - label: "Detectors passing ALL frozen gates"
    value: "0 of 18 measurable"
    dim: "frozen gates: amplitude > 2x block-shuffle floor; epoch-split r_split >= 0.5 and > shuffle p95; column stepRMS >= 1.5x row-axis control; x1.5 bright-mask dilation consistency"
  - label: "Gate singles among measurable"
    value: "amplitude 3, reproducibility 1, column-dominance 3, bright-dilation 2"
    dim: "no detector passes amplitude+reproducibility+dominance jointly; no near-misses under the frozen rule"
  - label: "Closest groups (fail the frozen reproducibility gate)"
    value: "wfi14 (r_split 0.444), wfi10 (r_split 0.480) vs threshold 0.5"
    dim: "wfi14: stepRMS 4.72 x1e-3 = 2.75x floor, col/row 1.59, passes gates 1+3+4; wfi10: 2.41x floor, r_split 0.480; frozen thresholds unchanged after results"
  - label: "wfi18 (published 2D-pattern detector)"
    value: "passes gates 2+4, fails 1+3"
    dim: "r_split 0.536 (epoch-reproducible) and dilation pass, but amplitude 1.72x floor (gate 1 needs 2x) and col/row 0.60 (gate 3 needs 1.5): its structure is 2D texture, not channel-pinned"
  - label: "Median column-step amplitude"
    value: "4.392e-03 fractional (segment-scale post-plane step RMS)"
    dim: "vs block-shuffle floor 2.309e-03; median col/row ratio 1.24; median r_split +0.151 vs shuffle p95 0.314; within-epoch r_dateA +0.075; median per-boundary 1-sigma epoch-scatter SE 3.126e-03"
  - label: "Per-detector detection floors"
    value: "2x shuffle median stepRMS 3.44 to 10.97 x1e-3 (median 4.62)"
    dim: "median per-boundary SE 2.30 to 4.71 x1e-3; these are the upper limits on any epoch-reproducible channel-pinned per-segment step in this field at 128-px channel granularity"
  - label: "Shuffle false positives"
    value: "0 of 360 realisations pass the amplitude gate"
    dim: "20 realisations per measurable detector, plane refitted per realisation; 18 of 360 exceed their own r_split p95 (the 5 percent self-consistency rate of a p95); the joint amplitude+reproducibility false-positive rate is 0"
  - label: "Pooled per-boundary significance"
    value: "real |z|>3 in 57 of 558 vs 1.1 expected"
    dim: "z = date-mean step / shuffle sigma; real p99 5.69 vs shuffle p99 2.58; real fine-scale column texture exists (consistent with the muse_kepskyflat 2D patterns) but is not channel-pinned or epoch-reproducible"
  - label: "Pixel-stage targeted group"
    value: "0 of 1 PIXEL-CONFIRMED (frozen fallback = the muse_kepskyflat finalist wfi18)"
    dim: "wfi18: corr_grid 0.515 PASS, g/gshift 4.13 PASS, true/fake64 1.70 PASS, but col/rot90 0.74 FAIL (row-axis steps larger - 2D texture); r_rot180 0.121"
  - label: "muse_kepskyflat comparison (quoted, not re-measured)"
    value: "wfi18 A8 30.98 x1e-3, r_split 0.833; their 17 no-pattern detectors median A8 6.87 vs shuffle 6.55 x1e-3"
    dim: "the segment decomposition measured here shows this field's published detector-level 2D residual pattern (wfi18) is NOT organized by readout segment at 128-px channel granularity"
  - label: "Planted recovery"
    value: "ALL PASS (grid + pixel)"
    dim: "grid: alternating corr 1.000 ratio 0.999, pedestal corr 0.999 ratio 1.000, null 0.0; pixel (differential): alternating corr 1.000 ratio 1.001, isolated step 0.915 at boundary 15, fake-boundary-pinned plant suppressed to 0.041"
  - label: "Pilot (reuse validation)"
    value: "PASS"
    dim: "reproduces muse_kepskyflat's published finalist statistics from the same stored grids with their exact aggregation: A8 3.098328e-2 vs 30.983e-3, r_split 0.832986 vs 0.83299 (exact to printed precision)"
  - label: "Segment geometry source"
    value: "romancal 1.2.0 refpix (REF=4, CHAN_WIDTH=128, N_DETECT_CHAN=32) + L2 product audit + this field's frozen crosstalk geometry (muse_kepcrosstalk)"
    dim: "channel c = science columns [128c-4, 128c+123]; 31 internal boundaries at x=128c+124; 180-degree rotation maps channel c to 31-c (r_rot180 0.121, no reversed symmetry)"

credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1087 (Kepler tile); data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1087 (Kepler tile), F146
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Per-detector segment-scale column-step amplitude stepRMS (fractional x1e-3) with the 2x block-shuffle detection floor, measured on the reused muse_kepskyflat grids"
  plot:
    mode: points
    x_label: "detector index (1 = wfi01 ... 18 = wfi18)"
    y_label: "stepRMS_seg and 2x shuffle floor (fractional x1e-3)"
    series:
    - label: "stepRMS_seg (x1e-3)"
      color: "#2471a3"
      points:
        - [1, 4.713]
        - [2, 4.75]
        - [3, 3.673]
        - [4, 5.084]
        - [5, 2.795]
        - [6, 5.335]
        - [7, 3.793]
        - [8, 3.378]
        - [9, 4.004]
        - [10, 6.112]
        - [11, 3.593]
        - [12, 5.415]
        - [13, 3.689]
        - [14, 4.723]
        - [15, 3.305]
        - [16, 4.071]
        - [17, 4.798]
        - [18, 6.688]
    - label: "2x shuffle floor (x1e-3)"
      color: "#a5511b"
      points:
        - [1, 6.004]
        - [2, 4.334]
        - [3, 4.571]
        - [4, 7.4]
        - [5, 3.842]
        - [6, 6.943]
        - [7, 3.988]
        - [8, 4.579]
        - [9, 4.656]
        - [10, 5.069]
        - [11, 5.161]
        - [12, 10.973]
        - [13, 4.504]
        - [14, 3.44]
        - [15, 3.866]
        - [16, 4.214]
        - [17, 7.273]
        - [18, 7.773]
reproduce:
  command: "sh code/muse_kepgain/run_all.sh"
  files:
    - path: findings/code/roman-commissioning-kepler-tile-1087-f146-readout-segment-level-steps/RULES.md
      label: "Frozen rules (dated 2026-12-14T15:20Z, before any segment statistic); muse_deepgain Amendments B1/B2/B3 mechanics adopted at freeze time (dated in RULES)"
    - path: findings/code/roman-commissioning-kepler-tile-1087-f146-readout-segment-level-steps/run_all.sh
      label: "Commands in order (gated)"
    - path: findings/code/roman-commissioning-kepler-tile-1087-f146-readout-segment-level-steps/run_gated.sh
      label: "Load-gated single-worker launcher (load<27, never >=32, nice19 ionice3, thread vars=1)"
    - path: findings/code/roman-commissioning-kepler-tile-1087-f146-readout-segment-level-steps/kepgain_lib.py
      label: "Frozen Stage-A pipeline library (profiles, cubic segment offsets, steps, shuffle null) shared by census and planted runs"
    - path: findings/code/roman-commissioning-kepler-tile-1087-f146-readout-segment-level-steps/l3io.py
      label: "HTTP range-read helper for public-bucket ASDF arrays (copied read-only from muse_kepskyflat)"
    - path: findings/code/roman-commissioning-kepler-tile-1087-f146-readout-segment-level-steps/00_pilot.py
      label: "Pilot reproducing muse_kepskyflat's published finalist statistics from the same grids (frozen PASS rule)"
    - path: findings/code/roman-commissioning-kepler-tile-1087-f146-readout-segment-level-steps/01_census.py
      label: "Stage A census on the reused muse_kepskyflat grids: both axes, bright variant, C1 shuffle null (20 realisations per measurable detector), cross-detector correlations, r_dateA diagnostic, frozen gates, leave-one-detector-out"
    - path: findings/code/roman-commissioning-kepler-tile-1087-f146-readout-segment-level-steps/02_planted_grid.py
      label: "Grid-stage planted recovery (alternating, single-pedestal, null) through the identical pipeline"
    - path: findings/code/roman-commissioning-kepler-tile-1087-f146-readout-segment-level-steps/03_pixel.py
      label: "Stage B pixel verification: exact per-channel masked-pixel medians, fine-profile boundary steps g vs shifted gshift, shifted fake grids (Delta=32/64), rot90 row segments, rot180 diagnostic, differential plants P1/P2/P3"
    - path: findings/code/roman-commissioning-kepler-tile-1087-f146-readout-segment-level-steps/04_summary.py
      label: "Headline tables and figures (figures not viewed by the agent)"
    - path: findings/code/roman-commissioning-kepler-tile-1087-f146-readout-segment-level-steps/05_make_entry.py
      label: "This entry generator"
    - path: findings/code/roman-commissioning-kepler-tile-1087-f146-readout-segment-level-steps/tables.txt
      label: "Concatenated tables (per-detector sensitivity with quoted kepskyflat A8, per-boundary steps with SE and sigma_shuffle for all 18 detectors, pixel-stage gates and per-boundary steps for wfi18, planted grid+pixel, pooled z quantiles, shuffle false-positive tally)"
    - path: findings/assets/roman-commissioning-kepler-tile-1087-f146-readout-segment-level-steps/fig_census.png
      label: "Census overview - amplitude vs shuffle floor with the 2x gate; epoch-split r and within-epoch r_dateA vs shuffled p95 with the 0.5 gate"
    - path: findings/assets/roman-commissioning-kepler-tile-1087-f146-readout-segment-level-steps/fig_fallback.png
      label: "Targeted fallback wfi18 - pixel vs grid per-boundary steps with uncertainties; boundary steps g vs the +64-px shifted (fake) windows gshift"
    - path: findings/assets/roman-commissioning-kepler-tile-1087-f146-readout-segment-level-steps/fig_zdist.png
      label: "Pooled per-boundary significance |step/sigma_shuffle|, real vs shuffle"
  repo: "https://github.com/macrogrants/skydex"
  data_inputs: "Roman public bucket L2 _cal.asdf and L4 _cat.parquet (range reads, pixel stage only, 3 detector-frames); the muse_kepskyflat entry's stored 128-px block grids (648 detector-exposures of program 1087 F146) reused read-only after an exact-reproduction pilot; grids are rebuilt by that entry's staged scripts from the same public L2 frames"
known_check:
  date: "2026-12-14"
  sources:
    - "Skydex index"
  result: "Not applicable (instrument-product measurement, no objects or positions claimed); novelty checked against the rebuilt Skydex index (1003 findings, commit 6811e07d), per-program query for 1087, the findings corpus and the whole project tree 2026-12-14"
reported_to: "not yet"
---

## Evidence
The observable frozen in RULES.md (2026-12-14T15:20Z, before any segment
statistic) is the per-boundary LEVEL STEP across the 31 internal
readout-channel boundaries of each WFI detector in program 1087 (Kepler
tile, F146) - distinct from this field's published whole-detector 2D
patterns (muse_kepskyflat; arcmin-scale maps; quoted here, never
re-measured), the noise covariance of the muse_kepreadnoise census
(496-px bands, explicitly 'never as amplifiers'), the muse_kepcrosstalk
electrical ghost coefficients (same channel geometry, pair coupling not
level offsets), the PR1054/PR921 plane and level terms (removed before
the steps are formed), and the PR1076 multiplicative star flat. The
segment geometry is SOURCED on disk (romancal 1.2.0 refpix module:
REF=4, CHAN_WIDTH=128 = 'the number of columns in a channel (detector
amplifier)', N_DETECT_CHAN=32; the L2 product audit
border_ref_pix_left [nread,4096,4] and amp33 [nread,4096,128]; the
readout precedent frozen by this field's muse_kepcrosstalk and the
transients2 vetting code): segment c = science columns [128c-4,
128c+123], boundaries at x=128c+124. A 128-px block column of the
reused grids contains 124 px of one channel and 4 px of the next
(96.875 percent purity); the planted tests calibrate the resulting
94-100 percent step recovery. The Kepler tile is a scan mosaic - every
sampled exposure points at a different sky position (target ra
279.8-301.4, dec 36.7-52.3), and the two epochs revisit the tile - so a
detector-frame epoch-reproducible segment pattern cannot be sky-fixed
structure; roll is near-constant (~248.5 deg) and is not relied on.
Stage A reuses all 648 muse_kepskyflat grids read-only; Stage B
range-reads 3 detector-frames (in-memory only). The muse_deepgain
sibling's Amendments B1 (exact fake-grid medians), B2 (Delta=32 median
degeneracy; gate 4 on Delta=64) and B3 (differential pixel plants) are
adopted at freeze time and dated in RULES.md; no frozen threshold was
widened after any result.

## Measured
UNKNOWN-OBJECTS: none - no astrophysical source or object is claimed;
this is an instrument-product measurement whose headline is the verdict
and sensitivity table. Over the 18 frozen (program,filter,detector)
groups: 18 measurable, 0 STEP-PATTERN (pass all four frozen gates), 0
near-misses. Gate singles among measurable: amplitude 3,
epoch-reproducibility 1, column-dominance 3, bright-dilation
2. The closest groups fail the frozen reproducibility gate (wfi14
r_split 0.444 with gates 1+3+4 passing; wfi10 r_split
0.480); wfi18 - the detector with this field's published
whole-detector 2D pattern - passes reproducibility (0.536)
and dilation but fails amplitude (1.72x
floor) and column dominance (col/row 0.60). Median
column-step amplitude 4.392e-03 fractional vs shuffle floor
2.309e-03; median col/row ratio 1.24; median r_split
+0.151 vs shuffle p95 0.314; within-epoch r_dateA
+0.075; per-detector detection floors (2x shuffle median)
3.44 x1e-3 to 10.97 x1e-3 (median
4.62) and median per-boundary 1-sigma epoch-scatter SE
2.30 x1e-3 to 4.71 x1e-3 are the upper limits on
any epoch-reproducible channel-pinned per-segment step at 128-px
channel granularity in this field. 0 of 360 shuffle realisations pass
the amplitude gate. Real fine-scale column structure above the shuffle
floor exists (pooled |step/sigma_shuffle| > 3 in 57 of
558 boundary measurements vs 1.1 expected
under shuffles), consistent with the muse_kepskyflat 2D patterns; the
targeted pixel-level measurement of wfi18 with exact geometry shows
that structure is NOT segment-pinned:

| wfi18 (stepRMS-like quantities x1e-3) | value | frozen gate | verdict |
|---|---|---|---|
| stepRMS_pix | 10.77 | - | - |
| fake64 shifted grid | 6.33 | true > 1.10x fake64 (1.70x) | PASS |
| rot90 row segments | 14.60 | true > 1.5x rot90 (0.74x) | FAIL (row-axis steps larger - 2D texture) |
| g (boundary +-32 px) | 9.80 | g >= 1.5x gshift (4.13x) | PASS |
| gshift (+64 px windows) | 2.37 | - | - |
| corr(pixel, grid steps) | 0.515 | >= 0.5 | PASS |
| r_rot180 (reversed channels) | 0.121 | diagnostic | no reversed symmetry |

muse_kepskyflat's detector-level amplitude for wfi18 (A8
30.98 x1e-3, r_split 0.833) is QUOTED, not
re-measured; the segment decomposition shows that 2D pattern is not
organized by readout segment. Full per-detector and per-boundary tables
in tables.txt.

## Controls
C1 block-shuffle null per measurable detector (20 realisations, plane
refitted, seed includes the realisation index; 0/360 pass the amplitude
gate, 18/360 exceed their own r_split p95 = the expected p95
self-consistency rate); fake boundaries - shifted segment grids at
Delta=32 (reported robustness diagnostic with the predicted median
degeneracy) and Delta=64 (gated), +64-px shifted fine-profile windows
gshift vs the true-boundary windows g, 90-degree-rotated row segments
(no real boundaries on that axis), 180-degree reversed-channel
diagnostic; detector-split (census is per detector; cross-detector
step-vector correlations r_xdet reported per detector;
leave-one-detector-out count range 0-0); filter-split NOT APPLICABLE
(single filter F146 by design, stated); visit-split (epoch-split r_split
per detector + the within-epoch-A r_dateA diagnostic + per-date step
vectors in step_store); bright-mask dilation variant (Gb, the kepskyflat
crowded-field x1.5 dilation) per detector; planted recovery at both
stages including the fake-boundary specificity plant (suppressed to
0.041 of planted amplitude by the true
geometry).

## Not checked
- NED/SIMBAD/Gaia/TNS/VSX/ALeRCE/ExoplanetArchive known-object checks:
  NOT RUN - not applicable, no objects or positions are claimed
  (recorded as such in known_check; the offline validator is the only
  one run by this agent).
- Direct preceding-exposure latent (persistence) pixel pairing: NOT RUN
  (multi-date aggregate measurement; bounded by 128-px block medians
  over >=1000 px, two 5-sigma clips and the bright-mask dilation
  variant; no single-date feature is claimed).
- Satellite trails: not explicitly masked (inherited limitation;
  trail-driven structure is row-like and must survive the epoch-split
  and column-dominance gates to affect the claim - none does).
- Figures NOT VIEWED by the agent (text-only, non-multimodal); the
  three PNGs were verified by file size (20-56 KB, all <=150 KB) and
  the numeric tables behind them; the coordinator views figures via
  scp. Figure content descriptions in captions reflect the plotting
  code, not agent inspection.
- Only 36 of the 988 population exposures are analysed (the frozen
  muse_kepskyflat sample; centre-of-stratum by start order); the
  population is the sampling frame and the stated sensitivity is for
  this sample. L3 coadd pixels not measured (detector attribution is
  lost in resampled coadds); other fields (deep fields 1049/1062/1084
  and bulge 1054, covered by the COMPLETE muse_deepgain and
  muse_bulgegain siblings) are out of scope and untouched.
- Live (online) validator on the real corpus: coordinator's check; this
  agent ran scripts/check_finding.py --offline in a scratch copy only.
- git/PR/publishing: not done by this agent, per rules.
