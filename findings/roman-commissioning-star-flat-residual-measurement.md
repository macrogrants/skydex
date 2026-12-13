---
id: roman-commissioning-star-flat-residual-measurement
name: 'Roman commissioning star-flat residual sensitivity measurement'
short_description: 'Star-flat residual sensitivity maps per detector/filter in 1049/1062/1084 from repeat-star photometry'
claim: 'A frozen star-flat residual measurement was made on Roman commissioning programs 1049, 1062 and 1084 using Level-4 detection tables already on disk. For bright unsaturated repeat stars (S/N at least 20, point-like, edge at least 20 px, group-median magnitude 17 to 22, at least 3 detections per star/epoch/filter group), each (epoch, filter) block was solved as magnitude = star mean + exposure-detector zeropoint + detector-position sensitivity S(detector, 8x8 bin), with the detector weighted mean of S absorbed into the zeropoints, so S is the within-detector structure left after per-exposure-detector medians and the pipeline flat. Of 234 pooled (program, filter, detector) maps, 85 are measurable at the frozen crossing-star counts (1049: 1 of 36, 1062: 0 of 108, 1084: 84 of 90). 43 map(s) pass the frozen detection flag (RMS above 0.005 mag, above twice the position-shuffle median RMS, and split-half correlation at least 0.5): P1084 f129 WFI01 RMS 0.0086 mag; P1084 f129 WFI02 RMS 0.0083 mag; P1084 f129 WFI03 RMS 0.0052 mag; and 40 more (full flagged list in tables.txt). A further 27 measurable map(s) pass the amplitude and shuffle rules but not the split-half rule (1084 F087/F106 correlations 0.46-0.47 and the single measurable 1049 map at 0.43). Median pooled RMS by program: 0.0090 mag in 1049 (1 measurable maps; shuffle median 0.0036 mag), no measurable pooled maps in 1062 at the frozen counts (all-map median RMS 0.0119 mag against shuffle median 0.0038 mag, an unmeasurable-level indication only), 0.0074 mag in 1084 (84 measurable maps; shuffle median 0.0012 mag). Dominated neither by one detector (leave-one-detector-out range is tabulated) nor by block noise (planted 0.020 mag peak-to-peak gradient plus 0.0075 mag small-scale pattern recovered in the primary planted block), these amplitudes are the measured residual sensitivity structure or limits. No recalibration beyond the measured residuals is claimed and no candidate is claimed.'
claim_type: measurement
status: candidate
kind: star-flat-residual-measurement
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-star-flat-residual-measurement/fig_maps.png
    label: 'Pooled 8x8 star-flat residual maps S (mag) per program, filters combined by inverse variance, 18 detector mini-maps per program on a common colour scale. Each map is relative to its detector weighted bin mean (detector medians absorbed).'
  - src: findings/assets/roman-commissioning-star-flat-residual-measurement/fig_rms_gradient.png
    label: 'Left: per-(program,filter,detector) pooled RMS versus gradient plane peak-to-peak amplitude (mag), measurable maps only, with the frozen 0.005 mag RMS floor. Right: real RMS versus position-shuffle median RMS (red dotted line is twice the shuffle RMS).'
  - src: findings/assets/roman-commissioning-star-flat-residual-measurement/fig_split_half.png
    label: 'Split-half reproducibility: pooled bin residuals from lab-parity star halves (half 0 versus half 1) per program, with the 1:1 line and median per-filter correlations.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Pooled maps flagged (frozen rule)
  value: '43 of 85 measurable maps (1049: 0/1, 1062: 0/0, 1084: 43/84)'
  dim: 'Flag: RMS > 0.005 mag, > 2x position-shuffle median RMS, split-half correlation >= 0.5'
- label: Median pooled RMS_S (measurable maps)
  value: '1049 0.0090 mag (1 measurable map); 1062 no measurable maps; 1084 0.0074 mag'
  dim: 'Position-shuffle medians: 1049 0.0036, 1062 unmeasurable, 1084 0.0012 mag'
