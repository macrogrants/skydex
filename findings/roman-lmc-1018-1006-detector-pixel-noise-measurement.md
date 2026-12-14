---
id: roman-lmc-1018-1006-detector-pixel-noise-measurement
name: "Roman commissioning: WFI detector pixel noise and lag-1 correlation in the crowded LMC fields 1018 and 1006"
short_description: "Crowded-field block-detrended pixel sigma, lag-1 correlation per detector in LMC 1018/1006, with 1018 epoch stability"
claim: "Pixel-scale noise covariance is measured in source-masked regions of Roman L2 cal exposures in the crowded LMC fields (programs 1018/1006 only; frozen sample of 300 detector-exposures in 22 exposures, 300 pass frozen quality flags, 0 BADQ, 0 errors; rules frozen 2026-12-14 in RULES.md before measurement). Median 128-pixel block-detrended robust pixel sigma sigma_hp (primary pixel-halo mask) is 2.31e+03 nJy/arcsec^2 over good frames, against a median core-only-mask sigma_hp of 2.43e+03 (median core/primary ratio 1.056); median lag-1 Pearson correlation of block-detrended residuals is 0.5704 along rows and 0.5701 along columns, while the shuffled-pixel null median is 3.796e-05 and the synthetic white null median is 2.257e-05. For program 1018 (F146, 66.41188 s stare) the pooled epochB/epochA median sigma_hp ratio is 0.951; per-detector within-exposure-normalised epoch medians differ by a median of 0.02007 (12 of 18 positive), with detectors flagged epoch-unstable under the frozen 10% rule: none; date-unstable under the frozen epoch-permutation rule: none. Per-detector within-exposure-normalised sigma_hp medians with mask coverage, row/column-band medians, per-program/filter scaling (group-median correlation of sigma_hp with sqrt(level/exptime) r=0.8143 over 9 program/filter groups), and a pipeline err/var_poisson comparison (median err / measured global sigma = 0.4438; outside the frozen 0.8-1.25 band, so the err/var_poisson comparison is reported as unit-inconsistent and no read-noise decomposition is claimed from it) are tabulated. Detectors flagged anomalous under the frozen pooled permutation rule: wfi03, wfi04, wfi07, wfi08, wfi09, wfi11. This is the crowded-field adaptation of the deep-field measurement in PR1084 (programs 1049/1062/1084, not re-measured here); the total pixel sigma is not equated with electronic read noise, no amplifier mapping is claimed (none is documented in the on-disk headers), per-detector differences are confounded by LMC crowding structure, and no astrophysical population claim is made."
claim_type: measurement
status: candidate
kind: detector-noise-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-lmc-1018-1006-detector-pixel-noise-measurement/readnoise_fig1.png
    label: "A: per-detector sigma_hp normalised within exposure, pooled over programs (median and MAD over frames; annotated points are flagged anomalous under the frozen rule). B: per-frame lag-1 rho along rows vs columns, coloured by filter and marked by program (squares 1018, circles 1006). C: median pipeline err vs measured global robust sigma (dashed grey is equality)."
  - src: findings/assets/roman-lmc-1018-1006-detector-pixel-noise-measurement/readnoise_fig2.png
    label: "A: 1018 epoch stability per detector (within-exposure-normalised sigma_hp median, epochA vs epochB; annotated points are flagged unstable under the frozen rules; grey line is equality). B-C: per-program/filter medians of sigma_hp and lag-1 rho_row (one point per program/filter group)."
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-lmc-1018-1006-detector-pixel-noise-measurement/readnoise_fig1.png
  figure_caption: "A: per-detector within-exposure-normalised block-detrended pixel sigma. B: lag-1 correlation along rows vs columns per frame. C: pipeline err median against the measured whole-detector robust sigma. See tables.txt for numbers."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI programs 1018 and 1006 LMC detector pixel-noise measurement roman-lmc-1018-1006-detector-pixel-noise-measurement
summary_rows:
- label: Sample measured
  value: "300 detector-exposures used of 300 in the frozen sample (22 exposures, programs 1018 and 1006)"
  dim: BADQ/ERROR frames excluded by frozen flags only; see tables.txt frames section
