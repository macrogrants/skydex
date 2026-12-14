---
id: roman-commissioning-ecliptic-large-scale-sky-flat-residuals
name: "Roman commissioning: large-scale sky-flat / background residual pattern reproducibility in the ecliptic fields 1020 and 1083"
short_description: "Post-plane sky residual pattern per prog/filter/exptime/detector vs shuffle, split and dilation controls"
claim: "Large-scale (arcminute-to-detector) sky-flat / background residual structure is measured in the Roman commissioning ecliptic programs 1020 and 1083 from masked L2 cal pixels, in a sample frozen on 2026-12-14 (Amendment T1 timing reduction before measurement) before any residual statistic: 64 exposures (P1020_T307: 7 filters x 4 epochs at 306.76 s; P1020_T120: 7 filters x 3 strip positions on 2026-11-29 at 120.17 s, single epoch; P1083_T294 strip: 5 filters x 3 strip positions on 2026-10-08 at 294.11 s, single epoch; the 1083 single-pointing stare is excluded because sky-fixed and detector-fixed structure are confounded there), all 18 detectors, 1152 detector-exposures expected. Exposure-time classes are NEVER pooled in primary statistics; every grouping carries its texp_class, and cross-exptime agreement (1020 T307 vs T120) is descriptive only. Per detector-exposure the scalar level and plane are removed; the remaining 2D fractional residual pattern is averaged over units in the DETECTOR frame and tested for split-half reproducibility against block-shuffle nulls, cross-detector and within-class cross-filter correlations, a 180-degree rotation control, and a doubled bright-source-mask dilation variant; pointings step by arcminutes between strip units and roll/pointing differ across T307 epochs, so a detector-frame reproducible pattern cannot be sky-fixed. RESULT: 0 of 188 measurable (program,exptime-class,filter,detector) maps pass all frozen gates (none). Of 342 frozen groups, 188 are measurable and 154 unmeasurable; 188 measurable maps show no reproducible pattern (per exptime class, never pooled: P1020_T307: median A8 2.05e-3 vs shuffle floor 1.68e-3, median r_split 0.58 vs shuffle p95 0.21 (54 measurable); P1020_T120: median A8 2.94e-3 vs shuffle floor 2.03e-3, median r_split 0.59 vs shuffle p95 0.22 (114 measurable); P1083_T294: median A8 36.5e-3 vs shuffle floor 25e-3, median r_split 0.01 vs shuffle p95 0.20 (20 measurable)). Block-shuffle calibration: 0 of 3760 realisations pass the amplitude+reproducibility gates. Focal-plane (tile-scale) level-offset coherence: 0 of 19 (program,texp,filter) combinations exceed the detector-label permutation p99. Planted quadrupole recovery: corr 0.995, amplitude ratio 1.01 [PASS]. Pixel-level verification: no finalists (0 REPRODUCIBLE-PATTERN groups). 27 near-pass maps pass amplitude+reproducibility but fail the frozen dilation gate. Cross-exptime descriptive: median cross-exptime-class map corr (1020, T307 vs T120, descriptive only) 0.168 over 51 (filt,det) pairs; never pooled into any gate. Passing maps (if any) are reported as CANDIDATE reproducible detector-fixed background residual patterns; no astrophysical diffuse-background claim is made, no source is claimed, and no cause is attributed beyond the named controls. Cross-epoch reproducibility is claimable only for P1020_T307; the single-epoch classes are strip-position reproducibility on one date. Scoped against PR1428 (the same observable in deep fields 1049/1062/1084 only, not re-measured or pooled here), PR921 scalar levels, PR1054 plane slopes, and PR1417 ecliptic persistence; the ecliptic post-plane mean-pattern reproducibility measured here was unmeasured in the index checked 2026-12-14."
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
  - src: findings/assets/roman-commissioning-ecliptic-large-scale-sky-flat-residuals/fig_rms_split.png
    label: "A: real vs shuffle amplitude. B: split-half r vs null. C: r distributions."
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-commissioning-ecliptic-large-scale-sky-flat-residuals/fig_rms_split.png
  figure_caption: "(A) Real arcminute-scale amplitude A8 vs the block-shuffle floor per measurable (program,texp,filter,detector); stars mark maps passing all frozen gates. (B) Split-half reproducibility r_split against the shuffled p95; the dashed line is the frozen r>=0.5 gate. (C) Split-half r distributions, real vs shuffled. Exposure-time classes are never pooled."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI 1020 P1020_T307 sky-flat residual patterns
