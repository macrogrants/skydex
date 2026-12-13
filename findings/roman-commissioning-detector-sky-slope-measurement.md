---
id: roman-commissioning-detector-sky-slope-measurement
name: "Roman commissioning: detector sky slope amplitude, direction and coherence in 1049, 1062 and 1084"
short_description: "Per-detector sky plane slopes, directions and coherence in 1049/1062/1084"
claim: "Detector sky slopes are measured from masked L2 cal pixels in a sample frozen on 2026-12-13 before measurement: the second OK exposure on the earliest date per imaging filter in programs 1049, 1062 and 1084 (all 18 detectors; 13 exposures, 234 of 234 detector-exposures pass frozen quality flags). A robust plane is fitted to 128-pixel block medians per detector-exposure (the PR921 estimator). The median gradient magnitude is 67.7 nJy/arcsec^2 per unit u/v, against a checkerboard scale of 3.015 and a block-shuffle 95th-percentile scale of 8.118; 0.987 of frames exceed their shuffle p95. Per-exposure direction coherence R_exp has median 0.705 (2 of 13 exposures exceed their program-pooled shuffle p95). No source candidate is claimed and no cause (stray light, earthshine, zodiacal light or other) is attributed to any slope; slopes are reported as an instrument/product measurement only. This is a direction/coherence follow-up scoped against PR921 (roman-commissioning-sky-background-levels), which reported scalar levels and a secondary gradient magnitude on the first earliest-date exposures; no dedicated gradient/slope entry exists in the index checked 2026-12-13."
claim_type: measurement
status: candidate
kind: sky-background-slope-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-detector-sky-slope-measurement/skyslope_figure.png
    label: "A: slope PA distribution. B: gradient magnitude vs level. C: per-exposure coherence vs program-pooled shuffle null. D: per-detector mean slope amplitude."
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-commissioning-detector-sky-slope-measurement/skyslope_figure.png
  figure_caption: "(A) Gradient position angle in pixel coordinates for all passing detector-exposures (dashed: per-program circular mean). (B) Gradient magnitude against plane level, coloured by program. (C) Per-exposure direction coherence R_exp against its program-pooled shuffle-null 95th percentile. (D) Per-detector mean slope amplitude pooled over exposures."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Sample measured
  value: "234 of 234 detector-exposures pass frozen flags (13 exposures)"
  dim: "second OK exposure on earliest date per filter, all 18 detectors; BADQ/ERROR listed in tables"
- label: Gradient magnitude
  value: "median 67.7 nJy/arcsec^2 per unit u/v (p16 40.15, p84 193.7)"
  dim: "robust plane to 128-pixel block medians; centre-to-edge per unit u/v"
- label: Checkerboard control
  value: "median slope-difference magnitude 3.015; median grad/checkerboard 24.3"
  dim: "even vs odd block plane fits per frame"
- label: Block-shuffle null
  value: "median shuffle p95 8.118; 0.987 of frames exceed own shuffle p95 (200 permutations)"
  dim: "block values permuted among kept blocks, plane refitted"
- label: Bright-mask sensitivity
  value: "median vector difference (primary minus x2-radius bright mask) 4.405 nJy/arcsec^2 per unit u/v"
  dim: "same in-memory frame, bright (AB<19) discs doubled; bounds bright-star masking leakage"
- label: Exposure direction coherence
  value: "median R_exp 0.705; 2 of 13 exposures above program-pooled shuffle p95"
  dim: "R_exp = |mean slope vector| / mean magnitude over 18 detectors; 1000 permutations within program"
