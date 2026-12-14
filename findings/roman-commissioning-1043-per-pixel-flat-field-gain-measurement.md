---
id: roman-commissioning-1043-per-pixel-flat-field-gain-measurement
name: "Roman commissioning: per-pixel flat-field gain measurement in program 1043"
short_description: "Native-pixel epoch-pair flat covariance per detector/filter in 1043 vs roll-shuffle and epoch-difference floors"
claim: "Per-pixel (native 4088x4088) residual flat-field gain deviations are measured in the Roman commissioning program 1043 from source-masked L2 cal pixels, in a sample frozen on 2026-12-14 before measurement: the 24 exposures, 432 detector-exposures, block grids and planes of the frozen 1043 sky-flat sample are reused read-only (F062 and F158, 4 exposures per filter in each of epochs E1 2026-09-20/10-08, E2 2026-10-14/11-06 and E3 2026-11-11/12-06, all 18 detectors), and each detector-exposure scalar level and plane is removed before stacking in the detector frame. Sources are masked by the frozen catalogue bounding-box union (bright variant adds magnitude discs for mag<19 at the undoubled radii used for the stored bright grids, Amendment B1), plus a two-pass 5-sigma clip on the fractional residual. The headline per (filter,detector) is the 128-px high-pass per-pixel map (block-scale structure removed by construction, which is the dedup boundary against the published large-scale sky-flat pattern in this field): its reproducible amplitude is the minimum epoch-pair covariance across E1/E2/E3, tested against 15 circular-roll shuffle covariances per group, the epoch-difference noise floor, a stratified random split-half, the bright-dilation variant, cross-detector and cross-filter correlations, a median-stack pixel verification, and a seeded planted per-pixel pattern recovery at RMS 5e-3. Within-epoch repeats are same-pointing and cross-date returns are at most about 1 px, so reproducibility rests on the cross-epoch pairs (different dates and, in E3, the overlap pointing), not on large roll changes; roll values are not in the sibling index and no roll-based claim is made. L2 cal products are already pipeline flat-corrected, so this measures RESIDUAL per-pixel gain deviations remaining in the public products as traced by masked sky background, not the absolute quantum-efficiency flat; additive hot-pixel and multiplicative gain structure are not separated by this estimator. RESULT: 0 of 35 measurable groups pass all frozen gates (none); 0 of 0 finalists pass the pre-stated median-stack pixel verification, leaving 0 verified groups (none). The median measurable reproducible amplitude is 29.660 x1e-3 against a median per-group sensitivity floor of 3.502 x1e-3. Passing groups are reported as CANDIDATE reproducible per-pixel residual gain patterns (candidate residual flat systematics); no astrophysical source claim and no cause beyond the named controls is made. Scoped against the 128-px-block sky-flat pattern in this same field (muse_1043skyflat), the per-amplifier segment-step census in this field (muse_1043gain), the deep-field block sky-flat (PR1428), catalogue-level star-flat residuals in deep fields (PR1076), and the per-pixel flat siblings in other fields (Kepler tile 1087, bulge 1054, LMC 1018+1006), none of which measures native per-pixel gains in 1043."
claim_type: measurement
status: candidate
kind: per-pixel-flat-gain-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-1043-per-pixel-flat-field-gain-measurement/fig_census.png
    label: "Reproducible per-pixel amplitude vs sensitivity floor and combined RMS vs epoch-difference noise, per group"
  - src: findings/assets/roman-commissioning-1043-per-pixel-flat-field-gain-measurement/fig_exemplar.png
    label: "Central crops of epoch and combined mean fractional maps for exemplar groups"
  - src: findings/assets/roman-commissioning-1043-per-pixel-flat-field-gain-measurement/fig_controls.png
    label: "Min epoch-pair correlation vs roll-shuffle p95, and bright-dilation amplitude ratio"
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-commissioning-1043-per-pixel-flat-field-gain-measurement/fig_census.png
  figure_caption: "(A) Minimum epoch-pair reproducible per-pixel amplitude vs the per-group sensitivity floor (roll-shuffle median and independence floor) in program 1043; stars mark groups passing all frozen gates. (B) Combined high-pass RMS vs the epoch-difference noise floor."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI 1043 F062 per-pixel flat-field gain measurement
