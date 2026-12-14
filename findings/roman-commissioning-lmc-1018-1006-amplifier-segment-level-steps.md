---
id: roman-commissioning-lmc-1018-1006-amplifier-segment-level-steps
name: "Roman commissioning: per-amplifier readout-segment level steps in the LMC programs 1018 and 1006 - census and limits"
short_description: "Per-amplifier segment level steps in LMC 1018+1006 masked-sky residuals - census, pixel checks, limits"
claim: "Per-amplifier readout-segment LEVEL STEPS are censused in the LMC fields of the Roman commissioning (programs 1018 and 1006; 60 exposures, 1080 detector-exposures, all 18 WFI detectors, 162 (program,filter,detector) groups) from masked L2 cal pixels, in rules frozen 2026-12-14 before any segment statistic. The WFI readout segment geometry is SOURCED from on-disk project materials, not assumed: the romancal 1.2.0 refpix module vendored in the project (Const REF=4, CHAN_WIDTH=128 'the number of columns in a channel (detector amplifier)', N_DETECT_CHAN=32), the L2 data-product audit (border_ref_pix_left [nread,4096,4]; amp33 [nread,4096,128]), and this field's frozen crosstalk geometry (muse_lmccrosstalk: 32 outputs of 128 columns, raw column = science column + 4): segment c spans science columns [128c-4, 128c+123], with 31 internal boundaries at x=128c+124. The frozen sample reuses this field's published sky-flat grid set READ-ONLY (muse_lmcskyflat; program 1018 F146 two epochs 2026-11-17 and 2026-11-29/30, 6 exposures each; program 1006 six exposures per filter across 2026-11-09/10 in 8 filters) after a pilot that reproduces muse_lmcskyflat's published group values exactly (1006 F062 wfi01 A8 2.797958149e-2 vs quoted 27.97958149068648e-3; r_split 0.058167235 vs 0.0581672351684201). The pipeline unit is the date for 1006 and the epoch for 1018 (frozen adaptation stated in RULES.md: 1018 within-epoch sky is fixed, so only the cross-epoch split separates detector-fixed structure from sky-fixed structure); the four STEP-PATTERN gate thresholds are identical to the frozen muse_deepgain/muse_kepgain census. RESULT: a quantified NULL for reproducible channel-pinned segment steps. 0 of 162 measurable groups pass all four frozen gates (amplitude above 2x the block-shuffle floor: 8 groups; unit-split reproducibility r_split>=0.5 and > shuffle p95: 0; column-axis dominance stepRMS>=1.5x the row-axis control: 2; bright-mask dilation consistency: 3); no near-misses; leave-one-detector-out count range 0-0. No group reaches the reproducibility gate (largest r_split 0.420 in 1018 F146 wfi05); the largest amplitude ratio is 2.45x the shuffle floor (1018 F146 wfi12, r_split +0.110). LIMITS: the median segment-scale column-step amplitude is 10.02 x1e-3 fractional against a median shuffle floor of 12.09 x1e-3; per-(program,filter) detection floors (2x median shuffle stepRMS) range from 7.33 x1e-3 (1006 F213, the lowest-noise filter here) to 28.52 x1e-3 (1006 F062), with 1018 F146 at 17.72 x1e-3 and median per-boundary 1-sigma unit-scatter SE 5.96 x1e-3 overall; 0 of 3240 shuffle realisations pass the amplitude gate and 0 pass amplitude+reproducibility jointly. Real masked-sky column profiles DO contain fine-scale structure above the shuffle floor (pooled per-boundary |step/sigma_shuffle| > 3 in 97 of 5022 boundary measurements vs 8.4 expected under block shuffles; real p99 3.65 vs shuffle p99 2.53) - the same crowding-dominated texture muse_lmcskyflat measured at arcmin scales in these fields (their median A8 29.38 x1e-3 vs shuffle 23.82 x1e-3 over the same 162 groups, QUOTED, not re-measured) - but it does not reproduce across units or pin to readout boundaries. The unit-scatter SE quoted per boundary rests on 2 units per group, so the |SL/SE|>4 boundary count (820 of 5022) is anti-conservative on its own; the shuffle-calibrated significance above is the quoted one. Targeted pixel-level measurements of the two frozen fallback groups (top published muse_lmcskyflat A8-ratio group per program: 1006 F106 wfi03 and 1018 F146 wfi16; fresh L2 range reads of the first exposure of each unit, Amendment-C1 bbox mask, exact segment geometry) confirm neither: 0 of 2 PIXEL-CONFIRMED. 1006_F106_wfi03 passes grid-reproduction (corr 0.563) but fails boundary-sharpness (g/gshift 1.17 vs 1.5), column dominance (col/rot90 0.79 vs 1.5) and the shifted grid (true/fake64 0.95 vs 1.10); 1018_F146_wfi16 passes grid-reproduction (corr 0.876) but fails sharpness (g/gshift 0.81), dominance (col/rot90 0.83) and the shifted grid (true/fake64 1.08 vs 1.10). Reversed-channel correlations are 0.142 and -0.034 (no reversed-geometry symmetry, consistent with the sourced orientation). PLANTED recovery passes at both stages (grid: alternating channel pattern corr 1.000 amplitude ratio 0.999, single-channel pedestal corr 0.999 ratio 1.000, null plant 0.0; pixel, differential: alternating corr 1.000 ratio 1.019; isolated step recovered at 0.943 of planted at the correct boundary 15 with the predicted half-amplitude split under the Delta=64 fake grid (0.413, predicted 0.5) and the predicted Delta=32 median degeneracy (0.662, predicted ~1.0); a pattern pinned to Delta=64 FAKE boundaries is suppressed to 0.062 of its amplitude by the true-geometry estimator, the frozen specificity test). Fake-boundary controls: shifted segment grids (Delta=32 reported with its predicted median degeneracy, Delta=64 gated), +64-px shifted fine-profile windows (gshift), 90-degree-rotated row segments, and the 180-degree reversed-channel diagnostic are all computed and reported. Stated limits: the reused grids inherit muse_lmcskyflat Amendment C1 masking (bbox-only primary; AB>=17 PSF-wing leakage is a stated limit of the bright control), and the 1006 roll span (~0.93 deg per filter) limits detector-vs-sky separation there to the pointing changes plus the date split. No astrophysical source or object is claimed (UNKNOWN table empty); no cause (bias, reference-pixel correction, flat error, crowding) is attributed beyond the named controls; this is an instrument-product measurement and its stated sensitivity."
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
  - src: findings/assets/roman-commissioning-lmc-1018-1006-amplifier-segment-level-steps/fig_census.png
    label: "A: column-step amplitude vs block-shuffle floor (162 groups; red 1018, blue 1006). B: unit-split r vs shuffled p95."
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-commissioning-lmc-1018-1006-amplifier-segment-level-steps/fig_census.png
  figure_caption: "(A) Segment-scale column-step amplitude stepRMS_seg vs the block-shuffle floor per measurable 1018/1006 group (red program 1018, blue program 1006); the dashed line is the frozen 2x gate. (B) Unit-split reproducibility r_split against the shuffled p95; the dashed line is the frozen r>=0.5 gate. No group passes all four frozen gates."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI 1006 F106 wfi03 readout-segment steps (targeted fallback, top published muse_lmcskyflat A8-ratio group of program 1006)
