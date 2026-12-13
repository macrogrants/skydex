# muse_tdenuc RULES — frozen 2026-12-13 (before any parent-galaxy per-visit flux screening in this search)

Search: single-epoch (single-date) nuclear brightenings, TDE-like, at bright
galaxy centres in deep fields 1049/1062/1084, using cached multi-visit L4
visit-coadd catalogue photometry (`work/highz/cat/<prog>/<cell>.parquet`,
aper02 centre aperture primary). Centre-aperture flux excess in one date
versus the other dates in the same filter ("leave-one-date-out").

## 0. Novelty gate (done 2026-12-13, before this freeze; Skydex index commit
718a119b 2026-12-13T13:57:12Z via code/skydex/match.py --program 1049/1062/1084,
plus on-disk entries read in full)
- `roman-commissioning-tde-search-null` (PR612): 0.3-arcsec *pixel* nuclear
  photometry (L2), pair-change tier cuts, fields incl. 1049/1062/1084, two
  filters per field. No TDE candidate.
- `roman-commissioning-variable-nuclei` (PR787): same pixel photometry, requires
  a >=5-sigma pair change AND an independent >=3-sigma confirmation (second
  filter same pair, or a third date); fields with >=3 dates only (1049, 1084);
  explicitly excludes two-date hltds1062. Single-endpoint-date brightenings
  without an independent comparison are not listed there.
- `skydex/muse_agnexpoch` (EDFS 1062 AGN epoch variability limits): 1062 only,
  catalogue-AGN-selected subset only, >=2 filters same sign across the epoch
  pair, own-cell L4 matching. Bright galaxies in general are not its parent.
- `skydex/muse_deepvar` (PR754): PFAC 1084 point-like stars, periodic LS screen.
  `skydex/muse_gaiavars`: Gaia-variable denominator recovery on stars. Neither
  covers extended galaxy centres.
- Sibling wave-10 `muse_pfacagnvar` (variable PFAC nuclei, EDFS remainder) had
  no folders on disk at gate time (checked 2026-12-13); if its RULES appear,
  this search dedupes per object and does not claim any object it lists.
Remainder claimed here, and only here: *single-date* leave-one-out brightenings
(no independent-confirmation requirement) of *bright extended galaxies* (not
AGN-catalogue-selected) in *catalogue aper02* fluxes, *all cached filters*
(1049: F062/F158; 1062: F062-F184; 1084: F106/F129/F158/F184 multi-date),
including the two-date fields 1049/1062 as a separately labelled class.
Every passer is deduped per object against PR612/PR787/agnexpoch lists
(Sec. 7); objects already listed there are dispositioned, never re-claimed.

## 1. Step-zero inventory (done before freeze; work/muse_tdenuc/inventory.txt)
Cached products exist for all three fields, so no fetching is forced:
- 1049: work/highz/cat/1049/ visit-coadd cell parquets (meta_0.csv): F062+F158,
  dates 2026-10-24 and 2026-11-12, 2 sub-visit codes per date/filter.
  NO work/highz/master/1049_*.parquet chunk exists -> parent taken from
  work/tde/cosmos1049/sample.parquet (read-only; Sec. 2).
- 1062: highz cells + master chunks 1062_0/1: F062,F087,F106,F129,F158,F184,
  dates 2026-09-29 and 2026-10-11, 4 sub-visit codes per date/filter.
- 1084: highz cells (meta_0/1/1088) + master chunks 1084_0-3: F106 3 dates,
  F129 4 dates, F158 9 dates, F184 8 dates; F087 1 date (untestable, excluded);
  cached dates end 2026-12-01 (the 2026-12-06/07 exposures in
  data/index/exposures_1084.csv are not in this cache — stated limitation).
Master semantics (code/highz/04_master.py): f2_/f4_ = inverse-variance weighted
mean aper02/aper04 flux over all rows; ext_ = detection-weighted mean
is_extended; ndet_ = row count.

