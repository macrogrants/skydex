# muse_dualagncosm RULES — frozen 2026-12-13 (before any 1049 pair counting in this search)

Search: dual/coloured AGN pair candidates in COSMOS (Roman program 1049) —
close pairs with AGN-like colours in BOTH components. Field remainder of
muse_dualagn (PFAC 1084 / EDFS 1062, PR1027: 31 unclaimed tentative pairs)
extended to COSMOS. BOTH members must independently pass the qsolocus
1049 single-colour box and the frozen point/compact cuts below.
Folders ONLY: code/muse_dualagncosm/, work/muse_dualagncosm/,
skydex/muse_dualagncosm/. No git/PRs/publishing; no edits to others.
Cap 1 computing worker; nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR
threads=1 set in shell and at script tops before numpy/scipy; start a
worker only while 1-min load <27 (stricter than the brief's <35, satisfies
both), nothing at >=32, keep >=1 core free (AGENTS_COMMON 2026-12-12
ceiling). House credit in any draft: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".

## 1. Novelty gate FIRST (done 2026-12-13 before this freeze; STOP if covered)
Read: AGENTS_COMMON.md; progress.md §§2,3,7; work/muse_dualagn/RULES.md +
HANDOFF.md + code (read-only reuse, provenance below); qsolocus RULES
(work/muse_qsolocus/RULES.md); galaxypairs RULES/HANDOFF; tdenuc RULES
(work/muse_tdenuc/RULES.md, wave-10 sibling); Skydex index via
code/skydex/match.py --program 1049 (index commit 732db32d 2026-12-13,
no rebuild) and disk folders.
- muse_dualagn (PR1027, on disk skydex/muse_dualagn/): both-members
  AGN-coloured point pairs 1-10 arcsec in 1062P+1084A (three-colour boxes).
  Its RULES §2 states "1049 excluded entirely (single colour; out of audit
  scope)". The 1049 remainder is exactly this search. NOT covered.
- muse_qsolocus (PR931 family): SINGLE isolated point sources in the
  z~1-2.5 quasar colour locus; its 1049 tier (1049S, single colour
  F062-F158) is a single-source secondary tier with neighbourhood/pixel
  isolation, never pair-counted (funnel.csv 1049 rows only). Here the unit
  is a PAIR of such sources at 1-10 arcsec; isolation is dropped for the
  partner only. Colour box REUSED from qsolocus 1049S (only provenance-
  allowed definition); no new box tuned here. NOT covered (singles).
- Close-quasar-pair search (PR618, roman-commissioning-close-quasar-pair-
  search): starts from KNOWN quasar parents (incl. 1049 F19) and grades
  companions, requiring AGN evidence for the primary only; companions
  without AGN evidence are explicitly not pair candidates. Here neither
  member needs a known parent; BOTH must pass the colour box. DISJOINT.
- Sub-arcsecond dual-nucleus AGN candidates (roman-subarcsec-dual-nucleus-
  agn-candidates, on Skydex index for 1049): parents are 20,489 KNOWN
  multi-wavelength AGN, separations 0.72-1.08 arcsec INSIDE resolved hosts,
  pixel-decomposition detections (one 1049 system, J100047.67+020406.7 at
  1.076 arcsec, total m158~16.6), plus CID-42 control at 0.494 arcsec.
  Here: Roman-only colour selection, both members catalogue point-like
  sources, 1-10 arcsec, no known-AGN parent, no host requirement.
  DISJOINT selection; the two named 1049 sub-arcsecond systems are
  disposition/overlap flags (§6), never re-claimed.
- muse_galaxypairs (PR819): galaxy-galaxy pairs, BOTH members EXTENDED,
  wave-3 photo-z agreement, 1084 ONLY (its RULES/HANDOFF; RA 261-267),
  1.5-20 arcsec. Disjoint field and morphology. The brief's parenthetical
  "galaxypairs (1049 pairs morphology)" does not match the on-disk
  galaxypairs search; the 1049 morphology pair inspection on disk is
  wave-2 muse_mergers (top-20/field stamps, prog==1049 in
  work/muse_mergers/classifications.csv). Both are dedupe-flagged in §6.
