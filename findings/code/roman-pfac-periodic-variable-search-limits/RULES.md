# muse_deepvar RULES — frozen 2026-12-12 (before any period search)

Search: periodic-variable census (RR Lyrae / eclipsing-binary candidates) in the
PFAC deep field, program 1084, from multi-epoch catalogue photometry. Distinct
from wave-2 ucdvar (known dwarf targets), lmcvar/M13 variable catalogues (other
fields), and transients2 (appearance/disappearance). Nothing is reported to VSX
or any other index by this search.

Machine rules: at most 2 computing workers, launch only while 1-minute load
< 26 (re-checked per launch), keep 1 core on kurn free, `nice -n 19 ionice -c3`,
OMP/OPENBLAS/MKL/NUMEXPR threads = 1 set before numpy/scipy import, <= ~20 GB
per process. Outputs only in code/muse_deepvar/, work/muse_deepvar/,
skydex/muse_deepvar/. No git/PRs/submissions.

## 1. Epoch inventory for 1084 (from indexes on disk, Roman only)

Source A (primary, per-exposure): work/ucd/p1084_p00/ (read-only reuse):
exposures.csv (250 exposures), det.parquet (31,020,714 per-exposure L4
detections, lab == master rid), master.parquet (3,257,839 linked sources).
Filters F087,F106,F129,F158,F184 (no F062, no prism in this set).
11 ucd epochs = nights 2026-10-01, 10-03, 10-05, 10-07, 10-10, 10-14, 10-29,
11-06, 11-07, 12-01, 12-06/07 (we use actual UTC date per exposure, so the
last epoch splits into 12-06 and 12-07). Exposure counts per (epoch,filter)
are tabulated in the build log. MJD span 61314.33-61381.06 (66.7 d).

Source B (context/cross-check): data/index/exposures_1084.csv has 445
exposures (adds 16 PRISM and 179 imaging exposures not in the ucd p1084_p00
cached set, mostly F158/F184 interleaved in the same visits). The primary
search scope is Source A (250 exposures); the missing exposures are a stated
coverage limitation, not silently ignored. work/highz/cat/1084/ (940 L3
visit-coadd tile catalogues) and work/highz/master/1084_*.parquet are used
only for the position cross-check in section 3.

## 2. Frozen sample cuts (applied to master.parquet before light curves)

A master source enters the sample iff ALL hold:
- median F158 flux f_f158 corresponds to AB in [17.0, 22.0]
  (flux between 575,440 nJy and 5,754 nJy; bright end excluded because
  AB<17 stars saturate and leave lattice latents, cf. AGENTS_COMMON latent
  section; faint end keeps per-point S/N high);
- point-like: ext_f158 <= 0.2 (fraction of extended-flagged F158 detections);
- isolated: nn >= 1.5 arcsec (nearest-neighbour distance in master);
- edge_min >= 10;
- coverage (counts only): nrow_f158 >= 20, sum of nrow over the five filters
  >= 40, and at least 3 filters with nrow >= 5.

The sample size N resulting from these cuts is recorded; the full frozen
sample is searched (no brightest-subset truncation). Stars failing the
coverage cuts are not searched and are counted as unsearchable at this
cadence, with the count reported.

## 3. Light curves and match verification (frozen)

Per sample star: det.parquet rows with lab == rid, joined to exposures.csv
by ie (mjd, filt, exp, epoch). A point is used iff psf_flux and psf_flux_err
are finite, err > 0, sn = flux/err >= 3, and the det (xi,eta) is within
1.0 arcsec of the master (xi,eta). No image_flags cut in the primary
analysis (OTHER_BAD_PIXEL lesson); the fractions of points carrying bit 30
(1<<30) and bit 0 are measured and reported.

Match/unit sanity checks (run before the search, recorded):
(a) median det-to-master (xi,eta) offset over sample stars < 0.2 arcsec;
(b) position cross-check against the independent highz master
(work/highz/master/1084_*.parquet): >= 95% of a 500-star random sample subset
have a highz-master source within 1.0 arcsec (arcsec units verified with the
haversine in code; a degrees/arcsec mix-up would fail this loudly);
(c) per-star point counts per filter/date reported (median precision =
median err/flux over used points).

Per-epoch ensemble offsets (EDFS F062 +16% lesson from wave-2 ucdvar;
1062 is not this field, so the same check is made here): before the search,
for each (date,filter) compute the median over sample stars of
flux/median_flux_filter - 1. Frozen handling:
- |offset| < 0.02: no correction;
- 0.02 <= |offset| < 0.10: primary search uses points divided by
  (1+offset) for that date-filter; the offset table is kept;