- label: Repeatability vs first exposure (PR921)
  value: "n=234, corr(bx) 0.990, corr(by) 0.958, median vector difference 7.079"
  dim: "matched program/filter/detector to PR921 earliest first exposures (on-disk frames.csv, read-only)"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Per-detector sky plane slopes in 1049/1062/1084; checkerboard, block-shuffle, flipped, bright-mask and coherence nulls included"
  plot:
    mode: points
    x_label: "filter central wavelength (micron, nominal)"
    y_label: "median gradient magnitude (nJy/arcsec^2 per unit u/v)"
    series:
    - label: "program 1049"
      color: "#2471a3"
      points:
      - [0.62, 618.5, 30.93]
      - [1.58, 421.7, 21.09]
    - label: "program 1062"
      color: "#2471a3"
      points:
      - [0.62, 71.81, 3.591]
      - [0.87, 46.38, 2.319]
      - [1.06, 57.96, 2.898]
      - [1.29, 70.71, 3.536]
      - [1.58, 72.88, 3.644]
      - [1.84, 44.3, 2.215]
    - label: "program 1084"
      color: "#2471a3"
      points:
      - [0.87, 69.26, 3.463]
      - [1.06, 52.51, 2.626]
      - [1.29, 64.15, 3.207]
      - [1.58, 73.03, 3.652]
      - [1.84, 49.54, 2.477]
reproduce:
  command: "sh code/muse_skyslope/run_all.sh"
  files:
    - path: findings/code/roman-commissioning-detector-sky-slope-measurement/01_manifest.py
      label: Frozen sample manifest (second OK earliest-date exposure per filter)
    - path: findings/code/roman-commissioning-detector-sky-slope-measurement/02_measure.py
      label: Range-read L2 cal plus L4 masking, block grids, primary and bright-expanded plane fits
    - path: findings/code/roman-commissioning-detector-sky-slope-measurement/03_summary.py
      label: Distributions, coherence, checkerboard, block-shuffle, flipped and PR921 repeatability summaries
    - path: findings/code/roman-commissioning-detector-sky-slope-measurement/04_plots.py
      label: Viewer figure
    - path: findings/code/roman-commissioning-detector-sky-slope-measurement/05_make_entry.py
      label: This entry and tables bundle
    - path: findings/code/roman-commissioning-detector-sky-slope-measurement/l3io.py
      label: HTTP range reader for public ASDF products (copied from shared project code)
    - path: findings/code/roman-commissioning-detector-sky-slope-measurement/RULES.md
      label: Dated frozen rules written 2026-12-13 before measuring slopes (includes novelty gate)
    - path: findings/code/roman-commissioning-detector-sky-slope-measurement/RULES_AMENDMENT_1_2026-12-13.md
      label: Shuffle-pool amendment before any slope was inspected
    - path: findings/code/roman-commissioning-detector-sky-slope-measurement/tables.txt
      label: Per-frame, per-program/filter, per-exposure, per-detector, shuffle, flip and repeatability tables
    - path: findings/code/roman-commissioning-detector-sky-slope-measurement/run_all.sh
      label: Command order; measurement worker runs only through the load-gated launcher
    - path: findings/code/roman-commissioning-detector-sky-slope-measurement/run_gated.sh
      label: Load gate (below 27 launch, nothing at 32 or above) for the single measurement worker
    - path: findings/assets/roman-commissioning-detector-sky-slope-measurement/skyslope_figure.png
      label: Viewer figure (PA distribution, amplitude vs level, coherence vs null, per-detector amplitude)
  data_inputs: "Public Roman bucket L2 _cal.asdf (data, dq, dq2 blocks by HTTP range request; no frame retained) and L4 _cat.parquet per detector-exposure, programs 1049, 1062, 1084; PR921 on-disk frames.csv used read-only for the repeatability comparison"
---

## Scope and novelty

This entry measures the DIRECTION and coherence of detector sky slopes in
1049/1062/1084. A novelty check on 2026-12-13 (Skydex findings, release
README, Muse progress log, all code/muse_* folders) found NO dedicated
sky gradient/slope entry. The nearest neighbour is
roman-commissioning-sky-background-levels (PR921), whose claim is scalar sky
levels; it reports a secondary 128-pixel block-median plane-gradient
magnitude (median 40.44 nJy/arcsec^2 per unit u/v, checkerboard 2.06) on the
FIRST earliest-date exposures. It does not report direction distributions,
per-exposure coherence across the 18 detectors, shuffled/rotated/flipped
nulls, bright-mask sensitivity, or first-vs-second exposure repeatability.
Frozen rules (RULES.md, 2026-12-13) were written before any slope in this
sample was measured; the sample here is the SECOND OK exposure on the
earliest date per filter (13 exposures, all 18 detectors), i.e. different
exposures from PR921. PR921 level/gradient medians are not re-claimed.