- label: Gradient peak-to-peak (median over measurable maps)
  value: '1049 0.0307 mag (1 map); 1062 no measurable maps; 1084 0.0250 mag'
  dim: 'Post-gradient small-scale RMS medians: 1049 0.0043, 1062 unmeasurable, 1084 0.0026 mag'
- label: Controls
  value: 'Position shuffle (10x), split-half, epoch repeatability, leave-one-detector-out, planted recovery: see Measured'
  dim: 'Planted gradient peak-to-peak recovered 0.0249 mag for 0.0200 mag injected; zero plant RMS 0.0000 mag'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Detection tables used read-only on disk: pm COSMOS roman_det for 1049, ucd edfs1062 det for 1062, ucd p1084_p00 det for 1084, with their exposures.csv tables.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Star-flat residuals: pooled 1084 F158 WFI01 bin residuals S (mag) versus 8x8 bin index, with bin errors'
  plot:
    mode: line
    x_label: Detector bin index (8x8, xb*8+yb) for 1084 F158 detector 1
    y_label: Pooled residual S (mag)
    y_ref: 0.005
    series:
    - label: '1084 F158 WFI01 pooled S'
      color: '#257de0'
      points:
      - [0, -0.00841, 0.00076]
      - [1, -0.00567, 0.00078]
      - [2, 0.00465, 0.00084]
      - [3, 0.00302, 0.00079]
      - [4, 0.00735, 0.00084]
      - [5, 0.01071, 0.00081]
      - [6, 0.01946, 0.00080]
      - [7, 0.02057, 0.00089]
      - [8, -0.00865, 0.00066]
      - [9, -0.00226, 0.00072]
      - [10, 0.00014, 0.00077]
      - [11, 0.00300, 0.00082]
      - [12, 0.00756, 0.00076]
      - [13, 0.01317, 0.00081]
      - [14, 0.01925, 0.00066]
      - [15, 0.01494, 0.00083]
      - [16, -0.00952, 0.00069]
      - [17, -0.00957, 0.00069]
      - [18, -0.00197, 0.00075]
      - [19, -0.00012, 0.00068]
      - [20, 0.00147, 0.00104]
      - [21, 0.00889, 0.00084]
      - [22, 0.01316, 0.00065]
      - [23, 0.01687, 0.00087]
      - [24, -0.01588, 0.00080]
      - [25, -0.00787, 0.00076]
      - [26, -0.00493, 0.00090]
      - [27, -0.00137, 0.00092]
      - [28, 0.00547, 0.00084]
      - [29, 0.00916, 0.00080]
      - [30, 0.01631, 0.00076]
      - [31, 0.01943, 0.00076]
      - [32, -0.01469, 0.00082]
      - [33, -0.01269, 0.00077]
      - [34, -0.00890, 0.00085]
      - [35, -0.00640, 0.00083]
      - [36, 0.00149, 0.00093]
      - [37, 0.00893, 0.00071]
      - [38, 0.01482, 0.00083]
      - [39, 0.01463, 0.00079]
      - [40, -0.01325, 0.00088]
      - [41, -0.01187, 0.00078]
      - [42, -0.01057, 0.00067]
      - [43, -0.00620, 0.00078]
      - [44, 0.00225, 0.00081]
      - [45, 0.01312, 0.00081]
      - [46, 0.01359, 0.00082]
      - [47, 0.01280, 0.00079]
      - [48, -0.01946, 0.00069]
      - [49, -0.01976, 0.00065]
      - [50, -0.01263, 0.00066]
      - [51, -0.00861, 0.00083]
      - [52, -0.00377, 0.00075]
      - [53, 0.00375, 0.00080]
      - [54, 0.00975, 0.00081]
      - [55, 0.00804, 0.00070]
      - [56, -0.02125, 0.00088]
      - [57, -0.01836, 0.00071]
      - [58, -0.01393, 0.00074]
      - [59, -0.00784, 0.00075]
      - [60, -0.00734, 0.00078]
      - [61, -0.00256, 0.00072]
      - [62, 0.00394, 0.00077]
      - [63, 0.00562, 0.00079]
