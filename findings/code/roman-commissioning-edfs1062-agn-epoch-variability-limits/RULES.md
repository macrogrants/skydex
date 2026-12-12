# muse_agnexpoch RULES — frozen 2026-12-12 (before any AGN epoch flux comparison in this search)

Novelty / disjoint scope (checked 2026-12-12 from README.md, progress-muse.md and
skydex_repo/findings/ read-only):
- PR786 roman-pfac-changing-sources-2026: blind changing sources in PFAC program 1084
  (10 claimed). Does NOT cover EDFS 1062, and is not a catalogue-AGN fraction.
- PR787 roman-commissioning-variable-nuclei: variable nuclei in COSMOS 1049 + PFAC 1084
  only; its rules explicitly exclude fields with two dates only (hltds1062 named).
- PR754 deepvar: PFAC 1084 periodic stars. PR743 ucdvar: UCD/dwarf variability;
  its flag is the systematics input here (see below), not the AGN measurement.
This search: EDFS program 1062 ONLY, catalogue-selected AGN candidates only,
cross-epoch (2 dates) catalogue photometry with ensemble-star renormalisation.
No PFAC/COSMOS object is measured or claimed here.

## 1. Field and epochs (frozen)
Program 1062 (HL-TDS / EDFS). Epoch 0 = 2026-09-29, epoch 1 = 2026-10-11 (12.6 d),
from data/index/exposures_1062.csv and work/highz/cat/1062/meta_0.csv visit dates
(visit prefixes 1xxx = epoch 0, 2xxx = epoch 1). Filters: F062,F087,F106,F129,F158,F184.

## 2. Samples (frozen before flux comparisons)
AGN-catalogue subset (targets): union, deduplicated within 2 arcsec
(priority Milliquas > eROSITA > AllWISE for the retained name/flag list), of
read-only field catalogues in work/tde/hltds1062/fieldcats/:
 (a) Milliquas_v8.csv all rows; (b) eROSITA_eRASS1_main.csv all rows;
 (c) AllWISE.csv rows with W1-W2 >= 0.8 (Vega) and e_W1mag < 0.4 and e_W2mag < 0.4.
A catalogue AGN enters the target list only if a Roman highz source (Sec. 3)
lies within 2.0 arcsec (in-field matching; separation recorded). Flags per
sub-catalogue recorded separately; WISE-only objects are labelled as such
(they dominate such lists and are the weakest AGN evidence).
Controls, identical pipeline (Sec. 3-4):
 (C1) Ensemble stars: highz deduplicated sources with is_extended False in
 >=80% of rows, median semimajor <= 0.20 arcsec, nn_distance > 2 arcsec where
 present, F158 median psf_flux SNR >= 20, not within 2 arcsec of any AGN
 target or dwarf target. If more than 5000 qualify, the 5000 brightest by
 F158 median psf_flux (seed-free deterministic rule). These define the
 renormalisation and floor (Sec. 4) and are also a control sample.
 (C2) Disc/halo dwarfs: work/pm/edfs1062/products/edfs_candidates.csv rows with
 cls containing "dwarf" (M dwarf + halo subdwarf; expected 10), at
 ra_roman/dec_roman. White-dwarf candidates (2) and motion-unconfirmed (3)
 are excluded from C2 counts and listed separately.
Supplementary reference only (not in fractions): known T7 control row of
work/ucd/final/candidates_b1.csv field=edfs1062 if present.

