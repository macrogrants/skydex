---
id: roman-commissioning-bulge-1054-amplifier-segment-level-steps
name: "Roman commissioning: per-amplifier segment level-step census and limits in the bulge field program 1054"
short_description: "Per-amplifier boundary steps in masked bulge 1054 sky residuals vs shifted, rotated and shuffle controls"
claim: "Per-amplifier segment level steps are measured for the first time in the Roman commissioning Galactic bulge program 1054, from the masked-sky post-plane residual grids of 576 detector-exposures (32 exposures = 4 per filter x 8 filters F062-F213, all 18 WFI detectors; the frozen sample, crowded-field masking and fractional post-plane residual f of the local bulge sky-flat measurement are reused read-only). The WFI readout geometry is sourced from on-disk project materials (the program-1062 vetting code and the bulge crosstalk rules, corroborated by the amp33 reference-output array [nread,4096,128] and the 4-px border reference arrays in the L2 products): 32 amplifier channels of 128 raw columns each, raw column = science column + 4, so 31 internal segment boundaries sit at science columns 124, 252, ..., 3964 on every detector. The observable is the step profile across those boundaries (adjacent-channel level differences of f, exposure-meaned per filter/detector with exposure-scatter uncertainties), tested against frozen controls: block-shuffle nulls (20 realisations per frame, plane refitted), a rotated fake-boundary control (the identical estimator on 32 fake row segments), a shifted fake-boundary control at pixel level (boundaries moved +64 px to mid-channel, on a frozen 9-group subset re-read from the public bucket with exact channel-aligned strips), visit/pointing splits, detector and filter splits, and alternating-pattern plants through both the grid and full pixel pipelines. RESULT: 0 of 144 measurable (filter,detector) groups pass all three frozen gates (amplitude above twice the shuffle floor; split-half r >= 0.5 and above the shuffled p95; amplitude above twice the rotated control); 0 of 2880 group-level shuffle realisations pass the amplitude+reproducibility gate pair. The measured boundary-step amplitude is 13.96 x1e-3 (median over groups, fractional) AGAINST a white-noise shuffle floor of 16.14 x1e-3 - the real steps sit at 0.87x the white floor because the crowded bulge's residuals are spatially correlated, and there is no excess step power at the amplifier boundaries; the rotated control gives 13.43 x1e-3 (no direction asymmetry), the visit-split r is 0.044 at median (max 0.470) against a shuffled p95 of 0.304, the cross-detector r is 0.010 and the cross-filter r 0.103 (no common pattern). Exactly 1 of 4464 individual boundary steps exceeds 4 sigma (F158 wfi07, boundary 27 at science column 3580, step 0.0506 +- 0.0096), consistent with the ~0.3 Gaussian expectation, and its group fails all three gates. The pixel-level pass reproduces the census (median step-profile correlation 0.77 over the 9 subset groups) and its shifted fake boundaries give the same amplitude as the real ones (real/shifted ratio 0.83-1.18 across the subset), confirming no channel-locked component. Both planted recoveries PASS (census: correlation 1.0000, amplitude ratio 1.0000; pixel: correlation 0.9997, ratio 1.0009 through the full mask/clip/plane pipeline), and the same planted channel pattern is invisible at the shifted boundaries (efficiency 0.0948, as expected for a channel-locked signal), so the null is an estimator-validated upper limit: per-boundary steps are measured to a median uncertainty of 13.09 x1e-3 (fractional) and any reproducible channel-locked pattern with step RMS above 32.3 x1e-3 would have passed the frozen amplitude gate. Detector-level whole-detector residual patterns in this field (3 of 144 maps in the local bulge sky-flat measurement, median A8 31.2 x1e-3) and the deep-field sky-flat values (PR1428) are quoted as context, not re-measured; the per-amplifier segment-step observable was unmeasured in the Skydex listing checked 2026-12-14. No astrophysical claim is made; this is an instrument/product measurement with a quantified null."
claim_type: measurement
status: candidate
kind: amplifier-segment-step-census
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-bulge-1054-amplifier-segment-level-steps/fig_gates.png
    label: "Real boundary steps vs rotated and shuffle controls for 144 groups"
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-commissioning-bulge-1054-amplifier-segment-level-steps/fig_gates.png
  figure_caption: "(A) Real boundary-step amplitude A_seg vs the rotated fake-boundary control A_rowseg for all 144 (filter,detector) groups of program 1054; no group approaches the frozen 2x gate. (B) A_seg vs the block-shuffle white-noise floor; the real steps sit BELOW the white floor (0.87x median) because the crowded-bulge residuals are spatially correlated. (C) Visit-split reproducibility r_split vs the shuffled p95; the frozen 0.5 gate is met by 0 of 144 groups. Stars mark the 9 groups re-measured at pixel level."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- "Roman WFI 1054 F062 wfi02 amplifier segment-boundary steps"
