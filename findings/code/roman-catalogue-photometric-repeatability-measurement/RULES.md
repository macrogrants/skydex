# muse_photrepeat RULES -- frozen BEFORE any repeatability scatter measurement

Date frozen: 2026-12-13 (UTC, kurn clock Sun Dec 13 02:40:53 UTC 2026 at write time).
Written after novelty check and schema/count/timing audit only (zpconsist audit.txt
counts, exposures.csv epoch/filter counts, 1018 exposure-file gap quantiles).
No pair difference, scatter, chi2, or ratio-versus-error statistic had been
computed for any star/filter/detector at freeze time.

## Novelty (checked first, 2026-12-13) -- NOT a duplicate
- No code/muse_photrepeat, work/muse_photrepeat, skydex/muse_photrepeat existed;
  grep of progress-muse.md/progress.md/README.md + work/muse_*/HANDOFF & RULES
  for photrepeat/photometric-repeatability/scatter-vs-psf_flux_err: no measurement.
- zpconsist PR864 (roman-detector-colour-zeropoint-consistency-measurement):
  per-detector MEDIAN colour/single-filter offsets across epochs (<0.02 mag),
  epoch-demeaned. It does not measure within-visit scatter against reported
  errors, and deliberately has no psf_flux_err. Boundary, not duplicate.
- depthmaps PR985-class (per-cell depth maps): median psf_flux_err of SNR 5-10
  rows converted to mag5 depth per sky cell. No repeat exposures paired, no
  scatter/error ratio. Boundary, not duplicate.
- skybg PR921 (roman-commissioning-sky-background-levels): L2/L3 pixel sky
  levels/gradients/pixel scatter. No catalogue flux repeatability. Boundary.
- wdvar-style chi2 screens ASSUME psf_flux_err is correct (PR842 ensemble
  offsets/jitter for a 220-target sample only). This task calibrates that
  assumption globally vs mag/filter/detector -- the missing input, hence novel.
Measurement only. No candidates claimed, no object claimed new.

## Question (frozen)
For the same star, same filter, same detector, repeat exposures within one
visit/epoch: is the observed flux scatter consistent with reported
psf_flux_err? Report scatter/error ratio vs magnitude, filter, detector,
program, and give error-inflation factors for chi2 variability screens.

## Samples (frozen, on-disk only, no bucket downloads)
- 1062 EDFS: read-only work/ucd/edfs1062/det.parquet (psf_flux, psf_flux_err,
  lab, ie, det, filt, epoch) + exposures.csv. 96 exposures, epochs 0-1,
  6 filters x 8 exposures per epoch.
- 1084 PFAC p00: read-only work/ucd/p1084_p00/det.parquet + exposures.csv.
  250 exposures, epochs 0-10, filters F087/F106/F129/F158/F184.
- 1018 LMC high-cadence: read-only work/lmc/lc/wfi01..wfi04_d0/d1 matrices
  (psf, err, pflag, iflag npy) + *_exposures.csv + *_ref.parquet.
  F146 only; d0 = 216 exposures on MJD 61361.68-61361.96, d1 = 648 on
  61373.98-61374.86 (audit: median gap 0.0013 d, max 0.0016 d, no gap >0.005 d
  in wfi01), i.e. one continuous run per date per detector. Filter label f146,
  detector = wfi number. Subset wfi01-wfi04 x d0/d1 frozen here for compute.
- Epoch/visit grouping: 1062/1084 = epoch column (groups separated by >2 d,
  pm/ucd convention). 1018 = date file (d0/d1) as one visit window.
- If a frozen sample file is missing a named column, that sample is reported
  unmeasurable with schema printed; no substitute sample is invented
  (amendment required before any substitution).

## Detection cuts (frozen, primary sample)
- psf_flux > 0, psf_flux_err > 0, finite; sn = psf_flux/psf_flux_err >= 10.
- is_extended == False (1018: ref.parquet row for that star), psf_flags == 0.
- edge >= 20 px where edge column exists (1062/1084); 1018: ref x_psf/y_psf
  within [20, 4068] px (detector 4088 px nominal; audit note in script).
- NO image_flags cut (OTHER_BAD_PIXEL lesson): fraction with image_flags!=0
  among kept detections is measured and reported per program.
- Magnitude for binning: AB = 31.4 - 2.5*log10(psf_flux_nJy), using the
  star-group MEDIAN flux (not single detection) to avoid binning on noise.
  Frozen bins: [15,16) [16,17) [17,18) [18,20) [20,22) [22,24) [24,26) [26,28).
- Primary error-inflation sample = mag >= 17.0 bins only (bright <17 is the
  measured saturation regime, see below). No upper mag cut beyond sn>=10
  and the last bin; bins with <200 pairs are reported but flagged thin.

## Primary estimator (frozen): consecutive repeat pairs
Group = (program, visit/epoch, filter, detector, lab/star). Sort detections
in group by ie (1062/1084 exposures.csv order) or exposure index (1018).
Primary pairs = consecutive detections in that order (adjacent repeats,
minutes apart in mosaic epochs; ~2 min in 1018). For each pair:
  z_raw = (f1 - f2) / sqrt(e1^2 + e2^2)         [flux space, nJy]
