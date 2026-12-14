---
id: roman-commissioning-bulge-1054-per-pixel-flat-residuals
name: "Roman commissioning: per-pixel flat-field gain residuals in the bulge field program 1054"
short_description: "Native-pixel split-half flat covariance per detector/filter in crowded bulge 1054 vs shift/shuffle nulls"
claim: "Per-pixel (native 4088x4088) residual flat-field gain deviations are measured in the Roman commissioning Galactic bulge program 1054, a crowded field, from source-masked L2 cal pixels, in a sample frozen on 2026-12-14 before measurement: the 32 exposures, 576 detector-exposures, grids and planes of the frozen bulge sky-flat sample are reused read-only (4 exposures per filter across dates and subfields, 8 filters, all 18 detectors), and each detector-exposure scalar level and plane is removed before stacking in the detector frame. Source masking is mandatory in this crowded field and is frozen: primary mask is the union of all L4 catalogue bounding boxes expanded by 2 px (magnitude discs saturate coverage here), with a bright variant dilating mag<19 boxes by 8 px per side, plus a frozen two-pass 5-sigma clip on the fractional residual. The headline amplitude per (filter,detector) is the split-half covariance between the first-two and last-two exposure half-stacks, which isolates detector-fixed per-pixel variance from per-exposure noise and from the different-subfield sky content; it is tested against circular-shift and permutation nulls, the bright-dilation variant, cross-detector and cross-filter correlations, a median-stack pixel verification, and a seeded planted per-pixel pattern recovery. Roll angles span only about 1.9 deg in this program, so detector-vs-sky separation rests on the pointing/subfield changes between exposures, not on large roll changes; unmasked faint-star wings are a stated crowded-field limit bounded by the dilation variant. L2 cal products are already pipeline flat-corrected, so this measures RESIDUAL per-pixel gain deviations remaining in the public cal products as traced by masked sky background, not the absolute quantum-efficiency flat. Only 34 of 144 groups are measurable under the frozen common-valid rule (at least 500000 pixels common-valid over all four exposures in both the primary and bright variants; the bright-variant intersection is the binding limit, above all in the redder filters, and per-filter measurable counts are in the summary table). RESULT: 0 of 34 measurable groups pass all frozen gates (none); 0 of 0 finalists pass the pre-stated median-stack pixel verification, leaving 0 verified groups (none). The median measurable split-half amplitude is 10.744 x1e-3 against a median max-null floor of 9.849 x1e-3. Passing groups are reported as CANDIDATE reproducible per-pixel residual gain patterns (candidate residual flat systematics); no astrophysical source claim and no cause beyond the named controls is made. Scoped against the 128-px-block sky-flat pattern in this same field (muse_bulgeskyflat), the per-amplifier segment-step census (muse_bulgegain), the deep-field block sky-flat (PR1428), catalogue-level star-flat residuals in deep fields (PR1076), and the bulge static-defect census (muse_bulgehotpixels), none of which measures native per-pixel gains in 1054."
claim_type: measurement
status: candidate
kind: per-pixel-flat-residual-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-bulge-1054-per-pixel-flat-residuals/fig_map.png
    label: "Full-mean per-pixel fractional map (stride-4 subsampled) for one measurable group (named in the panel) and pixel value distribution"
  - src: findings/assets/roman-commissioning-bulge-1054-per-pixel-flat-residuals/fig_cov.png
    label: "Split-half covRMS vs max shift/shuffle null, and r_split distribution"
  - src: findings/assets/roman-commissioning-bulge-1054-per-pixel-flat-residuals/fig_bright.png
    label: "Primary vs bright-dilation covRMS per group"
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-commissioning-bulge-1054-per-pixel-flat-residuals/fig_cov.png
  figure_caption: "(A) Real split-half per-pixel covRMS vs the max circular-shift/shuffle null per measurable group in program 1054; stars mark groups passing all frozen gates. (B) Split-half correlation distribution with the frozen gate line."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI 1054 F062 per-pixel flat residual measurement
