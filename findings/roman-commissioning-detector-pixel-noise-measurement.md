---
id: roman-commissioning-detector-pixel-noise-measurement
name: "Roman commissioning: WFI detector pixel noise and lag-1 correlation in deep fields 1049, 1062 and 1084"
short_description: "Block-detrended pixel sigma, lag-1 row/col correlation and pair-difference sigma per detector and filter"
claim: "Pixel-scale noise covariance is measured in masked blank regions of Roman L2 cal exposures (programs 1049, 1062, 1084; frozen sample of 312 detector-exposures, 312 pass frozen quality flags, 0 BADQ, 0 errors; rules frozen 2026-12-13 in RULES.md before measurement). Median 128-pixel block-detrended robust pixel sigma sigma_hp is 322 nJy/arcsec^2 over good frames, against a median whole-detector robust sigma of 324; median lag-1 Pearson correlation of block-detrended residuals is 0.04109 along rows and 0.03649 along columns, while the shuffled-pixel null median is 5.665e-06 and the synthetic white null median is 3.303e-05. Per-detector within-exposure-normalised sigma_hp medians, row/column-band medians, per-program/filter scaling with exposure time (group-median correlation of sigma_hp with sqrt(level/exptime) r=0.998), and a pipeline err/var_poisson comparison (median err / measured global sigma = 0.973; consistent with a common unit (ratio near unity)) are tabulated. Detectors flagged anomalous under the frozen permutation rule: none under the frozen rule. This is an instrumental measurement only: the total blank-pixel sigma is not equated with electronic read noise, no amplifier mapping is claimed (none is documented in the on-disk headers), and no astrophysical population claim is made."
claim_type: measurement
status: candidate
kind: detector-noise-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-detector-pixel-noise-measurement/readnoise_fig1.png
    label: "A: per-detector sigma_hp normalised within exposure (median and MAD over frames; annotated points are flagged anomalous under the frozen rule). B: per-frame lag-1 rho along rows vs columns, coloured by program. C: median pipeline err vs measured global robust sigma (dashed grey is equality)."
  - src: findings/assets/roman-commissioning-detector-pixel-noise-measurement/readnoise_fig2.png
    label: "A-C: per-program/filter medians vs exposure time (one point per program/filter median): sigma_hp, pair-difference ratio sigma_diff1_row/sigma_hp, and lag-1 rho_row."
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-commissioning-detector-pixel-noise-measurement/readnoise_fig1.png
  figure_caption: "A: per-detector within-exposure-normalised block-detrended pixel sigma. B: lag-1 correlation along rows vs columns per frame. C: pipeline err median against the measured whole-detector robust sigma. See tables.txt for numbers."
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
  value: "312 detector-exposures used of 312 in the frozen sample (26 exposures, programs 1049/1062/1084)"
  dim: BADQ/ERROR frames excluded by frozen flags only; see tables.txt frames section
- label: Median block-detrended pixel sigma
  value: "322 nJy/arcsec^2 (whole-detector robust sigma 324)"
  dim: median over good frames; 128-px block median subtracted per block
- label: Median lag-1 correlation
  value: "row 0.04109, col 0.03649; shuffle median 5.665e-06, synthetic-white median 3.303e-05"
  dim: Pearson on block-detrended neighbouring pairs, same block only
- label: Pipeline err check
  value: "median err / measured global sigma = 0.973"
  dim: err_med_sb and var_poisson medians over usable pixels; see limitations for the units verdict
- label: Anomalous detectors (frozen rule)
  value: "none under the frozen rule"
  dim: deviation over 10% (within-exposure-normalised) and observed spread above the 99th percentile of the detector-label permutation null