- |offset| >= 0.10: that date-filter is excluded from the primary search
  (too large to correct blindly) and counted.
Passers must also pass the sensitivity rerun on uncorrected points
(section 5).

## 4. Period search (frozen method and grid)

Normalised series per star: y = flux_corr / median_flux(filter) - 1,
dy = err_corr / median_flux(filter), using all used points across filters.
Require >= 40 points, >= 6 distinct dates, >= 3 filters with >= 5 points.

Lomb-Scargle (astropy, fit_mean=True) on the combined normalised series.
Period grid: P from 0.15 d to 30 d; frequency step df = 1/(10*T) with
T = 66.7 d (df ~ 0.0015/d, ~4450 frequencies). Recorded per star: best
period/power, second peak outside +/-5% in frequency, Baluev false-alarm
probability of the best peak, sine semi-amplitude A (fractional) and its
error from the LS model at the best frequency. Alias flag: best period
within 2% of 1.0 d, 0.5 d, or 2.0 d.

Screen pass (frozen, all required):
- LS power >= 0.30;
- Baluev FAP <= 1e-4;
- semi-amplitude A >= 0.15;
- A / sigma_A >= 6.

## 5. Claim-ready rules (frozen; all required for a candidate claim)

1. Screen pass (section 4).
2. Colour/split-half consistency: EITHER >= 2 filters (each >= 12 points)
   whose individual LS best periods agree with the combined best period
   within 3% (factor-of-2 harmonic within 3% also accepted, recorded) AND
   whose sine phases at the common period differ by < 0.20 cycles;
   OR odd/even-date split halves both recover the period within 3% with
   A >= 0.10 and phase agreement < 0.20 cycles.