- label: Median block-detrended pixel sigma
  value: "2.31e+03 nJy/arcsec^2 primary halo mask (2.43e+03 core-only mask)"
  dim: median over good frames; 128-px block median subtracted per block; crowded adaptation in RULES.md
- label: Median lag-1 correlation
  value: "row 0.5704, col 0.5701; shuffle median 3.796e-05, synthetic-white median 2.257e-05"
  dim: Pearson on block-detrended neighbouring pairs, same block only
- label: 1018 epoch stability
  value: "pooled sigma_hp epochB/epochA ratio 0.951; epoch-unstable detectors none; date-unstable none"
  dim: epochA 2026-11-17 vs epochB 2026-11-29/30, F146 66.41188 s; frozen E2/D1 rules in RULES.md
- label: Pipeline err check
  value: "median err / measured global sigma = 0.4438"
  dim: err_med_sb and var_poisson medians over usable pixels; see limitations for the units verdict
- label: Anomalous detectors (frozen rule)
  value: "wfi03, wfi04, wfi07, wfi08, wfi09, wfi11"
  dim: deviation over 10% (within-exposure-normalised) and observed spread above the 99th percentile of the detector-label permutation null; crowding confounding stated
- label: Scaling with exposure time
  value: "group-median r(sigma_hp, sqrt(level/exptime)) = 0.8143 over 9 program/filter groups"
  dim: descriptive correlation only; no read+photon decomposition claimed from scaling alone
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1018 and 1006; data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1018 and 1006
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Block-detrended pixel sigma per program/filter vs exposure time; per-detector, epoch, band and null tables in tables.txt"
  plot:
    mode: points
    x_label: "exposure time (s)"
    y_label: "median sigma_hp (nJy/arcsec^2)"
    series:
    - label: "program 1006 filter F062"
      color: "#d1495b"
      points:
      - [66.4119, 1575.57, 256.248]
    - label: "program 1006 filter F087"
      color: "#e08214"
      points:
      - [66.4119, 2232.6, 220.98]
    - label: "program 1006 filter F106"
      color: "#2ca25f"
      points:
      - [66.4119, 2508.19, 434.639]
    - label: "program 1006 filter F129"
      color: "#257de0"
      points:
      - [66.4119, 2574.45, 542.194]
    - label: "program 1006 filter F146"
      color: "#6a3d9a"
      points:
      - [60.0869, 2187.94, 523.199]
    - label: "program 1006 filter F158"
      color: "#1b9e77"
      points:
      - [66.4119, 2855.21, 593.308]
    - label: "program 1006 filter F184"
      color: "#b2182b"
      points:
      - [66.4119, 3394.73, 502.406]
    - label: "program 1006 filter F213"
      color: "#386cb0"
      points:
      - [66.4119, 3909.64, 383.228]
    - label: "program 1018 filter F146"
      color: "#6a3d9a"
      points:
      - [66.4119, 2144.43, 435.879]
