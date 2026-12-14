---
id: roman-commissioning-deep-field-readout-segment-level-steps
name: "Roman commissioning: per-amplifier readout-segment level steps in the deep fields 1049, 1062, 1084 - census and limits"
short_description: "Per-amplifier segment level steps in deep-field masked-sky residuals: census, pixel checks, limits"
claim: "Per-amplifier readout-segment LEVEL STEPS are censused in the Roman commissioning deep fields (programs 1049 COSMOS, 1062 EDFS, 1084 NEP-TDF) from masked L2 cal pixels, in rules frozen 2026-12-14 before any segment statistic. The WFI readout segment geometry is SOURCED from on-disk project materials, not assumed: the romancal 1.2.0 refpix module vendored in the project (Const REF=4, CHAN_WIDTH=128 'the number of columns in a channel (detector amplifier)', N_DETECT_CHAN=32), the L2 data-product audit (border_ref_pix_left [nread,4096,4]; amp33 [nread,4096,128]), and the readout-geometry precedent frozen in nine crosstalk agents' rules: each detector is read through 32 segments of 128 raw columns, segment c spanning science columns [128c-4, 128c+123], with 31 internal boundaries at x=128c+124. The frozen sample reuses the complete PR1428 sky-flat grid set READ-ONLY (34 exposures, up to 4 dates per program/filter, all 18 detectors, 612 detector-exposures, 234 (program,filter,detector) groups) after a pilot that reproduces PR1428's published finalist values exactly (A8 9.489e-3 vs quoted 9.49e-3; r_split 0.882 vs 0.88). RESULT: a quantified NULL for visit-reproducible channel-pinned segment steps. 0 of 215 measurable groups pass all four frozen gates (amplitude above 2x the block-shuffle floor: 12 groups; visit-split reproducibility r_split>=0.5 and > shuffle p95: 24; column-axis dominance stepRMS>=1.5x the row-axis control: 48; x2 bright-mask dilation consistency: 2); the single group passing the first three (1084 F184 wfi15, stepRMS 2.51e-3 = 2.27x floor, r_split 0.544, col/row 1.88) fails the dilation gate because its bright variant is unmeasurable, and is reported as a near-miss. LIMITS: the median column-step amplitude is 2.32 x1e-3 fractional against a shuffle floor of 2.01 x1e-3; per (program,filter) the median group detection floor (2x shuffle median stepRMS) ranges 2.96 to 5.72 x1e-3 and the median per-boundary 1-sigma visit-scatter uncertainty 0.94 to 3.52 x1e-3; 0 of 4300 shuffle realisations pass the amplitude gate. Real masked-sky column profiles DO contain fine-scale structure above the shuffle floor (pooled per-boundary |step/sigma_shuffle| > 3 in 276 of 6517 boundary measurements vs 13 expected under block shuffles; real p99 4.30 vs shuffle p99 2.56) - consistent with the detector-frame 2D residual patterns PR1428 already published, which this entry does NOT re-measure (their A8 values 9.49, 7.33 and 5.92 x1e-3 for 1049 F062 wfi18, 1062 F106 wfi12, 1062 F184 wfi12 are quoted for comparison). A targeted pixel-level measurement of those three PR1428 detectors with exact segment geometry (fresh L2 range reads, identical frozen mask) shows their fine-scale column structure is NOT pinned to readout-segment boundaries: 0 of 3 are PIXEL-CONFIRMED. 1049 F062 wfi18 passes the grid-reproduction (corr 0.997), boundary-sharpness (g/gshift 3.90) and shifted-grid (true/fake64 1.80) tests but FAILS column-axis dominance (col/row 1.04 - its fine structure is equally strong along rows, i.e. 2D texture); 1062 F106 wfi12 fails the sharpness gate marginally (g/gshift 1.48 vs frozen 1.5, col/row 1.57); 1062 F184 wfi12 fails sharpness, dominance and shifted-grid tests. The reversed-channel (180-degree) correlation is 0.01-0.15 for all three: no reversed-geometry symmetry, consistent with the sourced orientation. PLANTED recovery passes at both stages (grid: alternating channel pattern corr 1.000 amplitude ratio 0.999, single-channel pedestal corr 0.999 ratio 1.000, null plant 0.0; pixel: alternating corr 1.000 ratio 0.999; isolated step recovered at 0.910 of planted at the correct boundary 15; and a pattern pinned to Delta=64 FAKE boundaries is suppressed to 0.051 of its amplitude by the true-geometry estimator - the frozen specificity test). Fake-boundary controls: shifted segment grids (Delta=32 reported as a robustness diagnostic with predicted median degeneracy, Delta=64 gated), +64-px shifted fine-profile windows (gshift), 90-degree-rotated row segments, and the 180-degree reversed-channel diagnostic are all computed and reported. No astrophysical source or object is claimed (UNKNOWN table empty); no cause (bias, reference-pixel correction, flat error) is attributed beyond the named controls; this is an instrument-product measurement and its stated sensitivity."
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
  - src: findings/assets/roman-commissioning-deep-field-readout-segment-level-steps/fig_census.png
    label: "A: column-step amplitude vs block-shuffle floor (215 measurable groups). B: visit-split r vs shuffled p95."
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-commissioning-deep-field-readout-segment-level-steps/fig_census.png
  figure_caption: "(A) Segment-scale column-step amplitude stepRMS_seg vs the block-shuffle floor per measurable (program,filter,detector); the dashed line is the frozen 2x gate. (B) Visit-split reproducibility r_split against the shuffled p95; the dashed line is the frozen r>=0.5 gate. No group passes all four frozen gates."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI 1049 F062 wfi18 readout-segment steps
