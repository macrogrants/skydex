# muse_readnoise - detector read-noise / pixel correlated-noise census - FROZEN RULES

Frozen 2026-12-13, BEFORE any pixel-noise sigma, lag correlation, err or
var_poisson value was computed for this search. No noise property of the
analysis sample had been looked at when this file was written.

Read at freeze time: AGENTS_COMMON.md (newest gate 2026-12-12 04:45 UTC:
start a worker only while 1-min load <27, nothing at >=32, 1 core kept free
for the user; this brief is stricter: 1 worker), progress-muse.md,
code/muse_skybg/RULES.md + Amendments 1-3 and its HANDOFF (scalar sky levels,
PR 921), code/muse_diffusebg/RULES.md (large-scale fluctuation power vs
scale, wave 14, still running; distinct estimator and question).

## Novelty gate (checked first, 2026-12-13)
- Skydex index (work/skydex_index/findings.csv, roman_programs.csv):
  grep -i "read.?noise|correlated.?noise|noise.?census|pixel.?to.?pixel|lag-1"
  => NO hit.
- gh PR titles (macrogrants/skydex, in:title): "read-noise", "read noise",
  "correlated-noise", "correlated noise", "noise-census", "sky-background",
  "diffuse" => no read-noise/correlated-noise PR (sky-background/diffuse
  title searches also returned no PR921 title hit under in:title, but PR921
  is documented in progress-muse.md and treated below as the neighbour).
- code/muse_* (*.md, *.py): grep -i -l "read.?noise|correlated.?noise"
  => no file. No muse_readnoise folder existed.
Nearest neighbours, explicitly NOT duplicates:
- muse_skybg (PR921): scalar median SB level, one global robust pixel sigma
  and a 128-px plane gradient per detector-exposure. No lag correlation, no
  within-block detrended pixel sigma, no pair-difference estimator, no
  per-detector noise table normalised within exposure, no err/var_poisson
  comparison. This search measures the pixel-scale covariance that the
  skybg scalar sigma summarises without decomposition.
- muse_diffusebg (wave 14): binned variance vs block width 1..256 px after
  plane detrending per scale - large-scale residual fluctuation power.
  This search is lag-1/small-scale covariance and pair differences; the
  128-px detrending here removes, rather than measures, large scales.
STOP condition (duplicate) is NOT triggered.

## Audit outcome (schema only, before freezing; no data values computed)
Pilot (00_audit.py, header/schema only) on one 1049 F062 and one 1084 F158
L2 _cal.asdf:
- Arrays present per detector-exposure (4088x4088): data (float32), dq, dq2
  (uint32), err (float16), var_poisson (float16), chisq, dumo (float16);
  plus amp33 ([nread,4096,128] uint16; nread 5 in the 60 s frame, 15 in the
  601 s frame) and border_ref_pix_* arrays. No var_rnoise array in L2.
- Header carries exposure_time, conversion_megajanskys, pixel_area; CRDS
  log lines name gain/readnoise reference files used in processing, but no
  per-amplifier mapping of the 4088x4088 cal grid is documented in the
  header, and no other muse_* code documents an amplifier geometry.
  => Per-amplifier claims are NOT supported on-disk. Row bands and column
  bands (8 each) are reported as spatial bands only, never as amplifiers.
- Estimator choice (justification frozen here): primary = within-exposure
  estimators. (a) 128-px block-median detrended robust sigma and
  neighbouring-pair differences need no cross-exposure alignment and cancel
  large-scale sky structure (block median / 1-px differencing). (b) The
  frozen sample pairs earliest/latest dates whose pointings differ
  (mosaic/dither), so same-sky cross-exposure pixel differences do not exist
  for this sample without resampling; within-visit triplets are dithered,
  so a detector-pixel difference there mixes sky structure displaced by the
  dither. Cross-exposure differences are therefore NOT used as primary;
  the pair-difference estimator within each exposure is the supported
  substitute, and the limitation is stated in the entry.