reproduce:
  command: "sh code/muse_lmcreadnoise/run_all.sh"
  files:
    - path: findings/code/roman-lmc-1018-1006-detector-pixel-noise-measurement/00_audit.py
      label: Schema-only audit of on-disk L2 arrays and headers for programs 1018 and 1006 (no pixel values read)
    - path: findings/code/roman-lmc-1018-1006-detector-pixel-noise-measurement/00_pilot_coverage.py
      label: Catalogue-only coverage pilot sizing the crowded-field mask before the rules freeze (no pixel values read, no noise statistic)
    - path: findings/code/roman-lmc-1018-1006-detector-pixel-noise-measurement/01_manifest.py
      label: Frozen sample manifest from the 1018 exposure index and the 1006 visit list
    - path: findings/code/roman-lmc-1018-1006-detector-pixel-noise-measurement/02_measure.py
      label: Range-read L2 cal (data, dq, dq2, err, var_poisson), crowded pixel-halo and core masks plus persistence discs, residual-clipping block-detrended and pair-difference estimators in both mask tiers, shuffle and synthetic controls, row/col bands (single gated worker)
    - path: findings/code/roman-lmc-1018-1006-detector-pixel-noise-measurement/03_planted.py
      label: Planted white, smoothed and crowded synthetic fields through the identical estimator
    - path: findings/code/roman-lmc-1018-1006-detector-pixel-noise-measurement/04_summary.py
      label: Per-detector, per-program/filter, band, 1018 epoch-stability and permutation summaries, scaling correlations, anomalies and figures
    - path: findings/code/roman-lmc-1018-1006-detector-pixel-noise-measurement/05_make_entry.py
      label: This entry, tables bundle and figure sizing checks
    - path: findings/code/roman-lmc-1018-1006-detector-pixel-noise-measurement/l3io.py
      label: HTTP range reader for public ASDF products (copied from the shared project code)
    - path: findings/code/roman-lmc-1018-1006-detector-pixel-noise-measurement/RULES.md
      label: Dated frozen rules written before any noise value was computed, including the crowded-field mask adaptation, pilot outcome, epoch-stability rules and planted criteria
    - path: findings/code/roman-lmc-1018-1006-detector-pixel-noise-measurement/RULES_AMENDMENT_1_2026-12-14.md
      label: Dated timing-mechanics amendment (1018 sampled exposures 5 to 3 per epoch) written from elapsed-time log lines only, before any aggregate, with the first 3 frames discarded
    - path: findings/code/roman-lmc-1018-1006-detector-pixel-noise-measurement/run_all.sh
      label: Command order; the measurement worker runs only through the load-gated launcher
    - path: findings/code/roman-lmc-1018-1006-detector-pixel-noise-measurement/run_gated.sh
      label: Load-gated launcher for the single measurement worker (wait at load 40 or above, never start at 48 or above)
    - path: findings/code/roman-lmc-1018-1006-detector-pixel-noise-measurement/tables.txt
      label: Pilot, sample, per-frame selected columns, per-program/filter, tier, 1018 epoch, per-detector, band, control, scaling, planted and anomaly tables
  data_inputs: "Public Roman bucket L2 _cal.asdf (data, dq, dq2, err, var_poisson blocks by HTTP range request; no frame retained on disk) and L4 _cat.parquet per detector-exposure, programs 1018 and 1006, including the preceding-exposure catalogue used only for the persistence mask"
---

# Roman commissioning: WFI detector pixel noise and lag-1 correlation in the crowded LMC fields 1018 and 1006

## What is measured

The noise covariance at pixel scales in source-masked regions of the
crowded LMC fields, per detector and per program: the 128-pixel
block-detrended robust pixel sigma, neighbouring-pixel (pair-difference)
sigma, and lag-1 (and lag-2, diagnostic) row and column correlations,
tabulated per detector, per row/column band, and per program/filter/
exposure-time group. Two mask tiers are reported on the same frames: a
primary pixel-halo mask adapted to crowding and a core-only sensitivity
mask. For program 1018 the per-detector estimators are compared between
its two F146 stare epochs 12 days apart (epoch stability). This is
distinct from muse_readnoise (PR1084, programs 1049/1062/1084 deep
fields, blank-sky masks; not re-measured here), from muse_skybg (scalar
sky levels), from muse_diffusebg (large-scale fluctuation power), and
from muse_lmcskyflat (large-scale post-plane sky-flat residual patterns
in the same programs; a mean-pattern observable, not pixel-scale
covariance). No novelty duplicate was found (novelty gate in RULES.md:
Skydex index, skydex_repo findings, gh PR titles searched 2026-12-14;
only PR1084 matches read-noise).

## Audit outcome and estimator choice (frozen in RULES.md)