## 3. Photometry (frozen)
Roman L4 catalogue rows cached read-only in work/highz/cat/1062/*.parquet
(per sky cell, all visits/filters pooled; columns ra,dec,psf_flux,psf_flux_err,
aper04_flux,is_extended,semimajor,nn_distance,image_flags,visit,filt).
Match: nearest row within 1.0 arcsec of the target position, per (visit,filter)
cell row set; point used iff psf_flux and err finite, err>0, flux/err>=3.
No image_flags cut (OTHER_BAD_PIXEL lesson); bit30 fraction measured.
Per sample unit: points grouped by (filter, epoch-date). Epoch weighted mean
per (target,filter,epoch) from its points (expected <=2 points/epoch/filter
from the two sub-visits). Testable (target,filter) iff >=1 point in each epoch.
Deduplication of highz rows: sources pooled across cells are handled by the
1-arcsec nearest match per visit/filter; duplicate points at the same
position/visit/filter from overlapping cells: keep highest SNR point only.

## 4. Ensemble renormalisation and systematics floor (frozen a priori)
Motivation (PR743 flag, measured there on other samples): EDFS F062 has a
field-wide epoch offset (median +16% in their epoch naming) and ensemble
pass rates of 3-23% per filter at a 15% screen; Kepler is worse and is NOT
used here. Therefore no raw cross-epoch ratio is ever interpreted.
For each filter f, using ensemble stars (C1) only, testable in both epochs:
 R_f = median(F_epoch1 / F_epoch0) over stars (weighted-mean fluxes).
 floor_f = 1.4826 * MAD(log(F1/F0)) over the same stars (robust scatter of
 the log ratio; a per-object fractional floor, approx sigma).
Renormalised epoch-1 flux F1n = F1 / R_f for OTHERS (AGN, dwarfs) and also
for stars in control counts (leave-in effect negligible at n~thousands and
stated). Fractional change: frac = (F1n-F0)/F0. Its error: formal propagated
weighted-mean errors, plus floor_f added in quadrature (err_tot). The floor
is NOT refitted after seeing AGN results; if floor_f >= 0.10 in a filter,
that filter is flagged systematics-limited and any pass there needs the
>=2-filter rule below.

## 5. Screen, candidates, controls, injections (frozen)
Filter screen (per testable target-filter): PASS iff |frac| >= 0.15 AND
|frac|/err_tot >= 5.
Candidate (claim-ready subject to pixel check): >=2 PASS filters with the
same sign of frac. Single-filter passers are screen passers only, reported
in the fraction tables but not candidates.
Scrambled-epoch control: per candidate and per ensemble-star subsample,
permute epoch labels of the individual points within (target,filter)
preserving counts per epoch, 200 permutations (numpy default_rng(20261212)),
recompute frac with the same R_f/floor_f; empirical p = fraction of
permutations with |frac_perm| >= |frac_obs| in the primary filter (max-|z|
filter). Candidate requires p < 0.05 (with <=2 points/epoch the permutation
space is tiny; p is reported, and candidates failing it are dispositioned
as unresolved, not claimed).
Fractions: candidate fraction and screen-pass fraction for AGN vs C1 vs C2,
with Wilson 95% intervals; excess = AGN fraction - control fraction.
Injections: into C1 star (target,filter) epoch-1 fluxes multiply by
1.20, 0.80, 1.50, 0.67 (errors scaled likewise), run identical screen;
report recovery per filter and for the >=2-filter rule. Also 1.10/0.90.
Pixel verification (passers only): forced aperture photometry on L2/L3
images both epochs (download via code/s3util.py read-only, delete after),
fixed sky aperture 0.4 arcsec at the catalogue position, plus neighbour
check: any catalogue source within 1.5 arcsec, and detector/roll positions
per epoch recorded. A passer whose aperture change disagrees in sign or is
<2 sigma, or whose change is explained by a neighbour/deblend switch between
detector positions (wdvar lesson: check change per detector position where
available), is dispositioned artefact/unresolved, not a candidate.
Latent test (AGENTS_COMMON 2026-12-12 04:30): for pixel-verified passers
whose change rests on the epoch pair, check preceding-exposure same-pixel
bright predecessors in the L4 catalogues where exposure order is available;
record outcome. (Multi-date sources: latent applies to single-date claims;
stated per candidate.)
Known-object / Skydex checks for any candidate: code/skydex/match.py cone,
TNS Fink mirror cone with control, SIMBAD cone via Harvard TAP as in
muse_xray (control row first). Failures recorded as not checked.

## 6. Outcome rules (frozen)
- If AGN candidate fraction exceeds both controls and pixel-verified
  candidates remain: draft candidate limits entry with dispositioned list.
- If not: scoped limits draft stating the systematics floor per filter
  (R_f, floor_f), the amplitude floor (max(15%, 5*floor_f) per filter),
  injection recovery, and a 95% upper limit on the excess variable fraction.
- Either way: tables, figures, HANDOFF.md current; skydex/muse_agnexpoch/
  draft only with staging script (<=95 files, <4 MB, planted leftover-path
  test, offline validator if available), house credit:
  discoverer "@pmcao, Anna Cao, Alex Cao"; found_by/measured_by per
  AGENTS_COMMON 2026-12-11. No git/PRs/submissions by this agent.

## 7. Machine rules
1 computing worker; load gate: start only while 1-min load < 27, nothing at
>=32 (rechecked per launch); nice -n 19 ionice -c3; thread vars =1 before
numpy import in every script and shell; <=~20 GB/process. Own folders only:
code/muse_agnexpoch/, work/muse_agnexpoch/, skydex/muse_agnexpoch/.

Amendments: dated lines appended below with reason and what had been seen.
(none at freeze)

## Amendment A1 — 2026-12-12 (before any epoch flux comparison; after catalogue-schema inspection only)
Reason: catalogue positions differ in accuracy (Milliquas optical <1 arcsec,
AllWISE ~1 arcsec, eROSITA up to ~10 arcsec). Matching L4 points directly at
the external position with 1 arcsec would falsely drop/mismatch eROSITA and
some WISE entries. Change (position refinement only, no flux seen): each AGN
catalogue entry is first matched to the nearest deduplicated Roman highz
source (Sec. 3 grid) within 2.0 arcsec (Milliquas/WISE priority) or, for
eROSITA-only entries, within 10 arcsec; the Roman position (with match
separation recorded) is then the target position for the frozen 1.0 arcsec
L4 point matching. Entries with no Roman source in radius are out-of-field/
unmatched and counted, not measured. Star/dwarf exclusions use the refined
positions. All other rules unchanged.

## Amendment A2 — 2026-12-12 (after 01_build catalogue stage, before 02_stats ran)
Bugfix: the cls-contains-dwarf filter also matched the 2 white-dwarf-candidate
rows (12 rows), contrary to Sec. 2 C2 (10 dwarf rows; WD candidates excluded
and listed separately). Caught from the 01 log counts before any dwarf epoch
comparison was computed. Fix: white-dwarf-candidate rows dropped from
dwarf_catalogue.csv and points_dwarf.parquet (tids remapped 0-9); the 2 WD
rows remain in the pm source table read-only. No AGN/star result was seen.

## Amendment A3 - 2026-12-12 (after 02_stats; before pixel verification)
02 result: every >=2-filter passer fails the frozen scramble rule (min p=0.109),
so no claim-ready candidate exists to pixel-verify as a candidate. Pixel
verification is therefore applied to a diagnostic subsample: the 4 AGN screen
passers with largest max|z| (tids 345, 929, 376, 787) in their passing filters.
Within-epoch consistency diagnostic (post-hoc, labelled as such): individual
sub-visit points in the same epoch/filter disagree by factors 10-1000 for top
passers at <0.05 arcsec separations (detector-pair L4 scale artefact pattern,
cf. PR743). L3 fixed-aperture photometry (one sub-visit per epoch) tests
whether the catalogue changes survive.

## Amendment A4 - 2026-12-12 (pixel verification method correction)
First 03_pixel run: all L3 keys 404 because L3 visit codes encode the filter
sequence (v01001001002002 = F106 etc.), and the guessed keys were wrong;
result recorded in 03_log.txt, no measurement made. Correction: (a) primary
pixel-proxy check = L4 aperture fluxes (aper04/aper08) from the same cell
rows for the 4 diagnostic passers, from the cached/local cell parquets;
(b) true L3 coadd aperture photometry for tid 345 in F106 only (keys taken
from data/index/keys.tsv), epoch sub-visit 1001-pattern in each epoch.

## Amendment A5 - 2026-12-12 (bugfix after pixel diagnostic; first-pass results discarded)
The 03b own-cell check showed the first-pass pooled matching was wrong:
01_build matched targets against the concatenation of ALL sky-cell parquets,
so duplicate rows from other cells (with inconsistent fluxes at near-identical
stored positions) could be picked as the nearest row. In the source own cell
(top passers tids 345/929/376/787) psf and aperture fluxes are consistent
within ~5% across epochs, versus factors 10-50 in the pooled points. Fix:
rematch every sample within its own sky cell only (cell = nearest meta_0
cell centre), per (visit,filter), identical 1 arcsec / SNR>=3 rules; rewrite
points_*.parquet (pooled versions kept as *_pooledbak for audit) and rerun
02_stats. First-pass fractions are discarded and not reported as results.
No threshold changed.