## Estimator

Per detector-exposure, usable pixels are finite, DQ/DQ2-clear and outside
magnitude-dependent L4 catalogue discs united with expanded bounding boxes,
with two symmetric 5-sigma robust clipping passes (the frozen PR921 mask).
The detector is divided into 128-pixel blocks; each kept block contributes
its median, and an equal-weight plane a + bx*u + by*v (u,v in [-1,1]) is
fitted to the block medians in nJy/arcsec^2. This estimator was chosen over a
catalogue empty-aperture/aper_bkg grid because PR921 Amendment 3 showed
aper_bkg_flux is a post-subtraction residual (median -5.246), not the sky;
and over a pixel-level plane fit for robustness to unmasked compact pixels
and for comparability with PR921. Block grids are stored per frame, so all
controls below are computed from the same grids without re-reading pixels.
A bright-mask variant (disc radii x2 for AB<19 sources, same in-memory
frame) bounds bright-star masking leakage. Persistence latents occupy a few
dither-shifted pixels and cannot move a 128-pixel block median over >=1000
usable pixels by more than the bright-mask sensitivity measured here; no
source candidate rests on a single date, and a direct preceding-exposure
pixel pairing was not checked (stated, not claimed).

## Results

| program | filter | n | median level | median gradient | median bx | median by | checkerboard | bright-diff |
|---|---|---|---|---|---|---|---|---|
| 1049 | F062 | 18 | 2.893e+04 | 618.5 | -377.6 | -147.3 | 10.17 | 22.71 |
| 1049 | F158 | 18 | 3.713e+04 | 421.7 | -258.2 | -288.6 | 7.474 | 13.76 |
| 1062 | F062 | 18 | 4631 | 71.81 | -13.03 | -26.39 | 1.726 | 2.884 |
| 1062 | F087 | 18 | 4698 | 46.38 | -5.26 | -38.22 | 1.973 | 2.856 |
| 1062 | F106 | 18 | 5681 | 57.96 | 4.324 | -41 | 2.292 | 3.323 |
| 1062 | F129 | 18 | 5934 | 70.71 | 4.706 | -54.7 | 2.972 | 4.287 |
| 1062 | F158 | 18 | 6017 | 72.88 | -0.2863 | -65 | 3.529 | 3.916 |
| 1062 | F184 | 18 | 4383 | 44.3 | 7.412 | -19.47 | 2.37 | 2.745 |
| 1084 | F087 | 18 | 4055 | 69.26 | 0.9822 | -48.4 | 1.872 | 4.881 |
| 1084 | F106 | 18 | 4923 | 52.51 | 0.2467 | -46.72 | 3.853 | 5.983 |
| 1084 | F129 | 18 | 4848 | 64.15 | 6.407 | -54.69 | 3.8 | 3.574 |
| 1084 | F158 | 18 | 4935 | 73.03 | -8.619 | -66.82 | 3.239 | 4.43 |
| 1084 | F184 | 18 | 3848 | 49.54 | 0.5622 | -19.47 | 3.093 | 3.7 |

Per-exposure coherence (R_exp = |mean slope vector| / mean magnitude over
18 detectors; null = slope vectors permuted within program, 1000 draws):