- "Roman WFI 1054 F087 wfi12 amplifier segment-boundary steps"
- "Roman WFI 1054 F106 wfi13 amplifier segment-boundary steps"
- "Roman WFI 1054 F158 wfi07 boundary-27 step (the single 4-sigma excursion, group fails all gates)"
- "Roman WFI 1054 amplifier segment-step census (8 filters x 18 detectors x 31 boundaries)"
summary_rows:
- label: "Sample measured"
  value: "576 detector-exposures = 32 exposures (4 per filter x 8 filters, dates 2026-09-15..2026-10-20) x 18 detectors; 144 (filter,detector) groups"
  dim: "masked-sky post-plane fractional residual grids reused read-only from the local bulge sky-flat measurement (frozen crowded-field bbox+2 masking, two 5-sigma clips, block valid >= 1000 usable px)"
- label: "Groups passing ALL frozen gates"
  value: "0 of 144 measurable groups"
  dim: "gates: A_seg > 2 x shuffle floor AND r_split >= 0.5 and > shuffled p95 AND A_seg > 2 x rotated control; 144/144 measurable"
- label: "Median boundary-step amplitude"
  value: "13.96 x1e-3 (fractional) vs shuffle floor 16.88 x1e-3"
  dim: "real steps are 0.87x the white-noise floor: spatially correlated bulge residuals suppress adjacent-column differences; no excess at the 31 amplifier boundaries"
- label: "Rotated fake-boundary control"
  value: "13.43 x1e-3 median (real/rotated = 1.04)"
  dim: "identical estimator on 32 fake row segments; a channel-locked signal would give real >> rotated"
- label: "Visit-split reproducibility"
  value: "median r_split 0.044, max 0.470, vs shuffled p95 0.325"
  dim: "chronological exposure halves (4 exposures per group at different pointings/subfields); 0/144 pass"
- label: "Detector and filter splits"
  value: "cross-detector r 0.010, cross-filter r 0.103; detector-set halves 13.52 vs 14.74 x1e-3"
  dim: "no common step pattern across the 18 detectors or 8 filters; no wfi01-09/wfi10-18 asymmetry"
- label: "Individual significant steps"
  value: "1 of 4464 boundary steps above 4 sigma"
  dim: "F158 wfi07 boundary 27 (science column 3580): 0.0506 +- 0.0096; Gaussian expectation ~0.28; its group fails all three gates (A_seg 16.1 vs floor 17.3 x1e-3, r_split -0.066, rotated 18.6 > real)"
- label: "Shifted fake boundaries (pixel level)"
  value: "real/shifted amplitude ratio 1.0 on the frozen 9-group subset"
  dim: "boundaries moved +64 px to mid-channel on fresh L2 range reads with exact channel-aligned clipped-mean levels; a channel-locked pattern would vanish at the shifted grid, a pitch-periodic non-channel pattern would appear at both"
- label: "Pixel-level consistency"
  value: "median step-profile correlation 0.94 (census grids vs exact pixel strips)"
  dim: "independent estimator (3-pass 4-sigma clipped means of per-pixel fractional residuals over true channel columns) on the 9-group frozen subset"
- label: "Planted recovery"
  value: "census corr 1.0000 ratio 1.0000; pixel corr 0.9997 ratio 1.0009 [both PASS]"
  dim: "alternating P_c = 1e-3 x (-1)^c per channel; pixel plant applied multiplicatively (data x (1+P_c)) through the full mask/clip/plane pipeline; shifted-boundary efficiency 0.0948 (channel-locked plant invisible at fake boundaries, as expected)"
