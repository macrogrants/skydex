# muse_browndwarfvar RULES — frozen 2026-12-12 22:31 UTC (BEFORE any variability statistic)

Search: within-visit (minute-scale) variability of ultracool-dwarf (UCD) CANDIDATES
taken read-only from the pm lists (work/pm, never edited), in within-visit Roman
L4 catalogue fluxes. This search does NOT re-claim the UCDs themselves and does
not re-derive their classification.

## Novelty boundary (checked first, before statistics)
- muse_wdvar (PR842): within-visit variability of pm WHITE-DWARF candidates.
  Different target class; method/thresholds mirrored here.
- muse_ucdvar (PR743): UCD candidates, but its frozen primary screen for the
  multi-date tiers was the CROSS-VISIT epoch-mean chi2 (chi2_epoch on per-epoch
  weighted means, code/muse_ucdvar/02_stats.py). Its only within-visit screen
  (Tier B1, chi2_all on a single visit) was applied to the work/ucd s1020
  single-date list (92 rows), NOT to pm-list rows. The pm rows in ucdvar
  (Kepler ultracool A4, COSMOS UCD/T A5, EDFS pm A6) were never screened in
  per-visit (within-visit) groups: p_all was computed per filter over all
  epochs pooled, but the frozen Tier-A pass rule used chi2_epoch only.
  This search applies the wdvar per-visit grouping to the pm UCD rows only.
  If the coordinator judges the B1 test to be the same test, this search stops
  (see HANDOFF).
- muse_wdforced (PR913): forced pixel photometry follow-up of the 3 unresolved
  Kepler WD passers of PR842. Boundary inherited: single-visit pair passers
  remain UNRESOLVED (not variables) absent a second visit / forced test;
  visit-0 disc false rates are stated per stratum, never tile-wide.

Inherited caveats (stated wherever results are reported):
- pm Kepler list (work/pm/kepler1087/products) is the final-run table on disk;
  pm HANDOFF describes second pass complete for 91.7 pct of tile area at pause —
  preliminary provenance inherited via ucdvar RULES.
- COSMOS final list is the published pm result; UCD/T class is pm classification,
  not re-tested here; caveats in work/pm/cosmos/products/cosmos_ucd_class.csv
  (e.g. distance/mass assumptions) are inherited, not re-derived.
- pm EDFS list (work/pm/edfs1062/products/edfs_candidates.csv, 15 rows) has NO
  UCD/T class at all (M dwarf 7, halo subdwarf/cool WD 3, motion not confirmed 3,
  white-dwarf candidate 2); it is therefore EXCLUDED from this UCD sample
  (counted here so the exclusion is auditable). ucdvar A6 used all 15 rows
  regardless of class; that sample definition is not reused here.

Resource rule (task prompt): cap 1 computing worker; launch only while 1-minute
load < 27 (re-checked per launch); nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR
threads = 1 set BEFORE numpy/scipy import; <= ~20 GB/process. Folders ONLY:
code/muse_browndwarfvar/, work/muse_browndwarfvar/, skydex/muse_browndwarfvar/.
Never edit pm/wdvar/ucdvar files. No git/PRs/submissions; nothing to VSX/TNS/MPC/AAVSO.

Cadence audit (counts/times only, before freezing thresholds; no variability
statistic computed): per target x visit cluster x filter, group sizes from the
already-built pm catalogue linkages are mostly n=2 (Kepler F146, median dt
~1.5 min, ~2 tile exposures per visit cluster) and n=2-4 (COSMOS F158; F062
mostly below sn>=3 for these UCDs). Pooled-filter COSMOS groups reach n>=6 only
when both filters are usable. Following the wdvar/wdforced lesson, the scope is
therefore: primary per-visit screen where n permits, PLUS a frozen secondary
pair screen (wdvar amendment wording) whose results are bounded by the ensemble
floor and are never claim-ready from a single visit.

## 1. Target tiers (frozen; rows as in source files)
- K_UCD (primary): work/pm/kepler1087/products/kepler_candidates.csv rows with
  class == "ultracool dwarf candidate" (177 expected). Position rra/rdec.
- C_UCD (primary): work/pm/cosmos/products/cosmos_candidates_final.csv rows with
  cls == "UCD" (8) or cls starting with "T dwarf" (1 known T5 control,
  flagged known_control, excluded from any new-variable count) = 9 expected.
  Position ra/dec.
Expected primary total: 186. Full frozen lists searched; under-sampled targets
counted untestable, not dropped silently.

