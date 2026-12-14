---
id: roman-commissioning-lmc-1018-1006-sky-flat-residuals
name: "Roman commissioning: large-scale sky-flat residual pattern reproducibility in the LMC programs 1018 and 1006"
short_description: "Post-plane residual pattern per program/filter/detector in crowded LMC 1018+1006 vs shuffle and epoch controls"
claim: "Large-scale (arcminute-to-detector) sky-flat / background residual structure is measured in the Roman commissioning Large Magellanic Cloud programs 1018 and 1006, crowded fields, from masked L2 cal pixels, in a sample frozen on 2026-12-14 before measurement: 1018 contributes F146 in two epochs (2026-11-17 and 2026-11-29/30, 6 exposures each, rolled 12.71 deg apart) and 1006 contributes 6 exposures in each of 8 filters across its scan (all 18 detectors; 60 exposures, 1080 detector-exposures measured OK). Per detector-exposure the scalar level and plane (the sky-background-levels and sky-slope terms) are removed, using 128-px block medians of catalogue-masked pixels (blocks need >=1000 usable px, a frozen crowded-field adaptation; median usable fraction 0.531); the remaining 2D fractional residual pattern is averaged over exposures in the DETECTOR frame and tested for split-half reproducibility against block-shuffle nulls, cross-detector and cross-filter correlations, a 180-degree rotation control, and a bright-source disc-mask variant (Amendment C1) variant. For 1018 an additional frozen epoch-stability gate requires the pattern to repeat across the two epochs (r_epoch >= 0.5), because within an epoch the sky is fixed on the detector and only the cross-epoch comparison separates detector-fixed from sky-fixed structure; for 1006 roll spans only about 0.63 deg per filter, so discrimination there rests on the scan pointing changes (66-330 arcsec per exposure). RESULT: 0 of 162 measurable (program,filter,detector) maps pass all frozen gates (none), of which 0 in program 1018 and 0 in program 1006; 0 of 0 finalists pass the pre-stated independent pixel-level verification (corr >= 0.5), leaving 0 verified maps. The block-shuffle calibration gives 0 of 3240 realisations passing the amplitude+reproducibility gates (plus the epoch gate for 1018). No (program,filter) meets the frozen ensemble criterion (>=5 of 18 detectors in one program,filter), and the focal-plane (tile-scale) level-offset arrangement exceeds the detector-label permutation p99 in 1 of 9 (program,filter) combinations. The median measurable map amplitude is 29.4 x1e-3 against a shuffle floor of 23.8 x1e-3. Passing maps are reported as CANDIDATE reproducible detector-fixed background residual patterns (candidate flat/stray residual systematics); no astrophysical diffuse-background claim is made, no source is claimed, and no cause is attributed beyond the named controls. Scoped against the deep-field sky-flat measurement in programs 1049/1062/1084 (PR1428, disjoint programs), the wave-27/28 skyflat agents in programs 1054/1043/1061 and the Kepler, M13 and ecliptic fields (all disjoint), PR921 scalar levels, PR1054 plane slopes, the sky-fluctuation-power limits entry, and PR1076 multiplicative star-flat residuals; the post-plane mean-pattern reproducibility in programs 1018 and 1006 was unmeasured in the findings listing checked 2026-12-14."
claim_type: measurement
status: candidate
kind: sky-flat-residual-pattern-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-lmc-1018-1006-sky-flat-residuals/fig_rms_split.png
    label: "A amplitude vs shuffle floor, B split-half r vs null, C r distributions"
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-commissioning-lmc-1018-1006-sky-flat-residuals/fig_rms_split.png
  figure_caption: "(A) Real arcminute-scale amplitude A8 vs the block-shuffle floor per measurable (program,filter,detector) in LMC programs 1018 and 1006; stars mark maps passing all frozen gates. (B) Split-half reproducibility r_split against the shuffled p95; the dashed line is the frozen r>=0.5 gate. (C) Split-half r distributions, real vs shuffled."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI 1006 F062 sky-flat residual pattern
- Roman WFI 1006 F087 sky-flat residual pattern
- Roman WFI 1006 F106 sky-flat residual pattern
- Roman WFI 1006 F129 sky-flat residual pattern
- Roman WFI 1006 F146 sky-flat residual pattern
- Roman WFI 1006 F158 sky-flat residual pattern
- Roman WFI 1006 F184 sky-flat residual pattern
- Roman WFI 1006 F213 sky-flat residual pattern
- Roman WFI 1018 F146 sky-flat residual pattern
summary_rows:
- label: Sample measured
  value: "162 (program,filter,detector) groups; 162 measurable, 0 unmeasurable"
  dim: "60 exposures (1018 F146 12 in two epochs of 6; 1006 6 per filter across 8 filters), 18 detectors; 1080 detector-exposures measured OK"