- Roman WFI 1043 F158 per-pixel flat-field gain measurement
summary_rows:
- label: Sample measured
  value: "36 (filter,detector) groups; 35 measurable, 1 unmeasurable"
  dim: "24 exposures (12 per filter: 4 per epoch across E1/E2/E3, the frozen muse_1043skyflat sample reused read-only), 18 detectors; 432 detector-exposure frames measured OK in this pass"
- label: Groups passing ALL frozen gates
  value: "0 of 35 measurable groups"
  dim: "candidate reproducible detector-fixed per-pixel gain patterns: none; gate singles over measurable groups: gate1 35/35 gate2 0/35 gate3 35/35 gate4 35/35 gate5 34/35"
- label: Median-stack pixel verification
  value: "0 of 0 finalists PASS"
  dim: "per-pixel median stack on fresh range reads vs frozen high-pass mean map (stride-4), corr >= 0.5 frozen; n/a"
- label: Verified headline groups
  value: "0 of 35 measurable groups"
  dim: "gate passers also passing pixel verification (and the planted test passing): none"
- label: Median reproducible amplitude
  value: "A_repro_min 29.660 x1e-3"
  dim: "median per-group sensitivity floor 3.502 x1e-3; median r_epoch_min 0.0241"
- label: Noise scale
  value: "median A_pix 113.49 x1e-3, median epoch-difference noise 108.72 x1e-3"
  dim: "fractional per-pixel scatter in the stacked maps; reproducible variance is isolated by the epoch-pair covariance, not by the raw RMS"
- label: Near-passes excluded by the frozen bright gate
  value: "0 groups pass gates 1-4 but fail gate 5"
  dim: "frozen gate 5: bright-dilation amplitude >= 0.5 primary and bright min-pair covariance > 10x its independence floor"
- label: Filter ensemble criterion
  value: "NOT met in any filter"
  dim: "frozen rule: >= 5 of 18 detectors REPRODUCIBLE-PER-PIXEL-FLAT in one filter"
- label: Planted recovery
  value: "corr 0.985, amplitude ratio 1.014 [PASS]"
  dim: "seeded per-pixel pattern RMS 5e-3 added to all frames of one group; identical stacking rerun"
- label: Coverage
  value: "median usable fraction primary 0.870, bright variant 0.300"
  dim: "per detector-exposure after catalogue masking and the frozen f-clip"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1043; data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1043
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Per-filter median measurable per-pixel reproducible amplitude (fractional x1e-3) with MAD, program 1043"
  plot:
    mode: points
    x_label: "filter central wavelength (micron, nominal)"
    y_label: "median A_repro_min (fractional x1e-3)"
    series:
    - label: "program 1043 median A_repro_min per filter"
      color: "#2471a3"
      points:
      - [0.62, 30.462, 2.191]
      - [1.58, 28.380, 1.633]
