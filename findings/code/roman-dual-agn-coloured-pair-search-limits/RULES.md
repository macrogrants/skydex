# muse_dualagn RULES - frozen 2026-12-12 (before any pair counting in this search)

Search: dual AGN-coloured point-source pairs in Roman commissioning deep
fields 1062 (EDFS) and 1084 (PFAC), audit scope of this wave. BOTH members
must independently pass the qsolocus AGN colour box and point-like cuts.
Folders ONLY: code/muse_dualagn/, work/muse_dualagn/, skydex/muse_dualagn/.
No git/PRs/publishing; no edits to others. Cap 1 computing worker;
nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR threads=1 set in shell and
at script tops before numpy/scipy; start a worker only while 1-min load
<27, nothing at >=32 (AGENTS_COMMON 2026-12-12 ceiling). House credit in
any draft: discoverer "@pmcao, Anna Cao, Alex Cao"; found_by
"@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".

## 1. Novelty check FIRST (done before this freeze; stop if duplicate)
Read: AGENTS_COMMON.md; progress-muse.md boundaries (galaxypairs PR819
merged, qsolocus PR931 in held queue, xray PR761 merged); their RULES and
entries; skydex_repo grep for dual AGN / quasar pairs.
- galaxypairs PR819: galaxy-galaxy pairs, BOTH members EXTENDED (wave-3
  photo-z sample S, ext_f158>=0.5), photo-z agreement required, 1084 only,
  1.5-20 arcsec. Here both members POINT-LIKE (ext cuts below), no photo-z,
  AGN colour box for both members, 1062+1084. DISJOINT sample.
