# muse_pfacagnvar RULES — frozen 2026-12-13 (before any AGN epoch flux comparison in this search)

## Novelty gate (checked 2026-12-13, read-only, before freezing)
- Skydex index: `.venv/bin/python code/skydex/match.py --program 1084` (commit
  718a119b, 2026-12-13) lists, among others, roman-pfac-changing-sources-2026
  (PR786) and roman-commissioning-variable-nuclei (PR787) for program 1084.
- PR786 (roman-pfac-changing-sources-2026): blind changing sources selected from
  a catalogue search's strongest-tier positions (65 positions screened, 13
  vetted, 10 claimed), forced L2 aperture photometry in F158/F184 between
  per-object reference/change dates. It is NOT a catalogue-selected AGN parent
  sample, gives no AGN-versus-star fraction, and uses no per-filter
  ensemble-star renormalisation of L4 catalogue fluxes.
- PR787 (roman-commissioning-variable-nuclei): galaxy nuclei only (compact
  objects/quasars explicitly not eligible, presented in its "Left out"),
  >=3 dates, 0.3 arcsec nuclear aperture photometry, 5% floor; catalogue-flagged
  AGN in PFAC are its positive control (4 flagged confirmed of 31), not its
  measured sample, and its list is explicitly the no-catalogue-flag remainder.
  It does not measure a Milliquas/AllWISE-colour parent (incl. compact sources)
  through an early-vs-late L4 screen against ensemble stars.
- muse_agnexpoch (EDFS 1062, read-only verified: work/muse_agnexpoch/RULES.md,
  HANDOFF.md, summary.txt, skydex draft): epochs 2026-09-29 vs 2026-10-11,
  AGN 46/959 vs stars 110/1213, dwarfs 0/10, own-cell matching, 1 pixel-verified
  brightening (tid 709). Field 1062 only; explicitly no PFAC object measured.
- muse_gaiadr4agnvar (parallel, on disk complete 2026-12-13: HANDOFF.md):
  Gaia DR4 vari_agn table membership (classification-based) cross-matched to
  Roman masters; PFAC 82 matched of 84 in box. Its epoch-variability column is
  "NOT CHECKED (no ready per-epoch product for this field)" for PFAC rows.
  Distinct from Roman L4 epoch variability measured here. Deduped below.
- muse_deepvar (PFAC 1084 periodic stars, PR754): star-only periodic search;
  its ensemble offsets/jitter are a diagnostics input here, never an AGN claim.
VERDICT: proceed. Scope is the field remainder of muse_agnexpoch method:
catalogue-selected AGN candidates (incl. compact/point-like), PFAC 1084 ONLY,
two-block L4 cross-epoch screen with ensemble-star renormalisation, fraction
versus star controls. Any passer already claimed by PR786/PR787 is flagged
already-claimed and not presented as new.