## 2. Epoch inventories (from exposure indexes on disk; Roman only)
- COSMOS (prog 1049): work/pm/cosmos/exposures.csv, 48 exposures, 3 epochs
  (2026-10-24 / 11-12 / 12-08). Per epoch 8 F062 + 8 F158 in mosaic pointings.
- Kepler (prog 1087): footprint_det.csv MJD clusters separated by > 2 d
  (script inventories actual clusters before testing).
A target is testable only in exposures whose footprint/catalogue contains it.

## 3. Photometry (frozen)
L4 fluxes matched per exposure-detector to nearest catalogue detection within
1.0 arcsec. Kepler: work/pm/kepler1087/roman/<exp>_f146.parquet (non-finite
rows dropped before matching, ucdvar lesson). COSMOS: work/pm/cosmos/
roman_det.parquet via lab==rid linkage to roman_master; flux from mag
(AB = 31.4 - 2.5 log10 flux_nJy), err = flux/sn. Verification before statistics:
(a) known-pair arcsec check (Kepler CPM pair J190116.26+381809.4 /
J190116.41+381812.0, pm HANDOFF 3.1 arcsec, tol +-0.3, same haversine code);
(b) median matched separation per tier reported; (c) COSMOS bucket L4 psf_flux
vs roman_det mag/sn on >=6 (exposure,detector) combos containing a C_UCD target,
tolerance 0.02 mag / 5 pct sn (wdvar method); failure recorded, and if it fails
COSMOS photometry is rebuilt from bucket L4 for needed combos only (dated
amendment). Point used iff flux/err finite, err>0, sep<1.0 arcsec, sn>=3.
NO image_flags cut in primary (OTHER_BAD_PIXEL lesson); bit30/bit0 fractions
measured per tier. Unmatched exposures recorded in coverage, never zero flux.

## 4. Per-visit ensemble offsets and jitter (frozen; wdvar sec.4 verbatim logic)
Per (visit,filter,exposure): offset = median over ensemble stars (sec.6) of
flux/(star visit-filter median) - 1; need >=5 ensemble points else no correction.
|offset|<0.02 none; 0.02<=|offset|<0.10 divide by (1+offset); >=0.10 exclude
exposure from primary search and count it. Jitter per (field,filter): robust
excess scatter of ensemble stars about per-visit medians (MAD sigma minus median
dy in quadrature, floored 0), recorded before target search. dy_total =
sqrt(dy^2 + jitter^2). All chi2/LS use corrected fluxes + dy_total; passers must
also pass on uncorrected points (sec.5.6).

## 5. Statistic and frozen cuts (wdvar thresholds verbatim)
Groups per target x visit: per-filter groups and pooled group (flux normalised
by per-(visit,filter) median). chi2_const about weighted mean with dy_total;
frac_range = (max-min)/(2*median) on normalised y; Lomb-Scargle (fit_mean=True)
on pooled groups n>=6 when span>0, grid 2*median cadence to 2*span, df=1/(10*span)
capped 4000 freqs; semi-amplitude A evaluated at sampled times; phase coverage
(10 bins). LS n<6 or coverage<0.5 is diagnostic only.
PRIMARY screen (per group): per-filter n>=4, pooled n>=6; chi2 p<1e-4;
frac_range>=0.15; >=2 points >3.5 sigma same sign.
SECONDARY pair screen: n>=2; chi2 p<1e-5; frac_range>=0.15; largest deviation
>4 sigma. Claim-relevant ONLY if repeats in >=2 independent visits AND identical
secondary screen on controls passes at <1 pct of tested groups; single-visit
secondary passes are unresolved candidates for vetting, never variables.
CLAIM-READY variable (ALL required):
1. Primary pass in >=2 independent visits, OR primary pass in 1 visit in BOTH
   filters independently (COSMOS) / pooled with LS phase coverage>=0.5 (Kepler),
   AND odd/even split-half replication in passing visit(s): chi2 p<0.01 both
   halves, same sign largest deviation. (Secondary-only repetition per above is
   the only pair-sample claim path; split-half is not defined at n=2.)
2. Scrambles: 500 flux-permutations over group times (seed 20261212); empirical
   p for LS max power (pooled n>=6) <0.01. Time scramble does not change chi2;
   pair/chi2 claims rest on ensemble control (item 5), stated plainly.
