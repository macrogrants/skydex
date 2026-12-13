# muse_zpdrift RULES -- frozen BEFORE any per-exposure offset/drift measurement

Date frozen: 2026-12-13 (UTC, kurn clock at write time; see HANDOFF.md timestamp).
Written after novelty check and schema/count/timing audit only
(code/muse_zpdrift/00_audit.py -> work/muse_zpdrift/audit.txt; exposure-gap
counts). No magnitude offset, slope, or drift statistic had been computed for
any star/exposure/detector at freeze time. Later changes only by dated
amendment with reason; no amendment may widen a flag threshold after results.

## Novelty gate (checked first, 2026-12-13) -- PASS, boundaries flagged
- No code/muse_zpdrift, work/muse_zpdrift, skydex/muse_zpdrift existed at start;
  grep of code/muse_*/RULES.md for "zeropoint drift / zp drift / drift slope":
  no measurement.
- muse_zpconsist (PR864, roman-detector-colour-zeropoint-consistency):
  epoch-demeaned MEDIAN colour and same-star median offsets per detector
  ACROSS epochs (<0.02 mag). It explicitly lists "per-exposure zeropoint
  drift inside an epoch: not tested" in its Left-out section. Boundary, not
  duplicate. This task is the time-slope inside one epoch.
- muse_photrepeat (PR1017): consecutive-pair scatter vs reported
  psf_flux_err (robust sigma_z by mag/filter/detector) over 1062/1084/1018.
  It computes per-exposure offsets internally only to correct pairs; it
  reports no offset-vs-time slope/amplitude per detector/filter and no
  1049 series. Boundary, not duplicate.
- muse_wdvar (PR842): per-exposure ensemble offsets pooled over detectors
  (source,visit,filt,exp) for 1049-COSMOS + Kepler WD targets, used as a
  correction/exclusion for a small target sample. No per-detector/filter
  drift slopes, no 1062/1084 series. Nearest neighbour; flagged here.
- UCD work (PR743 family): per-VISIT (between-visit) flux-scale ratios and
  an EDFS F062 epoch offset. Between-visit, not within-visit slopes.
Measurement only. No candidate/source claimed.

## Question (frozen)
Within one commissioning visit (epoch), does the photometric zeropoint
drift with time: per-exposure median magnitude offset of repeat stars,
per detector and filter? Report drift amplitude (=slope x observed time
span) and slope limits per (program, epoch, filter, detector), plus pooled
common-mode series per (program, epoch, filter).

## Samples (frozen, on-disk only, no bucket downloads this run)
- 1049 COSMOS: read-only work/pm/cosmos/roman_det.parquet (mag, sn) +
  work/pm/cosmos/exposures.csv. 48 exposures, epochs 0-2, filters f062/f158,
  8 exposures per epoch/filter, per-filter spans 0.21-0.71 h (audit).
- 1062 EDFS: read-only work/ucd/edfs1062/det.parquet (psf_flux/psf_flux_err)
  + work/ucd/edfs1062/exposures.csv. 96 exposures, epochs 0-1, 6 filters,
  8 exposures per epoch/filter, per-filter spans 3.25-3.75 h with one
  ~2.7-3.1 h internal gap per epoch/filter (audit; slope is then largely a
  block-1 vs block-2 contrast, stated in results).
- 1084 PFAC: read-only work/ucd/p1084_p00/det.parquet +
  work/ucd/p1084_p00/exposures.csv. 250 exposures, epochs 0-10, filters
  f087/f106/f129/f158/f184 (not every filter in every epoch), per-filter
  spans 0.66-4.07 h (audit table).
- Visit = epoch column (pm/ucd convention used by zpconsist/photrepeat).
- If a frozen sample lacks a required column it is reported unmeasurable
  with schema printed; no substitute sample is invented.

## Star sample (frozen, bright unsaturated repeat detections)
Detection cuts, all programs:
- sn >= 20 (1049: sn column; 1062/1084: psf_flux/psf_flux_err);
  psf_flux > 0 / mag finite where applicable.
- is_extended == False; psf_flags == 0; edge >= 20 px.
- NO image_flags cut (OTHER_BAD_PIXEL lesson); fraction kept with
  image_flags != 0 reported per program.
- Magnitude AB = 31.4 - 2.5*log10(psf_flux_nJy), or 1049 mag column.
  Group-median magnitude (below) in [17, 22]: <17 excluded as the
  saturation regime measured by muse_photrepeat, >22 too faint for a
  0.02-mag-class median at these counts. Frozen bright window, as zpconsist.
- Repeat group = (program, epoch, filt, det, lab) with >= 3 kept detections
  in that group (reference median defined from repeats; audit group sizes
  peak at 1-2 in 1049, 2/4 in 1062, broad in 1084, so 1049 will be thin --
  reported, not loosened after seeing offsets).
- Intrinsic-variable contamination: median estimators only; no per-star
  variability cut (would bias a drift measurement). Stated as caveat.

## Per-exposure estimator (frozen)
For each repeat group, reference = median magnitude of the star in that
group; delta_i = mag_i - reference_i (self included, as in
muse_photrepeat/muse_wdvar group-median references; shrinkage is common to
real and control series).
Per-exposure cell = (program, epoch, filt, det, ie):
  offset = median(delta over stars in cell), n_stars, n_det,
  SE = 1.2533 * 1.4826 * MAD(delta in cell) / sqrt(n_stars)
  (analytic median error, as muse_zpconsist).
