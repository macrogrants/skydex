# muse_paalign — frozen rules

Frozen: 2026-12-13 (UTC). Written BEFORE any position-angle (PA) alignment
statistic was computed for this task. Inspected before freezing only:
AGENTS_COMMON.md, progress-muse.md, catalogue schema (columns in
work/highz/cat L3 cells and per-exposure L4), neighbours muse_galellip /
muse_shear2pt / muse_psfshape / muse_clustershear HANDOFFs, counts and
exposure selections already published by those agents. No PA value of any
source in the paalign sample was looked at before this freeze.

## Novelty gate (checked first, stop-if-duplicate)
Searched 2026-12-13: Skydex index work/skydex_index/findings.csv (grep
shear/ellipticity/orientation/alignment/position), gh PR search on
macrogrants/skydex (orientation/alignment/position-angle/ellipticity/shear),
and code/muse_* for orientation_sky usage.
- No PA-only / orientation-coherence / intrinsic-alignment entry exists.
- muse_galellip (PR1038): scalar ellipticity amplitudes only; its RULES
  state the cached L3 catalogues carry no PA, so no PA statistic exists
  there. This task is angles only (unit weight), amplitudes enter only as
  PA-reliability cuts/noise bins. Distinct.
- muse_shear2pt (PR1034): amplitude-weighted cosmic-shear xi_plus/xi_minus
  from PSF-subtracted ellipticity vectors, 1062/1084 F158 only, bounded
  null (PSF leakage). It implicitly weights pairs by ellipticity product
  and fits no PA distribution. This task: unit-weight mean cos2(dPA) vs
  separation, PA-vs-local-PSF-PA distribution, star PA reference, and
  field 1049 included. Distinct estimator and sample; boundary stated in
  the entry, shear2pt numbers not reproduced.
- muse_psfshape (PR922): star PSF ellipticity census per detector (no
  galaxy PA distribution, no pairwise galaxy alignment). Used only as the
  PSF-PA reference concept.
- muse_clustershear: tangential shear about cluster centres (PA convention
  calibration only). Distinct.
Verdict: proceed. Not a duplicate of any PA/orientation/alignment entry.

## Topic and scope (frozen)
Galaxy major-axis orientation coherence (intrinsic-alignment null test) in
commissioning deep fields 1049, 1062, 1084, F158 only: (a) PA distribution
of bright extended galaxies vs per-field/per-exposure-detector PSF
orientation (stars as PSF reference); (b) pairwise PA alignment
mean cos2(PA_i-PA_j) in separation bins. No ellipticity-amplitude science
product (contrast PR1038). No individual-object claims; pixel vetting not
applicable none highlighted.

## Data and exposures (frozen)
Public per-exposure Level-4 catalogues, F158, downloaded from the Roman
public bucket (generic client name), slimmed to the columns below, raw
files not retained. Exposure selection from data/index/exposures_<prog>.csv,
quality=OK, sorted by exp: 1049 all F158 OK (24), 1062 all F158 OK (16),
1084 first 12 F158 OK. Columns: ra, dec, x_psf, y_psf, ellipticity,
orientation_sky, orientation_pix, semimajor, semiminor, fwhm, sharpness,
nn_distance, is_extended, psf_flux, psf_flux_err, kron_flux, kron_flux_err,
psf_flags, image_flags, segment_area (+ exp, det, prog).
Cache seeding: 1062/1084 slim files already present in
work/muse_paalign/slim/ are reused; absent files are downloaded. (The
shear2pt slim cache was copied in as a seed only; contents are identical
public L4 rows restricted to the same columns/cuts; the fetch script is
complete without it.)