- Roman WFI 1054 F087 per-pixel flat residual measurement
- Roman WFI 1054 F106 per-pixel flat residual measurement
- Roman WFI 1054 F129 per-pixel flat residual measurement
- Roman WFI 1054 F146 per-pixel flat residual measurement
- Roman WFI 1054 F158 per-pixel flat residual measurement
- Roman WFI 1054 F184 per-pixel flat residual measurement
- Roman WFI 1054 F213 per-pixel flat residual measurement
summary_rows:
- label: Sample measured
  value: "144 (filter,detector) groups; 34 measurable, 110 unmeasurable"
  dim: "32 exposures (4 per filter, the frozen muse_bulgeskyflat sample reused read-only), 18 detectors; 576 detector-exposure frames measured OK in this pass"
- label: Measurable by filter (frozen common-valid rule)
  value: "F062 15/18, F087 16/18, F106 3/18, F129 0/18, F146 0/18, F158 0/18, F184 0/18, F213 0/18"
  dim: "frozen rule needs >=500000 common-valid pixels in BOTH variants over all 4 exposures; the primary variant alone reaches that in 143 of 144 groups, the bright variant only in the measurable subset (stated sensitivity limit, redder filters most affected)"
- label: Groups passing ALL frozen gates
  value: "0 of 34 measurable groups"
  dim: "candidate reproducible detector-fixed per-pixel gain patterns: none"
- label: Median-stack pixel verification
  value: "0 of 0 finalists PASS"
  dim: "per-pixel median stack on fresh range reads vs frozen mean map, corr >= 0.5 frozen; n/a"
- label: Verified headline groups
  value: "0 of 34 measurable groups"
  dim: "gate passers also passing pixel verification (and the planted test passing): none"
- label: Median split-half amplitude
  value: "covRMS 10.744 x1e-3"
  dim: "max shift/shuffle null median 9.849 x1e-3; median r_split 0.0057"
- label: Noise scale
  value: "median full-mean RMS 138.17 x1e-3, median half-difference RMS 276.16 x1e-3"
  dim: "fractional per-pixel scatter in the stacked maps; the shared (flat) variance is isolated by the split-half covariance, not by the raw RMS"
- label: Near-passes excluded by the frozen bright gate
  value: "1 groups pass gates 1+2 but fail gate 3"
  dim: "frozen gate 3: bright-dilation covRMS >= 0.5 primary and full-map correlation >= 0.5"
- label: Filter ensemble criterion
  value: "NOT met in any filter"
  dim: "frozen rule: >= 5 of 18 detectors PIXEL-FLAT-PATTERN in one filter"
- label: Planted recovery
  value: "corr 1.000, amplitude ratio 1.000 [PASS]"
  dim: "seeded per-pixel N(0,0.02) pattern added to all 4 frames of one group; identical stacking rerun"
- label: Crowded-field coverage
  value: "median usable fraction primary 0.653, bright variant 0.318"
  dim: "per detector-exposure after bbox catalogue masking and the frozen f-clip; source masking is mandatory in this crowded field (stated limit)"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1054 (Galactic bulge time-domain survey); data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1054
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Per-filter median measurable per-pixel split-half covRMS (fractional x1e-3) with MAD, program 1054"
  plot:
    mode: points
    x_label: "filter central wavelength (micron, nominal)"
    y_label: "median covRMS (fractional x1e-3)"
    series:
    - label: "program 1054 median covRMS per filter"
      color: "#2471a3"
      points:
      - [0.62, 10.760, 3.194]
      - [0.87, 13.277, 8.944]
      - [1.06, 0.878, 1.301]