- Roman WFI 1020 P1020_T120 sky-flat residual patterns
- Roman WFI 1083 P1083_T294 sky-flat residual patterns
summary_rows:
- label: Sample measured
  value: "342 (prog,texp,filt,det) groups; 188 measurable, 154 unmeasurable"
  dim: "64 exposures (P1020_T307 28 over 4 epochs; P1020_T120 21 strip units one date; P1083_T294 strip 15 one date), 18 detectors; texp classes never pooled"
- label: Maps passing ALL frozen gates
  value: "0 of 188 measurable maps"
  dim: "none"
- label: Pixel-level verification
  value: "no finalists (0 REPRODUCIBLE-PATTERN groups)"
  dim: "independent 256-px-block clipped-mean re-reads; frozen PASS corr >= 0.5"
- label: Shuffle false-positive calibration
  value: "0 of 3760 block-shuffle realisations pass amplitude+reproducibility gates"
  dim: "20 realisations per measurable map, plane refitted per realisation"
- label: Median amplitude A8 by exptime class (never pooled)
  value: "P1020_T307: median A8 2.05e-3 vs shuffle floor 1.68e-3, median r_split 0.58 vs shuffle p95 0.21 (54 measurable); P1020_T120: median A8 2.94e-3 vs shuffle floor 2.03e-3, median r_split 0.59 vs shuffle p95 0.22 (114 measurable); P1083_T294: median A8 36.5e-3 vs shuffle floor 25e-3, median r_split 0.01 vs shuffle p95 0.20 (20 measurable)"
  dim: "fractional arcmin-scale post-plane RMS vs block-shuffle floor, per class"
- label: Split-half reproducibility
  value: "per-class medians in Median A8 row; pooled descriptive median r_split 0.54 vs shuffle p95 0.21 (descriptive only, not a gate)"
  dim: "T307 splits are epoch halves; strip classes split strip positions on one date (stated, not epochs)"
- label: Near-passes excluded by dilation gate
  value: "27 maps"
  dim: "listed in tables.txt maps_summary"
- label: Focal-plane coherence
  value: "0 of 19 (prog,texp,filt) with C_fp > permutation p99"
  dim: "18-detector fractional post-plane level offsets; 1000 within-unit label permutations"
- label: Cross-exptime descriptive (1020)
  value: "median cross-exptime-class map corr (1020, T307 vs T120, descriptive only) 0.168 over 51 (filt,det) pairs; never pooled into any gate"
  dim: "T307 vs T120 map correlations; descriptive only, never pooled into gates"
- label: Planted recovery
  value: "corr 0.995, amplitude ratio 1.01 [PASS]"
  dim: "quadrupole P=1e-3*(u^2-v^2)/2 injected into all units of one group; whole pipeline rerun"
- label: Pilot (mechanics)
  value: "corr 1.000000000, median|dG|/a 0.0 [PASS]"
  dim: "optimised clip/float32 grids identical to original muse_skyflat estimator on one frame"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1020 and 1083; data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1020 and 1083
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Per-(texp class,filter) median measurable arcminute-scale post-plane residual amplitude A8 (fractional x1e-3) with MAD, against the block-shuffle floor; texp classes plotted separately, never pooled"
  plot:
    mode: points
    x_label: "filter central wavelength (micron, nominal)"
    y_label: "median A8 (fractional x1e-3)"
    series:
    - label: "P1020_T307 median A8"
      color: "#2471a3"
      points:
      - [0.62, 2.673, 0.563]
      - [0.87, 2.100, 0.275]
      - [1.06, 1.995, 0.110]
      - [1.29, 1.914, 0.072]
      - [1.58, 2.028, 0.000]
      - [1.84, 2.001, 0.301]
      - [2.13, 1.632, 0.259]
    - label: "P1020_T120 median A8"
      color: "#a35424"
      points:
      - [0.62, 8.046, 1.637]
      - [0.87, 3.342, 1.009]
      - [1.06, 2.133, 0.606]
      - [1.29, 2.049, 0.136]
      - [1.58, 2.519, 0.362]
      - [1.84, 3.036, 0.489]
      - [2.13, 2.350, 0.517]
    - label: "P1083_T294 median A8"
      color: "#3a7d44"
      points:
      - [0.62, 36.125, 15.525]
      - [1.06, 35.598, 1.724]
      - [1.58, 42.998, 0.000]
