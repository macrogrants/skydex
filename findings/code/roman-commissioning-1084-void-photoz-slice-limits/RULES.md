# muse_voidpz - frozen rules (written 2026-12-12 BEFORE any void-redshift join)

Any later change = dated amendment stating what had been seen. Amendment allowed
before a field join only for data-availability mechanics (see Audit).

## Task and novelty FIRST (checked before freezing)
Follow-up to wave-6 muse_voids (Skydex PR851, projected voids) using wave-3
muse_photoz (PR756, PFAC 1084 only). Novelty check 2026-12-12: progress-muse.md
lists PR851 (2D census) and PR756 (photoz validation) and no redshift follow-up
of the PR851 voids. Skydex existing index (commit bc40040bc20d, 657 findings,
not rebuilt) queried at the largest 1084 void-region centre
(262.07187, 73.21985, radius 600 arcsec): matches are table rows of other
searches plus the PR851 void entry itself (VOID-1084-05 at 249.6 arcsec,
VOID-1084-02 at 398.0 arcsec); no entry tests 3D-slice underdensity of the
PR851 apertures. Boundary: clusters = overdensity (opposite sign); photoz =
estimator validation, no void apertures; voids = 2D only, no redshifts.
This work does none of those: it joins the frozen PR851 apertures to
redshifts and tests slice-specific counts. No new object is claimed.

## Central caveats (stated in every claim)
- PR851 voids are 2D projected underdensities (R=4 arcmin, <=0.60x field
  median, depth-qualified eligibility after amendment A1 there). In 1084 the
  PR851 depth-stratified control exceeded the real void fraction
  (26.7% real vs 30.2% stratified), so no beyond-depth projected
  underdensity was established in 1084. A redshift-slice test here is
  conditional on those apertures; it cannot retroactively validate them.
- Wave-3 photoz (PR756): kNN k=10 in Roman colours, trained on DESI z<0.5
  (61 train / 61 held-out test). Held-out test: bias +0.033, NMAD 0.086,
  std 0.080, catastrophic (|dz|/(1+z)>0.15) 1.6%. Training range bounds
  application to z_phot 0.067-0.463. NMAD 0.086 in z is a line-of-sight
  smear of order sigma_z * c/H(z) ~ hundreds of Mpc at z~0.25, while a
  4-arcmin aperture at z~0.25 is only ~1 Mpc transverse. Pencil beams:
  only broad slices (Delta z >= 0.2, ~2.3 sigma) are even partly testable;
  narrow 3D voids on <~200 Mpc line-of-sight scales are NOT testable with
  this photoz and no such claim will be made. Exact smear numbers are
  computed from the stated NMAD with a flat LCDM (H0=70, Om0=0.3) integral
  in the analysis script and reported.
- DESI spec-z local table for 1084 has only 206 rows total (tiny). Spec
  test is a sparse audit, not a census.

## Resource gate (brief, newest wins)
Cap 1 computing worker; nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR=1 in
shell AND os.environ at script tops before numpy import; <20 GB/process;
1-min load checked before the worker, start only if <27, nothing at >=32.
Own folders only: code/muse_voidpz/, work/muse_voidpz/, skydex/muse_voidpz/.
Never edit muse_voids, muse_photoz, or other agents files. No git/PR/publish.

## Frozen void geometry (imported, NOT redefined; no z used here)
Source read-only: work/muse_voids/centres_1084.csv and regions_all.csv
(full m<=24 limit), frozen under muse_voids RULES.md + amendment A1.
- Tangent-plane grid centres (x,y in arcmin) with ra/dec, covfrac,
  eligible, void_full columns. R = 4.0 arcmin for every aperture.
- Void apertures: eligible==True AND void_full==True (expected 87).
- Control apertures: eligible==True AND void_full==False (expected 239).
- Region membership reconstruction (sky/counts columns only, before z):
  reshape void_full to the (ny,nx) grid in x/y order, 8-connectivity
  labelling exactly as muse_voids 01_census.py (scipy ndimage label,
  3x3 structure), keep components with >=5 cells. Expected 6 regions
  (ids 3,5,8,11,12,15 in regions_1084.csv). Validate reconstruction
  against regions_1084.csv (n_cells, centre_ra/dec mean of cells,
  mean_ratio=N_full/Nmed with Nmed=1131.5). If labels differ, map by
  nearest centre; if sets differ, stop and amend dated before any z join.
- Pooled void union: galaxies within R of ANY void aperture centre.
- Per-region union: within R of any member centre of that region.
  Report pairwise region-union overlaps (sky only).
- Control-only set (disjoint sensitivity): within R of a control centre
  AND NOT within R of any void centre. Aperture-level control means use
  all control apertures (overlaps with void apertures allowed, as in
  PR851 estimators) and are labelled as such.