Per-exposure offset correction (frozen, secondary column z_corr):
  For each (program, ie/exposure, detector), offset = median over groups of
  log10(f_det / f_group_median) for passing detections in groups with >=2
  detections; corrected flux f_corr = f / 10^offset. z_corr recomputed.
  Raw is reported alongside; conclusions use z_corr if offsets are non-trivial
  in a bin, and the raw-vs-corr difference is itself a reported result.
Per bin (program x mag, program x filter, program x detector, all-sample x mag,
all-sample x filter): report
  n_pairs, n_stars, robust_sigma_z = 1.4826*MAD(z - median(z)),
  rms_z (untrimmed), median_z, frac |z|>3, frac |z|>5, for z_raw and z_corr.
Robust sigma_z is THE scatter/error ratio (inflation factor k): k=1 means
reported errors describe repeat scatter. Minimum measurable: n_pairs >= 200.
Also per group (all detections, offset-corrected): chi2 vs weighted mean,
dof = n-1; per bin report median chi2/dof, pooled sqrt(sum chi2/sum dof),
and fraction of groups exceeding nominal chi2 thresholds (dof-scaled
p<0.001 approx via scipy chi2 sf where available, else chi2/dof>3 flagged).

## Bright-star saturation exclusion (frozen, measured not assumed)
Bins [15,16) and [16,17) are computed and reported in full (same estimator),
then EXCLUDED from the primary inflation table/recommendation. The measured
ratio in those bins (and any frac |z|>5 excess) is the justification, reported
as a number, not asserted. A mag<17 exclusion is also applied in a sensitivity
table: primary ratios recomputed with/without <17 to show the shift.

## Controls (frozen, all computed)
1. Scrambled pairing (wrong-star): within (program, visit, filter, detector,
   exposure-pair-index), pair detection 1 of star A with detection 2 of a
   DIFFERENT star B whose group-median mag differs by <=0.10 mag (nearest
   available, deterministic RNG seed 20261213). z_scr uses fA1-fB2 over
   sqrt(eA1^2+eB2^2). Expected >> in magnitude if identity matters; reported
   per program x mag bin (coarse bins [17,20) [20,24) [24,28)).
2. Residual scramble (sanity): fractional residuals r = f_corr/f_group_median-1
   permuted among stars within mag bin (same seed); z from permuted residuals
   with original fractional errors. Expected robust sigma ~ real k if the
   pipeline arithmetic is correct; a large departure flags a code fault.
3. Split-half stars (lab/index parity): robust sigma_z per half, primary bins.
   Real vs halves must agree within sampling error; reported difference.
4. No-offset variant: z_raw vs z_corr comparison (above) doubles as the
   per-exposure-systematics control.
Controls are reported with the same binning; none replaces the primary.

## Chi2-screen implications (frozen deliverable, computed after k)
For each primary regime (program/filter/mag-bin with measurable k_corr):
  inflation k, k^2 (chi2 scale), and the nominal chi2 threshold a wdvar-style
  screen should use instead = nominal_threshold * k^2 (per-bin). State plainly
  where k~1 (no inflation needed), where k>1.2 (inflate), where saturation
  bins make nominal chi2 invalid without a bright cut. This is a calibration
  statement from ensemble repeats, NOT a variability claim about any star.

## Caveats (frozen statements)
- Intrinsic variables in the field inflate tails (rms_z, |z|>5 frac) more than
  robust sigma_z; robust k is the error-calibration quantity, tails reported.
- Consecutive-pair estimator underweights slow drifts within a visit; group
  chi2 (all detections) is reported alongside for that reason (1018 dates are
  0.3-0.9 d long: slow variables inflate group chi2 but not adjacent pairs).
- Blends/crowding are reduced by point-like/edge cuts, not removed; stated.
- 1018 err array is float16-clipped at build time (code/lmc clip 6e4); any
  star with err at clip is excluded (counted in audit output).
- Mosaic groups on the same detector across pointings may include real
  intra-visit variables and latent-affected detections; no image_flags cut is
  the frozen choice and its kept fraction is reported (latent test n/a:
  no source is claimed from a single date/visit in this measurement).

## Deliverables (frozen)
Scatter/error ratio tables (CSV in work/, bundle txt in draft): by mag,
filter, detector, program + bright/saturation table + controls table +
group-chi2 table + inflation-recommendation table. One figure (PNG):
robust k vs mag per program (primary >=17 solid, <17 open/saturation),
second panel k by filter. Draft Skydex entry: measurement, no candidates,
house credit "@pmcao, Anna Cao, Alex Cao" / Muse Ember 1.1 (AGENTS_COMMON
2026-12-11 block), latent NOT_CHECKED with reason (no claimed source),
staging limits <=95 files <4MB <=500KB/file <150KB/figure, planted-file proof,
offline validator. HANDOFF.md kept current in work/muse_photrepeat/.