## PA estimator and its noise (frozen)
orientation_sky is the catalogue major-axis position angle, degrees from
North through East, modulo 180 (convention verified by clustershear L2
GWCS test, median agreement 0.25 deg). Per detection the shape vector is
e = ellipticity * exp(2i*phi), phi = 90deg - PA_sky (math angle), as in
shear2pt/clustershear. PA of any (consolidated or corrected) vector
(e1,e2): PA = (90 - 0.5*atan2(e2,e1) in deg) mod 180.
PSF vector per (prog,exp,det): median (e1,e2) of bright stars in that
file: not is_extended, psf mag 17.5-21.5, psf_flux/psf_flux_err > 30,
nn_distance > 1.0 arcsec, 20 <= x_psf,y_psf <= 4060 pix. Corrected vector
per detection: e_corr = e - e_psf(exp,det). Consolidated source vectors:
median e1,e2 (raw and corrected separately) over the source detections.
Consolidated PA_raw from raw vector, PA_corr from corrected vector.
Local PSF PA per source: mean over its detections of unit axial vectors
exp(2i*PA_psf(exp,det)), PA_psf_local = resulting angle mod 180.
PA noise (measured, frozen estimator): (i) repeat scatter — per-detection
axial residual dPA = wrap180(PA_det_corr - PA_src_corr) for sources with
>=3 detections, tabulated by ellipticity bin [0.1,0.2),[0.2,0.3),[0.3,0.5),
[0.5,0.9) and mag bin: median|dPA|, axial RMS sqrt(-ln R2)/... reported as
circular std of 2*dPA divided by 2, in degrees; (ii) split-half — PA from
odd vs even detections per source (sources >=2 detections with both halves
present), median |dPA_split| by ellipticity bin. Theory expectation
sigma_PA ~ sigma_comp/(2*|e|) rad (sigma_comp = per-component shape noise)
is printed for comparison; no noise-model correction is applied to any
statistic (unit-weight statistics are diluted by PA noise, stated).

## Consolidation (frozen)
0.5 arcsec grid gx=round(ra*7200), gy=round(dec*7200) per prog (galellip
convention). Per cell: median ra,dec; n_det rows; n_exp distinct exposures;
median kron mag (31.4-2.5log10 median kron_flux); median kron S/N;
mean is_extended fraction; median semimajor, nn_distance, ellipticity;
median raw/corrected e1,e2; modal det; PA_raw, PA_corr; PA_psf_local;
mean cos2/sin2 of (PA_det_raw - PA_psf(exp,det)) over detections.

## Samples (frozen)
Common source cuts: finite PA_corr, 20.0 <= kron mag < 24.0, median kron
S/N >= 10, n_det >= 2, median nn_distance >= 1.0 arcsec, |e_corr| < 0.9.
image_flags (incl. OTHER_BAD_PIXEL) is NOT a cut (house lesson).
- Galaxy PA sample (primary): mean is_extended fraction >= 0.5, median
  semimajor >= 0.20 arcsec, median ellipticity >= 0.20 (PA reliability;
  near-round sources have near-uniform PA and are excluded from primary,
  retained in sensitivity tables).
- Galaxy sensitivity samples: ellipticity >= 0.10; >= 0.30; n_det >= 3.
- Star sample (PSF reference): mean is_extended fraction <= 0.2, median
  semimajor < 0.25 arcsec, 17.5 <= kron mag < 21.5, same common cuts
  except semimajor/star mag as stated. Star PA stats also reported for
  ellipticity >= 0.05 subset.
Counts per cut step are reported (real sample flow).

## Statistics (frozen)
Per field and pooled (pooled = pair/source weighted across fields, never
cross-field pairs):
1. PA distribution: axial resultant R2 = |mean exp(2i PA)| and mean angle
   for galaxies (raw, corr) and stars, per field.
2. Vs PSF: C = mean cos2(PA - PA_psf_local), S = mean sin2(PA - PA_psf_local)
   for galaxies raw (the leakage observable) and corr, and for stars;
   bootstrap (200, seed 20261213) sigma over sources.