- Roman WFI 1018 F146 wfi16 readout-segment steps (targeted fallback, top published muse_lmcskyflat A8-ratio group of program 1018)
- Roman WFI 1018/1006 per-amplifier segment-step census (162 groups)
summary_rows:
  - label: "Sample measured"
    value: "162 (program,filter,detector) groups; 162 measurable, 0 unmeasurable"
    dim: "1080 detector-exposures reused read-only from the muse_lmcskyflat grids (1018: 12 F146 exposures, epochs A/B 6+6; 1006: 6 exposures x 8 filters over 2026-11-09/10; all 18 detectors, all OK); 0 new frames at census; 4 detector-frames range-read at pixel stage (first of each unit of the 2 fallback groups), in-memory only"
  - label: "Groups passing ALL frozen gates"
    value: "0 of 162 measurable"
    dim: "frozen gates (identical thresholds to muse_deepgain/muse_kepgain): amplitude > 2x block-shuffle floor; unit-split r_split >= 0.5 and > shuffle p95; column stepRMS >= 1.5x row-axis control; bright-mask dilation consistency (measurable bright variant, ratio >= 0.5, r_split_bright >= 0.5)"
  - label: "Gate singles among measurable"
    value: "amplitude 8, reproducibility 0, column-dominance 2, bright-dilation 3"
    dim: "reproducibility gate admits no group at all; no near-misses under the frozen rule; leave-one-detector-out STEP-PATTERN range 0-0"
  - label: "Closest groups"
    value: "max r_split 0.420 (1018 F146 wfi05); max amplitude ratio 2.45x floor (1018 F146 wfi12)"
    dim: "frozen thresholds unchanged after results; no group is promoted on any single statistic"
  - label: "Median column-step amplitude"
    value: "1.002e-02 fractional (segment-scale post-plane step RMS)"
    dim: "vs block-shuffle floor 1.209e-02; median col/row ratio 0.99; median r_split -0.012 vs shuffle p95 0.313; median per-boundary 1-sigma unit-scatter SE 5.961e-03"
  - label: "Per-(program,filter) detection floors"
    value: "2x median shuffle stepRMS 7.33 to 28.52 x1e-3"
    dim: "1018 F146 17.72 x1e-3; 1006 F213 7.33 x1e-3; these are the upper limits on any reproducible channel-pinned per-segment step at 128-px granularity in these fields"
  - label: "Shuffle false positives"
    value: "0 of 3240 pass amplitude; 0 pass amplitude+reproducibility jointly"
    dim: "20 realisations per measurable group, plane refitted per realisation, seed includes the realisation index; 29 of 3240 exceed their own r_split p95 with r>=0.5 (p95 self-consistency scale)"
  - label: "Pooled per-boundary significance"
    value: "real |z|>3 in 97 of 5022 vs 8.4 expected"
    dim: "z = unit-mean step / shuffle sigma; real p99 3.65 vs shuffle p99 2.53; real fine-scale texture exists (consistent with muse_lmcskyflat arcmin texture) but is not reproducible or channel-pinned; the 2-unit SE count (|SL/SE|>4 in 820) is anti-conservative alone and is not the quoted significance"
  - label: "Pixel-stage targeted groups"
    value: "0 of 2 PIXEL-CONFIRMED (frozen fallback = top published lmcskyflat A8-ratio group per program)"
    dim: "1006_F106_wfi03: corr_grid 0.563 PASS, g/gshift 1.17 FAIL, col/rot90 0.79 FAIL, true/fake64 0.95 FAIL; 1018_F146_wfi16: corr_grid 0.876 PASS, g/gshift 0.81 FAIL, col/rot90 0.83 FAIL, true/fake64 1.08 FAIL"
  - label: "muse_lmcskyflat comparison (quoted, not re-measured)"
    value: "their 162 groups: median A8 29.38 x1e-3 vs shuffle 23.82 x1e-3; 0 reproducible patterns"
    dim: "fallback groups quoted A8: 1006 F106 wfi03 44.63 x1e-3, 1018 F146 wfi16 44.14 x1e-3; the segment decomposition shows no channel-pinned organization in this field at 128-px granularity"
  - label: "Planted recovery"
    value: "ALL PASS (grid + pixel)"
    dim: "grid: alternating corr 1.000 ratio 0.999, pedestal corr 0.999 ratio 1.000, null 0.0; pixel (differential): alternating corr 1.000 ratio 1.019, isolated step 0.943 at boundary 15, fake-boundary-pinned plant suppressed to 0.062"
  - label: "Pilot (reuse validation)"
    value: "PASS"
    dim: "reproduces muse_lmcskyflat's published 1006 F062 wfi01 statistics from the same stored grids with their exact aggregation: A8 2.797958149e-2 vs 27.97958149068648e-3, r_split 0.058167235 vs 0.0581672351684201 (exact to printed precision)"
  - label: "Segment geometry source"
    value: "romancal 1.2.0 refpix (REF=4, CHAN_WIDTH=128, N_DETECT_CHAN=32) + L2 product audit + this field's frozen crosstalk geometry (muse_lmccrosstalk)"
    dim: "channel c = science columns [128c-4, 128c+123]; 31 internal boundaries at x=128c+124; 180-degree rotation maps channel c to 31-c (r_rot180 0.142 and -0.034 for the fallback groups, no reversed symmetry)"

credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1018 and 1006 (Large Magellanic Cloud); data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1018 and 1006 (LMC)
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Per-(program,filter) median segment-scale column-step amplitude stepRMS (fractional x1e-3) with the 2x block-shuffle detection floor, measured on the reused muse_lmcskyflat grids (1=1006F062, 2=1006F087, 3=1006F106, 4=1006F129, 5=1006F146, 6=1006F158, 7=1006F184, 8=1006F213, 9=1018F146)"
  plot:
    mode: points
    x_label: "program/filter index (1=1006F062 ... 9=1018F146; see export pill)"
    y_label: "median stepRMS_seg and 2x shuffle floor (fractional x1e-3)"
    series:
    - label: "median stepRMS_seg (x1e-3)"
      color: "#2471a3"
      points:
        - [1, 9.558]
        - [2, 8.455]
        - [3, 9.396]
        - [4, 9.954]
        - [5, 9.835]
        - [6, 10.64]
        - [7, 11.741]
        - [8, 3.545]
        - [9, 16.145]
    - label: "median 2x shuffle floor (x1e-3)"
      color: "#a5511b"
      points:
        - [1, 28.517]
        - [2, 24.751]
        - [3, 24.552]
        - [4, 25.174]
        - [5, 24.386]
        - [6, 24.42]
        - [7, 25.276]
        - [8, 7.327]
        - [9, 17.721]