- qsolocus PR931: SINGLE isolated point sources in the z~1-2.5 quasar
  colour locus (its RULES: "single isolated point sources, neighbour and
  pixel cuts", distinct from close-pair searches). Its passers found no
  excess over shifted/scrambled controls. Here the unit is a PAIR of such
  sources at 1-10 arcsec; qsolocus neighbour/pixel isolation is dropped
  for the partner only. The colour boxes are REUSED from qsolocus (the
  only provenance-allowed definition); no new box is tuned here.
- xray PR761: counterparts of archival SIMBAD X-ray sources by position
  (1049/1062). Here Roman-only colour selection, no X-ray input. DISJOINT.
- Close-quasar-pair search (Skydex roman-commissioning-close-quasar-pair-
  search-null, PR618 family): starts from KNOWN quasar parents and grades
  companions, requiring AGN evidence for the primary only; companions with
  no AGN evidence are explicitly "not a pair candidate". Here neither
  member needs a known parent; BOTH must pass the colour box. Its
  positive_controls.csv (65 rows) has no F09 (1062) or F34 (1084) field
  row; checked pre-freeze. DISJOINT selection.
- lensedqso/lensedgal (muse): multiples around lens galaxies. No lens
  galaxy required or looked for here; a lensed interpretation is listed
  as an untested alternative for any passer, never claimed.
No existing entry does exactly this (both-members AGN-coloured point
sources, 1-10 arcsec, 1062/1084). STOP condition met nowhere: proceed.

## 2. Scope and parent provenance (frozen)
Parents are the highz masters work/highz/master/1062_*.parquet and
1084_*.parquet (read-only), the same parents as qsolocus, rebuilt here
with its frozen clean cuts so that clean colours are available for the
colour-scramble control; counts must reproduce qsolocus funnel.csv
(work/muse_qsolocus/results/funnel.csv, read-only) for 1062P/1084A tiers
A/B before any pair result is used (script asserts this).
PRIMARY tiers (candidate-eligible): 1062P and 1084A (F087 usable),
magnitude tiers A (m158 19-23) and B (23-25) only.
SECONDARY (counts only, never candidates): 1084B (qsolocus: weaker box,
captures ~90% of its clean sample, contamination-dominated) and tier C
(m158 25-26.5; qsolocus: point-like flag not trusted there, extended
gauge 6-12x). 1049 excluded entirely (single colour; out of audit scope).

## 3. Frozen per-member cuts (copied from qsolocus RULES sections 4-5)
Magnitudes AB = 31.4 - 2.5 log10(psf_flux_nJy).
Clean: finite psf_flux>0 in every required filter; aper02 SN (f2/e2)
>=10 in F158, >=8 in F106 and primary blue (F062 for 1062; F087 for
1084A), >=5 in F129/F184; point-like ext_f158<0.20 AND ext_f106<0.50;
ndet_f158>=2; NO image_flags cut (recorded only).
Boxes: 1062P: F062-F158 in [-0.40,+1.05] AND F106-F158 in [-0.35,+0.50]
AND F158-F184 in [-0.35,+0.45]. 1084A: F087-F158 in [-0.50,+0.60] with the
same F106/F184 cuts. 1084B secondary box and tier C as in qsolocus.
A "dualagn member" = clean + in-box. A primary PAIR = two members,
same program+tier family (1062P with 1062P; 1084A with 1084A),
1.0 <= theta <= 10.0 arcsec (frozen here, per task example).
Theta from 3D unit vectors, dot-product angle (unit-tested in script 01
on a hand pair and on the closest qsopair parents pair in-field if any).
Dedup BEFORE counting: members within 0.5 arcsec of each other
(overlapping-cell duplicate detections, precedent muse_galaxypairs A2)
are collapsed to one representative (brightest m158, tie smallest ra);
primary pair counts use the deduped list. Raw (pre-dedup) counts are
reported as a diagnostic only. A "system" is a connected component of
the deduped primary-pair graph (triples+ are one system, not pairs).

## 4. Controls (frozen; all per program+tier family, tiers A/B pooled
##    for pair counts with per-tier counts also reported)
C1 Randomised positions: permute (ra,dec) among deduped box members
   within (prog x tier-family x magtier), 200 realisations, seed
   20261213; recount 1-10 arcsec pairs. Preserves N, density and the
   colour/mag marginals; destroys clustering and true pairs. This is
   the chance AGN-pair rate implied by the single-member density.
C2 Shifted positions (per-source): each member displaced exactly
   300 arcsec in a uniformly random direction (seed 20261214, 20
   realisations), recount. A uniform shift of all positions is vacuous
   (preserves separations) and is NOT used.
C3 Randomised colours: permute each box colour independently among the
   CLEAN sample within (prog x magtier) (qsolocus Amendment-1 scramble
   method), 20 realisations seed 20261215; recount box membership, then
   pairs at the real positions. Breaks colour-colour correlation.
C4 Shifted box: primary colour +0.7 mag (same width, other cuts same),
   recount pairs at real positions.
C5 Analytic cross-check: expected chance pairs from member density,
   N(N-1)/2 * annulus(1-10as) area / footprint area, footprint from the
   union of distinct master cells x (0.0733 deg)^2 (overcover noted;
   C1 is the primary chance estimate, C5 is a sanity check only).
Excess criterion (frozen): primary-bin excess is "significant" only if
real > C1 mean + 3*sd(C1) AND real > max(C2,C3,C4 pair counts/means as
applicable). Otherwise the population result is a scoped limit, and
individual systems may be listed only as dispositioned candidates if
they pass every pixel/catalogue cut in sections 5-6. No population
claim from pixel passers alone.

## 5. Pixel verification (frozen cap and criteria)
Cap: ALL primary systems if <=40, else 40. Ranking frozen now:
systems with BOTH members m158>=20.0 first (bright-star/saturation
avoidance, qsolocus Amendment 2 precedent), then mean member m158
ascending (brightest first), then theta ascending. Systems with any
member m158<20.0 are catalogue-only, never claimed. Remainder beyond
the cap is catalogue-only and stated as such.
Method: L3 coadd cutouts per member own cell (qsolocus 03_pixel
machinery: cat_links per-visit rows within 4.5 px pick visit/filter;
orientation verified on the brightest source in the cell/visit per
program). Filters: F158 + primary (F062 for 1062, F087 for 1084A).
Per member: centroid offset <=0.15 arcsec (partner-masked within
0.4 arcsec of partner centre when same cell), growth f(0.4as)/f(0.2as)
<=1.25x same-coadd star growth, present (catalogue row) in both filters.
Two-point-source decisive test (same-cell systems, F158): a peak pixel
within 3 px of EACH catalogue position, and the sky-subtracted saddle
(minimum on the straight segment between the two peaks) < 0.5 x
min(peak1, peak2). Cross-cell systems cannot pass this test and are at
best AMBIGUOUS (stated). No third source within 1.2 arcsec of either
member brighter than that member - 2 mag (partner excluded); no spike
wedge toward a >50x bright neighbour (partner excluded); not on an
edge (100<=x,y<4900 in the 5000px cell).
Verdicts: PASS-TWO-POINT (all of the above), FAIL-BLEND/SINGLE (saddle
or peak/centroid/growth fails), FAIL-ARTEFACT (spike/edge/no row),
AMBIGUOUS (anything else, incl. cross-cell). NO dual candidate is
listed without PASS-TWO-POINT. Latent-image test (AGENTS_COMMON
2026-12-12 04:30) is required for any PASS system whose members rest
on a single date/visit (ndet evidence recorded per member from the
masters/cat_links); multi-visit members state NOT_APPLICABLE with the
reason. The test outcome is stated per candidate.

## 6. Catalogue disposition (pixel passers, per member; frozen)
Local: qsopair parents.csv (work/qsopair/, read-only) match <2 and
<10 arcsec per member; known-dual lists: qsopair known_in_footprint.csv
and the close-quasar-pair positive_controls.csv, matched to systems.
Skydex: code/skydex/match.py only (no rebuild) on pixel-sample members.
SIMBAD (Harvard TAP) and NED (TAP) 10 arcsec cones per member of
PASS-TWO-POINT systems, canary-confirmed first (ULAS J1120+0641 region
must return rows, qsolocus pattern); failures = "not checked" + reason
+ query date. Dispositions per member: known QSO / star / galaxy /
artefact / uncatalogued colour-consistent. A system is a candidate
only if PASS-TWO-POINT, both members uncatalogued in the above, and
the latent test passes or is not applicable. Known QSO+QSO or
known-dual-list systems are dispositioned KNOWN DUAL, not new.
Wording always: "AGN-coloured point-source pair candidate (no
redshift, no spectroscopy)"; never "dual AGN" for an unconfirmed system.

