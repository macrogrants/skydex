# muse_deltasct RULES — frozen 2026-12-13 (before any periodogram)

Search: delta-Scuti / short-period pulsator search in PFAC program 1084 deepvar
light curves, using within-night sequences, periods 0.02-0.30 d — the cadence
regime the deepvar pooled screen (0.15-30 d, work/muse_deepvar/RULES.md) did not
target. This is a NEW search on the same curves; it does not re-claim any
deepvar or pfaceclipse object. Nothing is reported to VSX or any other index.

Machine rules (task brief, wave 9): maximum **1 computing worker**, launch only
while 1-minute load < 35 (re-checked before every launch; load read 6.34 at
freeze), keep 1 core on kurn free, `nice -n 19 ionice -c3`,
OMP/OPENBLAS/MKL/NUMEXPR threads = 1 set before numpy/scipy import, <= ~20 GB
per process. Folders ONLY: code/muse_deltasct/, work/muse_deltasct/,
skydex/muse_deltasct/. No git/PRs/submissions.

## 1. Source curves (read-only reuse, provenance)

Primary and only light-curve source: work/muse_deepvar/results/lightcurves.parquet
(328,365 points, 2,656 rids) built by code/muse_deepvar/01_build.py from
work/ucd/p1084_p00 (250 exposures, filters f087/f106/f129/f158/f184, 12 nights
2026-10-01..2026-12-07, MJD 61314.328-61381.059). Sample and coverage:
work/muse_deepvar/results/sample.csv (2,656 frozen-sample stars) and
lc_coverage.csv (2,649 deepvar-searchable: >=40 pts, >=6 dates, >=3 filters
with >=5 pts). Ensemble offsets: work/muse_deepvar/results/ensemble_offsets.csv
(60 date-filter cells; 5 cells |offset|>=0.02, none >=0.10). Jitter:
work/muse_deepvar/results/jitter.csv (per-filter 0.0126-0.0166, from the
deepvar dated amendment: dy_total = sqrt(dy^2 + jitter_filt^2)).

Processing identical to deepvar 02_search.py (copied, not edited): for cells
with |offset|>=0.02 divide flux and err by (1+offset); per-(rid,filter) median
of corrected flux; y = flux_corr/median - 1; dy = err_corr/median;
dyt = sqrt(dy^2 + jitter_filt^2). No image_flags cut in the primary analysis
(OTHER_BAD_PIXEL lesson; deepvar measured bit30 fraction 0.2472).

Sexagesimal/coverage limitation inherited from deepvar: the 250-exposure cached
set omits 195 exposures of the full 445-exposure 1084 index; this is stated in
every output, not silently ignored.

## 2. Within-night segment definition (frozen)

Exposures per (date,filter) cell in the 250-exposure set (deepvar build_log):
2026-10-01 f158:13 f184:9; 2026-10-03 f129:12 f184:9; 2026-10-05 f158:8;
2026-10-07 f129:12 f184:9 f158:5; 2026-10-10 f106:12 f184:9 f158:7;
2026-10-14 f087:12 f184:9 f158:10; 2026-10-29 f158:8 f184:9;
2026-11-06 f129:12 f184:9 f158:9; 2026-11-07 f158:4; 2026-12-01 f106:11
f129:11 f184:17 f158:10; 2026-12-06 f087:8; 2026-12-07 f158:6.
(Typical exposure spacing within a cell ~5 min for the 294 s sequences and
~11-31 min for the f158 sequences; exptime 294 s or 601 s.)

A **segment** is one (date, filter) cell's points for one star (rid) in the
lightcurves table. A segment is **replication-grade** iff it has >= 6 points
AND time span >= 0.30 x P_best. Segments of any size >= 2 are used for
within-segment scrambles. The pooled search uses all points of a star
regardless of segment grade; replication (sec. 5) uses replication-grade
segments only. Segment point counts, spans, and the number of
replication-grade segments per star are tabulated before the search results
are examined for candidates (inventory only, no periodogram).

## 3. Frozen sample

Search every deepvar-searchable star (lc_coverage.searchable == True,
N = 2,649 expected; verified in inventory). No brightest-subset truncation.
A star with fewer than 2 replication-grade segments at its best period simply
cannot become claim-ready; it is still screened and counted.