- label: Maps passing ALL frozen gates
  value: "0 of 162 measurable maps"
  dim: "candidate reproducible detector-frame residual patterns: none"
- label: Pixel-level verification
  value: "0 of 0 finalists PASS"
  dim: "independent 256-px-block clipped-mean estimator on fresh L2 range reads; corr vs frozen maps n/a"
- label: Verified headline maps
  value: "0 of 162 measurable maps"
  dim: "maps passing all frozen gates AND the pre-stated pixel-verification threshold corr >= 0.5"
- label: Epoch stability 1018
  value: "0 of 18 measurable 1018 maps pass all gates incl. r_epoch >= 0.5"
  dim: "epoch roll difference 12.71 deg and 12-day gap; chronological split-half equals the epoch partition by construction"
- label: Shuffle false-positive calibration
  value: "0 of 3240 block-shuffle realisations pass gates 1 and 2 combined (plus epoch gate for 1018)"
  dim: "per-map 20 realisations, plane refitted per realisation"
- label: Median amplitude A8
  value: "29.4 x1e-3 (fractional, arcmin-scale post-plane RMS)"
  dim: "shuffle-floor median 23.8 x1e-3; mean over exposures valid in >=2/3 of the group exposures"
- label: Split-half reproducibility
  value: "median r_split 0.006 vs shuffle p95 0.207"
  dim: "chronological exposure halves; 1006 roll span per filter about 0.63 deg so pointing/scan changes carry the discrimination there"
- label: Near-passes excluded by a frozen gate
  value: "0 maps pass amplitude+reproducibility but fail dilation or the 1018 epoch gate"
  dim: "frozen rule requires a measurable bright variant with A8_bright/A8 >= 0.5 and r_split_bright >= 0.5, and r_epoch >= 0.5 for 1018"
- label: Focal-plane (tile-scale) coherence
  value: "1 of 9 (program,filter) combos with C_fp > label-permutation p99"
  dim: "18-detector fractional post-plane level offsets per exposure; 1000 within-exposure label permutations"
- label: Ensemble criterion
  value: "NOT met in any (program,filter)"
  dim: "frozen rule: >= 5 of 18 detectors REPRODUCIBLE-PATTERN in one (program,filter)"
- label: Planted recovery
  value: "corr 0.998, amplitude ratio 1.03 [PASS]"
  dim: "quadrupole pattern injected into all exposures of one group; identical aggregation rerun"
- label: Crowded-field coverage
  value: "median usable fraction 0.531, median kept blocks 1024 of 1024"
  dim: "per detector-exposure after catalogue masking; blocks need >=1000 usable px (stated crowded-field limit)"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1018 and 1006 (Large Magellanic Cloud); data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1018 and 1006
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Per-filter median measurable arcminute-scale post-plane residual amplitude A8 (fractional x1e-3) with MAD, programs 1006 and 1018"
  plot:
    mode: points
    x_label: "filter central wavelength (micron, nominal)"
    y_label: "median A8 (fractional x1e-3)"
    series:
    - label: "program 1006 median A8 per filter"
      color: "#2471a3"
      points:
      - [0.62, 37.72, 13.1]
      - [0.87, 31.05, 11.3]
      - [1.06, 29.68, 12.4]
      - [1.29, 28.39, 11.5]
      - [1.46, 28.79, 10.3]
      - [1.58, 27.81, 9.09]
      - [1.84, 28.18, 9.51]
      - [2.13, 7.684, 2.35]
    - label: "program 1018 median A8 per filter"
      color: "#2471a3"
      points:
      - [1.46, 45.69, 22.2]