- err/var_poisson ARE retained, so a secondary pipeline comparison is
  supported: median err, median var_poisson and the paired median
  (err^2 - var_poisson) over usable pixels, converted with the same
  per-frame factor as data. Units check frozen: per-frame ratio
  median_err_SB / sigma_global_SB is tabulated in aggregate; if it is not
  near unity the err comparison is reported as unit-inconsistent and no
  read-noise decomposition is claimed from it.

## Question and claim discipline
Per-detector (and per-row/column-band) pixel-to-pixel robust sigma in
source-masked blank regions, lag-1 row/column correlation, and scaling with
filter/exposure time, in programs 1049/1062/1084. Instrumental
measurement/limits ONLY. NO astrophysical population claim. No claim that
the total pixel sigma equals electronic read noise: in blank sky pixels it
contains photon noise from sky (+dark) and any pipeline-introduced
correlation. The err/var_poisson comparison is the only read-noise
decomposition attempted, and only under the frozen units check above.
Anomalous detectors/filters/exposures are reported as observed values
under frozen flags, not attributed to a hardware cause.

## Sample (frozen algorithm; same design as muse_skybg/muse_diffusebg subset)
Programs 1049, 1062, 1084 only (1018 excluded for the skybg Amendment 2
reason: frozen disc mask leaves ~no usable pixels). Per imaging filter in
data/index/exposures_<prog>.csv (PRISM excluded): first quality-OK exposure
on the earliest date and first quality-OK exposure on the latest date for
that filter. Detectors: earliest-date all 18 (wfi01..wfi18); latest-date
subset wfi01,wfi04,wfi07,wfi10,wfi13,wfi16. Expected 312 detector-exposures,
26 exposures (1049: 2 filters x60.09 s; 1062: 6 filters, 306.76 s except
F184 407.96 s; 1084: 5 imaging filters, 294.11 s except the first F158 date
at 600.87 s - exptime always taken from the index/header per exposure, never
assumed per filter). Manifest script lists deviations; none patched silently.

## Units (frozen; skybg Amendment 3)
SB [nJy/arcsec^2] = data_cal * conversion_megajanskys * 1e15/206264.806^2,
per frame. err converted by the same factor; var_poisson by factor^2.
Raw-frame exptime and conversion tabulated per frame. Pixel scale
0.1092 arcsec/px (mask radii only).

## Masking (frozen; identical to muse_diffusebg)
1. data finite; 2. dq==0 and dq2==0;
3. outside L4 catalogue mask: disc per source by AB mag from psf_flux
   (m<17:20, <18:12, <19:8, <20:5, <21:3, <22:2, <24:1.2, else 0.8 arcsec)
   UNION bbox expanded by 2 px;
4. persistence: 2.0 arcsec discs around m<19 sources in the L4 catalogue of
   the immediately preceding exposure of the same program on the same
   detector (largest start before this exposure, any filter; if unfetchable,
   flag persist_unknown, no discs, frame stays). Added-pixel count recorded.
5. Two symmetric robust clipping passes (median +/-5*1.4826*MAD, recomputed).
Satellite trails not explicitly masked (stated limitation; clipping +
coverage cuts are the mitigation).
BADQ (frozen): frac_base<0.20 or kept 128-px blocks<100 => listed, excluded
from group medians. No frame excluded for its noise value.

## Estimators (frozen)
Trim to 3968x3968 (=31x128 blocks/side) for all block/pair estimators.
Block = 128x128 px tiles from origin. Block kept if usable coverage>=0.50
and n>=1000 usable px. Block median and block robust sigma per kept block.
Residual r = pixel - its block median.
Per frame PRIMARY quantities:
- sigma_global: 1.4826*MAD of clipped usable pixels (whole detector, SB) -
  the skybg-comparable scalar.
- sigma_hp: 1.4826*MAD of r over usable pixels in kept blocks.
- sigma_blockmed: median over kept blocks of block robust sigma.
- Lag-1 row (col): neighbouring pairs at offset +1 in x (y), both usable,
  same block. Pearson rho_row/rho_col on r pairs; and pair-difference
  robust sigma sigma_diff = 1.4826*MAD(r2-r1)/sqrt(2);
  rho_fromdiff = clip(1 - sigma_diff^2/sigma_hp^2, -1, 1) using robust
  sigmas (reported alongside Pearson, labelled as robust-sigma based).