## 7. Positive control and planted test (frozen)
Positive control: known QSOs (qsopair parents z=1-2.5 in F09/F34,
qsolocus positive_1062/1084 matched rows) that pass clean+box: any
1-10 arcsec pair among them in our member list is a recovery; report
how many known-QSO members exist and whether any form a primary pair
(expected ~0; a null here bounds, not validates, pair recovery).
Planted catalogue test: synthetic box members planted at 1,2,5,9 arcsec
offsets from isolated real members, run through the same pair finder;
report recovery per separation (pipeline unit test only, no
sensitivity claim; pixel-level injection efficiency is NOT measured
and stated as such).

## 8. Deliverable / draft (frozen)
Dispositioned candidate table or scoped limits with real-vs-control
counts (expected outcome given qsolocus single-source null: chance
pairs at the C1 rate). Draft in skydex/muse_dualagn/ only if warranted:
staging script must fail if >95 files, >=4 MB total, any file
>500 KB, any image >150 KB, short_description >120 chars, or leftover
local path/account string; leftover test written if-grep-then-exit-1
and proven with a planted bad file in a scratch dry run; offline
validator run on the scratch copy. Amendments to these rules are
dated lines at the end of this file stating what had been seen.
HANDOFF.md in work/muse_dualagn/ kept current throughout.

## Amendment A1, 2026-12-12 (after first pair run; before any interpretation or pixel work)
What was seen: C1 (permute positions among box members within magtier)
returned exactly the real count in all 200 realisations for both families
(sd 0.0). Permuting positions among the members themselves leaves the
position SET unchanged, so pair counts are invariant by construction -
a vacuous control (same trap as qsolocus Amendment 1 and galaxypairs A1).
Fix (thresholds, boxes, separations, pixel cap unchanged): C1 is replaced by
C1a label permutation - permute the in-box label among CLEAN positions
within (prog x tier x magtier), N_box fixed per stratum, dedup <0.5as
applied per realisation, 200 realisations seed 20261213; and
C1b uniform-in-footprint - N_box(deduped) points uniform in the union of
distinct master cells (cell centres from clean-sample medians, side
0.0733 deg, approximate), 200 realisations seed 20261216.
Also seen: real 1-10as pair counts (1062P AB 2056, 1084A AB 516) far exceed
the uniform analytic expectation, driven by spatial concentration of box
members (1062: 288 of 2454 raw members in cell 057m50x37y49, 149 in
x37y50). Box membership selects mainly stars, which cluster; pair-count
excess over uniform/displaced controls therefore cannot be read as dual
AGN evidence. Population claim is withdrawn in advance unless real also
exceeds C1a (which preserves clean-sample clustering) by the frozen
criterion; individual candidates remain pixel+catalogue dispositioned only.
C2/C3/C4 first-run values are retained from 02_pairs.log; C3 is recomputed
in 02b with scrambled-N reported. Planted test at exactly 1.0as recovered
15/40 (boundary: spherical theta of a tangent-plane 1.0as offset can fall
below the 1.0as cut); at 2/5/9as recovery is 160/160.