- label: Scaling with exposure time
  value: "group-median r(sigma_hp, sqrt(level/exptime)) = 0.998 over 13 program/filter groups"
  dim: descriptive correlation only; no read+photon decomposition claimed from scaling alone
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Block-detrended pixel sigma per program/filter vs exposure time; per-detector, band and null tables in tables.txt"
  plot:
    mode: points
    x_label: "exposure time (s)"
    y_label: "median sigma_hp (nJy/arcsec^2)"
    series:
    - label: "program 1049"
      color: "#d1495b"
      points:
      - [60.0869, 1541.24, 73.3799]
      - [60.0869, 1963.24, 93.0265]
    - label: "program 1062"
      color: "#257de0"
      points:
      - [306.76, 241.833, 10.0162]
      - [306.76, 320.237, 7.50338]
      - [306.76, 326.675, 5.20654]
      - [306.76, 322.416, 7.06789]
      - [306.76, 319.265, 5.16227]
      - [407.959, 361.264, 5.89117]
    - label: "program 1084"
      color: "#2ca25f"
      points:
      - [294.11, 302.209, 6.82492]
      - [294.11, 321.655, 8.35288]
      - [294.11, 302.405, 6.34799]
      - [600.869, 204.96, 4.99416]
      - [294.11, 425.683, 11.9484]
reproduce:
  command: "sh code/muse_readnoise/run_all.sh"
  files:
    - path: findings/code/roman-commissioning-detector-pixel-noise-measurement/00_audit.py
      label: Schema-only audit of on-disk L2 arrays and headers (no pixel values read)
    - path: findings/code/roman-commissioning-detector-pixel-noise-measurement/01_manifest.py
      label: Frozen sample manifest from the exposure indexes
    - path: findings/code/roman-commissioning-detector-pixel-noise-measurement/02_measure.py
      label: Range-read L2 cal (data, dq, dq2, err, var_poisson), frozen masking incl persistence discs, block-detrended and pair-difference estimators, shuffle and synthetic controls, row/col bands (single gated worker)
    - path: findings/code/roman-commissioning-detector-pixel-noise-measurement/03_planted.py
      label: Planted white and correlated synthetic fields through the identical estimator
    - path: findings/code/roman-commissioning-detector-pixel-noise-measurement/04_summary.py
      label: Per-detector, per-program/filter and band summaries, detector-permutation null, scaling correlations, anomalies and figures
    - path: findings/code/roman-commissioning-detector-pixel-noise-measurement/05_make_entry.py
      label: This entry, tables bundle and figure sizing checks
    - path: findings/code/roman-commissioning-detector-pixel-noise-measurement/l3io.py
      label: HTTP range reader for public ASDF products (copied from the shared project code)
    - path: findings/code/roman-commissioning-detector-pixel-noise-measurement/RULES.md
      label: Dated frozen rules written before any noise value was computed, including the audit outcome and estimator justification
    - path: findings/code/roman-commissioning-detector-pixel-noise-measurement/RULES_AMENDMENT_1_2026-12-13.md
      label: Dated compute amendment (even-start strided pairs, float32 medians, err subsample) written before aggregates
    - path: findings/code/roman-commissioning-detector-pixel-noise-measurement/run_all.sh
      label: Command order; the measurement worker runs only through the load-gated launcher
    - path: findings/code/roman-commissioning-detector-pixel-noise-measurement/run_gated.sh
      label: Load-gated launcher for the single measurement worker (launch only below load 27)
    - path: findings/code/roman-commissioning-detector-pixel-noise-measurement/tables.txt
      label: Sample, per-frame selected columns, per-program/filter, tier, per-detector, band, control, scaling, planted and anomaly tables
  data_inputs: "Public Roman bucket L2 _cal.asdf (data, dq, dq2, err, var_poisson blocks by HTTP range request; no frame retained on disk) and L4 _cat.parquet per detector-exposure, programs 1049, 1062, 1084, including the preceding-exposure catalogue used only for the persistence mask"
---

# Roman commissioning: WFI detector pixel noise and lag-1 correlation

## What is measured