3. Flag sensitivity: screen still passes excluding bit30/bit0 points.
4. Per-filter consistency (COSMOS): excursion present same-sign >2.5 sigma mean
   deviation in other filter of same visit, or other filter has no usable points.
5. Ensemble false alarm: identical screen on control ensemble gives pass rate
   <1 pct of tested groups per field/tier; >=1 pct blocks claims for that tier.
   Rates reported per visit stratum (wdforced lesson), never only pooled.
6. Offset sensitivity: screen still passes uncorrected (binding if sec.4 touched group).
7. Pixel spot-check passed; latent-predecessor test passed/negligible (sec.7).
8. Catalogue checks (sec.7): known-variable/known-UCD flags; unchecked = not checked.

## 6. Controls and injections (frozen)
- Kepler: disc dwarf class rows of the same kepler1087 file (262 expected),
  matched identically in F146.
- COSMOS ensemble: from roman_master, finite mag_f158, n_f158>=4, ext<=0.2,
  within 0.75 mag of a C_UCD target F158 magnitude, cap 5/target, seeded
  20261212 (wdvar ENS_COS method); plus named non-UCD COSMOS final rows
  (67 = WD 59 + ambiguous 3 + M dwarf/subdwarf 5) as CTL_COSF controls.
  Ensemble stars get identical offset correction and jitter.
- Injections into ensemble-star light curves at real sampling (fluxes replaced
  by median + signal): sinusoid fractional semi-amplitudes 0.05/0.10/0.20/0.40
  at periods 5/15/45/120/360 min, random phases seed 20261212; box dips depth
  0.20/0.40 duty 0.25 at same periods. Recovery = fraction passing frozen
  primary (and secondary) screen, per field/period/amplitude.
- Scramble distribution: sampled ensemble pooled groups (n>=6), 5 scrambles each.

## 7. Vetting of passers (frozen triggers)
Pixel spot-check for EVERY target screen passer (primary or secondary), up to
6 exposures/visit (most-deviant + quietest), L2 cal ranged reads only, deleted
after use. Pass iff aperture (r=4px, border-median bg) fractional change between
deviant and quiet exposures has catalogue sign and is within 50 pct of catalogue
fractional change; single point source at catalogue position; no neighbour
within 1 arcsec accounting for change; centroid bright-vs-quiet offset <0.3 arcsec.
Also pixel-check up to 2 control passers per field (calibration, labelled as such).
Latent-predecessor test (AGENTS_COMMON 2026-12-12 method, wdvar adaptation):
for most-deviant points of each passer, 1-2 preceding exposures on same detector
(any program/filter, from on-disk exposure indexes) — brightest source within
6px; est. latent = 1.2e-4 x back-1 flux + 0.19x that (back-2). FAIL only if
estimated latent >=20 pct of point deviation from visit median; else record PASS.
Required for any single-visit claim path; run and reported for all passers.
Catalogue checks: Skydex index (code/skydex/match.py) for every passer;
SIMBAD/Gaia only via on-disk pm bycatch (cosmos known/simbad columns; kepler
candidate known fields) or a read-only TAP cone with a must-return control
(failures = "not checked", date recorded); VSX not checked unless an on-disk
bycatch table covers the passer. Nothing submitted anywhere.

## 8. Outputs and draft rule (frozen)
Tables in work/muse_browndwarfvar/results/; figures in work/.../figs/ (light
curves for every target passer, injection recovery). HANDOFF.md kept current.
Draft in skydex/muse_browndwarfvar/ ONLY for claim-ready variables (secs.5+7),
claiming VARIABILITY only (UCD status remains pm classification); otherwise a
scoped limits entry (per-tier sensitivity from secs.4/6) if coordinator decides.
Any draft: house credit (discoverer three-name; found_by/measured_by Muse Ember
house wording per wdforced entry), staging proven (grep-before-sed planted test,
scratch dry-run, offline validator), limits <=95 files, <4 MB, <=500 KB/file,
<=150 KB/image, staging script fails if limits exceeded. No git/PRs by this search.

## Amendments
- 2026-12-12 (implementation fix, before any variability statistic): bucket-L4
  verification in 01_build_lc.py now drops non-finite ra/dec/flux catalogue rows
  before the nearest-match (ucdvar Kepler lesson; first build pass had NaN-poisoned
  argmin NOMATCH lines). Rerun gave 6/6 exact verifications. No threshold, target,
  epoch set or claim rule changed. 04_pixel.py was written generalised (jobs read
  from group_stats.csv; named COSMOS targets resolved via master rid) before its run.
