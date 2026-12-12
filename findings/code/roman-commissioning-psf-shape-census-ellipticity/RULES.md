# RULES — muse_psfshape: PSF-shape (ellipticity) census across WFI detectors
Frozen 2026-12-12, BEFORE fetching or measuring any catalogue rows for this
search. Seen before freezing: AGENTS_COMMON.md, README.md, progress-muse.md
(binaries PR708 anisotropy lessons; wdvar per-exposure offset lesson);
muse_binaries RULES/code and its published locus_by_detector.csv/summary
(read-only, for schema and comparison only); the L4 slim-parquet schema/ranges
of one muse_binaries catalogue file; exposure inventories (counts by
program/filter/quality only) for 1049, 1018, 1054, 1062, 1084, 1055.
No psfshape star statistics had been examined. Any later change = dated
amendment at the end, stating what had been seen.

## Novelty (checked 2026-12-12, before freezing)
- Skydex index work/skydex_index/findings.csv: grep for "ellipticity" returns
  no entry; grep for psf-shape census/anisotropy returns only
  roman-close-binary-psf-search-limits (PR708).
- code/, work/, skydex/ directory names: no *psfshape*/*ellipticity* folder.
- PR708 (code/muse_binaries) is a close-binary SEARCH: it reports a
  per-detector locus byproduct (locus_by_detector.csv: median |e_med|,
  z_e p99, frac z_e>6, semimajor/sharpness medians, pooled over exposures,
  no PA of the locus, no spatial bins, no filter-dependence table, no
  exposure-to-exposure scatter, no stellar-locus baseline percentiles).
  This task is the calibration MEASUREMENT those numbers lack: per-detector
  ellipticity amplitude/PA distributions, spatial variation within a
  detector, filter dependence, exposure scatter, and a stated baseline.
  Not a duplicate; PR708 findings are compared read-only, not re-adjudicated.
- STOP condition in the brief (duplicate PSF-shape measurement exists) is
  not met on the evidence above.

## Resource / load gate (brief, stricter than AGENTS_COMMON.md ceiling)
Cap 1 computing worker, nice -n 19 ionice -c3, OMP/OPENBLAS/MKL/NUMEXPR
threads=1 in os.environ before numpy/scipy import. Start a worker only
while 1-min load (cut -d" " -f1 /proc/loadavg) < 27; at >=32 start nothing.
Own folders only: code/muse_psfshape/, work/muse_psfshape/,
skydex/muse_psfshape/. No git, no PRs, no submissions. Other agents files
are read-only inputs (binaries locus, exposure indexes), never edited.

## Sample (deterministic algorithm frozen; implemented by 01_select.py)
Programs/filters chosen for (a) two filter-dependence baselines and
(b) one dense time-series field:
- 1049 COSMOS: F062 and F158, quality==OK, sorted by start, every 2nd
  exposure per filter (12 per filter, 24 total). 24-pointing mosaic.
- 1062 HLTDS demo: F062, F087, F106, F129, F158, F184, quality==OK, sorted
  by start, every 4th exposure per filter (4 per filter, 24 total).
- 1018 LMC: F146, quality==OK, largest (target_ra,target_dec rounded to
  3 dp) pointing group, sorted by start, 4 evenly spaced exposures.
Total planned: 52 exposures x 18 detectors. No exposure dropped after
seeing star statistics; missing L4 files are logged by 02_fetch.py.

## Catalogue schema (inspected before freezing; no pixel moments needed)
L4 _cat.parquet columns confirmed present (via muse_binaries 02_fetch.py
column list and one slim file): ellipticity, orientation_sky,
orientation_pix (degrees, -90..90), semimajor, semiminor, fwhm, sharpness,
roundness1, psf_flux(_err), x_psf, y_psf (0..~4096), nn_distance,
is_extended, image_flags, warning_flags, psf_flags, ra_psf/dec_psf.
Estimators therefore come from catalogue columns; the pixel-moment fallback
in the brief is NOT used, and this is stated here before analysis.

## Primary sample (per catalogue row; frozen)
mag = 31.4 - 2.5*log10(psf_flux) requires psf_flux>0. Primary iff:
- 17.5 <= mag <= 21.0 and psf_flux/psf_flux_err > 50 (S/N>50)
- nn_distance > 1.0 arcsec (bright isolated)
- is_extended == False
- 20 <= x_psf <= 4060 and 20 <= y_psf <= 4060 (edge margin; same as binaries)
Flags image_flags/warning_flags/psf_flags are NOT cuts (AGENTS_COMMON.md
lesson); their bit costs are measured and reported, incl. bit30
OTHER_BAD_PIXEL. Fetch keeps mag 17.0..21.5 slim rows so the primary cut
is auditable from our own files.

## Estimators (frozen)
Complex ellipticity e_sky = ellipticity*exp(2i*orientation_sky_rad), and
e_pix likewise with orientation_pix. Orientation in degrees, converted.
Per (prog,filt,det) pooled over exposures, and per (exp,det):
- n, n_exp; median components (med e1, med e2) -> |e_med|, PA_med (sky and
  pix, deg modulo 180); mean e (mean amplitude/PA) as a cross-check.
- robust sigma_e: 1.4826*MAD of pooled (e1-med1, e2-med2) components.
- |e| percentiles 5/16/50/84/95/99; frac |e| > 0.05/0.10/0.20/0.30.
- bootstrap SE of e_med (200 resamples, seed 20261212) per (prog,filt,det).
- semimajor, semiminor, fwhm, sharpness medians and p16/p84; axis-ratio
  ellipticity 1-semiminor/semimajor vs catalogue ellipticity (sanity corr).
Per (exp,det,magbin) locus (magbins 0.5 mag from 17.5; >=30 rows else
(exp,det) pooled; exactly the binaries v1 recipe) for excesses:
de=|e-e_med_locus|, z_e=de/sigma_locus, semi/sharp z. Baseline reported:
z_e percentiles, frac z_e>3/5/6, frac de>0.12, per (prog,filt,det) and pooled.
Spatial: per (prog,filt,det) quadrant (qx,qy halves at 2044 pix) and per
(prog,filt,det) 4x4 bins (1024 pix): n, |e_med|, PA_med, sigma_e.
Exposure scatter: per (prog,filt,det) sd/std of per-exposure (e1_med,e2_med)
across exposures, and odd/even-exposure split-half e_med difference vs
bootstrap SE. Filter dependence: within 1049 (F062 vs F158) and within
1062 (six filters), per-detector differences in |e_med|, axial PA diff,
sigma_e, semimajor/fwhm medians; pooled-across-detector summary.
wdvar lesson applied: per-exposure locus (not pooled-only) absorbs
per-exposure catalogue offsets; exposure scatter is reported, not hidden.

## Controls / planted tests (frozen, run in 03_measure.py)
(a) PA scramble x20 (seeds 1..20): shuffle orientation_sky within
    (exp,det,magbin); recompute per (prog,filt,det) |e_med| median/mean.
    Real detector coherence must exceed scramble spread.
(b) Planted vector: add delta_e = 0.05*exp(2i*30deg) to every primary row
    e_sky; estimator must recover e_med+delta within bootstrap-scale error.
    Also planted PA rotation check at catalogue-column level (rewrite
    ellipticity/orientation from e+delta, remeasure) for one filter-detector.
(c) Split-half (odd/even exposures) reproducibility of e_med per detector.
(d) Binaries comparison (read-only): join our (1018,F146) and (1049,F062/F158)
    per-detector rows to work/muse_binaries/locus_by_detector.csv; report
    differences in |e_med| definition/sample (ours: pooled median vector;
    theirs: median of per-exp-det-magbin-quadrant |e_med|), and whether the
    detector ranking agrees (Spearman). No re-adjudication of PR708.

## Deliverables (no candidate claims anywhere)
- Tables CSV in work/muse_psfshape/: per_detector, per_exposure_detector,
  spatial_quadrant, spatial_4x4 (if n>=30 else n reported anyway),
  filter_dependence, stellar_locus_baseline, controls, binaries_compare,
  summary.txt; 2 PNG figures (<150 KB each).
- Draft Skydex measurement entry in skydex/muse_psfshape/<id>/ with house
  credit (discoverer "@pmcao, Anna Cao, Alex Cao"; found_by/measured_by
  with Claude (AI agents) per AGENTS_COMMON.md 2026-12-11), claim_type
  measurement (not a candidate), plus stage_muse_psfshape.sh with the
  if-form leftover-path test proven by a planted bad file in a scratch
  dry run; limits <=95 files, <4 MB, <=500 KB/file, <=150 KB/image,
  short_description <=120 chars; offline validator run. No git/PR.
- run_all.sh in code/muse_psfshape listing every step in order; numbers
  reproducible from it (fetch from public bucket, gated launcher).

## Limits / not checked (stated in entry)
Catalogue-column shapes only (no pixel re-measurement); bright isolated
sample only (mag/SNR/nn cuts) so faint/crowded/extended shapes excluded;
1049/1062 are mosaics (detector position mixes sky positions across
exposures - spatial bins are detector coordinates, which is the point);
no latent-image test (no source is claimed); known-object checks not
applicable (no candidates); PA convention taken from L4 columns as-is.

## Amendments
(none yet)

## Amendment 2026-12-12 (before any fetch/star statistics; inventories only)
The frozen every-4th rule for 1062 picks tile B (target near 59.16,-49.20) for
F106/F184 but tile A (near 58.63,-49.44) for the other four filters, because
per-filter start order interleaves two tiles. Filter dependence should compare
the same tile. Amendment: for 1062 restrict to exposures within 0.1 deg in both
coordinates of the earliest 1062 exposure overall (tile A), sorted by start,
then every 2nd (4 per filter, 24 total). 1049/1018 unchanged. No star data seen.

## Amendment 2026-12-12 (control correction, AFTER seeing first scramble values)
The frozen control (a) shuffles orientation_sky within (exp,det,magbin). First run
gave scramble median-of-medians about 0.0236 vs real 0.0221. Reason recognised:
a within-cell shuffle preserves each cell PA histogram, hence its median vector
in expectation, so it cannot test pooled group-median coherence (in muse_binaries
the same shuffle tests per-star PA consistency across exposures of matched stars,
a different statistic). Amendment: primary null = uniform random PA per row
(-90..90 deg), 20 realisations seeds 2000..2019, recomputing per (prog,filt,det)
|e_med| identically; real coherence must exceed this null. The within-cell shuffle
is retained in controls.csv as a labelled diagnostic. No thresholds/sample changed;
06_summary entry text updated to match. Implemented in 03_measure.py.

## Amendment 2026-12-12 (bugfix after first full run; same sample/cuts/statistics)
First complete run produced NaN sharpness medians for 38 groups: np.median
propagates NaN and the sharpness column carries about 0.07% NaN rows, so every
large group contained at least one. Fix: np.nanmedian for semimajor/semiminor/
fwhm/sharpness/axis-ratio medians in 03_measure.py (no other change; verified
against primary_with_excess.parquet nanmedians). Same run also exposed, in the
entry builder only, prog read as int (1049 filter row printed n/a) and trailing
commas in plot points; both fixed in 06_summary.py. No sample, cut, estimator
definition or control was changed by this bugfix.
