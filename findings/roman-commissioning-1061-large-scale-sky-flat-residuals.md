---
id: roman-commissioning-1061-large-scale-sky-flat-residuals
name: "Roman commissioning: large-scale sky-flat / background residual pattern reproducibility in program 1061 (9 pointings by 5 filters, single night)"
short_description: "Post-plane masked-sky residual pattern per detector/filter in 1061 vs pointing-split, shuffle and mask-dilation controls"
claim: "Large-scale (arcminute-to-detector) sky-flat / background residual structure is measured in Roman commissioning program 1061 from masked L2 cal pixels, in a sample frozen on 2026-12-14 before measurement: the single imaging night 2026-10-26/27 (5 filters F062, F106, F146, F158, F213; 9 pointings stepping 205 arcsec; second exposure of each pointing group; 45 exposures, 810 detector-exposures, all 18 detectors; GRISM excluded). Per detector-exposure the scalar level and plane (the PR921/PR1054 terms) are removed; the remaining 2D fractional residual pattern is averaged over the 9 pointings in the DETECTOR frame and tested for pointing-split reproducibility (first 5 vs last 4 pointings) against block-shuffle nulls, cross-detector and cross-filter correlations, a 180-degree rotation control, and a doubled bright-source-mask dilation variant. LIMITS OF THIS SINGLE-NIGHT DESIGN, stated in every verdict: the roll span is only 0.18 deg, so discrimination rests on the 205-arcsec pointing steps (sky content shifts by about 3.7 arcminute bins per step while the detector does not move), not on roll changes; no cross-epoch or cross-night reproducibility is tested, so a night-long detector-frame drift common to all pointings cannot be separated from a static flat residual here; and a sky-fixed pattern with correlation length much larger than the 205-arcsec step could partially masquerade as detector-fixed, bounded by the per-frame plane removal and the named controls. RESULT: 0 of 56 measurable (filter,detector) maps pass all frozen gates: none. The block-shuffle calibration gives 0 of 1120 realisations passing the amplitude+reproducibility gates. The frozen ensemble criterion (>=5 detectors in >=2 filters) is NOT met. The focal-plane (tile-scale) level-offset coherence across pointings exceeds the 1000-permutation p99 in 0 of 5 filters. The median measurable map amplitude is 3.71 x1e-3 against a shuffle floor of 2.59 x1e-3. The planted quadrupole is recovered (corr 0.997, amplitude ratio 0.99), so the estimator is not the limiting factor at the planted amplitude.  Any passing map is reported as a CANDIDATE reproducible detector-frame background residual pattern of at most the measured amplitude; no astrophysical diffuse-background claim is made, no source is claimed, and no cause is attributed beyond the named controls. Scoped against PR1428 (deep fields 1049/1062/1084 post-plane pattern reproducibility, published 2026-12-14), PR921 (scalar levels), the plane-slope entry (first-order term only) and PR1076 (multiplicative star-flat residuals); program 1061 was unmeasured for this observable in the index checked 2026-12-14, and the wave-27 sibling sky-flat agents cover 1054 (bulge), 1087 (Kepler), 1055 (M13) and 1020/1083 (ecliptic) only."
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
  - src: findings/assets/roman-commissioning-1061-large-scale-sky-flat-residuals/fig_rms_split.png
    label: "A: real vs shuffle amplitude. B: pointing-split r vs null. C: r distributions."
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-commissioning-1061-large-scale-sky-flat-residuals/fig_rms_split.png
  figure_caption: "(A) Real arcminute-scale amplitude A8 vs the block-shuffle floor per measurable (filter,detector) map in 1061; stars mark maps passing all frozen gates. (B) Pointing-split reproducibility r_split against the shuffled p95; the dashed line is the frozen r>=0.5 gate. (C) Split-half r distributions, real vs shuffled. Single night, roll span about 0.18 deg; see claim limits."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1061 sky-flat residual pattern measurement
summary_rows:
- label: Sample measured
  value: "90 (filt,det) groups; 56 measurable, 34 unmeasurable"
  dim: "45 exposures (5 filters x 9 pointings, second exposure per pointing group), 18 detectors; 810 detector-exposures newly range-read; single night 2026-10-26/27 UTC"
- label: Maps passing ALL frozen gates
  value: "0 of 56 measurable maps"
  dim: "candidate reproducible detector-frame residual patterns: none"
- label: Pixel-level verification
  value: "no finalists to verify"
  dim: "independent re-read of finalists' L2 frames, 256-px blocks, 3-pass 4-sigma-clipped means, own plane; frozen gate corr >= 0.5; "
- label: Shuffle false-positive calibration
  value: "0 of 1120 block-shuffle realisations pass gates 1+2"
  dim: "per-map 20 realisations, plane refitted per realisation (seed 20261214)"
