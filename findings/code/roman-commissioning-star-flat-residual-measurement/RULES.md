# muse_starflat RULES -- frozen BEFORE any star-flat residual measurement

Date frozen: 2026-12-13 (UTC, kurn clock at write time).
Written after novelty check and schema/count/position-spread audit only
(code/muse_starflat/00_audit.py -> work/muse_starflat/audit_schema.txt;
00b_position_audit.py -> work/muse_starflat/audit_position.txt).
No magnitude offset, bin median, gradient, or residual statistic had been
computed for any star/exposure/detector/bin at freeze time. Later changes
only by dated amendment with reason; no amendment may widen a flag threshold
after results.

## Step-zero choice (frozen): catalogue level, not pixel stamps
Justification from the audit: the on-disk Level-4 detection tables for all
three programs carry both a stable star id (`lab`) and per-detection detector
pixel coordinates (`x_psf`, `y_psf`, `det`, `ie`, `epoch`, `filt`) for every
row. Repeat groups (same star, same epoch/filter, >=3 kept detections) move
by large detector distances between exposures: median (max-min) position
range is about 1930 x 2150 px in 1049, about 540 x 540 px in 1062 (dither
steps, 94% of groups cross an 8x8 bin boundary), and about 1900 x 1940 px
in most 1084 epoch/filter blocks (one block, 1084 epoch 8 F158, has zero
range and is therefore uninformative -- it is excluded by the crossing
requirement below, not by hand). Because catalogue fluxes are already
flat-corrected by the pipeline, the catalogue-level residual
S(detector, position) is exactly the quantity in the brief: what sensitivity
structure remains after the pipeline flat, as seen by point-source fluxes.
Pixel stamps would measure the same residual with far fewer stars and are
not the feasible path. Pixel level is therefore NOT used; this is stated
in the entry as a scope limit, not discovered after the fact.

## Novelty gate (checked first, 2026-12-13) -- PASS
- No code/muse_starflat, work/muse_starflat, skydex/muse_starflat existed
  at start. Grep of skydex_repo/findings and code/muse_*/RULES.md for
  star-flat / flat-field residual / spatial sensitivity: no measurement.
- muse_zpdrift (PR1046): per-exposure median offset vs star-group median
  fitted against TIME per detector/filter (within-visit zeropoint drift).
  Detector-median only; within-detector position explicitly untested.
  Boundary, not duplicate: this task removes per-exposure-detector medians
  and measures the POSITION dependence inside each detector.
- muse_photrepeat (PR1017): consecutive-pair scatter vs psf_flux_err by
  mag/filter/detector. No position binning, no sensitivity map. Boundary.
- muse_skyslope (PR1054): sky-background plane slopes in L2 pixels
  (additive nJy/arcsec^2 background), not multiplicative point-source
  sensitivity. Boundary.
- muse_zpconsist (PR864): per-detector median colour/single-filter offsets
  across epochs (detector medians). Its handover states "within-detector
  spatial terms untested". This task is that untested term.
Measurement only. No candidate/source claimed; no recalibration beyond the
measured residuals is claimed.

## Question (frozen)
After removing each star's mean magnitude and each exposure-detector median
zeropoint, is there residual per-detector spatial sensitivity structure
S(det, x-bin, y-bin) in the pipeline-flat-corrected catalogue fluxes of
1049/1062/1084? Deliver amplitude maps / limits per detector and filter:
overall RMS, large-scale gradient (peak-to-peak), and small-scale residual
RMS after the gradient plane.

## Samples (frozen, on-disk only, no bucket downloads)
- 1049 COSMOS: read-only work/pm/cosmos/roman_det.parquet (mag column) +
  exposures.csv. 48 exposures, epochs 0-2, filters f062/f158.
- 1062 EDFS: read-only work/ucd/edfs1062/det.parquet (psf_flux) +
  exposures.csv. 96 exposures, epochs 0-1, 6 filters.
- 1084 PFAC: read-only work/ucd/p1084_p00/det.parquet + exposures.csv.
  250 exposures, epochs 0-10, filters f087/f106/f129/f158/f184.
- If a frozen sample lacks a required column it is reported unmeasurable
  with schema printed; no substitute sample is invented.

## Star sample (frozen)
Detection cuts, all programs:
- sn >= 20; psf_flux > 0 / mag finite; x_psf, y_psf in [0, 4088).
- is_extended == False; psf_flags == 0; edge >= 20 px.
- NO image_flags cut (OTHER_BAD_PIXEL lesson); fraction kept with
  image_flags != 0 reported per program.