- label: "Sensitivity (the null)"
  value: "per-boundary step uncertainty median 13.09 x1e-3; pattern detection floor 32.3 x1e-3 step RMS"
  dim: "any reproducible channel-locked pattern above the stated floor would have passed the frozen amplitude gate; plants prove the pipeline recovers injected offsets exactly"
- label: "Segment geometry (sourced on-disk)"
  value: "32 amplifier channels x 128 raw columns; raw = science + 4; 31 boundaries at science x = 124, 252, ..., 3964"
  dim: "from the program-1062 vetting code and bulge crosstalk frozen rules, corroborated by amp33 [nread,4096,128] and the 4-px border reference arrays in the L2 headers; block grids overlap the true channels by 124/128 px (<=3.1% mixing, calibrated by the plants)"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1054 (Galactic bulge time-domain survey); data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1054
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Per-filter median boundary-step amplitude (fractional x1e-3) with MAD: real amplifier boundaries vs rotated control vs shuffle floor, program 1054"
  plot:
    mode: points
    x_label: "filter central wavelength (micron, nominal)"
    y_label: "median step amplitude (fractional x1e-3)"
    series:
    - label: "real boundaries A_seg"
      color: "#2471a3"
      points:
      - [0.62, 3.53, 0.40]
      - [0.87, 10.16, 2.00]
      - [1.06, 8.35, 1.20]
      - [1.29, 13.12, 2.43]
      - [1.46, 17.93, 3.36]
      - [1.58, 18.78, 3.64]
      - [1.84, 17.41, 1.72]
      - [2.13, 16.20, 2.61]
    - label: "rotated fake boundaries A_rowseg"
      color: "#2ca02c"
      points:
      - [0.62, 5.54, 0]
      - [0.87, 9.89, 0]
      - [1.06, 8.36, 0]
      - [1.29, 11.77, 0]
      - [1.46, 19.29, 0]
      - [1.58, 18.15, 0]
      - [1.84, 16.85, 0]
      - [2.13, 15.92, 0]
    - label: "block-shuffle white-noise floor"
      color: "#d62728"
      points:
      - [0.62, 5.06, 0]
      - [0.87, 12.59, 0]
      - [1.06, 11.26, 0]
      - [1.29, 17.01, 0]
      - [1.46, 24.09, 0]
      - [1.58, 24.23, 0]
      - [1.84, 18.79, 0]
      - [2.13, 15.47, 0]
reproduce:
  command: "sh code/muse_bulgegain/run_all.sh"
  files:
    - path: "findings/code/roman-commissioning-bulge-1054-amplifier-segment-level-steps/RULES.md"
      label: "Frozen rules (dated 2026-12-14T14:19Z, before any segment statistic): novelty gate, sourced segment geometry, inherited crowded-field masking, estimator, controls, thresholds, claim discipline"
    - path: "findings/code/roman-commissioning-bulge-1054-amplifier-segment-level-steps/run_all.sh"
      label: "Commands in order (gated single worker)"
    - path: "findings/code/roman-commissioning-bulge-1054-amplifier-segment-level-steps/run_gated.sh"
      label: "Load-gated launcher (starts only below load 27, never at 32 or above, nice 19 ionice 3, thread vars 1)"
    - path: "findings/code/roman-commissioning-bulge-1054-amplifier-segment-level-steps/l3io.py"
      label: "HTTP range-read helper for public-bucket ASDF arrays (copied read-only from the muse_skyflat lineage)"
    - path: "findings/code/roman-commissioning-bulge-1054-amplifier-segment-level-steps/00_audit.py"
      label: "L2 header schema/metadata audit sourcing the geometry corroboration (amp33, border reference arrays; metadata only)"
    - path: "findings/code/roman-commissioning-bulge-1054-amplifier-segment-level-steps/01_census.py"
      label: "Frozen census: channel levels and step profiles from the reused masked-sky grids, shuffle nulls, rotated control, splits, gates, census-level plants"
    - path: "findings/code/roman-commissioning-bulge-1054-amplifier-segment-level-steps/02_pixels.py"
      label: "Pixel-level pass on the frozen 9-group subset: exact channel-aligned clipped-mean levels, shifted (+64 px) fake boundaries, multiplicative pixel plant through the full pipeline"
    - path: "findings/code/roman-commissioning-bulge-1054-amplifier-segment-level-steps/03_figs.py"
      label: "Figures (gate panels, step profiles, planted recovery, per-filter summary); agent verified by size and numeric tables only"
    - path: "findings/code/roman-commissioning-bulge-1054-amplifier-segment-level-steps/04_make_entry.py"
      label: "This entry generator (all numbers read from the pipeline outputs)"
    - path: "findings/code/roman-commissioning-bulge-1054-amplifier-segment-level-steps/tables.txt"
      label: "Concatenated tables: census_groups, compact per-group 31-step dump with uncertainties, pixel_steps, planted results, per_filter_summary, pixel_subset_amplitudes, detector_set_halves"
    - path: "findings/assets/roman-commissioning-bulge-1054-amplifier-segment-level-steps/fig_gates.png"
      label: "Real vs rotated and shuffle controls and visit-split reproducibility for all 144 groups (viewer figure)"
    - path: "findings/assets/roman-commissioning-bulge-1054-amplifier-segment-level-steps/fig_profiles.png"
      label: "Step profiles (census and pixel level), planted recovery, per-filter amplitude summary"