reproduce:
  command: "sh code/muse_lmcgain/run_all.sh"
  files:
    - path: findings/code/roman-commissioning-lmc-1018-1006-amplifier-segment-level-steps/RULES.md
      label: "Frozen rules (dated 2026-12-14T15:57Z, before any segment statistic); muse_deepgain Amendments B1/B2/B3 mechanics adopted at freeze time (dated in RULES)"
    - path: findings/code/roman-commissioning-lmc-1018-1006-amplifier-segment-level-steps/run_all.sh
      label: "Commands in order (gated)"
    - path: findings/code/roman-commissioning-lmc-1018-1006-amplifier-segment-level-steps/run_gated.sh
      label: "Load-gated single-worker launcher (wait while load>=40, never >=48, nice19 ionice3, thread vars=1)"
    - path: findings/code/roman-commissioning-lmc-1018-1006-amplifier-segment-level-steps/lmcgain_lib.py
      label: "Frozen Stage-A pipeline library (profiles, cubic segment offsets, steps, shuffle null; units date for 1006 and epoch for 1018) shared by census and planted runs"
    - path: findings/code/roman-commissioning-lmc-1018-1006-amplifier-segment-level-steps/l3io.py
      label: "HTTP range-read helper for public-bucket ASDF arrays (copied read-only from muse_kepgain)"
    - path: findings/code/roman-commissioning-lmc-1018-1006-amplifier-segment-level-steps/catread.py
      label: "Remote parquet column reader for L4 catalogues (copied read-only from muse_lmcskyflat)"
    - path: findings/code/roman-commissioning-lmc-1018-1006-amplifier-segment-level-steps/00_pilot.py
      label: "Pilot reproducing muse_lmcskyflat's published 1006 F062 wfi01 statistics from the same grids (frozen PASS rule)"
    - path: findings/code/roman-commissioning-lmc-1018-1006-amplifier-segment-level-steps/01_census.py
      label: "Stage A census on the reused muse_lmcskyflat grids: both axes, bright variant, C1 shuffle null (20 realisations per measurable group), cross-detector/filter correlations, frozen gates, leave-one-detector-out, shuffle FP tally"
    - path: findings/code/roman-commissioning-lmc-1018-1006-amplifier-segment-level-steps/02_planted_grid.py
      label: "Grid-stage planted recovery (alternating, single-pedestal, null) through the identical pipeline"
    - path: findings/code/roman-commissioning-lmc-1018-1006-amplifier-segment-level-steps/03_pixel.py
      label: "Stage B pixel verification: exact per-channel masked-pixel medians (Amendment-C1 bbox mask), fine-profile boundary steps g vs shifted gshift, shifted fake grids (Delta=32/64), rot90 row segments, rot180 diagnostic, differential plants P1/P2/P3"
    - path: findings/code/roman-commissioning-lmc-1018-1006-amplifier-segment-level-steps/04_summary.py
      label: "Headline tables and figures (figures not viewed by the agent)"
    - path: findings/code/roman-commissioning-lmc-1018-1006-amplifier-segment-level-steps/05_make_entry.py
      label: "This entry generator"
    - path: findings/code/roman-commissioning-lmc-1018-1006-amplifier-segment-level-steps/tables.txt
      label: "Concatenated tables (per-(program,filter) sensitivity, per-group census verdicts for all 162 groups, pixel-stage gates and per-boundary steps for the 2 fallback groups, planted grid+pixel, pooled z quantiles, shuffle false-positive tally, pilot)"
    - path: findings/assets/roman-commissioning-lmc-1018-1006-amplifier-segment-level-steps/fig_census.png
      label: "Census overview - amplitude vs shuffle floor with the 2x gate (red 1018, blue 1006); unit-split r vs shuffled p95 with the 0.5 gate"
    - path: findings/assets/roman-commissioning-lmc-1018-1006-amplifier-segment-level-steps/fig_fallback.png
      label: "Stage-B fallback groups - pixel vs grid per-boundary steps with uncertainties; boundary steps g vs the +64-px shifted (fake) windows gshift"
    - path: findings/assets/roman-commissioning-lmc-1018-1006-amplifier-segment-level-steps/fig_zdist.png
      label: "Pooled per-boundary significance |step/sigma_shuffle|, real vs shuffle"
  repo: "https://github.com/macrogrants/skydex"
  data_inputs: "Roman public bucket L2 _cal.asdf and L4 _cat.parquet (range reads, pixel stage only, 4 detector-frames); the muse_lmcskyflat entry's stored 128-px block grids (1080 detector-exposures of programs 1018/1006) reused read-only after an exact-reproduction pilot; grids are rebuilt by that entry's staged scripts from the same public L2 frames"