The noise covariance at pixel scales in blank sky regions, per detector:
the 128-pixel block-detrended robust pixel sigma, neighbouring-pixel
(pair-difference) sigma, and lag-1 (and lag-2, diagnostic) row and column
correlations, tabulated per detector, per row/column band, and per
program/filter/exposure-time group. This is the small-scale covariance
that sets per-pixel photometric error floors. It is distinct from
muse_skybg (PR 921, scalar sky levels and one global pixel scatter per
detector-exposure) and from muse_diffusebg (large-scale fluctuation
power vs block width, where detrending removes large scales rather than
measuring them). No novelty duplicate was found (novelty gate in RULES.md:
Skydex index, gh PR titles and code/muse_* searched 2026-12-13).

## Audit outcome and estimator choice (frozen in RULES.md)

On-disk L2 cal products retain data, dq, dq2, err and var_poisson at
4088x4088 per detector-exposure, plus amp33/border-reference arrays with
no documented amplifier mapping to the cal grid (schema audit in
00_audit.py, no pixel values read). Single-exposure estimators are
therefore primary: block-median detrending and 1-pixel differencing
cancel large-scale sky structure without any cross-exposure alignment.
Cross-exposure same-sky differences are not used: the frozen earliest/
latest sample has different pointings, and within-visit triplets are
dithered, so detector-pixel differences across exposures would mix
displaced sky structure. Row and column bands are reported as spatial
bands only; no per-amplifier statement is made.

## Method in brief (frozen 2026-12-13 in RULES.md)

- Sample: programs 1049, 1062, 1084; per imaging filter, first OK exposure
  on the earliest and latest dates; earliest tier all 18 detectors,
  latest tier a frozen 6-detector subset (312 detector-exposures).
- Masking: finite, dq=dq2=0, catalogue discs+bboxes, 2 arcsec persistence
  discs around m<19 sources in the preceding same-detector catalogue, two
  5-sigma robust clipping passes. Trails are not explicitly masked.
- Units: per-frame conversion_megajanskys to nJy/arcsec^2 (skybg
  Amendment 3). err converted by the same factor, var_poisson by its square.
- Estimators: on the 3968x3968 trimmed grid, 128-px block medians are
  subtracted; sigma_hp is the robust sigma of the residuals; lag-1/2
  Pearson correlations and robust pair-difference sigmas use same-block
  neighbouring pairs; 8 row bands and 8 column bands repeat the lag-1
  estimators. Pipeline comparison: median err, median var_poisson and the
  paired median (err^2 - var_poisson) over usable pixels.
- Controls in the same pass: shuffled-pixel null (correlation must vanish),
  synthetic white Gaussian field at the measured sigma_hp through the
  identical estimator, detector-label permutation null for per-detector
  spread (999 shuffles, summary stage), earliest/latest tier split, and a
  planted white+correlated field test (03_planted.py) run before the
  measurement worker.

## Results

Per-program/filter medians (full tables in tables.txt):

- 1049 F062: exptime 60.09 s, median level 1.39e+04, sigma_hp 1.54e+03, rho_row 0.03688 (nJy/arcsec^2 unless stated)
- 1049 F158: exptime 60.09 s, median level 2.08e+04, sigma_hp 1.96e+03, rho_row 0.03507 (nJy/arcsec^2 unless stated)
- 1062 F062: exptime 306.8 s, median level 2.23e+03, sigma_hp 242, rho_row 0.04337 (nJy/arcsec^2 unless stated)
- 1062 F087: exptime 306.8 s, median level 2.93e+03, sigma_hp 320, rho_row 0.03926 (nJy/arcsec^2 unless stated)
- 1062 F106: exptime 306.8 s, median level 3.32e+03, sigma_hp 327, rho_row 0.03974 (nJy/arcsec^2 unless stated)
- 1062 F129: exptime 306.8 s, median level 3.41e+03, sigma_hp 322, rho_row 0.04081 (nJy/arcsec^2 unless stated)
- 1062 F158: exptime 306.8 s, median level 3.37e+03, sigma_hp 319, rho_row 0.04257 (nJy/arcsec^2 unless stated)
- 1062 F184: exptime 408 s, median level 3.72e+03, sigma_hp 361, rho_row 0.04104 (nJy/arcsec^2 unless stated)
- 1084 F087: exptime 294.1 s, median level 2.49e+03, sigma_hp 302, rho_row 0.04067 (nJy/arcsec^2 unless stated)
- 1084 F106: exptime 294.1 s, median level 2.88e+03, sigma_hp 322, rho_row 0.04124 (nJy/arcsec^2 unless stated)
- 1084 F129: exptime 294.1 s, median level 2.78e+03, sigma_hp 302, rho_row 0.04275 (nJy/arcsec^2 unless stated)
- 1084 F158: exptime 600.9 s, median level 2.79e+03, sigma_hp 205, rho_row 0.051 (nJy/arcsec^2 unless stated)
- 1084 F184: exptime 294.1 s, median level 3.3e+03, sigma_hp 426, rho_row 0.04043 (nJy/arcsec^2 unless stated)