- Roman WFI 1062 F106 wfi12 readout-segment steps
- Roman WFI 1062 F184 wfi12 readout-segment steps
- Roman WFI 1084 F184 wfi15 segment-step near-miss
summary_rows:
  - label: "Sample measured"
    value: "234 (prog,filt,det) groups; 215 measurable, 19 unmeasurable"
    dim: "612 detector-exposures reused read-only from the PR1428 sky-flat grids (34 exposures, up to 4 dates per prog/filt, second OK exposure per date, 18 detectors); 0 new frames at the census stage; 7 detector-frames range-read at the pixel stage, in-memory only"
  - label: "Groups passing ALL frozen gates"
    value: "0 of 215 measurable"
    dim: "frozen gates: amplitude > 2x block-shuffle floor; visit-split r_split >= 0.5 and > shuffle p95; column stepRMS >= 1.5x row-axis control; x2 bright-mask dilation consistency"
  - label: "Gate singles among measurable"
    value: "amplitude 12, reproducibility 24, column-dominance 48, bright-dilation 2"
    dim: "no group passes amplitude+reproducibility+dominance except the near-miss below"
  - label: "Near-miss"
    value: "1084 F184 wfi15"
    dim: "passes gates 1+2+3 (stepRMS 2.51e-3 = 2.27x floor, r_split 0.544 vs shuffle p95 0.249, col/row 1.88) and fails only the dilation gate: its bright variant is unmeasurable (same discipline as PR1428's excluded 1049 F158 wfi18 map)"
  - label: "Median column-step amplitude"
    value: "2.318e-03 fractional (segment-scale post-plane step RMS)"
    dim: "vs block-shuffle floor 2.011e-03; median col/row ratio 1.28; median per-boundary 1-sigma visit-scatter SE 1.331e-03"
  - label: "Per-(prog,filt) detection floors"
    value: "2x shuffle median stepRMS 2.96 to 5.72 x1e-3"
    dim: "median per-boundary SE 0.94 to 3.52 x1e-3; these are the upper limits on any visit-reproducible channel-pinned per-segment step in these fields"
  - label: "Shuffle false positives"
    value: "0 of 4300 realisations pass the amplitude gate"
    dim: "20 realisations per measurable group, plane refitted per realisation; the joint amplitude+reproducibility gate false-positive rate is therefore 0"
  - label: "Pooled per-boundary significance"
    value: "real |z|>3 in 276 of 6517 vs 13 expected"
    dim: "z = date-mean step / shuffle sigma; real p99 4.30 vs shuffle p99 2.56; real fine-scale column texture exists but is not channel-pinned or visit-reproducible"
  - label: "Pixel-stage targeted groups"
    value: "0 of 3 PIXEL-CONFIRMED (frozen fallback set = the PR1428 finalists)"
    dim: "1049 F062 wfi18: corr_grid 0.997, g/gshift 3.90, true/fake64 1.80, but col/row 1.04 (2D texture); 1062 F106 wfi12: g/gshift 1.48 (marginal fail); 1062 F184 wfi12: fails sharpness, dominance, shifted-grid"
  - label: "PR1428 comparison (quoted, not re-measured)"
    value: "A8 9.49, 7.33, 5.92 x1e-3"
    dim: "the segment decomposition measured here shows PR1428's detector-level 2D residual patterns are NOT organized by readout segment at 128-px channel granularity"
  - label: "Planted recovery"
    value: "ALL PASS (grid + pixel)"
    dim: "grid: alternating corr 1.000 ratio 0.999, pedestal corr 0.999 ratio 1.000, null 0.0; pixel (differential, Amendment B3): alternating corr 1.000 ratio 0.999, isolated step 0.910 at boundary 15, fake-boundary-pinned plant suppressed to 0.051"
  - label: "Pilot (reuse validation)"
    value: "PASS"
    dim: "reproduces PR1428's published finalist statistics from the same stored grids with their exact aggregation: A8 9.489e-3 vs 9.49e-3, r_split 0.882 vs 0.88"
  - label: "Segment geometry source"
    value: "romancal 1.2.0 refpix (REF=4, CHAN_WIDTH=128, N_DETECT_CHAN=32) + L2 product audit + 9 crosstalk agents' frozen precedents"
    dim: "channel c = science columns [128c-4, 128c+123]; 31 internal boundaries at x=128c+124; 180-degree rotation maps channel c to 31-c (r_rot180 0.01-0.15, no reversed symmetry)"

credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Per-(program,filter) median segment-scale column-step amplitude stepRMS (fractional x1e-3) with MAD, measured on the reused PR1428 grids"
  plot:
    mode: points
    x_label: "filter central wavelength (micron, nominal)"
    y_label: "median stepRMS_seg (fractional x1e-3)"
    series:
    - label: "program 1049 median stepRMS (x1e-3, MAD)"
      color: "#2471a3"
      points:
        - [0.62, 4.339, 0.765]
        - [1.58, 3.612, 0.296]
    - label: "program 1062 median stepRMS (x1e-3, MAD)"
      color: "#2471a3"
      points:
        - [0.62, 2.115, 0.483]
        - [0.87, 2.237, 0.403]
        - [1.06, 2.093, 0.516]
        - [1.29, 1.913, 0.205]
        - [1.58, 2.063, 0.189]
        - [1.84, 2.106, 0.507]
    - label: "program 1084 median stepRMS (x1e-3, MAD)"
      color: "#2471a3"
      points:
        - [0.87, 2.568, 0.348]
        - [1.06, 2.956, 0.556]
        - [1.29, 2.008, 0.325]
        - [1.58, 2.288, 0.524]
        - [1.84, 2.4, 0.549]

reproduce:
  command: "sh code/muse_deepgain/run_all.sh"
  files:
    - path: findings/code/roman-commissioning-deep-field-readout-segment-level-steps/RULES.md
      label: "Frozen rules (dated 2026-12-14T14:17Z, before any segment statistic) with dated Amendments P1, B1, B2, B3 (mechanics only)"
    - path: findings/code/roman-commissioning-deep-field-readout-segment-level-steps/run_all.sh
      label: "Commands in order (gated)"
    - path: findings/code/roman-commissioning-deep-field-readout-segment-level-steps/run_gated.sh
      label: "Load-gated single-worker launcher (load<27, never >=32, nice19 ionice3, thread vars=1)"
    - path: findings/code/roman-commissioning-deep-field-readout-segment-level-steps/deepgain_lib.py
      label: "Frozen Stage-A pipeline library (profiles, cubic segment offsets, steps, shuffle null) shared by census and planted runs"
    - path: findings/code/roman-commissioning-deep-field-readout-segment-level-steps/l3io.py
      label: "HTTP range-read helper for public-bucket ASDF arrays (copied read-only from muse_skyflat)"
    - path: findings/code/roman-commissioning-deep-field-readout-segment-level-steps/00_pilot.py
      label: "Pilot reproducing PR1428's published finalist statistics from the same grids (Amendment P1)"
    - path: findings/code/roman-commissioning-deep-field-readout-segment-level-steps/01_census.py
      label: "Stage A census on the reused PR1428 grids: both axes, bright variant, C1 shuffle null (20 realisations per measurable group), cross-detector/cross-filter correlations, frozen gates, leave-one-detector-out"
    - path: findings/code/roman-commissioning-deep-field-readout-segment-level-steps/02_planted_grid.py
      label: "Grid-stage planted recovery (alternating, single-pedestal, null) through the identical pipeline"
    - path: findings/code/roman-commissioning-deep-field-readout-segment-level-steps/03_pixel.py
      label: "Stage B pixel verification: exact per-channel masked-pixel medians, fine-profile boundary steps g vs shifted gshift, shifted fake grids (Delta=32/64), rot90 row segments, rot180 diagnostic, differential plants P1/P2/P3"
    - path: findings/code/roman-commissioning-deep-field-readout-segment-level-steps/04_summary.py
      label: "Headline tables and figures (figures not viewed by the agent)"
    - path: findings/code/roman-commissioning-deep-field-readout-segment-level-steps/05_make_entry.py
      label: "This entry generator"
    - path: findings/code/roman-commissioning-deep-field-readout-segment-level-steps/tables.txt
      label: "Concatenated tables (per-prog/filt sensitivity, full 234-group census, top-20 by ratio, near-miss, pixel-stage group gates, per-boundary steps for the targeted groups, planted grid+pixel, pooled z quantiles)"
    - path: findings/assets/roman-commissioning-deep-field-readout-segment-level-steps/fig_census.png
      label: "Census overview - amplitude vs shuffle floor with the 2x gate; visit-split r vs shuffle p95 with the 0.5 gate"
    - path: findings/assets/roman-commissioning-deep-field-readout-segment-level-steps/fig_fallback.png
      label: "Targeted fallback groups - pixel vs grid per-boundary steps with uncertainties; boundary steps g vs the +64-px shifted (fake) windows gshift"
    - path: findings/assets/roman-commissioning-deep-field-readout-segment-level-steps/fig_zdist.png
      label: "Pooled per-boundary significance |step/sigma_shuffle|, real vs shuffle"
  repo: "https://github.com/macrogrants/skydex"
  data_inputs: "Roman public bucket L2 _cal.asdf and L4 _cat.parquet (range reads, pixel stage only); the PR1428 sky-flat entry's stored 128-px block grids (work/muse_skyflat, 612 detector-exposures) reused read-only after an exact-reproduction pilot; grids are rebuilt by that entry's staged scripts from the same public L2 frames"