reproduce:
  command: "sh code/muse_bulgeflatpix/run_all.sh"
  files:
    - path: findings/code/roman-commissioning-bulge-1054-per-pixel-flat-residuals/RULES.md
      label: Frozen rules (dated 2026-12-14, before any per-pixel statistic) including crowded masking, stacking, gates and planted test
    - path: findings/code/roman-commissioning-bulge-1054-per-pixel-flat-residuals/run_all.sh
      label: Commands in order (gated)
    - path: findings/code/roman-commissioning-bulge-1054-per-pixel-flat-residuals/run_gated.sh
      label: Load-gated single-worker launcher (starts only below load 40, never at 48 or above, nice19 ionice3, thread vars 1)
    - path: findings/code/roman-commissioning-bulge-1054-per-pixel-flat-residuals/l3io.py
      label: HTTP range-read helper for public-bucket ASDF arrays (copied read-only from muse_bulgeskyflat)
    - path: findings/code/roman-commissioning-bulge-1054-per-pixel-flat-residuals/flatpix_lib.py
      label: Shared per-frame library (planes refitted from reused grids, bbox masks, fractional residuals, clipping)
    - path: findings/code/roman-commissioning-bulge-1054-per-pixel-flat-residuals/00_pilot.py
      label: Mechanics pilot (mask-union equivalence and plane refit proof, coverage and timing only)
    - path: findings/code/roman-commissioning-bulge-1054-per-pixel-flat-residuals/01_measure.py
      label: Per-group half-stacks, split-half covariance, shift/shuffle nulls, bright and rotation controls
    - path: findings/code/roman-commissioning-bulge-1054-per-pixel-flat-residuals/01b_shiftcontrols.py
      label: Amendment M1 repaired circular-shift nulls (properly masked; reproduces the as-run covRMS) per group
    - path: findings/code/roman-commissioning-bulge-1054-per-pixel-flat-residuals/02_analyze.py
      label: Frozen gates, cross-detector and cross-filter correlations, ensemble counts
    - path: findings/code/roman-commissioning-bulge-1054-per-pixel-flat-residuals/03_planted.py
      label: Seeded per-pixel planted recovery through the identical stacking path, plus null plant
    - path: findings/code/roman-commissioning-bulge-1054-per-pixel-flat-residuals/04_pixelcheck.py
      label: Median-stack pixel verification of gate passers on fresh range reads
    - path: findings/code/roman-commissioning-bulge-1054-per-pixel-flat-residuals/05_figs.py
      label: Figures (amplitude vs null, bright variant, example group map and histogram)
    - path: findings/code/roman-commissioning-bulge-1054-per-pixel-flat-residuals/06_make_entry.py
      label: Draft entry generator from the frozen pipeline tables
    - path: findings/code/roman-commissioning-bulge-1054-per-pixel-flat-residuals/tables.txt
      label: Bundled result tables (verdicts, controls, planted and pilot reports, coverage)
    - path: findings/assets/roman-commissioning-bulge-1054-per-pixel-flat-residuals/fig_map.png
      label: Target-group full-mean per-pixel map crop and value histogram
    - path: findings/assets/roman-commissioning-bulge-1054-per-pixel-flat-residuals/fig_cov.png
      label: Amplitude vs null floor and split-half correlation distribution
    - path: findings/assets/roman-commissioning-bulge-1054-per-pixel-flat-residuals/fig_bright.png
      label: Primary vs bright-dilation amplitudes
---

# Roman commissioning: per-pixel flat-field gain residuals in bulge program 1054

A crowded-field measurement of the native-pixel residual flat in the
public L2 cal products. No source is claimed; the headline is the
per-(filter,detector) verdict table.

## What was measured

The sample, block grids and per-frame planes are reused read-only from
the frozen bulge sky-flat search in this same field (32 exposures, 4 per
filter, 576 detector-exposures; first quality-OK exposure of each
filter-date dropped, which also avoids the known trailed first
exposures). For every detector-exposure the scalar level and plane are
removed at pixel level, sources are masked (catalogue bounding boxes
expanded by 2 px; a bright variant dilates mag<19 boxes to 8 px), and a
two-pass 5-sigma clip is applied to the fractional residual. Exposures
of a group are stacked in the detector frame as two chronological
halves. The amplitude is the split-half covariance of the two half-mean
maps over pixels usable in all four exposures: per-exposure noise and
the different-subfield sky content are independent between halves, so
their product averages down, while a detector-fixed per-pixel gain
deviation is shared and survives. Circular shifts and permutations of
one half give the null floor per group. L2 cal data are already
pipeline flat-corrected, so this is the residual gain deviation that
remains in the public products, traced by masked sky background, not
the absolute quantum-efficiency flat.