reproduce:
  command: "sh code/muse_lmcskyflat/run_all.sh"
  files:
    - path: findings/code/roman-commissioning-lmc-1018-1006-sky-flat-residuals/RULES.md
      label: Frozen rules (dated 2026-12-14, before any background statistic) including crowded-field adaptations, 1018 epoch gate and pixel-verification threshold
    - path: findings/code/roman-commissioning-lmc-1018-1006-sky-flat-residuals/run_all.sh
      label: Commands in order (gated)
    - path: findings/code/roman-commissioning-lmc-1018-1006-sky-flat-residuals/run_gated.sh
      label: Load-gated single-worker launcher (starts only below load 40, never at 48 or above, nice19 ionice3, thread vars 1)
    - path: findings/code/roman-commissioning-lmc-1018-1006-sky-flat-residuals/l3io.py
      label: HTTP range-read helper for public-bucket ASDF arrays (copied read-only from muse_skyflat)
    - path: findings/code/roman-commissioning-lmc-1018-1006-sky-flat-residuals/catread.py
      label: Remote parquet column-range reader for L4 catalogues (copied read-only from muse_lmcpersistence shared helper)
    - path: findings/code/roman-commissioning-lmc-1018-1006-sky-flat-residuals/01_manifest.py
      label: Frozen sample manifest (1018 two epochs of six F146 exposures; 1006 six exposures per filter across the scan)
    - path: findings/code/roman-commissioning-lmc-1018-1006-sky-flat-residuals/02_measure.py
      label: L2 frames via range reads, catalogue bbox masking (Amendment C1 crowded estimator) plus bright-source discs in the variant, 5-sigma clip, 128-px block medians, primary and bright variants
    - path: findings/code/roman-commissioning-lmc-1018-1006-sky-flat-residuals/03_analyze.py
      label: Frozen per-(program,filter,detector) statistics with arcmin maps, split-half r, epoch stability, shuffle and focal-plane controls
    - path: findings/code/roman-commissioning-lmc-1018-1006-sky-flat-residuals/04_planted.py
      label: Quadrupole injection through the whole pipeline plus null plant
    - path: findings/code/roman-commissioning-lmc-1018-1006-sky-flat-residuals/07_pixelcheck.py
      label: Finalist pixel-level verification with an independent 256-px-block clipped-mean estimator on fresh range reads
    - path: findings/code/roman-commissioning-lmc-1018-1006-sky-flat-residuals/05_figs.py
      label: Figures (mean residual maps, amplitude vs shuffle floor, split-half r, focal-plane patterns)
    - path: findings/code/roman-commissioning-lmc-1018-1006-sky-flat-residuals/06_make_entry.py
      label: This entry generator (all numbers read from pipeline outputs)
    - path: findings/code/roman-commissioning-lmc-1018-1006-sky-flat-residuals/tables.txt
      label: Concatenated tables (maps_summary, focalplane_summary, planted, pixelcheck, leave-one-detector-out, per-group aggregate)
    - path: findings/assets/roman-commissioning-lmc-1018-1006-sky-flat-residuals/fig_maps.png
      label: Mean fractional residual maps for 18 detectors in the chosen (program,filter), common scale
    - path: findings/assets/roman-commissioning-lmc-1018-1006-sky-flat-residuals/fig_rms_split.png
      label: Amplitude vs shuffle floor, split-half r vs null, and r distributions
    - path: findings/assets/roman-commissioning-lmc-1018-1006-sky-flat-residuals/fig_focalplane.png
      label: Focal-plane fractional level-offset patterns per (program,filter)
  repo: "https://github.com/macrogrants/skydex"
  data_inputs: "Roman public bucket L2 _cal.asdf range reads and L4 _cat.parquet per detector-exposure (in memory only, nothing retained); data/index/exposures_1018.csv and the CT1 visit index for program 1006"
known_check:
  date: "2026-12-14"
  sources:
    - "Skydex findings listing"
  result: "Not applicable (instrument-pattern measurement, no objects or positions claimed); novelty checked against the findings listing and on-disk neighbour entries 2026-12-14"
reported_to: "not yet"
---

## Evidence
Sample and estimator frozen in RULES.md (2026-12-14) before any background
statistic; the neighbouring measurements were read first (deep-field
sky-flat pattern PR1428 in programs 1049/1062/1084, PR921 scalar levels,
PR1054 plane slopes, sky-fluctuation-power limits, PR1076 star-flat
residuals, the wave-27/28 skyflat agents in disjoint programs) and this
entry measures the term they leave out, in the disjoint LMC programs
1018 and 1006: the post-plane MEAN residual pattern per
(program,filter,detector) and its reproducibility across exposures, and
for 1018 across its two epochs. Crowded-field adaptations frozen before
measurement: blocks valid at >=1000 usable px rather than >=50 percent
of a block, BADQ at usable fraction <0.10, group bins valid in >=2/3 of
exposures, and the pixel-verification threshold corr >= 0.5 stated in
RULES.md itself. Amendment C1 (dated 2026-12-14, before any pattern statistic; trigger was coverage mechanics only: the frozen discs+bbox primary mask saturates at LMC source densities, frac_usable0=0.0 with 0 kept blocks on the first three pilot frames of 158k-171k catalogue rows per detector) replaces the primary mask with bbox-only masking and makes the bright variant add AB<17 discs capped at 6 arcsec (frozen radii mask 98.5-99.7% of pilot frames; AB>=17 wing leakage is a stated limit of the control); no threshold, sample or gate changed. For 1018 the single 18.97 s tile-jump exposure is
excluded by the frozen sample rule (different pointing and exposure
time regime), and the epoch gate r_epoch >= 0.5 is required because
within an epoch the sky is fixed on the detector.