On-disk L2 cal products retain data, dq, dq2, err and var_poisson at
4088x4088 per detector-exposure, plus amp33/border-reference arrays with
no documented amplifier mapping to the cal grid (schema audit in
00_audit.py, no pixel values read). The deep-field arcsec disc radii mask
100% of pixels on pilot LMC catalogues (67000-171445
source rows per detector in the pilot), so blank-sky masking is
impossible in these fields: the frozen adaptation masks catalogue cores
and pixel-scale halos (primary tier by magnitude; the pilot halo mask
masked 0.296-0.484 of pixels with about
100% of 128-px blocks at >=25% coverage, core sensitivity tier beside
it), plus the preceding-exposure persistence discs at pixel radii, and
replaces global raw clipping with clipping on 128-pixel block residuals
so crowding gradients are not clipped as if they were sources. Within
each exposure, block-median detrending and 1-pixel differencing cancel
large-scale structure without cross-exposure alignment; cross-exposure
same-sky differences are not used (1006 pointings differ between
exposures, and the 1018 epochs differ by a 12.8 deg roll change). Row and
column bands are spatial bands only; no per-amplifier statement is made.

## Method in brief (frozen 2026-12-14 in RULES.md)

- Sample: program 1018 F146 stare (66.41188 s, quality OK), epochs
  2026-11-17 and 2026-11-29/30, 3 sampled exposures per epoch (first,
  middle and last after dropping each epoch's first exposure; reduced
  from 5 by the dated timing-mechanics Amendment 1, before any
  aggregate), all 18 detectors;
  program 1006, 8 imaging filters, first exposure after dropping the
  first of each filter-date on the earliest (2026-11-09) and latest
  (2026-11-10) dates, 18 detectors earliest tier and a frozen
  6-detector subset latest tier (300 detector-exposures in total).
  The 1006 visit list carries no quality flag (stated limitation).
- Masking (primary): finite, dq=dq2=0, catalogue bbox+1 and pixel-halo
  discs (40/25/15/9/5/3 px by magnitude), persistence discs (9 px for
  preceding m<17, 5 px for 17<=m<19), then two 5-sigma robust clipping
  passes on 128-px block residuals with block medians recomputed. Core
  tier: bbox+1 and 3-px discs for every catalogue source, same clipping
  path. Blocks kept at >=25% usable coverage and >=1000 usable pixels.
  Trails are not explicitly masked.
- Units: per-frame conversion_megajanskys to nJy/arcsec^2. err converted
  by the same factor, var_poisson by its square.
- Estimators: on the 3968x3968 trimmed grid, 128-px block medians are
  subtracted; sigma_hp is the robust sigma of the residuals; lag-1/2
  Pearson correlations and robust pair-difference sigmas use same-block
  neighbouring pairs; 8 row bands and 8 column bands repeat the lag-1
  estimators (primary tier). Pipeline comparison: median err, median
  var_poisson and the paired median (err^2 - var_poisson) over usable
  pixels.
- Controls in the same pass: shuffled-pixel null, synthetic white
  Gaussian field at the measured sigma_hp, detector-label permutation
  null (999 shuffles, summary stage), 1018 epoch-label permutation null
  per detector, tier/epoch splits, core-vs-primary mask rung, and the
  planted test (03_planted.py) run before the measurement worker.

## Results

Per-program/filter medians (full tables in tables.txt):

