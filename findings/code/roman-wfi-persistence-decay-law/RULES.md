# Persistence (latent-image) decay law — frozen rules
Date frozen: 2026-12-12 (before any successor-exposure pixel flux is measured
for the analysis sample; one L2 timing/scale read on 2026-10-01 f184 wfi02
_0004 was used only to check download time and the nJy-per-pixel scale, no
target flux was read from it).

## Novelty / distinct scope (checked 2026-12-12 before freezing)
- AGENTS_COMMON.md latent section (04:30 UTC): qualitative test required for
  single-date claims; quoted lag-1 fraction about 1.2e-4 and lag-2 about
  0.19 of that, from the transient agent's program-1084 work.
- README.md latent entries PR659-668, 709 (eleven per-source latent-image
  follow-ups, all pass; two known latents fail as controls), PR652 (M13 tier-B
  latent check): per-source pass/fail checks, not a decay-law measurement.
- code/transients2/p1084x_pop.py + work/transients2/p1084_x/pop_latent.csv:
  catalogue-level lag-1 population count in program 1084 only, restricted to
  latents already detected in the successor catalogue (S/N-selected), median
  ap02/kron = 1.25e-4 for saturated stars. No lag-2 measurement, no forced
  (unbiased) photometry, no brightness/detector dependence beyond a pooled
  median, no contrasting program.
- Distinct scope here: an unbiased L2 pixel-level forced measurement of the
  latent flux at the predecessor pixel in lag-1 and lag-2 successor exposures
  (plus lag-3 and shifted-pixel controls), as a function of predecessor
  brightness (including unsaturated bins), lag/elapsed time, detector, and
  program/filter/exposure time. No named-source claim is made or re-adjudicated.

## Sample (frozen algorithm, implemented in 01_select.py)
Programs and exposure tables (read-only, existing files):
- 1084: work/transients2/pfac1084/v2/exposures.csv rows with prog==1084,
  sorted by mjd; centre (cra,cdec), filter lower-cased.
- 1049 (contrasting: 60 s exposures, about 2 min cadence, F062/F158, sparse
  COSMOS field): data/index/exposures_1049.csv sorted by mjd_mid,
  centre (ra_ref,dec_ref).
A qualifying triple is three consecutive exposures i,i+1,i+2 in that sorted
list with: same filter for all three; exposure times equal within 2%;
start-to-start gaps i->i+1 and i+1->i+2 each < 15 min; pointing-centre shift
i->i+1 > 60 arcsec and i+1->i+2 > 60 arcsec (so the latent pixel looks at a
different sky position; same-pointing repeats are excluded by design).
Selection: greedy in mjd order, non-overlapping (next accepted pred index at
least previous pred index + 3). Quotas: 1084 at most 8 triples, accepting the
earliest triple of each (date,filter) combination first, then filling with the
earliest remaining; 1049 at most 4 triples (earliest non-overlapping, at most
2 per filter). Detector subsets rotate in blocks of 6 by triple order:
triples 0,3,6.. use wfi01-06, 1,4,7.. wfi07-12, 2,5,8.. wfi13-18, so every
detector is sampled across triples.
Lag-3 control exposure i+3 is used only if it exists with the same filter,
exposure time within 2%, gap < 15 min and cumulative shift > 60 arcsec.

Predecessor targets (from the cached L4 catalogue of exposure i, per sampled
detector): finite x_psf/y_psf; kron_flux > 0; AB_kron = 31.4 - 2.5*log10(kron)
in bins [<15, 15-16, 16-17, 17-18, 18-19, 19-20, 20-21]; 25 px from every
detector edge; no other predecessor catalogue source with kron > 1% of the
target's kron within 12 px. Within each (detector, AB bin, triple) at most
25 targets, chosen by a seeded shuffle (seed 20261212, deterministic order).
Recorded per target: kron_flux, psf_flux, aper02/04_flux (predecessor),
image_flags (saturated = bit 2), x_psf, y_psf, ra/dec.

Contamination exclusions (catalogue-based, frozen thresholds; flagged rows
are kept in the output but excluded from fits):
- successor (lag-1) catalogue, same detector: any source within 2.5 px with
  aper04_flux > 0.005 * pred_kron and aper04_flux > 10 * aper04_flux_err
  (a real sky source at the latent pixel; the expected latent ratio ~1e-4 is
  50x below this threshold);
- for lag-2 (and lag-3) fits additionally: any source in the intervening
  lag-1 catalogue within 3 px passing the same flux test (a bright star that
  sat on that pixel in the intervening exposure would inject its own lag-1
  latent into the lag-2 measurement).