reproduce:
  command: 'See run_all.sh in the attached code bundle; it lists every step in order (schema audit, position audit, measure with controls, figures/summary, this entry generator) and rebuilds the tables, figures and entry from the read-only pm/ucd Level-4 detection tables on disk. No bucket downloads were needed.'
  data_inputs: 'Read-only detection tables work/pm/cosmos (roman_det.parquet), work/ucd/edfs1062 (det.parquet) and work/ucd/p1084_p00 (det.parquet), each with exposures.csv; Skydex index in this repository for the novelty check'
  files:
    - path: findings/code/roman-commissioning-star-flat-residual-measurement/run_all.sh
      label: Reproduce chain in order
    - path: findings/code/roman-commissioning-star-flat-residual-measurement/RULES.md
      label: Frozen dated rules (2026-12-13, before any residual statistic)
    - path: findings/code/roman-commissioning-star-flat-residual-measurement/RULES_AMENDMENT_1_2026-12-13.md
      label: Dated amendment (iteration cap convergence, differential planted evaluation)
    - path: findings/code/roman-commissioning-star-flat-residual-measurement/00_audit.py
      label: Schema audit on the frozen on-disk samples
    - path: findings/code/roman-commissioning-star-flat-residual-measurement/00b_position_audit.py
      label: Step-zero position-spread audit justifying the catalogue-level path
    - path: findings/code/roman-commissioning-star-flat-residual-measurement/01_measure.py
      label: Block solves, position shuffle, split-half, planted and 4x4 controls
    - path: findings/code/roman-commissioning-star-flat-residual-measurement/02_figs_summary.py
      label: Figures, ensemble/flag summaries and tables bundle generator
    - path: findings/code/roman-commissioning-star-flat-residual-measurement/03_make_entry.py
      label: This entry generator
    - path: findings/code/roman-commissioning-star-flat-residual-measurement/tables.txt
      label: Bundled result tables (ensemble, pooled maps, controls, planted)
---

## Evidence

This is a measurement entry. No source is claimed. Novelty was checked first (2026-12-13): no prior muse_starflat folders existed and a search of the Skydex findings and muse RULES files for star-flat, flat-field residual and spatial sensitivity found no measurement. The neighbouring measurements are boundaries, not duplicates: (i) muse_zpdrift (PR1046) fitted per-exposure detector-median offsets against time and explicitly left within-detector spatial terms untested; this task absorbs those per-exposure-detector medians in Z and measures the position dependence S inside each detector; (ii) muse_photrepeat (PR1017) measured repeat scatter versus reported errors with no position binning; (iii) muse_skyslope (PR1054) measured additive sky-background planes in L2 pixels, not multiplicative point-source sensitivity; (iv) muse_zpconsist (PR864) measured per-detector median offsets across epochs and likewise left within-detector spatial terms untested. Rules were frozen in the dated RULES.md in the attached code bundle on 2026-12-13 before any magnitude offset, bin median or gradient was computed, after a schema/count/position audit only. Step zero chose the catalogue level over pixel stamps on audited evidence: all three on-disk tables carry lab, det, x_psf and y_psf for every detection, and repeat groups move by about 1930 x 2150 px (1049), about 540 x 540 px (1062 dithers) and about 1900 x 1940 px (most 1084 blocks) between exposures, so the same stars sample many detector bins directly in catalogue fluxes. Inputs are the on-disk Level-4 detection tables: 1049 pm roman_det (2,292,643 rows, 48 exposures, epochs 0-2, F062/F158), 1062 ucd det (11,500,191 rows, 96 exposures, epochs 0-1, six filters) and 1084 ucd det (31,020,714 rows, 250 exposures, epochs 0-10, F087-F184). Kept detections after the frozen cuts (S/N >= 20, point-like, psf_flags 0, edge >= 20 px, no image_flags cut, group size >= 3 and group-median magnitude 17 to 22) total 740004 over 44 (epoch, filter) blocks.

## Measured