## Measured
UNKNOWN-OBJECTS: none — no astrophysical source or object is claimed; the
headline is the verdict table below, a flat-field / background residual
pattern measurement (an instrument-product observable). Verdict counts
over the 162 frozen (program,filter,detector) groups: 162 measurable,
of which 0 REPRODUCIBLE-PATTERN and 162
NO-REPRODUCIBLE-PATTERN; 0 UNMEASURABLE (1018 F146: 0 of
18 measurable pass; 1006: 0 of
144). The maps passing all frozen gates (A8 =
exposure-mean arcmin-scale fractional RMS x1e-3; gates: A8 > 2x
block-shuffle floor; split-half r >= 0.5 and > per-map shuffle p95;
bright-disc-mask dilation (Amendment C1) A8_bright/A8 >= 0.5 and
r_split_bright >= 0.5; and
for 1018 r_epoch >= 0.5 across the two epochs):

| prog | filt | det | n_exp | A8 | shuf floor | r_split | shuf p95 | r_epoch | A8b/A8 | r_split_bright | r_xdet | classification |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| (none) | | | | | | | | | | | | |

Pixel-level verification (independent 256-px-block clipped-mean
estimator on fresh range reads, pre-stated threshold corr >= 0.5):
0 of 0 finalists PASS (none).
Only maps passing both the frozen gates and pixel verification (0)
are carried as verified headline patterns. Shuffle false-positive
calibration: 0 of 3240 block-shuffle realisations pass gates 1+2
(plus the epoch gate for 1018). Near-passes excluded by a frozen gate:
0. Median measurable A8 29.4e-3 vs shuffle floor
23.8e-3 (x1e-3); median split-half r 0.006 vs shuffle p95
0.207. Focal-plane level-offset coherence: 1 of 9
(program,filter) combinations above the 1000-permutation label null p99.
Roll spans: 1006 about 0.63 deg per filter and the 1018 epoch
separation 12.71 deg (index metadata), stated limits:
in 1006 scan pointing changes, and in 1018 the cross-epoch roll change,
separate detector-fixed from sky-fixed structure. Crowded-field coverage:
median usable fraction 0.531 (1018 0.536, 1006
0.512) and median kept blocks 1024 of 1024 per
detector-exposure. Full per-group quantities, including per-epoch means
correlation components for 1018, are in tables.txt.

## Controls
Block-shuffle (20 realisations per group, plane refitted per realisation;
also the false-positive calibration, with the epoch gate applied to
shuffled 1018 realisations); chronological split-half per group;
cross-epoch stability for 1018 plus descriptive within-epoch splits;
cross-detector and cross-filter map correlations; 180-degree rotation;
bright-source disc-mask dilation (Amendment C1); leave-one-detector-out; focal-plane
detector-label permutation (1000 per (program,filter)); planted
quadrupole through the whole pipeline (corr 0.998, amplitude ratio 1.03, PASS);
finalist pixel-level re-measurement with an independent estimator.

## Confidence
Statements are limited to the frozen sample (60 exposures,
1080 detector-exposures measured OK) and the 55.9-arcsec bin
scale of the primary statistic. Crowding is the main limit: catalogue
masking in the LMC fields leaves a median usable fraction of
0.531; blocks below 1000 usable px are excluded, unmasked
faint-star PSF wings may contribute a common term that the dilation
control bounds but cannot remove, and saturated-star bleeds are
excluded only where DQ-flagged. Persistence/latent images are bounded
by >=1000-px block medians, the 5-sigma clip and the dilation variant,
and for 1018 by the cross-epoch gate; a direct preceding-exposure latent
pairing was NOT run (aggregate measurement, no single-exposure feature
claimed). Satellite trails are not explicitly masked (stated
limitation); trail-driven structure is expected to fail the split-half
and epoch gates. The ~0.63 deg roll span in 1006 (instead of
the tens of degrees available in the deep fields) is a further stated
limit on detector-vs-sky attribution there. The focal-plane level-offset
observable is degenerate by construction: the per-frame plane fit forces
the mean fractional residual (hence delta) to numerical zero, so its RMS
values in the table are ~1e-13 (x1e-3 units), as in PR1428; the single
FP-PATTERN flag (1018 F146, C_fp above its permutation p99) is reported
as computed but carries no physical tile-scale amplitude and is not
interpreted as a pattern claim.

## Left out
L3 coadd pixels are not measured (detector attribution is lost in
resampled coadds; the tile-scale term is addressed by the focal-plane
observable). Sky-frame stacking is not attempted. Live validator on the
real corpus is the coordinator's check. No objects, and no candidates
outside the instrument-pattern verdicts.