3. Scramble test: 200 within-filter permutations of y over the star's times
   (seed 20261212); empirical p = (1 + #scramble maxima >= real)/(201)
   must be < 0.01.
4. Flag sensitivity: excluding bit30/bit0 points, best period within 3%
   of the primary best period and A >= 0.12.
5. Ensemble-offset sensitivity: LS on uncorrected fluxes recovers a period
   within 5% of the primary best period (only binding if any correction
   or exclusion was applied in section 3).
6. Aperture/psf consistency in the catalogue light curve: median
   aper02_flux/psf_flux per filter must be consistent between the
   bright-phase and faint-phase points (ratio of medians within 25%);
   blends fail here or at pixels.
7. Pixel spot-check passed (section 6) on the subset defined there.
8. Latent-predecessor test passed or shown numerically negligible
   (section 6).
9. Catalogue checks (section 7): a match to a known variable flags the
   object as known (reported, not claimed new); unchecked catalogues are
   recorded as not checked, never as queried.

Tentative class (period/amplitude/colour only, never morphology-free):
RR-Lyrae-like if 0.2 <= P < 1.0 d and A >= 0.20; eclipsing-like if the
phase-folded curve shows a dip narrower than 0.25 in phase with depth
>= 3x the out-of-dip scatter; otherwise "other periodic". An LS period
for an eclipsing system may be half the orbital period; this is stated
wherever such a candidate is reported.

## 6. Pixel verification and latent test (frozen triggers)

Pixel spot-check trigger: every screen passer. subset: up to 6 exposures —
2 near maximum phase, 2 near minimum phase (same filter preferred), 1-2 in
a second filter at maximum phase. L2 cal cutouts are read by ranged reads
(calio pattern copied from code/muse_ucdvar), deleted/not retained after
measurement. Pass iff: aperture flux (r = 4 px, border median background)
fractional change between max- and min-phase exposures has the catalogue
sign and is within 50% of the catalogue fractional change; the source is a
single point source at the catalogue position (no neighbour within 1 arcsec
accounting for the change); centroid offset between bright and faint
exposures < 0.3 arcsec.

Latent test (adapted from code/transients2/21_latent_check.py): for up to
8 most-deviant catalogue points of each passer, take the 1-2 preceding
program-1084 exposures (full 445-exposure table) on the same detector and
look within 6 px of the candidate pixel for the brightest source.
Numeric rule: estimated latent = 1.2e-4 x predecessor flux (back-1) plus
0.19x that again (back-2). FAIL only if estimated latent >= 20% of the
point's deviation from the star's median flux; otherwise record the
numbers and PASS/negligible. Sample stars are AB>=17 by construction, so
self-latents are expected negligible; neighbour latents are what this
catches.

## 7. Catalogue checks (frozen)

- Skydex index via code/skydex/match.py for every passer (cone + offsets).
- VSX/SIMBAD: bycatch tables already on disk first (work/bulge/ext/vsx_*.tsv,
  work/lmcvar/ext/vsx.tsv, work/m13/ext/*, work/highz/known/* if present);
  coverage of the 1084 field by each table is checked before use. If no
  table covers PFAC, a TAP cone query (Harvard SIMBAD mirror) is attempted
  per passer with a control position that must return rows; failures are
  recorded as "not checked". Nothing is submitted to VSX.

## 8. Controls and injections (frozen)

(a) Constant ensemble: the identical screen run on the full sample — most
sample stars are constant, so the sample pass rate is the ensemble false
rate at the frozen cuts; reported plainly (with N).
(b) Scrambles: 400 sample stars chosen by seeded RNG (seed 20261212) from
stars whose constant-fit chi2/dof < 2, each with 5 within-filter time
scrambles through the identical LS screen; distribution of scramble maxima
(power, FAP) compared with the real maxima.
(c) Injections: into the same 400-star constant subset (150-star seeded
subset of it to bound compute), inject into their real times/errors:
sinusoids semi-amplitude 0.10/0.20/0.40 at P = 0.3, 0.55, 0.8, 1.7, 3.5,
9, 20 d (random phases), and box eclipses depth 0.30/0.50 duty cycle 0.05
at P = 1.7, 3.5, 9 d. Recovery = fraction passing the frozen screen,
reported per amplitude/period/type. Injected eclipses recovered at P/2 by
LS are counted as recovered-with-harmonic and reported separately.

## 9. Outputs and draft rule (frozen)

Tables in work/muse_deepvar/results/ (epoch inventory, sample, light-curve
coverage, ensemble offsets, LS results for all searched stars, screen
passers, control/scramble/injection results, vetting outcomes); figures in
work/muse_deepvar/figs/ (phase-folded curves for every passer, ensemble
offset panel). HANDOFF.md kept current.

Draft in skydex/muse_deepvar/ if >= 1 claim-ready candidate: periodic
candidates with class tentative per section 5; else a scoped limits entry
(sensitivity from sections 8b/8c and the ensemble pass rate) — the
coordinator decides. Any draft: default three-name credit, staging proven
(scratch dry-run, planted bad file, offline validator), limits <= 95 files,
< 4 MB total, <= 500 KB/file, <= 150 KB/image, short_description <= 120
chars, staging script fails if limits are exceeded. No git/PRs by this
search.

## Amendments
- 2026-12-12 (calibration, before any period search; only build/ensemble
  statistics had been seen): (1) Ensemble offsets measured on the frozen
  sample: 5 of 60 (date,filter) cells have |offset| >= 0.02 (worst
  2026-12-06 F087 -5.7%, 2026-12-01 F129 -4.0%, 2026-12-07 F158 -2.7%,
  2026-12-01 F184 +2.5%, 2026-12-01 F158 -2.2%); none >= 0.10, so under
  sec.3 those five cells are corrected by 1/(1+offset) in the primary
  search and none is excluded. (2) Catalogue errors are strongly
  underestimated for this sample (median constant-fit chi2/dof = 57 with
  raw errors; median per-point dy = 0.0024-0.0033 vs pooled MAD scatter
  0.013-0.017 per filter). Frozen addition: the search uses
  dy_total = sqrt(dy^2 + jitter_filt^2), jitter_filt = robust excess
  scatter per filter estimated from the offset-corrected pooled residuals
  (MAD sigma minus median dy in quadrature), computed in the build of the
  search script and recorded in results/jitter.csv before the real-data
  search runs. No threshold in sec.4/5 is changed. (3) Sanity check (b)
  is computed as the minimum separation over the four highz-master chunks
  per star (the chunks partition the field); the build-log concatenation
  was a coding error, corrected before the search.
- 2026-12-12 (implementation bug fix, after the first search pass but
  before any claim/control conclusion): the semi-amplitude A had been
  computed from the LS model over a full phase cycle. For stars whose
  sampled phases avoid the trough (aliasing with the visit cadence) this
  extrapolates beyond the data — e.g. rid 1065178: data range 0.127 in y
  but reported A = 0.144. A is now computed from the model evaluated at
  the star's own sampled times, (max-min)/2, with the full-cycle value
  kept as a diagnostic column (amp_full). Powers and FAPs are unaffected
  by the bug (same LS fit); only the A column and hence the sec.4 screen
  changed. The search was rerun in full with the corrected A; no
  threshold was changed. A phase-coverage column (fraction of 10 phase
  bins occupied at P_best) is added to the results.