reproduce:
  command: "sh code/muse_eclipticskyflat/run_all.sh"
  files:
    - path: findings/code/roman-commissioning-ecliptic-large-scale-sky-flat-residuals/RULES.md
      label: Frozen rules (dated, before any residual statistic) with Amendment T1 timing mechanics
    - path: findings/code/roman-commissioning-ecliptic-large-scale-sky-flat-residuals/run_all.sh
      label: Commands in order (gated)
    - path: findings/code/roman-commissioning-ecliptic-large-scale-sky-flat-residuals/run_gated.sh
      label: Load-gated single-worker launcher (wait load>=40, never >=48, nice19 ionice3, thread vars=1)
    - path: findings/code/roman-commissioning-ecliptic-large-scale-sky-flat-residuals/l3io.py
      label: HTTP range-read helper for public-bucket ASDF arrays (copied read-only from muse_skyflat)
    - path: findings/code/roman-commissioning-ecliptic-large-scale-sky-flat-residuals/00_pilot.py
      label: Pilot mechanics check (optimised clip vs original estimator on one frame)
    - path: findings/code/roman-commissioning-ecliptic-large-scale-sky-flat-residuals/01_manifest.py
      label: Frozen sample manifest (per texp class, epochs vs strip units; 1083 stare excluded)
    - path: findings/code/roman-commissioning-ecliptic-large-scale-sky-flat-residuals/02_measure.py
      label: L2 frames via range reads, catalogue masking (discs+bbox), 5-sigma clip, 128-px block grids, primary+bright planes
    - path: findings/code/roman-commissioning-ecliptic-large-scale-sky-flat-residuals/03_analyze.py
      label: Frozen per-(prog,texp,filt,det) statistics (arcmin maps, A8/A32, split-half r, shuffle/C2/C3/C4/C5 controls, focal-plane coherence, cross-texp descriptive)
    - path: findings/code/roman-commissioning-ecliptic-large-scale-sky-flat-residuals/04_planted.py
      label: Quadrupole injection through the whole pipeline + null plant
    - path: findings/code/roman-commissioning-ecliptic-large-scale-sky-flat-residuals/07_pixelcheck.py
      label: Finalist pixel-level verification with independent 256-px-block clipped-mean estimator, fresh L2 range reads
    - path: findings/code/roman-commissioning-ecliptic-large-scale-sky-flat-residuals/05_figs.py
      label: Figures (mean residual maps per texp class, amplitude vs shuffle floor, split-half r, focal-plane patterns)
    - path: findings/code/roman-commissioning-ecliptic-large-scale-sky-flat-residuals/06_make_entry.py
      label: This entry generator
    - path: findings/code/roman-commissioning-ecliptic-large-scale-sky-flat-residuals/tables.txt
      label: Concatenated tables (maps_summary, focalplane_summary, planted, pixelcheck, xt_rows, leave-one-det-out, controls and manifest reports)
    - path: findings/assets/roman-commissioning-ecliptic-large-scale-sky-flat-residuals/fig_maps.png
      label: Mean fractional residual maps, 18 detectors per texp class (chosen filter), common scale
    - path: findings/assets/roman-commissioning-ecliptic-large-scale-sky-flat-residuals/fig_rms_split.png
      label: Amplitude vs shuffle floor; split-half r vs null; r distributions
    - path: findings/assets/roman-commissioning-ecliptic-large-scale-sky-flat-residuals/fig_focalplane.png
      label: Focal-plane (tile-scale) fractional level-offset patterns per texp class
  repo: "https://github.com/macrogrants/skydex"
  data_inputs: "Roman public bucket L2 _cal.asdf (range reads) and L4 _cat.parquet; muse_eclipticpersistence exposures_full.csv inventory (metadata only)"