- muse_tdenuc (wave-10 sibling, RULES frozen 2026-12-13): single-date
  nuclear brightenings of bright EXTENDED galaxies in catalogue aper02,
  1049/1062/1084. Temporal single-nucleus test, not colour pairs. DISJOINT.
- muse_pfacagnvar (wave-10 sibling named in tdenuc RULES §0): no folders
  on disk at its gate, and none found by this agent 2026-12-13
  (find code/work/skydex -iname '*pfacagnvar*' empty). PFAC variable-nuclei
  scope in any case, not 1049 pairs. Recorded as NOT FOUND / not checked
  beyond that disk search; if it appears, its listed objects are flags.
- xray PR761 (1049/1062 SIMBAD X-ray counterparts by position) and
  gaiadr4agnvar (Gaia vari_agn singles): position-selected singles, no
  Roman colour-pair selection. DISJOINT.
No existing entry does exactly this (both-members single-colour-box
point-like sources, 1-10 arcsec, 1049 COSMOS). STOP condition nowhere:
proceed. Full 1049 footprint searched; no field subset.

## 2. Parent and provenance (frozen)
Parent: work/muse_redcompact/sample_1049.parquet (read-only, 589,695 rows;
aper02 stacked fluxes f_f062/f_f158 with errors, ext_f*_ , ndet_*, x, y,
cell, nn_arcsec), the same parent qsolocus used for its 1049S tier
(its funnel.csv: master_rows 589695). There is NO work/highz/master/
1049_*.parquet (confirmed on disk; tdenuc inventory agrees), so the
merged redcompact sample is the only provenance-allowed 1049 parent.
No re-download/rebuild of catalogues. EE corrections as qsolocus §2:
F062 0.80, F158 0.62 (aper02 EE fractions); AB = 31.4 - 2.5 log10(flux/EE).
Script 01 must reproduce qsolocus funnel.csv 1049 rows exactly
(clean_point, clean_ndet2, real per magtier A/B/C) before any pair result
is used; assertion printed, mismatch stops the search.
PRIMARY tiers (candidate-eligible): mag tiers A (m158 19-23) and B (23-25)
only, pooled for headline pair counts, per-tier also reported.
SECONDARY (counts only, never candidates): tier C (m158 25-26.5), mirroring
dualagn (qsolocus: point-like flag not trusted there). m158<19 excluded
from candidates (saturation-risk bright end, dualagn/qsolocus precedent),
counted in funnel diagnostics only.

## 3. Frozen per-member cuts (mirroring dualagn/qsolocus stated)
Clean (qsolocus 1049 frozen definition, RULES §§4-5): finite EE magnitudes
in F062 and F158; aper02 S/N (f/e stacked) >=8 in F158, >=3 in F062;
point/compact ext_f158 < 0.50 (the qsolocus 1049 point definition — the
1062/1084 master ext_f106<0.50 second cut does not exist in the 1049
parent, stated adaptation); ndet_f158 >= 2; NO image_flags cut (recorded
only; the sample stores none). Colour box (single colour available in
1049; the F106/F184 legs of the dualagn 1062P/1084A boxes cannot be
mirrored and are NOT invented): F062-F158 in [-0.40, +1.05] — identical to
the primary-colour leg of 1062P and to qsolocus 1049S. A "member" = clean
+ in-box. A primary PAIR = two members, both tier A/B, 1.0 <= theta <=
10.0 arcsec (same frozen range as dualagn). Theta from 3D unit vectors,
dot-product angle (unit-tested in script 01 on hand pairs at dec 2 and 60).
Dedup BEFORE counting: members within 0.5 arcsec collapsed to one
representative (brightest m158, tie smallest ra; dualagn/galaxypairs A2
precedent); primary counts use the deduped list; raw counts diagnostic.
A "system" = connected component of the deduped primary-pair graph.

## 4. Controls (frozen; per magtier, tiers A/B pooled for headline counts)
C1a Label permutation (primary chance estimate): permute the in-box label
  among CLEAN positions within magtier (N_box fixed per stratum), dedup
  <0.5 arcsec per realisation, 200 realisations seed 20261213; recount
  1-10 arcsec pairs. Preserves clean-sample clustering and density.
  (dualagn Amendment A1 form; the vacuous position-permutation among
  members themselves is NOT used.)