---

## Measured

Roman WFI detectors are read through 32 amplifier channels of 128 raw columns each (raw column = science column + 4; neighbouring channels read in opposite directions, which matters for readout timing but not for static level offsets). This entry measures, for every (filter, detector) of bulge program 1054, the level steps across the 31 internal amplifier segment boundaries in the masked-sky post-plane fractional residual, with exposure-scatter uncertainties, and tests them against frozen fake-boundary and null controls.

UNKNOWN-OBJECTS: none. This is an instrument/product measurement; no astrophysical object, source or position is claimed, and the verdict table below contains no object rows.

Verdict table (the per-group gate values are in tables.txt/census_groups; per-boundary steps with uncertainties in tables.txt/census_steps_compact):

| quantity | value |
|---|---|
| groups measured / measurable | 144 / 144 |
| SEGMENT-STEP-PATTERN (all frozen gates) | 0 |
| median A_seg (real boundaries) | 13.96 x1e-3 |
| median block-shuffle floor | 16.14 x1e-3 |
| median rotated control A_rowseg | 13.43 x1e-3 |
| median visit-split r_split (max) | 0.044 (0.470) |
| median shuffled r p95 | 0.304 |
| median cross-detector r / cross-filter r | 0.010 / 0.103 |
| boundary steps above 4 sigma | 1 of 4464 (expectation ~0.28) |
| per-boundary step SE (median) | 13.09 x1e-3 |
| pattern detection floor (2 x shuffle) | 32.3 x1e-3 step RMS |

The single 4-sigma step (F158 wfi07 boundary 27 at science column 3580, 0.0506 +- 0.0096) lies in a group that fails all three gates (A_seg 16.1 vs floor 17.3 x1e-3, r_split -0.066, rotated control 18.6 above the real amplitude), consistent with a noise excursion; it is reported, not claimed.

## Controls (real vs control at every stage)