### Inherited wild-cell exclusions (primary search)
These (rid, date, filter) cells, documented as wild/outlier-driven in
work/muse_deepvar/results/vet_diagnostics.csv, are EXCLUDED from the primary
search points (counted in inventory):
- rid 61772: 2026-10-07/f158, 2026-10-14/f087, 2026-12-06/f087
- rid 72628: 2026-10-10/f158, 2026-10-14/f184, 2026-10-29/f184
- rid 99675: 2026-10-14/f184, 2026-10-29/f184, 2026-11-06/f184
- rid 134116: 2026-10-07/f158, 2026-10-10/f158

### Never-claim list (dedupe, frozen)
rid 61772, rid 78397, rid 819559 — artefacts established by
work/muse_pfaceclipse (pixel FAIL / toggle check; HANDOFF there) and deepvar
wild cells — are searched and reported in the dedupe table but NEVER claimed
as candidates in this search, whatever their short-period statistics.

## 4. Period search and frozen screen (before looking at survivors)

Lomb-Scargle (astropy, fit_mean=True, center_data=True,
normalization="standard") on the pooled normalised series (all points,
all filters, sec. 1 processing) per star.
Grid: P in [0.02, 0.30] d; frequency from 1/0.30 to 1/0.02 per day in steps
df = 1/(10*T), T = 66.73 d (df ~ 0.0015/d, ~31k frequencies).
Recorded per star: P_best, power, power2 (max outside +/-5% in frequency),
Baluev FAP of best peak, A = (max-min)/2 of the LS model evaluated at the
star's own sampled times (deepvar amendment definition; full-cycle A_full
kept as diagnostic), sig_A = sqrt(2/sum(1/dyt^2)), A/sig_A, phase coverage
(fraction of 10 phase bins occupied at P_best), n points.

**Screen pass (all required):**
- LS power >= 0.30
- Baluev FAP <= 1e-4 (errors = dyt, i.e. catalogue errors plus jitter)
- A >= 0.04 (fractional semi-amplitude; ~2.5x the per-point jitter, above
  the <=1.5% uncorrected ensemble-offset systematics; stated sensitivity
  limit of this search)
- A / sig_A >= 6

## 5. Claim-ready rules (frozen; ALL required for a candidate claim)

1. Screen pass (sec. 4).
2. **Replication:** at the global P_best, fit per replication-grade segment
   the weighted linear model y = a + b*sin(2*pi*t/P) + c*cos(2*pi*t/P)
   (free segment mean a). A segment replicates iff A_seg >= 0.02 AND
   A_seg >= 0.5 * A_global_sine (A_global_sine = sqrt(b^2+c^2) of the same
   fit over all points) AND |circular phase difference of segment vs global
   sine peak| <= 0.25 cycles AND A_seg/sig_A_seg >= 3
   (sig_A_seg = sqrt(2/sum(1/dyt^2)) over the segment).
   Claim requires **>= 2 distinct nights** with a replicating segment
   **OR >= 2 distinct filters** with a replicating segment.