reproduce:
  command: "sh code/muse_1043flatpix/run_all.sh"
  files:
    - path: findings/code/roman-commissioning-1043-per-pixel-flat-field-gain-measurement/RULES.md
      label: Frozen rules (dated 2026-12-14, before any per-pixel statistic) including sample reuse, masking, high-pass, gates and planted test
    - path: findings/code/roman-commissioning-1043-per-pixel-flat-field-gain-measurement/run_all.sh
      label: Commands in order (gated)
    - path: findings/code/roman-commissioning-1043-per-pixel-flat-field-gain-measurement/run_gated.sh
      label: Load-gated single-worker launcher (starts only below load 40, never at 48 or above, nice19 ionice3, thread vars 1)
    - path: findings/code/roman-commissioning-1043-per-pixel-flat-field-gain-measurement/l3io.py
      label: HTTP range-read helper for public-bucket ASDF arrays (copied read-only from muse_1043skyflat)
    - path: findings/code/roman-commissioning-1043-per-pixel-flat-field-gain-measurement/pixlib.py
      label: Shared per-frame library (planes refitted from reused grids, catalogue masks, fractional residuals, clipping, high-pass)
    - path: findings/code/roman-commissioning-1043-per-pixel-flat-field-gain-measurement/00_pilot.py
      label: Mechanics pilot (mask equivalence and plane refit proof, coverage and timing only)
    - path: findings/code/roman-commissioning-1043-per-pixel-flat-field-gain-measurement/01_measure.py
      label: Per-group epoch stacks, epoch-pair covariances, roll-shuffle nulls, random split-half, bright and rotation controls
    - path: findings/code/roman-commissioning-1043-per-pixel-flat-field-gain-measurement/02_analyze.py
      label: Frozen gates, cross-detector and cross-filter correlations, ensemble counts
    - path: findings/code/roman-commissioning-1043-per-pixel-flat-field-gain-measurement/03_planted.py
      label: Seeded per-pixel planted recovery through the identical stacking path, plus null plant
    - path: findings/code/roman-commissioning-1043-per-pixel-flat-field-gain-measurement/04_pixelcheck.py
      label: Median-stack pixel verification of gate passers on fresh range reads
    - path: findings/code/roman-commissioning-1043-per-pixel-flat-field-gain-measurement/05_figs.py
      label: Figures (amplitude vs floors, exemplar crops, controls)
    - path: findings/code/roman-commissioning-1043-per-pixel-flat-field-gain-measurement/06_make_entry.py
      label: Draft entry generator from the frozen pipeline tables
    - path: findings/code/roman-commissioning-1043-per-pixel-flat-field-gain-measurement/tables.txt
      label: Bundled result tables (verdicts, controls, planted and pilot reports, coverage)
    - path: findings/assets/roman-commissioning-1043-per-pixel-flat-field-gain-measurement/fig_census.png
      label: Reproducible amplitude vs sensitivity floor and combined RMS vs noise floor
    - path: findings/assets/roman-commissioning-1043-per-pixel-flat-field-gain-measurement/fig_exemplar.png
      label: Central epoch/combined mean-map crops for exemplar groups
    - path: findings/assets/roman-commissioning-1043-per-pixel-flat-field-gain-measurement/fig_controls.png
      label: Epoch-pair correlations vs roll null and bright-dilation ratios
---

# Roman commissioning: per-pixel flat-field gain measurement in program 1043

A measurement of the native-pixel residual flat in the public L2 cal
products, per (filter,detector), across three epochs. No source is
claimed; the headline is the per-group verdict table with its
epoch splits stated next to every pooled number.

## What was measured

The sample, block grids and per-frame planes are reused read-only from
the frozen 1043 sky-flat search in this same field (24 exposures:
F062/F158 x epochs E1/E2/E3 x earliest/latest dates x 2 exposures,
432 detector-exposures). For every detector-exposure the scalar level
and plane are removed at pixel level, sources are masked (catalogue
bounding boxes expanded by 2 px; a bright variant adds magnitude
discs for mag<19 at the undoubled radii used for the stored bright
grids, Amendment B1), and a two-pass 5-sigma clip is applied to
the fractional residual. Exposures of a group are stacked in the
detector frame per epoch. The primary observable is the 128-px
high-pass map: each epoch/combined mean map minus its own 128-px block
medians, so block-scale structure (the published large-scale observable
in this field) is removed by construction and only pixel-to-pixel
structure remains. The reproducible amplitude is the minimum
epoch-pair covariance of the clipped high-pass maps; 15 circular rolls
of one epoch map per group give the covariance null, and the
epoch-difference RMS gives the noise floor. L2 cal data are already
pipeline flat-corrected, so this is the residual gain deviation that
remains in the public products, traced by masked sky background, not
the absolute quantum-efficiency flat.

## Measured

UNKNOWN-OBJECTS: none -- no astrophysical source or object is claimed;
the headline is the verdict table below, an instrument-product
measurement. Verdict counts over the 36 frozen (filter,detector)
groups: 35 measurable, of which 0 REPRODUCIBLE-PER-PIXEL-FLAT
and 35 MEASURABLE-NO-PATTERN; 1
UNMEASURABLE. Gate singles over measurable groups: gate1 35/35 gate2 0/35 gate3 35/35 gate4 35/35 gate5 34/35. The
binding gate is gate 2: the combined high-pass RMS does not exceed
twice the epoch-difference noise in any measurable group, although
the epoch-pair covariance itself exceeds its roll-shuffle and
independence floors in 35/35 measurable groups (median reproducible
amplitude 29.660 x1e-3 vs median sensitivity floor
3.502 x1e-3). That is, a shared per-pixel variance at the
quoted amplitude is present in the covariance sense, but below the
frozen amplitude gate, and its detector-fixed versus sky-fixed origin
is not separated where pointings coincide; it is therefore reported
as a measured amplitude with its floors, not as a reproducible flat
pattern. Groups
passing all frozen gates (amplitudes in x1e-3; gates: min epoch-pair
covariance > 10x max(roll median, independence floor); combined RMS
> 2x epoch-difference noise; min epoch-pair r above roll p95 and
above 5/sqrt(N); random split-half covariance > 10x its floor;
bright amplitude >= 0.5 primary with bright covariance > 10x floor):