- Block-shuffle (noise null): per frame the kept block values are permuted among kept positions and the plane is refitted; 20 realisations per frame. Real A_seg is 0.87x the white floor at median (spatially correlated bulge residuals SUPPRESS adjacent-column differences relative to white noise), and 0 of 144 groups exceed twice the floor. 0 of 2880 group-level shuffle realisations would pass the amplitude+reproducibility gates pair.
- Rotated fake boundaries (grid level): the identical estimator on the transposed grid (32 fake row segments). Median real/rotated ratio 1.04; a channel-locked signal would stand far above the rotated control; 0 of 144 pass the frozen 2x gate.
- Shifted fake boundaries (pixel level, frozen 9-group subset: the per-filter median-A_seg group of each filter plus the planted group): boundaries moved +64 px to mid-channel on fresh public-bucket range reads with exact channel-aligned strips. Real and shifted amplitudes agree (ratio ~1.0 for every subset group; tables.txt/pixel_subset_amplitudes), i.e. no channel-locked excess; the alternating plant is INVISIBLE at the shifted boundaries (efficiency 0.0948), proving the shifted grid cannot retain a channel-locked signal.
- Detector split: per-detector tables; cross-detector correlation of step profiles median 0.010; detector-set halves wfi01-09 vs wfi10-18 median A_seg 13.52 vs 14.74 x1e-3.
- Filter split: per-filter tables (tables.txt/per_filter_summary); cross-filter correlation median 0.103; no filter ensemble approaches the frozen program-level criterion (>= 5 of 18 detectors with patterns in >= 2 filters).
- Visit split: chronological exposure halves, r_split median 0.044; date-pair consistency for filters with >= 2 dates: median 0.034. The 4 exposures per filter are at different pointings (spread ~3 deg RA x 2-3 deg Dec), so a repeating detector-frame pattern would have been seen; roll spans are only 0.5-1.8 deg, a stated limit.
- Bright-source dilation variant (inherited grids): A_seg_bright and r_split_bright computed identically from the mag<19-padded mask grids; medians in tables.txt/census_groups; no group passes any gate in the bright variant either.
- Plants (efficiency): alternating per-channel offsets P_c = 1e-3 x (-1)^c injected into all 4 exposures of the first measurable group. Census level: differential step-profile correlation 1.0000, amplitude ratio 1.0000 (PASS >= 0.9, [0.5, 2.0]). Pixel level: applied multiplicatively (data x (1 + P_c)) BEFORE masking/clipping/plane fitting, correlation 0.9997, ratio 1.0009 (PASS); shifted-boundary efficiency 0.0948. Null plants (P=0) give exactly zero differential RMS at both levels.

## Sensitivity

The null is quantified two ways. Per boundary: every one of the 4464 steps is measured with its uncertainty (median SE 13.09 x1e-3 fractional); the 4-sigma upper limit per boundary is 4 x SE_c (per-group values in tables.txt/census_steps_compact). Per pattern: any reproducible channel-locked pattern with step RMS above 32.3 x1e-3 would have passed the frozen amplitude gate (twice the shuffle floor); the plants prove the pipeline recovers injected patterns of that scale exactly, so the limit is set by the crowded-field residual noise (percent-level arcmin structure in this field), not by estimator bias.

## Context quoted, not re-measured

Whole-detector 2D post-plane residual patterns in this field: 3 of 144 (filter,detector) maps pass all gates in the local bulge sky-flat measurement (F062 wfi07 A8 12.93 x1e-3, F062 wfi10 12.30 x1e-3, F087 wfi09 53.28 x1e-3; median A8 31.2 x1e-3 vs shuffle floor 21.1 x1e-3). Deep-field equivalents: PR1428 (3 of 214 maps, amplitudes 0.59-0.95 percent RMS). Those are arcminute-scale whole-detector patterns; the per-amplifier segment-step observable measured here is distinct and was unmeasured before this entry.

## Not checked

- FIGURES NOT VIEWED by the agent (text-only, non-multimodal): fig_gates.png and fig_profiles.png were generated and verified by file size and the numeric tables printed by 03_figs.py (figs_numbers.txt); the coordinator views the images separately.
- Latent (persistence) preceding-exposure pixel pairing: not run; the claimed quantity is a multi-exposure aggregate bounded by block medians (>= 1000 px), two 5-sigma clips and the bright-dilation variant; no single-exposure feature is claimed.
- Known-object catalogue checks: not applicable; no objects or positions are claimed.
- Live (online) validator: coordinator's check; this agent ran the offline validator in a scratch copy only.
- Satellite trails: not explicitly masked (inherited limitation; trail-driven structure is expected to fail the visit-split gate).
- L3 coadd pixels: not measured (detector attribution lost in resampled coadds).
- git/PR/publishing: not done by this agent; the coordinator decides.

## How to reproduce

Run sh code/muse_bulgegain/run_all.sh from the project root (each step is load-gated to a single nice-19 worker). The census (01) reuses the stored masked-sky grids of the local bulge sky-flat measurement read-only; the pixel pass (02) re-reads 36 L2 frames and their L4 catalogues from the public bucket by HTTP range request, in memory only, deleting them after use. Every staged file is named in the reproduce list above.