Pooled over good frames, the median lag-1 correlation is
0.04109 (rows) and
0.03649 (columns), against a
shuffled-pixel median of 5.665e-06 and a synthetic-white median of
3.303e-05; the synthetic-white pair-difference ratio recovers the input
sigma (see controls in tables.txt). The planted test passes both frozen
criteria (white: rho near zero and ratio near 1; smoothed: rho > 0.25,
ratio < 0.9, shuffled rho near zero; planted section in tables.txt).

Detectors flagged anomalous under the frozen rule (within-exposure
normalised median deviating >10% and spread above the permutation-null
99th percentile): none under the frozen rule. Frame-level robust-z>5 anomalies within
program/filter groups are listed as observed values in tables.txt.

The pipeline comparison (median err / measured global sigma =
0.973) is consistent with a common unit (ratio near unity). Implied excess sigmas from
err^2 - var_poisson are tabulated per frame regardless; they are a
pipeline-model comparison, not a direct electronic read-noise measurement
from pixels, and are reported only under the units verdict above.

The tier split (tables.txt) shows the 1049 latest-date sigma_hp medians are lower (1160 in F062 and 1441 in F158, against earliest-tier 1570 and 1986), following the lower latest-date levels found by muse_skybg, and 1084 F158 gives the within-program/filter exposure-time contrast: sigma_hp 203 nJy/arcsec^2 in the 601 s earliest tier against 300 nJy/arcsec^2 in the 294 s latest tier at similar median levels (2782 against 2870 nJy/arcsec^2).

Scaling is reported descriptively: the group-median correlation of
sigma_hp with sqrt(level/exptime) is r = 0.998 over the
program/filter groups. Photon noise from a higher sky level in a shorter
exposure raises the blank-pixel sigma in surface-brightness units with
the same estimator, so this correlation alone does not separate photon
noise from read noise; no decomposition is claimed from scaling alone.

## Limitations and not checked

- The total blank-pixel sigma contains sky photon noise (and dark) as
  well as any read noise and pipeline-introduced correlation. It is not
  equated with electronic read noise anywhere in this entry.
- No amplifier geometry is documented in the on-disk headers, so row and
  column bands are spatial diagnostics only. The amp33 and border
  reference-pixel arrays are inventoried in the audit but not measured:
  their mapping to the cal grid is not documented in the products used.
- Cross-exposure difference imaging of the same sky at the same detector
  pixels was not used (different pointings/dithers; see audit section).
  A resampled within-visit triplet difference is a possible future
  estimator and was not checked here.
- Satellite trails are mitigated only by clipping and coverage cuts.
  The persistence mask covers bright preceding sources only.
- err and var_poisson are float16; quantization at the median level is
  small compared with the frame-to-frame spread but is not modelled.
- L3 coadd pixels were not re-measured; implications for coadd noise
  floors are limited to the L2 per-exposure covariance measured here.
- No candidate source, and no astrophysical population, is claimed.

## Reproduction

`sh code/muse_readnoise/run_all.sh` rebuilds the manifest, planted test,
gated measurement, summaries, figures and this entry from the public
bucket; raw frames are read by range request and not retained. The
staged tables bundle contains the sample, per-frame selected columns,
and all summary tables; the full frames/bands tables are rebuilt by
02_measure.py.