known_check:
  date: "2026-12-14"
  sources:
    - "Skydex index"
  result: "Not applicable (instrument-product measurement, no objects or positions claimed); novelty checked against the rebuilt Skydex index (1000 findings, commit 8bcc2c09), per-program queries, the findings corpus and the whole project tree 2026-12-14"
reported_to: "not yet"
---

## Evidence
The observable frozen in RULES.md (2026-12-14T14:17Z, before any segment
statistic) is the per-boundary LEVEL STEP across the 31 internal
readout-channel boundaries of each WFI detector - distinct from the
whole-detector 2D patterns of PR1428 (arcmin-scale maps; quoted here,
never re-measured), the noise covariance of the PR1084 read-noise census
(496-px bands, explicitly 'never as amplifiers'), the PR1054/PR921 plane
and level terms (removed before the steps are formed), and the PR1076
multiplicative star flat. The segment geometry is SOURCED on disk
(romancal 1.2.0 refpix module: REF=4, CHAN_WIDTH=128 = 'the number of
columns in a channel (detector amplifier)', N_DETECT_CHAN=32; the L2
product audit border_ref_pix_left [nread,4096,4] and amp33
[nread,4096,128]; the readout precedent of nine crosstalk agents):
segment c = science columns [128c-4, 128c+123], boundaries at
x=128c+124. A 128-px block column of the reused grids contains 124 px
of one channel and 4 px of the next (96.875 percent purity); the
planted tests calibrate the resulting 94-100 percent step recovery.
Stage A reuses all 612 PR1428 grids read-only; Stage B range-reads 7
detector-frames (in-memory only). Amendments P1 (pilot), B1 (exact
fake-grid medians), B2 (Delta=32 median degeneracy; gate 4 corrected to
the Delta=64 comparison BEFORE any Stage-B run), B3 (differential pixel
plants after the first run's harness bug) are dated in RULES.md; no
frozen threshold was widened after any result.

## Measured
UNKNOWN-OBJECTS: none - no astrophysical source or object is claimed;
this is an instrument-product measurement whose headline is the verdict
and sensitivity table. Over the 234 frozen (program,filter,detector)
groups: 215 measurable, 0 STEP-PATTERN (pass all four frozen gates),
215 NO-STEP-PATTERN, 19 UNMEASURABLE. Gate singles among measurable:
amplitude 12, visit-reproducibility 24, column-dominance 48,
bright-dilation 2. Near-miss: 1084 F184 wfi15 passes gates 1+2+3 and
fails only the dilation gate (bright variant unmeasurable). Median
column-step amplitude 2.318e-03 fractional vs shuffle floor
2.011e-03; median col/row ratio 1.28; per-(program,filter)
detection floors (2x shuffle median) 2.96 x1e-3
to 5.72 x1e-3 and median per-boundary 1-sigma
visit-scatter SE 0.94 x1e-3 to
3.52 x1e-3 are the upper limits on any
visit-reproducible channel-pinned per-segment step at 128-px channel
granularity in these fields. 0 of 4300 shuffle realisations pass the
amplitude gate. Real fine-scale column structure above the shuffle
floor exists (pooled |step/sigma_shuffle| > 3 in 276 of
6517 boundary measurements vs 13 expected
under shuffles), consistent with the PR1428 2D patterns; the targeted
pixel-level measurement of PR1428's three finalist detectors with exact
geometry shows that structure is NOT segment-pinned:

| group (stepRMS-like quantities x1e-3) | stepRMS_pix | fake64 | rot90 | g | gshift | corr_grid | gate verdicts (1 corr, 2 sharp, 3 axis, 4 shift) |
|---|---|---|---|---|---|---|---|
| 1049 F062 wfi18 | 4.78 | 2.66 | 4.61 | 4.56 | 1.17 | 0.997 | PASS, PASS, FAIL (col/row 1.04), PASS |
| 1062 F106 wfi12 | 2.13 | 1.70 | 1.35 | 1.63 | 1.10 | 0.832 | PASS, FAIL (g/gshift 1.48), PASS, PASS |
| 1062 F184 wfi12 | 1.47 | 1.38 | 1.41 | 1.59 | 1.29 | 0.883 | PASS, FAIL, FAIL, FAIL |

PR1428's detector-level amplitudes (A8 9.49, 7.33, 5.92 x1e-3 for these
three groups) are QUOTED, not re-measured; the segment decomposition
shows those 2D patterns are not organized by readout segment. The
reversed-channel correlation r_rot180 is 0.01-0.15 (no reversed-geometry
symmetry; orientation consistent with the sourced geometry). Full
per-group and per-boundary tables in tables.txt.