- 1006 F062: exptime 66.41 s, median level 5.43e+03, sigma_hp 1.58e+03, sigma_hp_core 1.59e+03, rho_row 0.4106, rho_col 0.3989 (nJy/arcsec^2 unless stated)
- 1006 F087: exptime 66.41 s, median level 7.08e+03, sigma_hp 2.23e+03, sigma_hp_core 2.3e+03, rho_row 0.4561, rho_col 0.4532 (nJy/arcsec^2 unless stated)
- 1006 F106: exptime 66.41 s, median level 8.24e+03, sigma_hp 2.51e+03, sigma_hp_core 2.63e+03, rho_row 0.5001, rho_col 0.493 (nJy/arcsec^2 unless stated)
- 1006 F129: exptime 66.41 s, median level 8.32e+03, sigma_hp 2.57e+03, sigma_hp_core 2.73e+03, rho_row 0.5449, rho_col 0.5427 (nJy/arcsec^2 unless stated)
- 1006 F146: exptime 60.09 s, median level 8.5e+03, sigma_hp 2.19e+03, sigma_hp_core 2.35e+03, rho_row 0.65, rho_col 0.6523 (nJy/arcsec^2 unless stated)
- 1006 F158: exptime 66.41 s, median level 9.05e+03, sigma_hp 2.86e+03, sigma_hp_core 3.06e+03, rho_row 0.579, rho_col 0.5771 (nJy/arcsec^2 unless stated)
- 1006 F184: exptime 66.41 s, median level 9.86e+03, sigma_hp 3.39e+03, sigma_hp_core 3.59e+03, rho_row 0.5274, rho_col 0.5246 (nJy/arcsec^2 unless stated)
- 1006 F213: exptime 66.41 s, median level 3.24e+04, sigma_hp 3.91e+03, sigma_hp_core 4.06e+03, rho_row 0.4042, rho_col 0.4 (nJy/arcsec^2 unless stated)
- 1018 F146: exptime 66.41 s, median level 8.49e+03, sigma_hp 2.14e+03, sigma_hp_core 2.3e+03, rho_row 0.6581, rho_col 0.6618 (nJy/arcsec^2 unless stated)

Pooled over good frames, the median lag-1 correlation is
0.5704 (rows) and
0.5701 (columns), against a
shuffled-pixel median of 3.796e-05 and a synthetic-white median of
2.257e-05; the synthetic-white pair-difference ratio recovers the input
sigma (see controls in tables.txt). The median core-only sigma_hp is
2.43e+03 nJy/arcsec^2 against 2.31e+03 for the
primary halo mask (median ratio 1.056), so the mask rung is
tabulated per frame and per group rather than assumed negligible.
The planted test passes all four frozen criteria (white: rho near zero and pair ratio near 1; smoothed: rho above 0.25; crowded-white with 1500 injected stars: sigma recovered within the frozen 0.8-1.25 band and rho within 0.15; crowded-smoothed: rho above 0.25; planted section in tables.txt). The measured lag-1 correlations (per-group medians
0.40-0.66) are far above the deep-field PR1084 values (0.04) at the same
estimator and above the planted crowded-white case (rho near zero), so
they are reported as crowding-contaminated envelopes: residual PSF-wing
flux beyond the halo radii and uncatalogued faint-star flux in nominally
masked pixels are correlated at lag 1 and dominate over any
pipeline-introduced correlation. The planted pass does not certify the
real field crowding-clean, because the planted stars are Gaussians of
sigma 0.9 px masked at radii keyed to their injected peaks, whereas the
real PSF wings and the uncatalogued faint population extend further.

Program 1018 epoch stability: the pooled median sigma_hp ratio
epochB/epochA is 0.951 (full pooled epoch table in
tables.txt). Per-detector within-exposure-normalised epoch medians differ
by a median of 0.02007 across the 18 detectors (12
positive): detectors flagged epoch-unstable under the frozen 10% paired
rule (E2): none; flagged date-unstable under the frozen epoch-label
permutation rule (D1): none. Within-epoch trends of the per-exposure
sigma_hp median against sampled-exposure order are tabulated descriptively
(D2 in tables.txt). The two epochs are the same pointing regime at a
12.8 deg different roll, so a detector-fixed noise property repeats in
detector coordinates while sky-fixed crowding structure rotates; the
normalised per-detector comparison is the frozen diagnostic, and the
absolute pooled ratio also carries any epoch change in sky level, which
is tabulated beside it.

Detectors flagged anomalous under the frozen pooled rule
(within-exposure normalised median deviating >10% and spread above the
permutation-null 99th percentile): wfi03, wfi04, wfi07, wfi08, wfi09, wfi11. These flags are
descriptive only: in the LMC each detector tile sits at a different
crowding level and each 1006 pointing places different sky on a detector,
so a flagged detector is not attributed to hardware. Frame-level
robust-z>5 anomalies within program/filter/tier groups are listed as
observed values in tables.txt, with per-detector mask coverage in the
per-detector table.