- label: Median amplitude A8
  value: "3.71 x1e-3 (fractional, arcmin-scale post-plane RMS)"
  dim: "shuffle-floor median 2.59 x1e-3; A8 is the pointing-mean map RMS over cross-pointing-valid 55.9-arcsec bins"
- label: Pointing-split reproducibility
  value: "median r_split 0.255 vs pooled shuffle p95 0.248"
  dim: "first 5 vs last 4 pointings; roll span only 0.18 deg (single night, see claim limits)"
- label: Near-passes excluded by the frozen dilation gate
  value: "5 maps pass amplitude+reproducibility but fail or are unmeasurable under dilation"
  dim: "frozen rule requires a measurable x2 bright-mask variant with ratio >= 0.5 and r_split_bright >= 0.5; see maps_summary in tables.txt"
- label: Focal-plane (tile-scale) coherence
  value: "0 of 5 filters with C_fp > label-permutation p99"
  dim: "18-detector fractional post-plane level offsets per pointing; 1000 within-pointing label permutations; slot-plane gradient fit not done (no slot geometry assumed)"
- label: Ensemble criterion
  value: "NOT met"
  dim: "frozen rule: >= 5 of 18 detectors REPRODUCIBLE-PATTERN in >= 2 filters of 1061"
- label: Planted recovery
  value: "corr 0.997, amplitude ratio 0.99 [PASS]"
  dim: "quadrupole P=1e-3*(u^2-v^2)/2 injected into all 9 pointings of one (filter,detector); whole pipeline rerun"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1061; data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1061
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Per-filter median measurable arcminute-scale post-plane residual amplitude A8 (fractional x1e-3) with MAD, against the block-shuffle floor"
  plot:
    mode: points
    x_label: "filter central wavelength (micron, nominal)"
    y_label: "median A8 (fractional x1e-3)"
    series:
    - label: "1061 F062 median A8"
      color: "#2471a3"
      points:
      - [0.62, 5.264, 1.48]
    - label: "1061 F106 median A8"
      color: "#2471a3"
      points:
      - [1.06, 4.408, 1.56]
    - label: "1061 F146 median A8"
      color: "#2471a3"
      points:
      - [1.46, 3.176, 0.567]
    - label: "1061 F158 median A8"
      color: "#2471a3"
      points:
      - [1.58, 4.315, 1.1]
    - label: "1061 F213 median A8"
      color: "#2471a3"
      points:
      - [2.13, 1.799, 0.617]
reproduce:
  command: "sh code/muse_1061skyflat/run_all.sh"
  files:
    - path: findings/code/roman-commissioning-1061-large-scale-sky-flat-residuals/RULES.md
      label: Frozen rules dated 2026-12-14 before any 1061 background statistic, with single-night limits
    - path: findings/code/roman-commissioning-1061-large-scale-sky-flat-residuals/run_all.sh
      label: Commands in order (gated)
    - path: findings/code/roman-commissioning-1061-large-scale-sky-flat-residuals/run_gated.sh
      label: Load-gated single-worker launcher (wait while load>=40, never>=48, nice19 ionice3, thread vars=1)
    - path: findings/code/roman-commissioning-1061-large-scale-sky-flat-residuals/l3io.py
      label: HTTP range-read helper for public-bucket ASDF arrays (copied read-only from muse_skyflat)
    - path: findings/code/roman-commissioning-1061-large-scale-sky-flat-residuals/01_manifest.py
      label: Frozen sample manifest (9 pointings x 5 filters, second exposure per pointing group, metadata only)
    - path: findings/code/roman-commissioning-1061-large-scale-sky-flat-residuals/02_measure.py
      label: L2 range reads, catalogue masking (discs plus bbox), 5-sigma clip, 128-px block grids, primary and bright planes
    - path: findings/code/roman-commissioning-1061-large-scale-sky-flat-residuals/03_analyze.py
      label: Frozen per-(filter,detector) statistics (arcmin maps, A8/A32, pointing-split r, shuffle and C2 to C6 controls, focal-plane coherence)
    - path: findings/code/roman-commissioning-1061-large-scale-sky-flat-residuals/04_planted.py
      label: Quadrupole injection through the whole pipeline plus null plant
    - path: findings/code/roman-commissioning-1061-large-scale-sky-flat-residuals/07_pixelcheck.py
      label: Finalist pixel-level verification with an independent 256-px-block clipped-mean estimator on fresh L2 range reads
    - path: findings/code/roman-commissioning-1061-large-scale-sky-flat-residuals/05_figs.py
      label: Figures (mean residual maps per filter, amplitude vs shuffle floor, pointing-split r, focal-plane offsets)
    - path: findings/code/roman-commissioning-1061-large-scale-sky-flat-residuals/06_make_entry.py
      label: This entry generator
    - path: findings/code/roman-commissioning-1061-large-scale-sky-flat-residuals/tables.txt
      label: Concatenated tables (maps_summary, focalplane_summary, planted, pixelcheck, leave-one-detector-out, per-filter aggregate)
    - path: findings/assets/roman-commissioning-1061-large-scale-sky-flat-residuals/fig_maps.png
      label: Mean fractional residual maps, 18 detectors per filter, common scale
    - path: findings/assets/roman-commissioning-1061-large-scale-sky-flat-residuals/fig_rms_split.png
      label: Amplitude vs shuffle floor; pointing-split r vs null; r distributions
    - path: findings/assets/roman-commissioning-1061-large-scale-sky-flat-residuals/fig_focalplane.png
      label: Focal-plane (tile-scale) fractional level-offset patterns per filter and pointing
  repo: "https://github.com/macrogrants/skydex"
  data_inputs: "Roman public bucket L2 _cal.asdf range reads and L4 _cat.parquet; data/index/exposures_1061.csv for the frozen sample"