## Controls
C1 block-shuffle null per measurable group (20 realisations, plane
refitted; 0/4300 pass the amplitude gate); fake boundaries - shifted
segment grids at Delta=32 (reported robustness diagnostic with the
predicted median degeneracy; Amendment B2) and Delta=64 (gated),
+64-px shifted fine-profile windows gshift vs the true-boundary windows
g, 90-degree-rotated row segments (no real boundaries on that axis),
180-degree reversed-channel diagnostic; detector-split (census is per
detector; cross-detector step-vector correlations r_xdet reported per
group; leave-one-detector-out count range 0-0); filter-split
(cross-filter correlations r_xfilt per group; per-filter sensitivity
table); visit-split (r_split per group; per-date step vectors in
step_store); bright-mask dilation variant (Gb) per group; planted
recovery at both stages including the fake-boundary specificity plant
(suppressed to 0.051 of planted amplitude by the true geometry).

## Not checked
- NED/SIMBAD/Gaia/TNS/VSX/ALeRCE/ExoplanetArchive known-object checks:
  NOT RUN - not applicable, no objects or positions are claimed
  (recorded as such in known_check; the offline validator is the only
  one run by this agent).
- Direct preceding-exposure latent (persistence) pixel pairing: NOT RUN
  (multi-date aggregate measurement; bounded by 128-px block medians
  over >=1000 px, two 5-sigma clips and the x2 bright-mask dilation
  variant; no single-date feature is claimed).
- Satellite trails: not explicitly masked (inherited limitation;
  trail-driven structure is row-like and must survive the visit-split
  and column-dominance gates to affect the claim - none does).
- Figures NOT VIEWED by the agent (text-only, non-multimodal); the
  three PNGs were verified by file size (20-129 KB, all <=150 KB) and
  the numeric tables behind them; the coordinator views figures via
  scp. Figure content descriptions in captions reflect the plotting
  code, not agent inspection.
- L3 coadd pixels not measured (detector attribution is lost in
  resampled coadds); other fields (bulge 1054 and the per-field
  skyflat/readnoise/crosstalk agents) are out of scope and untouched.
- Live (online) validator on the real corpus: coordinator's check; this
  agent ran scripts/check_finding.py --offline in a scratch copy only.
- git/PR/publishing: not done by this agent, per rules.