3. Phase coverage >= 0.6 at P_best.
4. Own-star scramble test: 200 permutations of y within each segment
   (seed 20261213), identical pooled LS screen; empirical
   p = (1 + #scramble max-power >= real power)/201 must be < 0.01.
5. Flag sensitivity: excluding bit30 (1<<30) points, LS best period within
   3% of P_best and A >= 0.032.
6. Ensemble-offset sensitivity: LS on uncorrected fluxes (no sec. 1 offset
   division) recovers a period within 5% of P_best (binding only if the star
   has points in any corrected cell).
7. Wild-segment sensitivity: excluding any segments with median |y| >= 0.25
   (generic wild definition inherited from deepvar vet), LS best period
   within 3% of P_best (vacuously true if the star has no such segment).
8. Aperture/psf consistency: median aper02/psf_flux per filter must agree
   between bright-phase and faint-phase points (ratio of medians within 25%),
   as deepvar sec. 5 rule 6.
9. Not on the never-claim list (sec. 3), and no wild cell of sec. 3 remains
   (those points are already excluded from the primary; a candidate must
   also not be driven by them — checked by rule 7).
10. Pixel spot-check passed (sec. 6) — triggered for every claim-ready passer.
11. Latent statement: if replication rests on a single night (rule 2 via
    filters only) or the claim otherwise rests on one night/visit, the
    predecessor-exposure latent test result must be stated numerically;
    multi-night claims state the numeric self/neighbour latent estimate
    (sample is AB>=17, so self-latents are expected negligible).

Tentative class: "delta-Scuti/short-period pulsator candidate" is used only
for claim-ready objects; period/amplitude alone never proves the class
(eclipsing/contact binaries at P/2 and other short-period variables are
stated alternatives). LS period may be half the true period for a
non-sinusoidal variable; stated wherever relevant.

## 6. Pixel verification and latent test (frozen triggers)

Pixel spot-check trigger: every object satisfying rules 1-9. Subset: up to
6 exposures — 2 near maximum phase, 2 near minimum phase (same filter
preferred), 1-2 in a second filter near maximum phase. L2 cal cutouts read
by ranged reads (pattern copied from code/muse_pfaceclipse/calio.py),
deleted/not retained after measurement. Pass iff aperture flux (r = 4 px,
border-median background) fractional change max-vs-min has the catalogue
sign and is within 50% of the catalogue fractional change; the source is a
single point source at the catalogue position; centroid offset between
bright and faint exposures < 0.3 arcsec.

Latent test (adapted from code/transients2/21_latent_check.py, numeric form
as deepvar sec. 6): for up to 8 most-deviant catalogue points, predecessor
1-2 exposures on the same detector; estimated latent = 1.2e-4 x predecessor
flux (back-1) + 0.19x that again (back-2). FAIL only if estimated latent
>= 20% of the point's deviation from the star's median flux. Exposure
integration smearing (294/601 s vs P >= 0.02 d) is a stated limitation:
injections (sec. 7) are at catalogue-point level, so recovery at the
shortest periods is optimistic.

## 7. Controls and injections (frozen)

(a) Constant ensemble: the identical screen on the full searchable sample;
most stars are constant, so the real pass count/rate is reported against N.
(b) Scrambled within-night curves: constant pool = searchable stars with
chi2/dof of y about 0 using dyt < 2 (if pool < 400, the 400 lowest-chi2/dof
stars, recorded). 400 stars by seeded RNG (seed 20261213), 5 scrambles each
permuting y within each (date,filter) segment, identical pooled LS screen
(sec. 4). Pass counts and max-power/amp distributions reported.
(c) Injections: 150-star seeded subset of the same 400 (seed 20261213);
sinusoids added to the real y at the real times/errors, P in
{0.03, 0.05, 0.10, 0.20, 0.30} d x A in {0.03, 0.05, 0.10, 0.20}, random
phases (3000 trials). Reported per (P,A): screen-pass fraction (sec. 4),
precise-period fraction (within 3%), harmonic fraction (P/2 or 2P within
3%), and screen+replication fraction (rules 2-3 of sec. 5, the
scramble/pixel rules excluded and stated as such).

## 8. Catalogue checks (frozen)

- Skydex index via code/skydex/match.py for every screen passer (and every
  claim-ready object), cone + reported separations.
- VSX/SIMBAD: on-disk bycatch tables first (deepvar sec. 7 tables), with
  PFAC-box coverage counted. A live TAP cone query is attempted only if a
  must-return control query on the same path returns rows first; any
  failure is recorded as "not checked" with the reason. Nothing is
  submitted to VSX/SIMBAD or any index.

## 9. Outputs and draft rule (frozen)

Tables in work/muse_deltasct/results/ (segment inventory, searchable list,
LS results for all searched stars, screen passers, dedupe table vs
deepvar/pfaceclipse, scramble/injection results, vetting outcomes, catalogue
checks, summary); figures in work/muse_deltasct/figs/ (screen plane,
phase-folded curves for every passer/diagnostic viewed, injection recovery,
segment-replication panel for passers). HANDOFF.md kept current.

Draft in skydex/muse_deltasct/: candidate entry/entries if >=1 claim-ready
candidate passes sec. 5-6; else a scoped limits entry (the coordinator
decides). Any draft: Muse Ember 1.1 credit wording (`discoverer:
"@pmcao, Anna Cao, Alex Cao"`; `found_by`/`measured_by` crediting Muse
Ember 1.1 with the three names, per the wave instruction), staging proven
(grep-before-sed leftover-path test proven by a planted bad file in a scratch
dry run, offline validator), <= 95 files, < 4 MB total, <= 500 KB per file,
<= 150 KB per image, short_description <= 120 chars, staging script fails if
limits are exceeded. No git/PRs by this search.

## Amendments
- 2026-12-13 (diagnostics definition for vetting only, after the screen and
  controls were complete; no screen/claim threshold changed and no star can
  be claimed from this set): the vetting script's diagnostic subset was
  defined in code as amp >= 0.04 AND power >= 0.25. The completed screen has
  0 passers and no star satisfies both diagnostic cuts (8 stars reach
  amp >= 0.04, highest power among them 0.245). The diagnostic subset for
  replication/sensitivity reporting is therefore all stars with amp >= 0.04
  (8 stars), ranked by power. These remain non-passers and cannot be claimed.