## 1. Field and epochs (frozen)
Program 1084 (PFAC deep field) ONLY, cached read-only L4 rows in
work/highz/cat/1084/*.parquet (per sky cell, all visits pooled), visit dates
from the union of work/highz/cat/1084/meta_0.csv and meta_1.csv (two parts of
the same fetch; meta_1088.csv merged-program rows are excluded because their
visits are absent from the 1084 meta union).
Epoch 0 (early block): t_mean date 2026-10-01 to 2026-10-14 inclusive.
Epoch 1 (late block): t_mean date 2026-12-01 only (latest 1084 date).
Intermediate dates (2026-10-29, 2026-11-06, 2026-11-07) are excluded from the
primary test and stated as such (endpoint contrast, not diluted block mean).
Filters in the 1084 cache: f087, f106, f129, f158, f184. f087 occurs only in
epoch 0 in this cache, so it is not testable and is stated, not dropped silently.

## 2. Samples (frozen before flux comparisons)
AGN parent (targets): union, deduplicated within 2 arcsec (priority
Milliquas > AllWISE for retained name/flags), of the cached PFAC field
catalogues in work/tde/pfac1084/fieldcats/:
  (a) Milliquas_v8.csv all rows (5 rows in the cached PFAC extract);
  (b) AllWISE.csv rows with W1-W2 >= 0.8 (Vega) and e_W1mag < 0.4 and
      e_W2mag < 0.4.
No eROSITA tier: the cached PFAC fieldcats contain no eRASS1 file, and
work/tde/pfac1084/fieldcats_status.csv records eROSITA eRASS1 main queried
over the PFAC cone with 0 rows (status ok). Provenance and this limitation are
stated in every product. Pre-filter box RA 260-268, Dec 71.5-74.5, then Roman
refinement decides in-field (below), mirroring muse_agnexpoch Sec. 2/A1.
A catalogue entry enters the target list only if the nearest deduplicated
Roman source (Sec. 3 grid) lies within 2.0 arcsec; the Roman position (match
separation recorded) is then the target position. Flags per sub-catalogue are
recorded separately; WISE-only objects are labelled as such.
Controls, identical pipeline (Secs. 3-5):
  (C1) Ensemble stars (primary control + renormalisation): highz deduplicated
  sources with is_extended False in >=80% of rows (ext_frac <= 0.2),
  median semimajor <= 0.20 arcsec, nn_distance > 2 arcsec where present,
  F158 median psf_flux SNR >= 20, not within 2 arcsec of any AGN target.
  If more than 5000 qualify, the 5000 brightest by F158 median psf_flux.
  (C2) deepvar star diagnostics (secondary control, never AGN): the frozen
  sample in work/muse_deepvar/results/sample.csv (ra,dec), run through the
  identical pipeline; overlap with C1 reported. deepvar's own ensemble-offset
  table (work/muse_deepvar/results/ensemble_offsets.csv) is reported as a
  diagnostics cross-check only.
No dwarf control is used: no PFAC pm dwarf list was part of the cached inputs
checked for this search (contrast EDFS C2 in muse_agnexpoch); stated, not imputed.

## 3. Photometry (frozen; own-cell matching)
Roman sources grid: cached cell rows pooled, grouped by position rounded to
1 arcsec (ra*3600, dec*3600) exactly as muse_agnexpoch 01_build, for the
Sec. 2 refinement and C1 selection only.
Point matching is OWN-CELL ONLY (muse_agnexpoch Amendment A5 lesson: pooled
matching across cells picks duplicate inconsistent rows): cell = nearest
meta cell centre (union meta_0+meta_1 deduplicated by cell); within that
cell's parquet only, per (visit,filter), nearest row within 1.0 arcsec;
point used iff psf_flux and psf_flux_err finite, err > 0, flux/err >= 3.
No image_flags cut (OTHER_BAD_PIXEL lesson); image_flags stored per point.
Per sample unit: points grouped by (filter, epoch); epoch weighted mean per
(target,filter,epoch). Testable (target,filter) iff >=1 point in each epoch
and both weighted means > 0. Full parent sample is reported (testable and
non-testable counts per sub-catalogue); no brightness subsampling of AGN.

## 4. Ensemble renormalisation and systematics floor (frozen a priori)
For each filter f, using C1 ensemble stars only, testable in both epochs:
  R_f = median(F_epoch1 / F_epoch0);  floor_f = 1.4826 * MAD(log(F1/F0)).
Renormalised F1n = F1 / R_f for all samples (stars included; leave-in effect
negligible at n~thousands, stated). frac = (F1n-F0)/F0; err_tot = formal
propagated weighted-mean error with floor_f added in quadrature. The floor is
not refitted after seeing AGN results. If floor_f >= 0.10 the filter is
flagged systematics-limited; any pass there still needs the >=2-filter rule.

## 5. Screen, candidates, controls, injections (frozen)
Filter screen PASS iff |frac| >= 0.15 AND |frac|/err_tot >= 5.
Candidate (claim-ready subject to pixel check): >=2 PASS filters, same sign.
Single-filter passers are screen passers only.
Scrambled-epoch control: per candidate, permute epoch labels of its individual
points within (target,filter) preserving epoch counts, 200 permutations
(numpy default_rng(20261213)), same R_f/floor_f; p = (count(|frac_perm| >=
|frac_obs|)+1)/(n_finite_perm+1) in the primary (max-|z| pass) filter.
Candidate requires p < 0.05 to be claim-ready; failing candidates are
dispositioned unresolved, not claimed (reported, not waived). With few
points/epoch/filter the permutation space is tiny; this is stated.
Fractions: candidate and any-filter screen fractions for AGN vs C1 vs C2 with
Wilson 95% intervals; excess = AGN fraction - C1 fraction (SE from the two
Wilson-scale binomial SEs, as muse_agnexpoch).
Injections: into C1 star epoch-1 fluxes multiply by 1.20, 0.80, 1.50, 0.67
(errors scaled likewise), plus 1.10/0.90 per filter; identical screen;
candidate-level recovery (>=2 filters same sign) reported for 1.20/0.80/1.50/0.67.
Pixel verification (passers only, needed only): (a) L4 aperture proxy from the
same own-cell rows (aper04/aper08 epoch fractional changes in each passing
filter) for every >=2-filter candidate if there are <=12, else the 12 strongest
by max|z|; (b) true L3 fixed-aperture (0.4 arcsec) photometry only for a passer
that survives (a) with sign agreement, at most 2 objects, F158, one visit per
epoch, keys from data/index/keys.tsv, images deleted after use. A passer whose
aperture change disagrees in sign or is <2 sigma, or is explained by a neighbour
within 1.5 arcsec / centroid shift >0.3 arcsec between epochs / aper04 frac
near zero or opposite sign while psf frac is large, is dispositioned
artefact/unresolved, not a candidate.
Latent statement (AGENTS_COMMON 2026-12-12): epoch 1 rests on a single date
(2026-12-01, multiple visits/filters). For any pixel-surviving passer, run or
state-not-run the same-detector-pixel predecessor check (bright AB<=17 star on
the same pixel in preceding exposures); a claim resting on the late date
without it is labelled latent-not-checked. Multi-filter/multi-visit persistence
within 2026-12-01 mitigates a single-exposure latent but does not by itself
exclude the dithered-visit latent pattern; both facts are stated per candidate.
Known-object checks for any pixel-surviving candidate: code/skydex/match.py
cone, TNS Fink mirror cone with control, SIMBAD cone via Harvard TAP
(control row first). Failures recorded as not checked, with date.
Dedupes (recorded per candidate and for the parent): (i) within 1 arcsec of
work/muse_agnexpoch/agn_targets_infield.csv (different field; expected none);
(ii) within 1 arcsec of work/muse_gaiadr4agnvar/matched_pfac1084.csv matched
rows; (iii) PR786 claimed/withheld positions and PR787 listed nuclei
(skydex_repo/findings code tables), flagged already-claimed.

## 6. Outcome rules (frozen)
- If the AGN candidate fraction exceeds C1 and pixel-verified candidates
  remain: draft a candidates entry with per-object dispositions.
- If not: draft a scoped limits entry stating per-filter R_f/floor_f,
  amplitude floor max(15%, 5*floor_f), injection recovery, and a 95% upper
  limit on the positive excess screen fraction.
- Either way: full parent counts, per-object epoch table for passers,
  HANDOFF.md current, skydex/muse_pfacagnvar/ draft only with staging script
  (<=95 files, <4 MB, planted leftover-path test, offline validator),
  credit: discoverer "@pmcao, Anna Cao, Alex Cao";
  found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
  measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by
  Muse Ember 1.1 (AI agent) on the public products". No git/PRs/submissions.

## 7. Machine rules
1 computing worker (brief cap); start only while 1-min load < 27, nothing at
>= 32 when checked per launch (stricter AGENTS_COMMON gate; brief load<35
noted but the stricter gate binds); nice -n 19 ionice -c3; thread vars =1 in
shell and at script tops before numpy import; <=~20 GB/process.
Folders ONLY: code/muse_pfacagnvar/, work/muse_pfacagnvar/, skydex/muse_pfacagnvar/.
Cached read-only inputs are read, never edited. Pixel images deleted after use.

Amendments: dated lines appended below with reason and what had been seen.
(none at freeze)

## Amendment A1 — 2026-12-13 (before any epoch flux comparison; after schema/inventory inspection only)
Reason: the 1084 cache is 940 cell files (~5.3 GB); pooling all rows in memory
for the Sec. 3 grid (as in muse_agnexpoch 1062) is unnecessary. The grid is
built per cell file (grouped by the same 1-arcsec rounded position, 1084-meta
visits only) and combined across cells by count-weighted means of the per-cell
medians/minima (ext_frac from summed counts). Selection criteria in Sec. 2 are
unchanged; this changes only how the grid medians are aggregated. Point
matching remains own-cell (Sec. 3) and is done in the same per-cell pass.
No AGN/star epoch flux has been compared by this search at this point.