- Magnitude AB = 31.4 - 2.5*log10(psf_flux_nJy), or the 1049 mag column.
- Star group = (program, epoch, filt, lab) pooled over detectors/exposures,
  >= 3 kept detections; group-median magnitude in [17, 22] (the <17
  saturation regime measured by muse_photrepeat is excluded; >22 too faint
  for millimagnitude map medians at these counts -- frozen bright window,
  as zpdrift/zpconsist).
- A star is CROSSING in a block if its kept detections occupy >= 2 distinct
  (det, bin8) cells. Only crossing-star detections identify S (see
  degeneracy); per-bin counts n_cross are reported for every bin.
- Median/mean estimators only in aggregate; no per-star variability cut
  (would bias a sensitivity measurement). Clipping rule below is frozen.

## Position binning (frozen)
Primary: 8 x 8 bins per detector, width 511 px (4088/8), xb = min(7,
int(x_psf//511)), likewise yb; bin8 = xb*8+yb.
Sensitivity: 4 x 4 bins, width 1022 px, same solve.
Detector pixel coordinates are the catalogue x_psf/y_psf (0-based as stored).

## Estimator / degeneracy handling (frozen)
Per independent block B = (program, epoch, filt):
    mag_i = M_star(i) + Z_(ie,det)(i) + S_(det,bin)(i) + noise
solved by alternating group-MEAN updates (numpy bincount), starting
Z = S = 0, up to 40 iterations, stopping when the largest |change in S|
is < 1e-6 mag:
  M_star  = mean over star detections of (mag - Z - S)
  Z_ie,det = mean over cell detections of (mag - M - S)
  S_det,bin = mean over cell detections of (mag - M - Z)
Degeneracies, handled exactly as follows:
  (a) Detector median absorbed: after each S update, for each detector the
      count-weighted mean of S over its bins is subtracted from S and added
      to every Z of that detector. S therefore has zero weighted mean per
      (block, detector); the detector median-level sensitivity is in Z/M,
      never in S. Maps are quoted relative to their detector mean.
  (b) Exposure-detector zeropoint: Z is free per (ie, det), so any
      per-exposure common-mode (including the time drift of PR1046 and
      per-exposure detector medians of PR864) is absorbed before S is read.
  (c) Star mean: M is free per (epoch, filt, lab), so a star's average
      sensitivity over the bins it visits is absorbed; S is identified only
      by stars that move between bins/detectors (crossing stars). Bins with
      n_cross = 0 are unidentifiable and given zero weight everywhere.
  (d) Overall level: count-weighted mean of Z over the block is subtracted
      into M each iteration.
Robust refit (frozen, one pass): after the first solve, residuals
r = mag - M - Z - S; block sigma = 1.4826*MAD(r); detections with
|r| > 5*sigma are dropped (fraction reported per block) and the solve is
repeated from Z = S = 0 on the survivors. All reported maps come from the
refit. Variability/blend outliers are thus clipped symmetrically; the same
clip applies to every control and planted run.
Per-bin error (frozen): SE_bin = 1.2533 * sigma_block_resid / sqrt(n_cross),
sigma from the refit residuals of the block; n_cross = 0 => SE infinite.
Pooled map per (program, filt, det): inverse-variance weighted mean of the
block S values over epochs (weights 1/SE_bin^2), then re-centred to zero
count-weighted mean over bins using pooled n_cross as weights. Pooled
(global) RMS/gradient summaries use the same weights.
Gradient vs small scale (frozen): per pooled (or block) det map, weighted
least-squares plane S ~ a + bx*u + by*v over bin centres, u = (xb-3.5)/3.5
in [-1,1] (8x8; (xb-1.5)/1.5 for 4x4). Report bx, by (mag per half-width),
plane peak-to-peak = max-min of the plane over the bin centres, and
residual RMS after the plane (small-scale structure). Also report weighted
RMS of S about 0, and range (max-min bin value).

## Measurability and flag rule (frozen)
A pooled (program, filt, det) map is MEASURABLE iff every one of the 64 bins
has pooled n_cross >= 10 and the median bin pooled n_cross >= 30.
A block (program, epoch, filt, det) map is used for epoch-repeatability
only if its median bin n_cross >= 10.
A measurable pooled map is FLAGGED (residual structure detected) iff ALL:
  1. weighted RMS_S > 0.005 mag (about 0.5% photometry; frozen amplitude
     floor, half the 0.01 mag class -- continuous RMS is reported for
     every map regardless of the label);
  2. RMS_S > 2 x the median position-shuffle RMS for the same
     (program, filt, det) (control 1);
  3. split-half reproducibility for its (program, filt): correlation of
     pooled half-maps (control 2) >= 0.5.
Flag counts are reported with and without rule 3. Everything not flagged
is reported as a measured amplitude / limit with its SE. No flag is a
candidate; flags are systematic-effect measurements.

## Controls (frozen, all computed and reported)
1. Position-shuffled null: within each block and each (ie, det) cell,
   permute the bin8 assignment among that cell's kept detections (seed
   20261213, 10 realisations, whole pipeline rerun per realisation).
   This preserves star, exposure, detector, magnitudes and per-cell bin
   counts, and destroys only the star-position link. Report per
   (program, filt, det) the median and max shuffle RMS and the pooled
   ensemble median RMS shuffle vs real.
2. Split-half stars: lab-parity halves (lab % 2), full solve per half,
   pooled maps per (program, filt); report flattened map correlation over
   det x bin cells with pooled n_cross >= 5 in both halves, RMS of each
   half, and RMS of the half-difference.
3. Epoch repeatability: pairwise correlations of block maps per
   (program, filt, det) over bins measurable in both blocks; report median.
4. Per-detector leave-out: ensemble RMS (over all measurable pooled maps
   of a program) recomputed leaving out each detector in turn; report the
   range. No single detector may drive the ensemble claim.
5. Planted recovery: add to mags of one frozen-choice block the known
   pattern S_add = 0.010*u_x + 0.0075*((xb % 2)*2 - 1) mag (gradient
   peak-to-peak 0.020 mag, alternating-column small scale RMS 0.0075 mag),
   where the block is 1084 epoch 9 filt f158 if present in the kept sample,
   else the first block in sorted (program, epoch, filt) order. Rerun the
   identical solve on that block; report recovered plane peak-to-peak,
   post-plane residual RMS, and map correlation vs S_add.
   Null plant: add exactly 0 to 1062 epoch 0 f062 (same fallback rule);
   report its recovered RMS.
6. 4x4 sensitivity: identical solve with 4x4 bins; report pooled RMS and
   gradient amplitudes alongside the primary 8x8 numbers.

## Caveats (frozen statements)
- S is relative to each detector's weighted bin mean (degeneracy a); an
  all-detector common gradient in sky coordinates cannot be separated from
  per-detector gradients here and is not claimed.
- 1062 dither steps (~540 px) cross 8x8 bins only marginally: 8x8 maps in
  1062 measure mostly adjacent-bin contrast; the 4x4 sensitivity solve is
  the check, and a 1062 8x8 null does not bound smooth large-scale terms
  better than its gradient fit states.
- Epoch 8 F158 in 1084 has no position movement: its block maps are
  unidentifiable (n_cross = 0) and carry zero weight. Reported, not hidden.
- Stars are assumed constant within an epoch/filter block after the frozen
  5-sigma clip; genuine variables inflate block sigma and SEs, which is
  conservative for S.
- Latents/persistence (AGENTS_COMMON 2026-12-12): no source is claimed and
  no statistic rests on a single date/star; latent test NOT CHECKED with
  reason stated (as zpdrift/photrepeat).
- Blends/crowding are reduced by point-like/edge cuts, not removed.

## Deliverables (frozen)
Block and pooled map tables (CSV in work/, bundled txt in draft): per
(program, epoch, filt, det[, bin]) S, n, n_cross, SE; per pooled
(program, filt, det) RMS, range, gradient peak-to-peak, post-plane RMS,
measurable/flag status; controls (shuffle, split-half, epoch corr,
leave-out, planted, 4x4). Figures (PNG, viewed before staging):
(1) pooled 8x8 residual maps per program (filters combined by inverse
variance, 18 detector mini-maps, common colour scale);
(2) per-(program,filt,det) RMS vs gradient peak-to-peak with the frozen
0.005 mag floor, real vs shuffle-median RMS;
(3) split-half map values (half0 vs half1) per program.
Draft Skydex entry: measurement/limits, house credit exactly as briefed,
claim:/reproduce:/images complete, staging limits <=95 files <4 MB
<=500 KB/file <150 KB/figure, planted-file proof, offline validator 0.
HANDOFF.md kept current in work/muse_starflat/.