## Fields and data-availability audit (frozen equivalence criteria)
Primary field: 1084 (PFAC) only, unless audit finds an equivalent product.
Equivalent = a per-galaxy low-z photoz table for that field with a
documented estimator + validation errors, covering order 10^4 galaxies
comparable to muse_photoz sample_photoz.parquet (54088 rows, NMAD 0.086).
Inventory candidates by filename/provenance (rows, columns, z column
range) WITHOUT joining them to void apertures: work/muse_photoz/
sample_photoz.parquet; work/highz/photoz/real_1062_photoz.csv,
real_1084_photoz.csv, final_photoz.csv; work/highz/sel/b45_photoz.csv;
work/lens/checks/*photoz*.csv. Tens-of-rows high-z dropout SED tables
(z_best ~6-12) and few-row per-candidate external check tables are NOT
equivalent by these criteria. Audit outcome is recorded in audit.csv;
excluded fields are stated with audit numbers. No new photoz estimator
will be built for 1049/1062 (products do not exist = not equivalent).
If audit unexpectedly finds an equivalent census product for 1049/1062,
it is added only by dated amendment BEFORE joining that field to voids.

## Redshift samples (frozen)
Photoz primary (1084): work/muse_photoz/sample_photoz.parquet (read-only),
finite ra/dec/z_phot, is_outlier==False. Sensitivities (reported, not
headline): all finite rows; and is_outlier==False AND ncov_f158>=2 AND
ncol>=3. Outlier flag and D_out=0.923 are as frozen in muse_photoz;
no refit here.
Spec-z primary (1084): work/highz/spec/field_redshifts_desi.csv (206 rows)
with wave-1 muse_photoz cuts zwarn==0, spectype==GALAXY, 0.05<z<0.5,
deltachi2>100, using mean_fiber_ra/dec and z directly (no Roman match
required for the aperture census). Sensitivity: all 206 rows.

## Frozen slices and statistics
Slices (same for photoz and spec): [0.0,0.2), [0.2,0.4), [0.4,0.6).
Note photoz is bounded <0.5 and spec primary <0.5, so slice 3 is partial
([0.4,0.5) effectively); pooled all-z is also reported.
For each set S in {pooled void union, each region union, control-only}
and each slice k:
- N_S_all, N_S_k (unique galaxies), f_S_k = N_S_k/N_S_all.
- D_k = f_void_k / f_all_k where f_all_k is the slice fraction in the
  full redshift sample. D_k=1 means no slice-specific deficit beyond the
  projected (all-z) void/field pattern. D_k<1 = slice deficit.
- Randomised-z control (primary null, seed 20261212, 2000 permutations):
  permute the z array among all sample galaxies (sky positions fixed),
  recompute N_void_k and f_void_k each time; two-sided Monte Carlo p =
  fraction with |f_perm - median(f_perm)| >= |f_real - median(f_perm)|
  (plus-one correction stated). Same for per-region (exploratory,
  uncorrected, flagged) and for spec sample.
- Aperture level (descriptive): mean count per void aperture in slice k
  (A_void_k) vs mean per control aperture (A_ctrl_k), ratio A_k, and
  A_all. Apertures overlap (1-arcmin grid, 4-arcmin radius) so counts are
  not independent; taken with the permutation test, not alone.
- Errors on unique-galaxy counts: Poisson sqrt(N) stated; permutation
  scatter is the operative null error. Cosmic variance not folded in.
Decision rule (frozen): a pooled slice underdensity is claimed only if
D_k<1 with permutation two-sided p<0.01 AND A_k < A_all. Per-region
results are descriptive unless Bonferroni (18 tests) p<0.05. Otherwise
the result is stated as absence/limits with the audit numbers.

## Planted recovery test (frozen)
Copy of the primary photoz catalogue with ALL galaxies in the pooled
void union AND slice [0.2,0.4) removed; the counting code must recover
N_void_slice=0, D=0 (or undefined-by-construction reported as 0 count),
and permutation p at the minimum attainable. Reported as pipeline
recovery, not as evidence about the real sky.

## Highlighted brightest z-void galaxies (frozen; catalogue census)
No per-galaxy pixel check (per brief: catalogue census). Highlighted =
5 brightest (smallest m_f158) primary-photoz galaxies in the pooled void
union, plus brightest per region (unique set, <=11). For each: ra/dec,
m_f158, z_phot, ncol, ncov_f158, single_visit, region id(s).
Skydex check: existing index via code/skydex/match.py, 10 arcsec, no
rebuild (concurrent agents). DESI check: nearest in local 1084 table,
separation quoted, 2-arcsec flag. Latent test: N/A stated (catalogue
census; single_visit flag carried per galaxy). No novelty wording.

## Outputs and draft (frozen)
Scripts code/muse_voidpz/01_audit.py 02_voidpz.py 03_figs.py
04_checks.py 05_summary.py 06_draft.py run_all.sh run_all_gated.sh.
Outputs work/muse_voidpz/: audit.csv, region_recon.csv, slice_counts.csv,
aperture_counts.csv, spec_counts.csv, planted.csv, highlighted.csv,
skydex_checks.csv, summary.txt, figs (webp <=150KB each).
Draft: standalone Skydex entry in skydex/muse_voidpz/ (census/limits,
coords null), credit Muse Ember 1.1 ONLY (per brief; overrides the
generic three-person line in AGENTS_COMMON.md for this wave).
Staging: <=95 files, <4MB total, <=500KB/file, <=150KB/image,
short_description <=120 chars, leftover-path test as
if grep ...; then exit 1; fi proven with a planted bad file in a scratch
dry run, clean stage exit 0, offline validator in scratch copy.
No publishing, no git. Bulky per-galaxy tables excluded from bundle
(scripts rebuild them); reduced tables concatenated in tables.txt.

## Amendments
(none yet)