known_check:
  date: "2026-12-14"
  sources:
    - "Skydex index"
  result: "Not applicable (instrument-product measurement, no objects or positions claimed); novelty checked against the Skydex findings corpus and the whole project tree 2026-12-14 (segment-step terms only in the muse_deepgain/muse_bulgegain/muse_kepgain/muse_m13gain siblings in disjoint fields)"
reported_to: "not yet"
---

## Evidence
The observable frozen in RULES.md (2026-12-14T15:57Z, before any segment
statistic) is the per-boundary LEVEL STEP across the 31 internal
readout-channel boundaries of each WFI detector in LMC programs 1018
and 1006 - distinct from this field's published whole-detector 2D
patterns (muse_lmcskyflat; arcmin-scale maps, 0/162 reproducible;
quoted here, never re-measured), the noise covariance of the
muse_lmcreadnoise census (496-px bands, explicitly never amplifiers),
the muse_lmccrosstalk electrical ghost coefficients (same channel
geometry, pair coupling not level offsets), the PR1054/PR921 plane and
level terms (removed before the steps are formed), and the PR1076
multiplicative star flat. The segment geometry is SOURCED on disk
(romancal 1.2.0 refpix module: REF=4, CHAN_WIDTH=128 = the number of
columns in a channel (detector amplifier), N_DETECT_CHAN=32; the L2
product audit border_ref_pix_left [nread,4096,4] and amp33
[nread,4096,128]; this field's muse_lmccrosstalk frozen geometry):
segment c = science columns [128c-4, 128c+123], boundaries at
x=128c+124. A 128-px block column of the reused grids contains 124 px
of one channel and 4 px of the next (96.875 percent purity); the
planted tests calibrate the resulting step recovery. The pipeline
unit is the date for 1006 and the epoch for 1018: 1018 is two
same-pointing stares (epoch B rolled 12.8 deg relative to epoch A), so
only the cross-epoch split separates detector-fixed steps from
sky-fixed structure; 1006 is a scan with ~0.93 deg roll span per
filter, relying on pointing changes plus the two-date split (stated
limit). Stage A reuses all 1080 muse_lmcskyflat grids read-only;
Stage B range-reads 4 detector-frames (in-memory only). The
muse_deepgain sibling's Amendments B1 (exact fake-grid medians), B2
(Delta=32 median degeneracy; gate 4 on Delta=64) and B3 (differential
pixel plants) are adopted at freeze time and dated in RULES.md; no
frozen threshold was widened after any result. The four gate
thresholds are identical to the frozen muse_deepgain/muse_kepgain
census.

## Measured
UNKNOWN-OBJECTS: none - no astrophysical source or object is claimed;
this is an instrument-product measurement whose headline is the verdict
and sensitivity table. Over the 162 frozen (program,filter,detector)
groups: 162 measurable, 0 STEP-PATTERN (pass all four frozen gates), 0
near-misses. Gate singles among measurable: amplitude 8,
unit-reproducibility 0, column-dominance 2, bright-dilation
3. No group reaches the reproducibility gate (largest r_split
0.420); the largest amplitude ratio is
2.45x the shuffle floor. Median column-step amplitude
1.002e-02 fractional vs shuffle floor 1.209e-02; median
col/row ratio 0.99; median r_split -0.012 vs
shuffle p95 0.313; per-(program,filter) detection floors
(2x median shuffle stepRMS) are in tables.txt (range
7.33 x1e-3 for 1006 F213 to
28.52 x1e-3, with 1018 F146 at
17.72 x1e-3) and the median
per-boundary 1-sigma unit-scatter SE is 5.961e-03 fractional; these
are the upper limits on any reproducible channel-pinned per-segment
step at 128-px channel granularity in these fields. 0 of 3240 shuffle
realisations pass the amplitude gate (joint amplitude+reproducibility
false-positive rate also 0). Real masked-sky column structure above
the shuffle floor exists (pooled |step/sigma_shuffle| > 3 in
97 of 5022 boundary measurements vs
8.4 expected under shuffles), consistent with
the muse_lmcskyflat arcmin texture (their median A8 29.38 x1e-3 vs
shuffle 23.82 x1e-3 over the same 162 groups, QUOTED not
re-measured); it does not reproduce across units or pin to segment
boundaries. Caveat on the unit-scatter SE: with exactly 2 units per
group the SE is half the unit difference, so the |SL/SE|>4 count
(820 of 5022) is anti-conservative alone; the
shuffle-calibrated pooled significance quoted above is the headline
significance. The two targeted pixel-level measurements with exact
geometry (first exposure of each unit; Amendment-C1 bbox mask) confirm
neither fallback group:

| group (stepRMS-like quantities x1e-3) | corr_grid | g/gshift | col/rot90 | true/fake64 | r_rot180 | verdict |
|---|---|---|---|---|---|---|
| 1006_F106_wfi03 | 0.563 PASS | 1.17 FAIL | 0.79 FAIL | 0.95 FAIL | 0.142 | NOT PIXEL-CONFIRMED |
| 1018_F146_wfi16 | 0.876 PASS | 0.81 FAIL | 0.83 FAIL | 1.08 FAIL | -0.034 | NOT PIXEL-CONFIRMED |

Full per-group and per-boundary tables in tables.txt.

## Controls
C1 block-shuffle null per measurable group (20 realisations, plane
refitted, seed includes the realisation index; 0/3240 pass the
amplitude gate, 29/3240 exceed their own r_split p95 with r>=0.5, joint
0); fake boundaries - shifted segment grids at Delta=32 (reported
robustness diagnostic with the predicted median degeneracy) and
Delta=64 (gated), +64-px shifted fine-profile windows gshift vs the
true-boundary windows g, 90-degree-rotated row segments (no real
boundaries on that axis), 180-degree reversed-channel diagnostic;
detector-split (census is per detector; cross-detector step-vector
correlations r_xdet reported per group; leave-one-detector-out STEP-
PATTERN count range 0-0); filter-split (r_xfilt per group for 1006;
NOT APPLICABLE for 1018, single filter, stated); unit-split (r_split =
cross-date for 1006, cross-epoch for 1018); bright-mask dilation
variant (Gb, the muse_lmcskyflat Amendment-C1 bright mask: bbox+2px
union AB<17 discs capped at 6 arcsec) per group; planted recovery at
both stages including the fake-boundary specificity plant (suppressed
to 0.062 of planted amplitude by the
true geometry).

## Not checked
- NED/SIMBAD/Gaia/TNS/VSX/ALeRCE/ExoplanetArchive known-object checks:
  NOT RUN - not applicable, no objects or positions are claimed
  (recorded as such in known_check; the offline validator is the only
  one run by this agent).
- Direct preceding-exposure latent (persistence) pixel pairing: NOT RUN
  (multi-unit aggregate measurement; bounded by 128-px block medians
  over >=1000 px, two 5-sigma clips and the bright-mask dilation
  variant; no single-unit feature is claimed).
- Satellite trails: not explicitly masked (inherited limitation;
  trail-driven structure is row-like and must survive the unit-split
  and column-dominance gates to affect the claim - none does).
- Figures NOT VIEWED by the agent (text-only, non-multimodal); the
  three PNGs were verified by file size (all <=150 KB) and the numeric
  tables behind them; the coordinator views figures via scp. Figure
  content descriptions in captions reflect the plotting code, not
  agent inspection.
- Crowding limit inherited from muse_lmcskyflat Amendment C1: the
  primary mask is bbox-only, so AB>=17 PSF-wing leakage is not tested
  by the bright control (stated in RULES.md); the 1006 roll span
  (~0.93 deg per filter) limits detector-vs-sky separation there to
  pointing changes plus the date split (stated).
- Live (online) validator on the real corpus: coordinator's check; this
  agent ran scripts/check_finding.py --offline in a scratch copy only.
- git/PR/publishing: not done by this agent, per rules (gate agent
  batches measurements).