known_check:
  date: "2026-12-14"
  sources:
    - "Skydex index"
  result: "Not applicable (instrument-pattern measurement, no objects or positions claimed); novelty checked against the Skydex index, PR1428 and the wave-27 sibling agents on 2026-12-14"
reported_to: "not yet"
---

## Evidence
Sample and estimator frozen in RULES.md (2026-12-14) before any 1061
background statistic. The estimator is the PR1428 one (muse_skyflat,
deep fields 1049/1062/1084) with the frozen adaptations listed in
RULES.md: the reproducibility unit is the pointing (9 pointings, one
night) instead of the date, no grids are reused, and the focal-plane
test is the coherence-plus-permutation form without a slot-plane
gradient fit. This entry therefore measures the same post-plane term
PR1428 measured, in the one remaining commissioning program in the
wave-27 sky-flat set, with single-night limits stated in the claim.

## Measured
UNKNOWN-OBJECTS: none — no astrophysical source or object is claimed;
the headline is the verdict table below, a flat-field / background
residual pattern measurement (an instrument-product observable).
Verdict counts over the 90 frozen (filter,detector) groups:
56 measurable, of which 0 REPRODUCIBLE-PATTERN and
56 NO-REPRODUCIBLE-PATTERN; 34 UNMEASURABLE.
Frozen gates: A8 > 2x block-shuffle floor; pointing-split
r_split >= 0.5 and > per-map shuffle p95; x2 bright-mask dilation
A8_bright/A8 >= 0.5 and r_split_bright >= 0.5. DETECTOR-SPECIFIC iff
r_split - r_xdet >= 0.2. Reproducibility here means across the 9
pointings within one night at fixed roll (span 0.18 deg);
it does not establish cross-night stability.

| filt | det | pointings | A8 | shuf floor | r_split | shuf p95 | A8b/A8 | r_split_bright | r_xdet | classification |
|---|---|---|---|---|---|---|---|---|---|---|


Pixel verification of finalists with the independent 256-px-block
clipped-mean estimator: 0 of 0 PASS at the frozen
corr >= 0.5 gate (). Cross-filter agreement among passing
same-detector maps: none (no detector passes in two filters). 56 measurable maps show
no reproducible pattern (median A8 3.71e-3 vs shuffle floor
2.59e-3; 0 of 1120 shuffle realisations pass the
amplitude+reproducibility gates). Focal-plane (tile-scale)
level-offset coherence across pointings: 0 of 5
filters above the label-permutation p99. Full per-map quantities in
tables.txt.

## Controls
Block-shuffle (20 realisations per map, plane refitted per
realisation; also the false-positive calibration); pointing-split
halves (first 5 vs last 4 pointings, 205-arcsec steps, roll span
0.18 deg); cross-detector and cross-filter map
correlations; 180-degree rotation; doubled bright-source-mask
dilation; leave-one-detector-out; focal-plane detector-label
permutation (1000 per filter); planted quadrupole through the whole
pipeline (corr 0.997, amplitude ratio
0.99, status PASS); finalist
pixel-level re-measurement with fresh range reads.

## Confidence
Statements are limited to the frozen sample (45 exposures, 810
detector-exposures, one night) and the 55.9-arcsec bin scale; the
128-px block medians, masking rule and plane removal follow PR1428
exactly. Persistence/latent images are bounded by block medians, the
5-sigma clip and the bright-mask dilation variant; a direct
preceding-exposure latent pairing was NOT run (no single-pointing
feature is claimed). Satellite trails are not explicitly masked; any
trail-driven structure is expected to fail the pointing-split gate.
A sky-fixed pattern smooth on scales much larger than the 205-arcsec
pointing step is only partly separated by this design (see claim).

## Left out
L3 coadd pixels are not measured (detector attribution is lost in
resampled coadds; the tile-scale term is addressed by the focal-plane
observable). Sky-frame stacking is not attempted. The focal-plane
slot-plane gradient fit of PR1428 is not done (no slot geometry was
assumed). Live validator on the real corpus is the coordinator's
check. No objects, no candidates outside the instrument-pattern
verdicts. Figures were written by script and size-checked; the agent
did not view them (coordinator views via scp).