| filt | det | A_repro_min | floor | A_pix | r_min | A_repro_b | r_xdet | r_xfilt | flags |
|---|---|---|---|---|---|---|---|---|---|
| none | | | | | | | | | |

Median-stack pixel verification (fresh range reads, pre-stated
threshold corr >= 0.5 on stride-4 maps): 0 of 0
finalists PASS (none). Only groups passing
the frozen gates, this verification, and with the planted test passing
(0) are carried as verified headline patterns. Planted recovery:
seeded per-pixel pattern RMS 5e-3 into all frames of one group,
corr 0.985,
amplitude ratio 1.014
(status PASS; frozen
corr >= 0.9 and ratio in [0.5, 2.0]). Median measurable reproducible
amplitude 29.660 x1e-3 vs median sensitivity floor 3.502
x1e-3; median min epoch-pair r 0.0241; median combined high-pass
RMS 113.49 x1e-3 vs median epoch-difference noise 108.72
x1e-3. Within-epoch repeats are same-pointing, a stated limit:
reproducibility rests on the cross-epoch pairs. Coverage: median
usable fraction 0.870 primary, 0.300 bright. Full
per-group quantities, including all three epoch-pair covariances and
correlations, are in tables.txt.

## Controls

Epoch pairs E1/E2, E1/E3, E2/E3 (each stated per group in tables.txt);
stratified random split-half (2 exposures per epoch per half);
15 circular-roll shuffles per group (the operative covariance null);
bright-dilation variant with mag<19 discs (Amendment B1); cross-detector and
cross-filter correlations; 180-degree rotation; hot-pixel tail census
(fractions beyond 5 and 10 robust sigma, in tables.txt); planted
per-pixel recovery through the identical stacking path plus a null
plant; median-stack pixel verification of finalists on fresh range
reads.

## Confidence

Statements are limited to the frozen sample (24 exposures, 2 filters,
18 detectors, three epochs) and to ordinary pixels surviving the clip:
persistently extreme defective pixels are excluded by the clip and are
a separate static-defect observable. The sensitivity per group is its
quoted floor (median 3.502 x1e-3); shared variance below
about 3.2x that floor in RMS cannot pass the frozen gates and is
reported as a limit at that floor. Sky-fixed leakage (unmasked faint
wings repeating at the same detector pixel when pointings coincide) is
bounded by the bright variant and by the cross-epoch design (E3 uses
the overlap pointing), and is a stated limit where pointings coincide.

## Not checked

Live validator: coordinator only (the agent ran the offline validator).
Known-object and archive checks: not applicable (no objects claimed).
Latent/persistence paired-exposure test: NOT RUN (the quantity is a
12-exposure three-epoch aggregate, not a single-exposure feature; the
clip and dilation variant bound sparse latents, and the sibling 1043
persistence entry brackets latents on this program). Roll angles are
not in the sibling index (recorded NaN there), so no roll-based
separation is claimed. Satellite trails are not explicitly masked
(stated limitation). Other 1043 tile filters beyond F062/F158 are out
of scope (stated limit).

## Scope against neighbouring measurements

The 128-px-block sky-flat pattern in this same field averages native
pixels away by construction and is removed here by the high-pass; the
per-amplifier segment census measures channel-boundary steps from
those blocks; the deep-field sky-flat (PR1428) is the block-scale
observable in disjoint programs; star-flat (PR1076) is catalogue-level
coarse-bin sensitivity in deep fields; the per-pixel flat siblings in
Kepler tile 1087, bulge 1054 and LMC 1018+1006 measure other fields.
None measures the native per-pixel gain distribution in 1043.