Estimator (frozen): per (program, epoch, filter) block, magnitude = star mean M + exposure-detector zeropoint Z + sensitivity S(detector, bin), solved by alternating group-mean updates with one frozen 5-sigma clipped refit. The detector weighted mean of S is subtracted into Z at every iteration (detector medians absorbed), Z is free per exposure-detector (per-exposure common modes, including PR1046 drift and PR864 detector medians, absorbed), and S is identified only by crossing stars that visit at least two distinct detector bins. Primary binning is 8x8 (511 px); 4x4 is the sensitivity solve. A pooled (program, filter, detector) map is measurable only if all 64 bins have at least 10 crossing-star detections pooled over epochs and the median bin has at least 30. The frozen flag requires measurable, RMS above 0.005 mag, RMS above twice the position-shuffle median RMS for the same map, and split-half correlation at least 0.5 for its (program, filter).

Result: 43 of 85 measurable pooled maps are flagged (P1084 f129 WFI01 RMS 0.0086 mag; P1084 f129 WFI02 RMS 0.0083 mag; P1084 f129 WFI03 RMS 0.0052 mag; and 40 more (full flagged list in tables.txt)). Measurable pooled RMS: 1049 median 0.0090 mag (max 0.0090, 1 of 36 maps measurable), 1062 no measurable maps (0 of 108; all-map median RMS is tabulated but is not a measurement at the frozen counts), 1084 median 0.0074 mag (max 0.0132, 84 of 90). Gradient plane peak-to-peak medians (measurable maps): 1049 0.0307 mag, 1062 none (no measurable maps), 1084 0.0250 mag; post-gradient small-scale RMS medians: 1049 0.0043 mag, 1062 none, 1084 0.0026 mag. Largest measurable maps: P1084 f087 WFI12 RMS 0.0132 mag, gradient peak-to-peak 0.0401 mag; P1084 f184 WFI01 RMS 0.0131 mag, gradient peak-to-peak 0.0524 mag; P1084 f158 WFI01 RMS 0.0115 mag, gradient peak-to-peak 0.0451 mag. Split-half (lab parity) median map correlations by program: 1049 0.43, 1062 0.06, 1084 0.80. Epoch-repeatability median correlations (only program/filter combinations with at least two blocks passing the frozen per-block count; see tables): 1049 0.62, 1062 0.24, 1084 0.64. Leave-one-detector-out ensemble RMS ranges: 1049 not applicable (fewer than two measurable detectors), 1062 not applicable (fewer than two measurable detectors), 1084 0.0076 to 0.0079 mag (full ensemble 0.0078 mag). No single detector drives an ensemble where the leave-one-out range exists. The 4x4 sensitivity solve gives median RMS 0.0082 (1049), 0.0058 (1062) and 0.0052 mag (1084), with median gradient peak-to-peak 0.0238, 0.0149 and 0.0157 mag. Planted recovery: a known pattern (gradient peak-to-peak 0.0200 mag plus alternating-column RMS 0.0075 mag) added to the frozen-choice block (1084 epoch 9 F158) was recovered with median plane peak-to-peak 0.0249 mag, median post-plane RMS 0.0073 mag and map correlation 0.993 versus the added pattern; for the zero plant in 1062 epoch 0 F062 the differential RMS is 0.0000 mag by construction (identical input mags), while the absolute block RMS there is 0.0417 mag at only a few detections per bin, which is why that block is unmeasurable at the frozen counts; the operative zero-level null is the position shuffle above, not the zero plant. The pipeline therefore recovers a planted residual of this size differentially. Solver note: every block reached the amended 300-iteration cap without meeting the 1e-6 mag tolerance (test-block max|S change| was still about 2e-05 mag at iteration 300, and the 60-to-300 iteration RMS drift on that block was 0.0019 mag); all maps, shuffles and halves use the identical capped solver, so comparisons are like-for-like, but an iteration-level uncertainty of order 0.002 mag RMS should be attached to individual map amplitudes. Pattern note: in 1084 the fitted gradient is coherent across detectors and filters, with median by (y-gradient per half-width) between +0.0079 and +0.0106 mag in every filter and median bx near zero (per-map bx/by in tables.txt), i.e. a focal-plane-scale +y gradient common to all detectors rather than independent per-detector tilts; 1049 maps show the same sense at lower counts, while 1062 shows no reproducible pattern (split-half correlations -0.02 to +0.08).