C1b Uniform-in-footprint: N_box(deduped) points uniform in the union of
  distinct parent cells (cell centres from clean-sample medians, side
  0.0733 deg, approximate), 200 realisations seed 20261216.
C2 Per-source displacement: each deduped member displaced exactly
  300 arcsec in a uniformly random direction (seed 20261214, 20
  realisations), recount. (Uniform shift of all positions is vacuous,
  not used.)
C4 Shifted colour box: primary colour +0.7 mag (same width), recount
  deduped pairs among clean at real positions; -0.7 and +1.4 also run as
  qsolocus diagnostics (single-source counts in funnel; pair counts for
  +0.7 headline, others reported).
C3 Colour scramble: for a SINGLE colour, permuting F062-F158 among clean
  within magtier and re-applying the box selects a random N_box subset of
  clean positions — mathematically the C1a construction. It is run with
  independent seed 20261215 (20 realisations) only as a consistency check
  and reported as degenerate with C1a, never as independent evidence.
C5 Analytic: N(N-1)/2 * annulus(1-10as) area / footprint area, footprint =
  distinct parent cells x (0.0733 deg)^2 (overcover noted; sanity only).
Excess criterion (frozen, dualagn form): population excess "significant"
only if real > C1a mean + 3*sd(C1a) AND real > max(C2 mean, C3 mean,
C4 pairs). Otherwise the population result is a scoped limit and
individual systems may be listed only as dispositioned candidates if they
pass every pixel/catalogue cut below. No population claim from pixel
passers. GIVEN qsolocus's frozen verdict on this single colour (1049S
real singles BELOW shifted-box counts: A 3119 vs +0.7 5273; B 3678 vs
6810 — contamination-dominated, one colour cannot separate the stellar
locus), a population excess is not expected; this is stated in advance,
not tuned after seeing pair counts.

## 5. Pixel verification (frozen cap and criteria; needed stamps only)
Cap: ALL primary systems if <=40, else 40. Ranking frozen now: systems
with BOTH members m158 >= 20.0 first (bright-star/saturation avoidance,
qsolocus Amendment 2 / dualagn precedent), then mean member m158
ascending, then theta ascending. Systems with any member m158 < 20.0 are
catalogue-only, never claimed. Remainder beyond cap = catalogue-only,
stated as such. Only the pixel-sample systems' stamps are fetched
(needed stamps only); both components must be resolved for a pass.
Method: L3 coadd cutouts per member own cell (dualagn 03_pixel machinery
adapted: cat_links per-visit rows within 4.5 px pick best-S/N visit/filter;
orientation verified on the brightest source in the cell/visit). Filters:
F158 + F062. Per member: centroid offset <=0.15 arcsec (partner-masked
within 0.4 arcsec of partner centre when same cell — as implemented in
dualagn 03 via best-row selection; recorded), growth f(0.4as)/f(0.2as)
<= 1.25x same-coadd star growth, present (catalogue row) in both filters.
Two-point-source decisive test (same-cell systems, F158): a peak pixel
within 3 px of EACH catalogue position, and sky-subtracted saddle
(minimum on the straight segment between the two peaks) < 0.5 x
min(peak1, peak2). Cross-cell systems cannot pass and are at best
AMBIGUOUS (stated). No third source within 1.2 arcsec of either member
brighter than that member - 2 mag (partner excluded; dualagn cut
aper02 > member/6.3 within 22 px beyond 4.5 px); no spike wedge toward a
>50x bright neighbour (partner excluded); not on an edge (100<=x,y<4900
in the 5000px cell).
Verdicts: PASS-TWO-POINT (all above), FAIL-BLEND/SINGLE (saddle or
peak/centroid/growth fails), FAIL-ARTEFACT (spike/edge/no row),
AMBIGUOUS (anything else, incl. cross-cell). NO candidate is listed
without PASS-TWO-POINT.
Latent-image test (AGENTS_COMMON 2026-12-12 04:30): per member ndates_*
from the parent sample are recorded. Members with >=2 distinct dates in
F158 (2026-10-24 and 2026-11-12 visits exist in 1049) are multi-date:
test NOT_APPLICABLE with that reason. A PASS system with any single-date
member is NOT claimed as a candidate unless a predecessor-exposure latent
test is run and passes; absent that test it is dispositioned
PIXEL-PASS / LATENT-NOT-CHECKED, never a claimed candidate. Outcome
stated per candidate.