| program | filter | exposure | R_exp | shuffle median | shuffle p95 | mean bx | mean by |
|---|---|---|---|---|---|---|---|
| 1049 | F062 | r0104901001001001001_0002 | 0.410 | 0.495 | 0.705 | -233.1 | -102.4 |
| 1049 | F158 | r0104901001001002001_0002 | 0.631 | 0.495 | 0.705 | -115.2 | -260.5 |
| 1062 | F062 | r0106201001001001001_0002 | 0.453 | 0.710 | 0.825 | -6.098 | -32.78 |
| 1062 | F087 | r0106201001001007001_0002 | 0.880 | 0.710 | 0.825 | -2.553 | -40.49 |
| 1062 | F106 | r0106201001001002001_0002 | 0.724 | 0.710 | 0.825 | -1.785 | -45.59 |
| 1062 | F129 | r0106201001001003001_0002 | 0.773 | 0.710 | 0.825 | 1.978 | -54.22 |
| 1062 | F158 | r0106201001001005001_0002 | 0.794 | 0.710 | 0.825 | -2.978 | -60.67 |
| 1062 | F184 | r0106201001001006001_0002 | 0.401 | 0.710 | 0.825 | 0.811 | -17.01 |
| 1084 | F087 | r0108408001001001001_0002 | 0.665 | 0.704 | 0.853 | 3.217 | -46.75 |
| 1084 | F106 | r0108406001001001001_0002 | 0.748 | 0.704 | 0.853 | 1.041 | -42.52 |
| 1084 | F129 | r0108403001001001001_0002 | 0.880 | 0.704 | 0.853 | 0.89 | -56.08 |
| 1084 | F158 | r0108402002001001001_0002 | 0.705 | 0.704 | 0.853 | 4.184 | -58.11 |
| 1084 | F184 | r0108402001001001001_0002 | 0.357 | 0.704 | 0.853 | 8.735 | -18.32 |

Overall: median gradient 67.7 nJy/arcsec^2 per
unit u/v (p16 40.15, p84 193.7),
which is a median 0.0126 of the plane
level. Checkerboard median 3.015; block-shuffle p95
median 8.118 and 0.987
of frames exceed their own shuffle p95, so the planes are spatially structured
in these block grids, not permutation noise. Flipped/rotated grids transform
the fitted slopes as required arithmetically (median maximum deviation
1.464e-12, maximum 3.217e-11
nJy/arcsec^2 per unit u/v over frames; see flip_checks.csv). The bright-mask
variant changes the slope vector by a median 4.405
(median 0.060 of the gradient
magnitude), so the reported slopes are not driven by the frozen bright-star
mask radii at that level.
Direction coherence: median R_exp 0.705; the global
unit-vector resultant over all frames is 0.611 at PA
-95.0 degrees (pixel coordinates), directions cluster toward negative v in pixel coordinates, driven mainly by repeatable per-detector vectors (median pooled R_det 0.794; see per_detector.csv). The program-pooled shuffle retains this common direction, so per-exposure coherence above that null is the exposure-specific excess, and it is small. Per-exposure values above their program-pooled
shuffle p95: 2 of 13 (table above);
this is the measured statement, with no cause attributed.
Repeatability against the first exposure on the same date (PR921 frames,
matched program/filter/detector, read-only): n=234,
corr(bx)=0.990, corr(by)=0.958,
median vector difference 7.079 nJy/arcsec^2 per unit
u/v (0.118 of the new gradient magnitude).

## Limitations and not checked

No astrophysical claim is made and no halo/stray-light/earthshine/zodiacal
cause is attributed: a plane in masked L2 pixels is reported as a product
measurement. Detector-frame PA is reported; a sky-frame PA would need the
per-exposure WCS/roll applied vectorially and is not claimed (roll_ref is
tabulated per frame). Persistence is bounded only via block-median robustness
and the bright-mask variant; a direct preceding-exposure latent pixel pairing
was NOT checked. Program 1018 is excluded (crowded-field masking, as PR921).
Only the second earliest-date exposure per filter is measured here; slopes on
other dates are PR921 sample or unmeasured. PR921 repeatability uses its
published on-disk table, not a re-measurement of those exposures.

## Reproduction

`sh code/muse_skyslope/run_all.sh` rebuilds the manifest, the gated
measurement (single worker, load below 27 launch gate), summaries, figure and
this entry from the public bucket; raw frames are range-read and not retained.
The staged tables bundle (`tables.txt`) contains the per-frame measurements,
per-program/filter and per-exposure/detector summaries, block-shuffle and
flip controls, and the PR921 repeatability table.