## Measured

UNKNOWN-OBJECTS: none -- no astrophysical source or object is claimed;
the headline is the verdict table below, an instrument-product
measurement. Verdict counts over the 144 frozen (filter,detector)
groups: 34 measurable, of which 0 PIXEL-FLAT-PATTERN and
34 MEASURABLE-NO-PATTERN; 110
UNMEASURABLE. Groups passing all frozen gates (covRMS in x1e-3; gates:
covRMS >= 2x max shift/shuffle null and >= 1e-3; r_split >= 0.01;
bright-dilation covRMS >= 0.5 primary and primary-bright map
correlation >= 0.5):

| filt | det | common px | covRMS | max null | r_split | covRMS bright | r_brightcorr | r_xdet | r_xfilt | flags |
|---|---|---|---|---|---|---|---|---|---|---|
| none | | | | | | | | | | |

Median-stack pixel verification (fresh range reads, pre-stated
threshold corr >= 0.5): 0 of 0 finalists PASS
(none). Only groups passing the frozen
gates, this verification, and with the planted test passing (0)
are carried as verified headline patterns. Planted recovery: seeded
per-pixel pattern RMS 20 x1e-3 into all four frames of one group,
corr 1.000,
amplitude ratio 1.000
(status PASS; frozen
corr >= 0.9 and ratio in [0.5, 2.0]). Median measurable covRMS
10.744 x1e-3 vs median max-null 9.849 x1e-3; median
r_split 0.0057. Median full-mean pixel RMS 138.17 x1e-3 is
the noise-plus-sky scale the covariance removes. Roll span is about
1.9 deg, a stated limit: subfield changes, not roll, separate
detector-fixed from sky-fixed pixel structure. Crowded-field coverage
(mandatory source masking): median usable fraction 0.653
primary, 0.318 bright. Full per-group quantities are in
tables.txt.

## Controls

Split-half (chronological halves, independent exposures and subfields);
3 circular shifts + 2 seeded permutations of the late half per group
(the operative null, also the false-positive calibration in
tables.txt); bright-source bbox-dilation variant; cross-detector and
cross-filter full-map correlations; 180-degree rotation; row/column
profile RMS (descriptive, in tables.txt); planted per-pixel recovery
through the identical stacking path plus a null plant; median-stack
pixel verification of finalists on fresh range reads.

## Confidence

Statements are limited to the frozen sample (32 exposures, 8 filters,
18 detectors) and to ordinary pixels surviving the clip: persistently
extreme defective pixels are excluded by the clip and are the separate
static-defect census observable. Crowding is the main limit: bbox
masking leaves faint-star wings partially unmasked by design (disc
masking saturates coverage at 1054 densities); the bright-dilation
variant bounds the bright-source part, and wing leakage that moves
with the sky between subfields does not reproduce in the split-half
covariance. The 1e-3 materiality floor means shared variance below
0.1% RMS is reported as a limit at the stated per-group null floor.

## Not checked

Live validator: coordinator only (the agent ran the offline validator).
Known-object and archive checks: not applicable (no objects claimed).
Latent/persistence paired-exposure test: NOT RUN (the quantity is a
four-exposure two-half covariance, not a single-exposure feature; the
clip and dilation variant bound sparse latents). Satellite trails are
not explicitly masked (stated limitation).

## Scope against neighbouring measurements

The 128-px-block sky-flat pattern in this same field averages native
pixels away by construction; the per-amplifier segment census measures
channel-boundary steps from those blocks; the deep-field sky-flat
(PR1428) is the block-scale observable in disjoint programs; star-flat
(PR1076) is catalogue-level coarse-bin sensitivity in deep fields; the
bulge static-defect census counts extreme pixels this estimator clips
out. None measures the native per-pixel gain distribution in 1054.