known_check:
  date: "2026-12-14"
  sources:
    - "Skydex index"
  result: "Not applicable (instrument-pattern measurement, no objects or positions claimed); novelty checked against the Skydex index and repo findings 2026-12-14"
reported_to: "not yet"
---

## Evidence
Sample and estimator frozen in RULES.md (2026-12-14, Amendment T1 before
measurement) before any residual statistic. The neighbouring measurements
were read first: PR1428 (same observable, deep fields 1049/1062/1084 only),
PR921 (scalar levels), PR1054 (plane slopes) and PR1417 (ecliptic
persistence/latents). This entry measures the ecliptic post-plane MEAN
residual pattern per (program, exptime class, filter, detector) and its
reproducibility across units in the detector frame. Units are epochs only
for P1020_T307 (4 dates); P1020_T120 and P1083_T294 units are strip
positions on a single date each and are never described as epochs.
Exposure-time classes are never pooled in any primary statistic; the
cross-exptime correlation for 1020 is descriptive only.

## Measured
UNKNOWN-OBJECTS: none — no astrophysical source or object is claimed; the
headline is the verdict table, a flat-field / background residual pattern
measurement (an instrument-product observable). Verdict counts over the
342 frozen groups: 188 measurable, of which 0
REPRODUCIBLE-PATTERN and 188 NO-REPRODUCIBLE-PATTERN;
154 UNMEASURABLE. Frozen gates: A8 > 2x block-shuffle floor;
split-half r >= 0.5 and > per-map shuffle p95; x2 bright-mask dilation
A8_bright/A8 >= 0.5 and r_split_bright >= 0.5; DETECTOR-SPECIFIC iff
r_split - r_xdet >= 0.2.

| prog | texp_class | filt | det | verdict |
|---|---|---|---|---|
| (none pass all frozen gates) | | | | |

Pixel-level verification (independent 256-px-block clipped-mean estimator,
corr >= 0.5 gate frozen before finalists): no finalists (0 REPRODUCIBLE-PATTERN groups). Planted recovery:
corr 0.995, amplitude ratio 1.01 [PASS]. Shuffle calibration: 0 of 3760
realisations pass the amplitude+reproducibility gates. Focal-plane
coherence: 0 of 19 (program,texp,filter) above the
label-permutation p99. 27 near-pass maps fail only the dilation
gate (listed in tables.txt). Cross-exptime descriptive (1020, never pooled):
median cross-exptime-class map corr (1020, T307 vs T120, descriptive only) 0.168 over 51 (filt,det) pairs; never pooled into any gate. Full per-map quantities in tables.txt.

## Controls
Block-shuffle (20 realisations per map, plane refitted per realisation;
also the false-positive calibration); split-half halves (epochs for
P1020_T307, strip positions for the single-epoch classes); cross-detector
and within-texp-class cross-filter map correlations; 180-degree rotation;
doubled bright-source-mask dilation; leave-one-detector-out; focal-plane
detector-label permutation (1000); planted quadrupole through the whole
pipeline; pilot mechanics check; finalist pixel-level re-measurement.

## Confidence
Statements are limited to the frozen sample (64 exposures;
P1020_T307 is the only multi-epoch class) and the 55.9-arcsec bin scale.
Persistence/latent images are bounded by block medians, the 5-sigma clip
and the dilation variant; a direct preceding-exposure latent pairing was
NOT run (PR1417 measures that term on these programs; no single-date
feature is claimed). Satellite trails are not explicitly masked; any
trail-driven structure is expected to fail split-half. Figures were NOT
viewed by the text-only agent; the coordinator views them separately.

## Left out
The 1083 single-pointing stare (120 exposures) is not measured (sky-fixed
and detector-fixed structure confounded at one pointing). L3 coadd pixels
are not measured (detector attribution lost in resampled coadds; the
tile-scale term is addressed by the focal-plane observable). Live
validator on the real corpus is the coordinator's check. No objects.