## Inferred

What is established is the measured set of numbers above and nothing stronger: pooled per-detector/filter maps either show residual structure passing all three frozen controls (flagged maps) or bound the within-detector sensitivity residual at the quoted RMS and gradient levels for the measurable maps. Detector-median sensitivity, per-exposure zeropoints and any sensitivity component common to all bins of a detector are absorbed by construction and are not measured here (they are the PR864/PR1046 quantities). A sky-common gradient cannot be separated from per-detector gradients with this estimator and is not claimed. No recalibration is proposed beyond quoting these residuals: applying S as a correction would require the coordinator/pipeline decision, a wavelength and time stability demonstration beyond these commissioning blocks, and pixel-level confirmation, none of which is in the frozen rules.

## Confidence

Confidence follows the controls per program rather than a single global statement: it is high where maps are measurable, shuffle RMS is well below real RMS for any flagged map, split-half and epoch correlations are high, and the planted pattern is recovered; it is correspondingly lower where maps are unmeasurable at the frozen crossing counts or correlations are low, and those maps are tabulated as unmeasurable rather than as limits. The 1062 8x8 maps rest on dither steps of about 540 px (mostly adjacent-bin contrast), so their gradient fits carry the large-scale information and the 4x4 solve is the relevant comparison there.

## Left out

- Detector-median and exposure-common sensitivity terms: absorbed into Z/M by design (see Inferred); not zeros measured here.
- Physical cause of S: not separated. A position-dependent catalogue-flux residual can arise from residual pixel sensitivity (flat), from PSF-model variation across the detector field, or both; this measurement quantifies the combined catalogue-level effect that a star-flat correction would need to absorb, and a pixel-level follow-up would be needed to attribute it.
- Pixel-level (intra-bin, sub-511 px) sensitivity: the catalogue x/y positions and PSF-weighted fluxes average over the PSF footprint; structure below the bin scale appears only as scatter, bounded by the block residual sigma in tables.txt. Pixel stamps were audited at step zero and rejected as the primary path (see Evidence).
- 1084 epoch 8 F158: no position movement between exposures, so its block maps are unidentifiable (zero crossing stars) and carry zero weight; counted in the block table, not hidden.
- Faint (group-median magnitude > 22) and bright (< 17, saturation regime of PR1017) stars: excluded by the frozen magnitude window; their residuals are not bounded here.
- Time variability of S between epochs is summarised by the epoch-correlation control, not modelled; a drifting flat would lower that correlation and is reported as such.
- Latent (persistence) test: NOT CHECKED, because no source is claimed and no statistic rests on a single star or date; all maps are aggregates over crossing-star detections with a frozen 5-sigma clip. Pixel checks: none; nothing rests on a detected source.
- Skydex, SIMBAD and VSX checks: not applicable to a measurement with no candidates and no coordinates; the Skydex index was searched for novelty only, as stated in Evidence.

## Open questions

- Do flagged maps, if any, repeat at pixel level in L2 stamps (intra-bin structure, bad-pixel patches), or is the catalogue-level signal the whole effect? That needs a separate dated pixel follow-up.
- Is S stable across the full release (later epochs, other programs) at the pooled amplitudes measured here, or is it a commissioning-epoch property?
- Can the 1062 gradient be tightened with a continuous-position (unbinned) plane solve, given its dither steps barely cross 8x8 bins?

## Reproduce

The attached code bundle contains the frozen dated rules, the schema and position audits, the measurement script (block solves, position-shuffled null, split-half stars, epoch repeatability, leave-one-detector-out, planted recovery and the 4x4 sensitivity solve), the figure and summary script, and this entry generator. run_all.sh lists the commands in order. Every number in the entry is in the attached tables bundle (ensemble summary, pooled 8x8 and 4x4 map summaries, block summary, split-half and epoch correlations, leave-one-detector-out table, shuffle table and planted recovery). Full per-bin block maps (tens of thousands of rows) are rebuilt by 01_measure.py and are not bundled, to stay under the staging size limits.