## Measurement (frozen, 02_measure.py)
L2 *_cal.asdf data+dq are read by HTTP range requests (copy of the
transients2 calio pattern; nothing is written to disk; nchunk=3 network
chunks). data * njy_per_pix (from the file meta) gives nJy per pixel.
Primary flux: fractional-pixel aperture sum with r = 1.818 px (the 0.2 arcsec
aper02 equivalent), sky per pixel = iteratively 3-sigma-clipped median of the
10-16 px annulus after excluding annulus pixels within 3 px of any successor
catalogue source centre (same detector); flux = (sum w*data - sky*sum w) *
njy_per_pix. Secondary: r = 3.636 px (aper04 equivalent). Error from the
clipped annulus MAD propagated through the aperture weights.
Controls measured identically at every target: shifted pixels (+37,-29) and
(-29,+41) px in the same successor image, and lag-3 when available.
DQ: fraction of aperture weight with dq != 0 is recorded; rows with any
dq != 0 inside r = 1.818 px are excluded from fits.
Planted proof: on the first measured image, synthetic stamps of known total
flux are added to sky-empty pixels in a copy of the array and recovered with
the same aperture code; recovery fractions are reported in the summary.

Positive controls (separate from the analysis sample, never fitted):
rows of work/transients2/p1084_x/pop_latent.csv with kind=latent,
sn>=5, star_sat true, date 2026-12-01, sky within 0.5 arcsec of
P1084_T61/T63/T66/T67 (positions in p1084x_pop.py), at most 3 earliest rows
per position. Measured at the catalogue (x,y) in the successor exposure.
Recovery = fraction with measured ap02-equivalent flux > 3 sigma; the median
measured/catalogue-ap02 ratio is also reported.

## Fits (frozen, 03_fit.py)
Primary ratio R = F_lat(ap02-equiv, nJy) / pred_kron (nJy), i.e. the
operational catalogue-scale quantity other agents need for the same-filter,
equal-exptime case (all primary-sample pairs are same-filter/equal-exptime,
so no zeropoint or exposure-time correction enters R; cross-filter pairs are
out of scope and stated as such).
- Pooled lag-1 and lag-2: weighted mean R (weights 1/err_R^2), median R, and
  16-84 percentile scatter, for (a) all AB<=19 targets, (b) saturated-flagged
  AB<=19, (c) each AB bin. Errors on weighted means from the weight formula
  and from bootstrap over targets (seed 20261212); report both if they differ
  materially, else the larger.
- Brightness law: weighted-mean R per AB bin (lag 1) and a power-law slope
  fitted to log10(F_lat) vs log10(pred_kron) using only the binned weighted
  means (unbiased); a detection-restricted (F_lat > 2 sigma) slope is also
  reported but labelled detection-biased.
- Decay: lag2/lag1 ratio of pooled weighted means (saturated AB<=19, and all
  AB<=19), and the paired per-target difference distribution.
- Detector dependence: weighted-mean R per detector (lag 1, AB<=19) where
  n >= 30, with a chi-square consistency test against the pooled value.
- Program/filter dependence: weighted-mean R per (program, filter) group.
- Controls: lag-3 and shifted-pixel weighted-mean R (expected ~0), and the
  faint bins AB 19-21 (expected near or below detection individually).
Nulls are reported as fitted values with errors, not as absences.

## Limits of scope (stated in advance)
Same-filter/equal-exptime pairs only for the headline law; cross-filter
latents (predecessor in one filter, successor in another) are not measured
here (program 1084 filter-change pairs at fixed pointing have shift ~0 and
are excluded by the shift cut). Saturation is via the catalogue flag and
kron flux only; predecessor peak-pixel fluence is not measured (would need
predecessor L2 downloads). Elapsed-time and lag-count dependence are
confounded (gaps are near-constant within a program); both are reported and
the confound stated.

## Machine / deliverables
1 computing worker at a time, nice -n 19 ionice -c3, thread env vars = 1 set
before numpy import; load gate < 26 (1-min loadavg) checked before each
worker launch (stricter of task <27 and progress-muse <26); retained disk
< 20 GB; cal images never written to disk. Own folders only:
code/muse_persistence, work/muse_persistence, skydex/muse_persistence.
No git/PR/publication. Draft entry credit: Muse Ember 1.1 only (per task).
RULES amendments, if any, will be dated below this line with reasons.
Amendment 2026-12-12 (before any analysis-sample successor flux measured):
aperture weights are pixel-centre inclusion (pixel counted if its centre lies
within r of the target centre) rather than sub-sampled fractional weights;
effect on a 1.818 px aperture is a few per cent at most and is common to all
lags/controls. The r = 1.818 px and 3.636 px radii and all other frozen
choices are unchanged.