## 2. Parent samples (frozen; counts recorded in build log after freeze)
Galaxy parent, per field, deduplicated within 1.0 arcsec (brightest kept):
- 1062/1084 (highz master pooled): reference filter F158 if f4_f158 present,
  else reddest filter with columns. Require ext_<ref> >= 0.5,
  f4_<ref> finite with AB = 31.4-2.5log10(f4) in [17.5, 22.5],
  f2_<ref>/e2_<ref> >= 20, ndet_<ref> >= 4.
- 1049 (work/tde/cosmos1049/sample.parquet): ext >= 0.5 (frozen as written here;
  build log records the column's distinct values), f04 AB in [17.5, 22.5],
  nrow >= 4. Position = sample ra/dec.
Ensemble stars (normalisation + star control; identical photometry pipeline):
master point-like ext_<ref> <= 0.2, psf_<ref>/epsf-equivalent SNR >= 20
(psf_f158/e2_f158 >= 20 used as the frozen SNR proxy, recorded),
psf_<ref> AB in [17.0, 22.0], ndet_<ref> >= 4; if >5000 qualify, the 5000
brightest by psf_<ref> (deterministic). 1049 stars: tde sample rows with
ext <= 0.2 and fpsf-derived AB in [17,22] (fpsf column, nJy), same caps;
build log records which columns were used. Stars need not be excluded near
galaxies beyond the master position dedupe.

## 3. Photometry (frozen)
Source: cached own-cell L4 visit-coadd rows only (agnexpoch A5 lesson: pooled
matching across cells is wrong). Cell = nearest meta cell centre
(ra_c/dec_c) to the parent position. Match per (visit,filter) within the own
cell parquet: nearest row within 0.5 arcsec of the parent position.
Point used iff aper02_flux, aper02_flux_err finite, err>0, flux/err>=3.
No image_flags cut (OTHER_BAD_PIXEL lesson); bit30 fraction recorded.
Date unit: (filter, UTC date of meta t_mean for that visit code), weighted
mean of the sub-visit points in the date (aper02 and aper04 separately);
>=1 sub-visit point makes a date unit. Sub-visit fluxes retained for the
internal-consistency check (Sec. 5).

## 4. Ensemble normalisation (frozen, stars only)
Per (field,filter,date): R = median over ensemble stars of
F_date/F_med where F_med is the star's weighted mean over its dates in that
filter (stars testable in >=2 dates for 2-date fields, >=3 for 1084 filters
used). floor = 1.4826*MAD(log(F_date/F_med)) over the same stars.
All galaxy/star fluxes in that (filter,date) are divided by R.
floor is added in quadrature in every fractional error (Sec. 5).
R/floor tables are reported per field/filter/date; no refit after seeing
galaxy results.

## 5. Screen (frozen)
Per galaxy-filter with >=2 date units (testable-2: exactly 2 dates;
testable-multi: >=3 dates), for each date d:
  base = inverse-variance weighted mean of the other dates (Sec. 4 fluxes);
  frac = (F_d - base)/base;
  err_frac = sqrt( (e_d/F_d)^2 + (e_base/base)^2 + floor_d^2 + floor_basebar^2 )
  where floor_basebar = weighted-mean floor of the other dates (floor^2/n_other
  if n_other>1 else floor_other^2); z = frac/err_frac.
PASS(filter,date) iff ALL:
  - frac >= +0.25 and z >= 5;
  - F_d SNR >= 8 and base SNR >= 8 (formal errors, pre-floor);
  - bright-date internal consistency: every sub-visit point of date d within
    20% of F_d (vacuous if 1 sub-visit);
  - other dates mutually consistent: for every other date i,
    |F_i-base|/base <= max(0.20, 3*floor_i);
  - aper04 gate (claim-level, Sec. 6): aper04 frac_d >= +0.15 with the same
    LOO construction (no z cut frozen here; recorded).
Single-epoch candidate (catalogue level): >=1 PASS(filter,date), aper04 gate
satisfied in >=1 passing filter, and all passing dates across filters are the
SAME UTC date (multi-filter same-date passes strengthen; passes on >1 distinct
date make the object class "multi-date variable", reported separately, not a
single-epoch candidate). Class label: "multi-date" fields (1084) vs
"two-date" (1049, 1062; only one other date exists, stated as unconfirmable
by construction).
Fading control: identical screen with frac <= -0.25 (z on |frac|), aper04 gate
mirrored; counts reported per field at every cut.

## 6. Controls and injections (frozen)
- Star control: identical Sec. 5 screen on ensemble stars (aper02), pass
  counts per field/filter-date class.
- Scrambled dates: for every catalogue passer and for 500 seeded-random
  (seed 20261213) parent galaxies per field, 200 permutations of date labels
  within (galaxy,filter) recomputing the max LOO frac/z PASS; empirical
  p = (1+#perm PASS)/(201). Claim-level (pre-pixel) requires p < 0.05;
  failures are dispositioned unresolved, not waived (2-date fields: p is
  reported with its tiny permutation space stated).
- Injections: multiply aper02 AND aper04 flux+err of one chosen date by
  1.30/1.50/2.00 in 1000 seeded-random testable galaxy-filter series per
  field (seed 20261213, date chosen at random among the series' dates),
  run Sec. 5 PASS + aper04 gate; recovery reported per field/class/factor.
- Off-centre control is at pixel stage (Sec. 7), not catalogue stage (catalogue
  apertures are centred by construction; stated).

## 7. Vetting of passers (frozen; pixel + latent mandatory for any claim)
Only catalogue-level candidates (Sec. 5) enter vetting, in z order, all of them
(capped at 40 per field by max z if more pass; cap stated if hit).
(a) Dedupe first: within 2 arcsec of (i) PR787 variable_nuclei.csv rows,
    (ii) PR612 all_objects.csv rows, (iii) agnexpoch candidates_raw.csv +
    tid 709 position, (iv) deepvar/gaiavars star samples. Overlap = disposition
    "already listed", not a new candidate (classifications quoted, not redone).
(b) Pixel check on L3 sky-cell coadds (keys from data/index/keys.tsv, cell +
    filter + visit codes of the bright date and of a baseline date; download
    via code/s3util.py into work/muse_tdenuc/tmp_px/, delete after measuring,
    keep only measured PNG stamps <=150 KB): aperture diameter 0.4 arcsec at
    the catalogue position and at 4 displaced positions (+/-2 arcsec RA/Dec).
    PASS iff centre excess (bright-baseline, per filter where available) has
    the catalogue sign and >=50% of the catalogue aper04 excess in nJy
    (within factor 2), and every displaced excess < 50% of the centre excess.
    If no L3 key/format yields a measurement for a date, record NOT CHECKED:
    object stays catalogue-level only.
(c) Latent-predecessor test (mandatory for any single-date claim; adaptation
    of code/transients2/21_latent_check.py, read-only): for the bright date's
    per-exposure L4 rows (downloaded per detector as needed) find the source
    detector pixel (x_psf,y_psf) in each bright-date exposure in the passing
    filter; for the 1-2 preceding program exposures (data/index/
    exposures_<prog>.csv order, any filter) on the same detector, brightest
    source within 6 px -> AB. Estimated latent = 1.2e-4 * F_prev(back1)
    + 0.19 * 1.2e-4 * F_prev(back2) summed appropriately per exposure.
    FAIL iff estimated latent >= 20% of the measured centre excess (nJy).
    Results per exposure recorded; a claim needs PASS or numerically
    negligible (<20%) on every bright-date exposure measured, and at least
    one exposure measured (else NOT CHECKED -> not claim-ready).
(d) Known-object checks for pixel-passers: Skydex match.py cone 10 arcsec;
    TNS through Fink mirror (code/skydex/tns_mirror.py cone, control cone
    263.03981 73.05540 10 must return AT 2026amvp); SIMBAD cone via Harvard
    TAP with a must-return control. Failures recorded "not checked". Dates
    recorded. Nothing submitted anywhere.
Claim-ready = catalogue PASS + aper04 gate + scramble p<0.05 + not deduped +
pixel PASS + latent PASS/negligible + known checks done (no known match
required to state "candidate"; nature "single-epoch nuclear brightening,
TDE-like" labelled tentative, AGN/SN alternatives stated).

## 8. Outcome / draft rules (frozen)
- >=1 claim-ready: candidate entry listing each object with Sec. 7 outcomes.
- Else: scoped limits entry (no "null" in title): parent sizes per field,
  R/floor per filter-date, screen real vs star/fading/scramble counts,
  injection recovery, deduped dispositions, 95% upper limit on the
  single-epoch brightening fraction per field class (Wilson/rule-of-three
  on claim-ready count over testable parent, with the Sec. 6 recovery stated).
- Draft in skydex/muse_tdenuc/ with staging script (<=95 files, <4 MB,
  <=500 KB/file, <=150 KB/image, planted leftover-path test proven,
  offline validator), Muse Ember 1.1 credit per AGENTS_COMMON
  (found_by/measured_by Muse Ember 1.1 wording). No git/PRs/submissions.

## 9. Machine rules (frozen)
1 computing worker (this brief: max 1); launch only while 1-min load < 35
(this brief), nothing at >=35... gate in run_all.sh uses <35 per brief and
keeps >=1 core free (load checked per launch); nice -n 19 ionice -c3;
OMP/OPENBLAS/MKL/NUMEXPR threads=1 set before numpy import in every script;
<=~20 GB/process. Folders only: code/muse_tdenuc/, work/muse_tdenuc/,
skydex/muse_tdenuc/. HANDOFF.md kept current. Amendments dated below.

## Amendments
- Amendment A1 — 2026-12-13 (before the screen was run; no galaxy variability
  result had been seen — only the parent-build logs existed): scramble control
  for the 500-per-field *random* (non-passer) sample uses 200 permutations on
  ONE seeded-random testable filter per galaxy instead of every filter
  (compute bound; passers still get 200 permutations on every testable filter,
  and p counts all 200, no early stop). No threshold changed.
- Amendment A2 — 2026-12-13 (AFTER the catalogue screen and scrambles were run,
  BEFORE any L3 pixel measurement existed; disclosed in the entry):
  The frozen scramble gate (p<0.05) is permutation-invariant for the signal
  this search targets: permuting date labels relocates a single-date spike to
  another date label, it does not destroy it, so PASS recurs in most
  permutations by construction (seen: 0 of 745 single-date passers with
  p<0.05; multi-date-field passers cluster at p~1). The scramble p is therefore
  demoted to a reported diagnostic (per-object values in tables; the star and
  fading controls through the identical screen remain the population-level
  false-rate measurement, and injections the sensitivity measurement).
  Claim-ready gates become: catalogue PASS + aper04 gate + dedupe-clean +
  L3 pixel PASS + latent PASS/negligible (the two tests the coordinator brief
  makes mandatory for any single-visit claim), with scramble p reported per
  object and never waived silently. Pixel cap unchanged (40/field by max z).
  This is a post-screen gate change made for the stated mathematical reason,
  recorded here before pixel results exist; the coordinator may reverse it,
  in which case the claim-ready count under the frozen gate is 0.
- Amendment A3 — 2026-12-13 (implementation scope, before any successful pixel
  measurement; the first pixel run failed on every object with KeyError('data')
  because L3 coadds store the image at tree['roman'].data with WCS at
  tree['roman'].meta.wcs — verified by inspecting one downloaded coadd, then
  fixed): the L3 pixel check is applied to the single best passing filter
  (largest z) per object instead of every passing filter, to bound serial
  downloads of 5-50 MB coadds. The pixel PASS/FAIL criteria are unchanged.
  Objects failing in their best filter are not rescued by other filters
  (stated limitation).