The pipeline comparison (median err / measured global sigma =
0.4438) is outside the frozen 0.8-1.25 band, so the err/var_poisson comparison is reported as unit-inconsistent and no read-noise decomposition is claimed from it. In these crowded fields the
measured global sigma is inflated by the residual source flux discussed
above, while the pipeline err model does not include uncatalogued-star
flux, so a ratio well below unity is expected under crowding and is not
interpreted as a unit error on its own; under the frozen verdict no
read-noise decomposition is claimed from it regardless. Implied excess
sigmas from err^2 - var_poisson are tabulated per frame regardless; they
are a pipeline-model comparison, not a direct electronic read-noise
measurement from pixels, and are reported only under the units verdict
above.

Scaling is reported descriptively: the group-median correlation of
sigma_hp with sqrt(level/exptime) is r = 0.8143 over the
9 program/filter groups (exposure times here take only the
values 60.08694 s and 66.41188 s, so the leverage is mostly filter and
program contrast, not exposure time). Photon noise and unresolved-star
flux raise the masked-pixel sigma in surface-brightness units with the
same estimator, and LMC crowding varies by filter, pointing and tile, so
this correlation alone does not separate photon noise from read noise;
no decomposition is claimed from scaling alone.

## Limitations and not checked

- The total pixel sigma contains sky photon noise (and dark), flux from
  unresolved or uncatalogued faint stars and PSF wings beyond the frozen
  masks, and any read noise and pipeline-introduced correlation. It is
  not equated with electronic read noise anywhere in this entry.
- Blank sky does not exist in these fields at deep-field mask radii
  (pilot coverage in RULES.md and tables.txt: the PR1084 mask masks
  100% of pilot pixels): the primary mask leaves the least-crowded
  pixels and blocks at >=25% coverage, which selects against the densest
  tiles. Per-frame mask fractions, kept-block counts and per-detector
  coverage are tabulated so the selection can be audited, and the
  core-only tier bounds the mask choice on the same frames.
- Per-detector differences are confounded by LMC crowding structure and,
  in 1006, by different pointings per filter; no hardware attribution is
  made from them. The 1018 epoch comparison is within-detector paired,
  but the absolute pooled epoch ratio also reflects any sky-level change
  between epochs. With 3 sampled frames per detector per epoch (Amendment
  1), the D1 epoch-label permutation null is coarse (the observed
  labelling is frequently itself the most extreme of the 3-vs-3 labelings,
  so its 99th percentile equals the observed statistic for most
  detectors); the E2 paired normalised differences and the pooled E1
  medians are the primary epoch readouts, and D1 is reported for
  completeness with that resolution stated.
- No amplifier geometry is documented in the on-disk headers, so row and
  column bands are spatial diagnostics only. The amp33 and border
  reference-pixel arrays are inventoried in the audit but not measured.
- Cross-exposure difference imaging of the same sky at the same detector
  pixels was not used (1006 pointings differ; 1018 epochs differ in roll).
  The 1006 visit list has no quality flag, so no quality screen was
  applied there (the dropped-first guard of the frozen sample is the
  mechanical mitigation for first-exposure effects).
- Satellite trails are mitigated only by clipping and coverage cuts.
  The persistence mask covers preceding bright sources at pixel radii;
  in the 1018 stare the preceding exposure is the previous stare frame
  at essentially the same pointing.
- err and var_poisson are float16; quantization at the median level is
  small compared with the frame-to-frame spread but is not modelled.
- L3 coadd pixels were not re-measured; implications for coadd noise
  floors are limited to the L2 per-exposure covariance measured here.
- Programs beyond 1018/1006 were not measured (PR1084 and the wave-27/28
  sibling read-noise entries cover their own programs).
- No candidate source, and no astrophysical population, is claimed.

## Reproduction

`sh code/muse_lmcreadnoise/run_all.sh` rebuilds the manifest, planted test,
gated measurement, summaries, figures and this entry from the public
bucket; raw frames are read by range request and not retained. The
staged tables bundle contains the pilot, sample, per-frame selected
columns, and all summary tables; the full frames/bands tables are rebuilt
by 02_measure.py.