3. Pairwise: A(r) = mean cos2(PA_i - PA_j), B(r) = mean sin2(PA_i - PA_j)
   over galaxy-galaxy pairs in separation bins edges
   [30,60,120,240,480,960] arcsec, PA_corr primary, PA_raw diagnostic.
   Deterministic subsample: sources sorted by (ra,dec), seeded permutation
   (seed 20261213), cap 8000 per field. Jackknife sigma from 4x4 equal-area
   tangent-plane cells (occupied cells >=10 sources; leave-one-cell-out,
   pairs touching the cell dropped), diagonal jackknife formula.
   Weighted mean over bins 60-480 arcsec (inverse jackknife-variance
   weights) per field and pooled.
4. Detector split: modal det 1-9 vs 10-18, pooled A weighted mean 60-480.
   Per-detector PSF PA table: median PA_psf per (prog,det) over exposures
   plus scatter.

## Controls (frozen, mandatory)
- PA shuffle: 100 seeded permutations of PA_corr within field (positions,
  bins, pairs fixed), A(r) recomputed; distribution reported.
- 90-degree rotation: (a) PA-vs-PSF with PA+90 must flip C sign exactly
  (cos2(x-90deg) = -cos2 x); (b) pairwise with one PA rotated +90 must
  flip A sign exactly. Arithmetic checks, reported.
- Star PA distribution and star-star A(r) (same bins, star subsample cap
  8000): PSF-reference null.
- Sin component B(r): parity null, expectation 0.
- Per-field and per-detector splits as above.
- Planted: on the pooled per-field subsamples, synthetic PAs: fraction
  f=0.20 of sources (seeded) assigned PA0=37deg, rest uniform random
  (seeded); expected A(r) = fraction of pairs with both ends aligned
  (others expectation 0); estimator rerun, recovered-vs-expected per bin
  with jackknife sigma. Catalogue-level machinery test only.

## Pass/fail gates (frozen)
G1 PA noise sane: median split-half |dPA| < 25 deg in ellipticity bin
   0.3-0.5 AND < 20 deg for >=0.5, AND median|dPA_split| strictly
   decreasing across bins [0.2,0.3), [0.3,0.5), [0.5,0.9).
G2 Pairwise detection: pooled A weighted mean 60-480 arcsec > 0 at >=4 sigma
   (jackknife diagonal), all three bins 60-480 > 0, and >=2 of 3 fields
   with weighted mean > 0.
G3 PSF leakage small (corr): pooled |C_corr| <= max(3*sigma_boot, 0.01)
   and |S_corr| <= max(3*sigma_boot, 0.01).
G4 Controls clean: shuffle max |trial mean|/trial std over pooled bins < 3
   (frozen literal), and pooled B weighted mean 60-480 within 2 sigma of 0.
G5 Planted recovered: every bin 60-480 arcsec |recovered-expected| <= 3 sigma_jk.
G6 Robustness: n_det>=3 sensitivity weighted mean 60-480 has the same sign
   as primary, and detector-half weighted means are both > -2 sigma.
Detection claimed only if G1-G6 all pass. Otherwise limits entry:
A(r) per bin, weighted mean, UL95 = estimate + 1.96 sigma_jk, C values.
No cosmological/IA model fitted; A(r) is the catalogue-frame observable.

## Draft, staging, credit
Entry in skydex/muse_paalign/<id>/ with claim:, reproduce: naming EVERY
staged code file, images.figure set (viewer: figure since no sky image
is the product; figures are plots). House credit EXACTLY:
discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Staging limits: <=95 files, <4MB total, <=500KB/file, <=150KB/image;
planted-bad-file test in a scratch dry run must trip (exit 1), clean
restage exit 0; offline validator exit 0. Every figure viewed and checked
non-blank before finishing. No git/PRs/publishing by this agent.
Latent-image test: inapplicable (consolidated multi-exposure catalogue
measurement, no single-date/single-visit source claimed).
HANDOFF.md in work/muse_paalign/ kept current.

Amendments: none yet. Any later change dated here with reason before use.

Amendment A1, 2026-12-13 (clarification before 03_measure runs; no
thresholds changed): G1 thresholds are evaluated per field on the
split-half table (each field must pass). No alignment statistic had
been computed when this was recorded.