- Lag-2 row/col: same at offset +2 (diagnostic): rho2, sigma_diff2.
- Bands: 8 row bands and 8 column bands over the trimmed grid (496 px
  each): per band sigma_hp, rho_row, rho_col, sigma_diff_row/col (bands.csv).
- Pipeline comparison: err_med_SB, sqrt(median var_poisson)_SB,
  excess_var_paired = median(err_cal^2 - var_poisson_cal)*factor^2 over
  usable pixels, implied_excess_sigma = sqrt(max(excess_var_paired,0))
  signed variance kept as a column. Secondary only (units check above).
Aggregation: medians/MADs over frames per program/filter (and tier split),
per detector (normalised within exposure for earliest tier), never pooled
pixels. Scaling reported descriptively per program/filter: median
sigma_hp/sigma_diff/rho vs exptime and vs median level, plus correlation of
group medians with sqrt(level/exptime) computed in summary; no physical
read+photon decomposition claimed from the scaling alone.

## Controls (frozen; computed in the same pass)
C1 Shuffled-pixel null: r values permuted among usable kept-block positions
   (seed 20261213+17*frame_index+1), identical lag-1/diff estimators.
   Frozen expectation: |rho| must vanish (~0); real rho is credited only
   where it exceeds shuffle by the reported amounts.
C2 Synthetic white Gaussian field: Normal(0, sigma_hp) on the same usable
   positions (seed +2), identical estimators. Expectation: rho~0 and
   sigma_diff ~= sigma_hp (recovery of the input sigma within 5% in median).
C3 Detector-label permutation null (summary stage, table-level): within
   each program/filter/tier group, detector labels shuffled among frames
   999x (seed 20261213); null distribution of the spread (std of per-detector
   medians / group median) for sigma_hp and rho_row. Observed per-detector
   spread is reported against this null; a detector is flagged anomalous
   only if its within-exposure-normalised median ratio deviates >10% from 1
   AND the observed spread exceeds the 99th percentile of the permutation
   null. Flags are descriptive.
C4 Planted synthetic through the identical estimator (03_planted.py,
   before the real run in run_all): (i) white-only field sigma=300 must give
   |rho_row|,|rho_col| <=0.05 and sigma_diff/sigma_hp in [0.9,1.1];
   (ii) separable-smoothed field (white 300 convolved [1,2,1]/4 in both axes,
   applied twice) must give rho_row>0.25 and rho_col>0.25 and
   sigma_diff/sigma_hp <0.9, with its shuffled version |rho|<=0.05.
   Failure of (i) or (ii) voids any correlation claim and is reported.
C5 Earliest/latest tier split per program/filter tabulated side by side.

## Anomaly flags (frozen, descriptive only)
Frame: robust |z|>5 within its program/filter group (median/MAD over frames)
for sigma_hp or rho_row. Detector: C3 rule above. Filter/exposure scaling
outliers are read from the per-program/filter table, not flagged ad hoc.

## Machine discipline
1 computing worker (this brief overrides the wave cap). Check 1-min load
before launch: start only if <27, launch nothing at >=32, keep >=1 core free.
nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR_NUM_THREADS=1 in shell and at
top of every script before numpy import. No process >20 GB. Range reads
only; no frames/catalogues retained. Gated launcher re-reads load at launch.

## Deliverables
00_audit.py (schema audit), 01_manifest.py, 02_measure.py (frames.csv,
bands.csv), 03_planted.py (planted.csv/log), 04_summary.py (per-detector,
per-program/filter, detector-permutation, scaling tables + 2 figures,
<=150KB each, every panel viewed), 05_make_entry.py (draft entry with
claim:, reproduce: naming EVERY staged code file, images.figure),
run_all.sh, run_gated.sh, l3io.py copy. Draft staged <=95 files, <4 MB,
<=500KB/file, <=150KB/image; stage script enforces limits and the
leftover-path test (if-grep form), planted-bad-file dry run must trip it;
offline validator (skydex_repo/scripts/check_finding.py) exit 0 on the
scratch staging. HANDOFF.md in work/muse_readnoise/ kept current.
Credit exactly: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by
Muse Ember 1.1 (AI agent) on the public products".