## 6. Catalogue disposition and dedupe (frozen)
Local: qsopair parents.csv (work/qsopair/, read-only) match <2 and <10
arcsec per member (F19 field); qsopair known_in_footprint.csv matched to
systems; positive_controls if present on disk.
Skydex: code/skydex/match.py only (no rebuild) on pixel-sample members.
SIMBAD (Harvard TAP) and NED (TAP) 10 arcsec cones per member of
PASS-TWO-POINT systems, canary-confirmed first (ULAS J1120+0641 region
must return rows, dualagn pattern); failures = "not checked" + reason +
query date.
Dedupe flags per system/member (matched <2 arcsec unless stated):
 (i) muse_dualagn PFAC/EDFS systems (results/systems_primary.csv +
     pixel_sample_members.csv): different field (RA~58/262 vs ~150) —
     expected zero overlaps; counted and stated, not assumed.
 (ii) muse_galaxypairs systems (work/muse_galaxypairs/systems_deduped.csv,
     1084 extended photo-z pairs): different field/morphology — expected
     zero; counted and stated. Plus wave-2 muse_mergers 1049 targets
     (classifications.csv prog==1049 + clear.csv): any member/system hit
     flagged OVERLAP-MERGERS, not re-claimed as new.
 (iii) Sub-arcsecond dual-nucleus entry: named 1049 systems
     J100047.67+020406.7 (150.19862,+2.06853; partner 150.19834,+2.06844)
     and control CID-42 (150.17980,+2.11038): systems matching either
     core <2 arcsec flagged OVERLAP-SUBARCSEC-DUAL, not re-claimed.
 (iv) qsolocus 1049 passers are the member superset by construction —
     matched trivially, listed as provenance, not a dedupe failure.
Dispositions per member: known QSO / star / galaxy / artefact /
uncatalogued colour-consistent. A system is a candidate only if
PASS-TWO-POINT, both members uncatalogued in the above, no overlap flag,
and latent passes or is multi-date-not-applicable. Known QSO+QSO or
known-dual-list systems are dispositioned KNOWN, not new.
Wording always: "AGN-coloured point-source pair candidate (single colour
F062-F158, no redshift, no spectroscopy)"; never "dual AGN" for an
unconfirmed system; never "confirmed dual AGN" without spectroscopy.

## 7. Positive control and planted test (frozen)
Positive control: qsopair parents z=1-2.5 in F19 (1049) matched <2 arcsec
to box members (qsolocus positive_1049 recovery subset as cross-check);
report how many known-QSO members exist in the deduped member list and
whether any form a primary pair (expected ~0; bounds, not validates,
pair recovery).
Planted catalogue test: synthetic box members planted at 1,2,5,9 arcsec
offsets from isolated real members, same pair finder; recovery per
separation (pipeline unit test only; pixel-level injection efficiency
NOT measured, stated as such).

## 8. Deliverable / draft (frozen)
Per-pair tables for pixel-sample systems; scoped limits or dispositioned
candidates with real-vs-control counts. Draft in skydex/muse_dualagncosm/
only if warranted: staging script must fail if >95 files, >=4 MB total,
any file >500 KB, any image >150 KB, short_description >120 chars, or
leftover local path/account string; leftover test written
if-grep-then-exit-1 and proven with a planted bad file in a scratch dry
run; offline validator run on the scratch copy. Pair candidates first
(candidate language) if any pass §5-6, else scoped limits. Amendments to
these rules are dated lines at the end stating what had been seen.
HANDOFF.md in work/muse_dualagncosm/ kept current throughout.

## Amendments
(none at freeze, 2026-12-13)