Time = exposure mjd from the program exposures.csv (ie join), in hours.
Series = (program, epoch, filt, det): offset vs (mjd - first mjd in series),
hours. Slope by weighted least squares, weights 1/SE^2 (cells with
SE<=0 or non-finite use unweighted OLS and are flagged in output);
also report unweighted OLS slope as a check column.
Per series report: n_exposures, span_h, slope_mag_per_h, slope_SE,
t = slope/SE, amplitude_mag = slope * span_h (signed), |amplitude|,
peak-to-peak range of offsets, RMS offset about series median,
median n_stars/cell, median SE. Same quantities for the pooled common-mode
series per (program, epoch, filt) over all detectors.

## Measurability and drift-significance rule (frozen)
A detector series is MEASURABLE iff: >= 4 exposure cells,
median n_stars/cell >= 30, minimum n_stars/cell >= 10, span_h > 0.
(Thresholds frozen here, before offsets.)
A measurable series is FLAGGED (drift detected) iff ALL hold:
  1. |amplitude_mag| > 0.02 mag (house 0.02-mag class threshold);
  2. |t| >= 3 for the WLS slope;
  3. time-shuffle p <= 0.01 (control 1, 200 seeded permutations);
  4. split-half reproducibility: slopes from lab-parity halves (computed
     identically) have the same sign (reported; failure demotes a flag to
     "not reproducible" in the flagged list, flag count reported both ways).
Pooled/common-mode series use the same rule 1-3 (no detector split-half).
Everything not flagged is reported as a limit: |amplitude| upper envelope
per (program, epoch, filter) = max |amplitude| over measurable series and
the 90th percentile, with median slope SE quoted. No candidate is claimed
from any flag; flags are systematic-effect measurements.

## Controls (frozen, all computed and reported)
1. Time-shuffle null: within each series, permute exposure times among its
   cells (seed 20261213, 200 permutations of measurable series; pooled
   series likewise), recompute WLS slope. p = (1 + #{|slope_shuf| >=
   |slope_obs|}) / (1 + 200). Also pooled RMS slope real vs shuffled.
2. Detector-swap null: within each (program, epoch, filt, ie), permute det
   labels among kept detections (seed 20261213, 5 realisations), recompute
   per-(fake-detector) offset series and slopes for measurable fake series.
   This preserves each exposure time and the pooled per-exposure offset
   but destroys detector identity: fake series track common-mode drift
   only. Report fake RMS/median |slope| vs real, and how many fake series
   would flag under rules 1-2 only (rule 3 not rerun per fake series).
3. Colour-split: star colour proxy C = group-median mag in the star filt
   minus group-median mag in f158 (same epoch, all detectors pooled);
   for f158 stars C = f158 - f106 (1062/1084) or f158 - f062 (1049), sign
   convention stated in outputs. Split at the median C of kept stars in
   (program, epoch, filt); slopes per (program, epoch, filt, det) in each
   half where measurable; report median slope difference (red-blue),
   correlation of half slopes, and sign agreement for flagged series.
4. Split-half stars (lab parity): per-series slopes in each half (used in
   rule 4 above) and pooled median |half difference|.
5. Planted recovery: inject a known ramp (+0.10 mag from first to last
   exposure of a frozen chosen series: 1084 epoch 9 f158 det 1 if measurable,
   else the first measurable 1084 series in sorted order -- choice rule, not
   result-dependent) into detection magnitudes before the estimator, rerun
   estimator on that series only, and report recovered slope/amplitude
   vs injected. Also inject zero ramp into a second frozen series
   (1062 epoch 0 f062 det 1 under same fallback rule) as a null plant.
   Planting is into copies; on-disk inputs untouched.

## Caveats (frozen statements)
- 1062 slopes over a ~3 h internal gap are block contrasts, not smooth
  drift measurements; 1049 spans (~0.2 h) bound only fast drift.
- Tile pattern repeats within an epoch: a star is on the same detector in
  its group by construction; detector-specific footprint/population effects
  are absorbed in the star reference, common-mode tile effects are not.
- Group-median self-inclusion shrinks offsets toward zero when group size
  is small (factor ~ (n-1)/n for mean-like cases); controls share the
  shrinkage, so null comparisons are fair but amplitudes are conservative.
- Latents/persistence (AGENTS_COMMON 2026-12-12): no source is claimed and
  no statistic rests on a single date; medians over >=30 stars/cell.
  Latent check therefore NOT CHECKED with reason stated (as photrepeat).
- Blends/crowding reduced by point-like/edge cuts, not removed.

## Deliverables (frozen)
Series table (CSV in work/, bundled txt in draft): per
(program, epoch, filt, det) slopes/amplitudes/SEs/t/p/n + pooled series +
control summaries (shuffle, detector-swap, colour-split, split-half) +
planted-recovery numbers. Figures (PNG, viewed before staging):
(1) offset vs time for pooled series per program (small multiples) with
fits; (2) per-detector slope/amplitude strip vs filter-program, 0.02-mag
line, real vs detector-swap fake distribution. Draft Skydex entry:
measurement, no candidates, claim_type measurement/null-result as results
dictate (frozen wording rule: call it a drift detection only for flagged
series passing ALL rules; otherwise limits), house credit EXACTLY
discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Staging: <=95 files, <4 MB total, <=150 KB per figure; planted bad-file
proof of the leftover-path test; offline validator exit 0.
HANDOFF.md kept current in work/muse_zpdrift/.
