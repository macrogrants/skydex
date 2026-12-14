# muse_gaiadr4eclipticspec RULES — frozen 2026-12-14 BEFORE any ecliptic
# galaxy/qso candidate matching, classification count, or novelty count

Search: Gaia DR4 spectroscopic-classification candidates (galaxy_candidates
with UGC redshifts, qso_candidates with QSOC redshifts; gum_galaxy/gum_qso
and grav_lens_redshift supporting; ap_class stellar guard) in own cones
covering only the Roman ecliptic programs 1020 (19 fields s1020_p00..p18)
and 1083 (Orion mosaic + 303-deg stare), cross-matched to the existing
Roman quality samples. Method adapted from muse_gaia4spec (deep fields
1049/1062/1084: per-object 70-arcsec cones, 1.0/2.0-arcsec radii,
+60-arcsec shifted controls, prob-ordered class verdicts, frozen
novelty criteria, pixel cap 5 brightest). Adaptations for ecliptic
footprints are stated here and dated before unblinding.

## Dedup on disk first (done 2026-12-14 before this freeze)
- Own folders code/work/skydex muse_gaiadr4eclipticspec: ABSENT on kurn
  at audit time (checked by ls before writing any script).
- muse_gaia4spec (method parent, RULES/HANDOFF/entry read): DR4 spec
  cross-match for PFAC 1084 / COSMOS 1049 / EDFS 1062 lists A/B/B2/C
  only. No 1020/1083 cone queried there.
- muse_gaiadr4ecliptic (RULES/HANDOFF/entry read): observables are
  (A) DR4-only sources, (B) DR4 vari_summary characterisation,
  (C) high-PM DR4 stars, matched at 1 arcsec, 16 headline UNKNOWNs
  dispositioned. DISTINCT OBSERVABLE: here the observable is the
  DR4 galaxy/quasar candidate classification and UGC/QSOC redshift
  of sources in the same footprints. Its footprint_audit.csv,
  roman_sample_meta.csv and Roman quality samples are REUSED
  read-only (below); its headline list is a dedupe exclusion (N4).
- muse_gaiadr4eclipticxp (RULES/HANDOFF read): AP-XP/GSP-Phot stellar
  classification (teff/logg, DSC star/galaxy/quasar probs of bright
  point sources) at 2 arcsec. DISTINCT: XP stellar parameter classes
  vs galaxy/qso candidate redshifts here. Its pixel-pass list is a
  dedupe exclusion (N4). No galaxy_candidates/qso_candidates
  redshift search for 1020/1083 exists in either sibling.
- Skydex index check is run in 03_match (match.py, 5-arcsec radius on
  novelty candidates, criterion N2) and at audit time the program
  listings for 1020/1083 in the ecliptic siblings show movers, KBOs,
  vari/PM/XP remainders and no DR4 spec-classification entry.
Verdict: ecliptic DR4 spectroscopic-candidate search NOT covered.
Proceed. Stop-on-duplicate condition not met.

## Machine / access (frozen)
Kurn only, no Mac compute (scripts authored in the synced tree, copied
to kurn, every execution on kurn; only viewing of copied figures on
the Mac). Own folders ONLY code/, work/, skydex/ muse_gaiadr4eclipticspec.
1 computing worker at a time. Gate before every compute step: start
only while 1-min load <40, wait while >=40, never start at >=48
(launcher in run_all.sh enforces both bounds). nice -n 19 ionice -c3;
OMP/OPENBLAS/MKL/NUMEXPR threads=1 in os.environ before numpy in every
script; <=~20 GB/process. ESA TAP sequential only (1 request in flight,
>=0.6 s spacing, generic UA sky-gaiadr4eclipticspec/1.0).
ESA outage rule (AIP precedent, muse_gaiadr4eclipticxp Amendment A2):
try ESA sync once per run; if it returns the unavailable page or fails,
switch once to the AIP official partner async TAP
(gaia.aip.de/tap/async), disclose the endpoint in the entry, and keep
it for the run. Canary must PASS on the chosen endpoint before any
footprint query is trusted. If both endpoints fail after bounded
retries (3 tries, backoff 5/15/30 s), stop: record NOT CHECKED, build
the fallback NOT-CHECKED draft, and rerun unchanged when TAP recovers.
No frozen waiter loop beyond those bounded retries. No git/PRs.

## Footprints and own cones (frozen)
21 subfields from the parent footprint_audit.csv (19 x 1020, 1083_orion,
1083_303), boxes expanded by 0.1 deg for TAP supersets only; a spec
entry counts as in-footprint only via its Roman counterpart match.
Own cones: per subfield, tile centres on a 0.6-deg grid (RA step
0.6/cos(dec)) covering the expanded box, radius 0.5 deg, dedupe by
source_id per subfield/table. gum_galaxy/gum_qso: direct BETWEEN boxes
on their ra/dec columns over the same expanded boxes. No cone outside
1020/1083 is queried (canary cones on 3C 273 / M31 / Sirius field are
path controls only, never science rows).

## Roman parent sample (frozen, read-only reuse)
work/muse_gaiadr4ecliptic/roman/sample_<field>.parquet for the 21
subfields (its RULES section 2 quality cuts: 1020 snmax>=10 and n>=3;
Orion S/N>=10, ndet>=2, ext<0.5 in >=1 filter; 303 S/N>=10, >=2 filters,
>=3 detections). Columns used: rid, ra, dec, ndet, snmax, best_filt,
best_ab, ext_best, nn, mjd. Field epoch = roman_sample_meta.csv
mjd_median per field. Galaxies are not required to be point-like
(no ext<0.2 cut here; that was the XP sibling's stellar sample).

## Gaia retrieval (frozen; canary first, cached, sequential)
Inventory first via TAP_SCHEMA for gaiadr4.gaia_source,
galaxy_candidates, qso_candidates, gum_galaxy, gum_qso,
grav_lens_redshift, ap_class (sister schema caches used only for
column names; every table re-verified by own canary). A table is
MATCH-READY only if listed, its must-return control returns rows,
and its footprint queries complete; otherwise NOT CHECKED per table.
Canaries (before footprint queries): C1 gaia_source 0.1-deg cone on
3C 273 field >=1 row; C2 qso_candidates joined cone on 3C 273 >=1 row
with finite redshift_qsoc; C3 galaxy_candidates joined 1.0-deg cone
on M31 >=1 row; C4 source_id round-trip on a C1 row; C5 ecliptic cone
0.1 deg at s1020_p00 centre TOP 20 = 20 rows; C6 known control
source 1652371603508534656 (gaia4spec CONFIRM-QSO, z 1.178) returns
its qso_candidates row. If C2/C3 fail, that table is NOT CHECKED and
no verdict rests on it. Tile failures after 2 tries are logged and
counted NOT CHECKED for that tile.

## Matching (frozen radii, propagation, controls, planted)
Spec-entry positions from the gaia_source join (gal/qso tiles) or gum
ra/dec. Galaxies/quasars: intrinsic PM/parallax ~0 stated; no
propagation unless the matched gaia_source row has |pmra| or |pmdec|
> 10 mas/yr, in which case propagate by (field_epoch_year - ref_epoch)
x pm (cos(dec) RA term) and flag it. Field epoch year from the meta
mjd_median. Primary radius 1.0 arcsec, secondary ring 1.0-2.0 arcsec
reported separately. Nearest Roman entry wins (tangent-plane KDTree
per subfield, workers=1). Controls: Roman positions shifted +60 arcsec
Dec and +60 arcsec RA/cos(dec), matched identically; real vs shifted
counts reported at 1.0 and 2.0 arcsec. Planted test: 20 synthetic spec
rows placed at the propagated-back positions of 20 named Roman sample
rows (known PM 10,-5 mas/yr, ref_epoch 2017.5) must be recovered
20/20 at <1.0 arcsec through the same matcher before matched counts
are trusted (logged in planted_test.csv).

## Class verdicts (frozen; gaia4spec order, adapted to matched rows)
For a spec entry with a Roman counterpart <=1.0 arcsec: QSO if in
qso_candidates with prob_quasar >= prob_galaxy (or gum_qso only);
GALAXY if in galaxy_candidates with prob_galaxy >= prob_quasar (or
gum_galaxy only); BOTH/AMBIG if in both with probs within 0.1
(redshift then qso first if finite, else ugc, ambiguity stated);
STELLAR-GUARD if ap_class star prob > 0.9 and galaxy+quasar probs
< 0.1 and no gal/qso candidate entry. Redshifts quoted with
lower/upper where present; no new redshift measured here. Counts are
catalogue cross-identifications, not new objects.

## Novelty criterion (frozen; claimable cross-id only if ALL hold)
N1: galaxy_candidates entry with prob_galaxy>=0.5 and finite
redshift_ugc, OR qso_candidates entry with prob_quasar>=0.5 and
finite redshift_qsoc with redshift_qsoc_prob>=0.5 (galaxies have no
ugc prob column in inventory; if inventory shows one, >=0.5 applies).
Gum-only entries are catalogue cross-ids only, never novelty.
N2: no Skydex index match within 5 arcsec (match.py current index).
N3: Roman counterpart within 1.0 arcsec in the parent quality sample
with finite best_ab in [15,26] (saturation guard below 15 stated).
N4: not within 2 arcsec of any gaiadr4ecliptic headline position or
gaiadr4eclipticxp pixel-pass position (dedupe lists read read-only).
N5: ap_class stellar guard does not fire (star>0.9 and gal+qso<0.1
with a spec entry is CONTRADICT-GUARD, reported, not novelty).
If >5 objects meet N1-N5, pixel-check only the 5 brightest (smallest
best_ab), stamps needed-only, deleted after inspection, truncation
stated. Pixel PASS-CENTRED (frozen): centroid offset <=0.33 arcsec
in the best-exposure L2 stamp AND r=5px-equivalent aperture S/N>=5
AND growth f(0.4as)/f(0.2as) finite in [0.4,3.0]. Latent screen: for
the pixel exposure, check the same detector pixel in the preceding
exposure on that detector for a bright (AB<17) source; a preceding
bright source within 2 px flags LATENT-SUSPECT and blocks PASS.
Parent Roman sources rest on >=2-3 catalogue detections, stated per
object; a pixel PASS is verification of the catalogue counterpart,
not a single-date discovery.

## Controls, reporting, draft (frozen)
Real vs shifted counts per subfield group (1020 / Orion / 303) and
pooled at 1.0/2.0 arcsec; per-object tables for all <=2-arcsec matches
with verdicts complete before any novelty object is reported. Draft
claim: only DR4 classifications/redshifts as catalogue facts with
Roman cross-ids in 1020/1083, plus pixel-passed novelty cross-ids if
any meet all criteria. Limits material is a compact fallback only.
House credit EXACT: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried
out by Muse Ember 1.1 (AI agent) on the public products".
Staging: <=95 files, <4 MB total, <=500 KB/file, <=150 KB/image;
leftover-path test written as if-grep-then-exit and proven with a
planted bad file in a scratch dry run; offline validator exit 0.
claim:/reproduce: (naming every staged file) complete in the entry.

## Amendments
A1 (2026-12-14, mechanics only; seen before this amendment: first canary
run on the AIP fallback endpoint. gaia_source cones C1/C5 passed, but the
TAP_SCHEMA inventory check compared bare table names against the AIP
endpoint's fully-qualified table_name values, so C2/C3/C6 were skipped
without being queried and the run fell back to NOT CHECKED. A direct
probe then showed C2 (3C 273 qso join, z 0.157), C3 (M31 galaxy join)
and C6 (control quasar 1652371603508534656, z 1.178) all pass on the
same endpoint. Fix: strip the schema prefix when parsing the inventory
and run C2/C3/C6 unconditionally; the canary pass criteria C1-C6 are
unchanged and still required before any footprint query. No cut,
radius, verdict or novelty criterion changed; no survivor had been
seen (no footprint query had run). The fallback NOT-CHECKED draft from
the first run is discarded and rebuilt by the rerun.
A2 (2026-12-14, query strategy only; seen before this amendment: canary
PASS on the AIP endpoint, then the first 4 galaxy tile cones for
s1020_p00 took about 45-90 s each with gateway retries, projecting
many hours for the full tile grid). Change: replace tiled cone joins
with IN-list chunks (5000 ids, split-on-fail recorded) over the cached
gaiadr4ecliptic gaia_source cone ids per subfield (same 0.5-deg tile
coverage of the same expanded boxes, eclipticxp precedent), joined to
gaia_source for positions; gum boxes unchanged. No footprint, cut,
radius, verdict or novelty criterion changed; no matching had run and
no survivor had been seen. The 4 tile caches are kept in raw/ for
provenance and not used by the matcher.
A3 (2026-12-14, query strategy only; seen before this amendment: the
A2 join form (gaia_source joined to the spec table over 5000-id IN
lists) received gateway 504s at submit and completed no chunk in
about 4 minutes). Change: single-table IN-list queries against
galaxy_candidates/qso_candidates alone (2000 ids, split-on-fail to
1000/500 recorded), with ra/dec/ref_epoch/pm/parallax/G attached from
the cached cone rows for the same ids (eclipticxp single-table fetch
pattern). Same id universe, same tables, same columns for verdicts;
no cut, radius or criterion changed; no matching had run.
A4 (2026-12-14, query strategy only; seen before this amendment:
probes on the AIP endpoint timed an IN-1000 single-table query at
about 57 s and a 2000-id chunk all-retries gateway 504, while a
0.5-deg galaxy cone tile took about 23 s and a gum box about 17 s;
the A3 IN-list form would need roughly 560 jobs against roughly 260
tile jobs). Change: restore the original tiled-cone form (0.6-deg
grid, 0.5-deg radius, gaia_source join) plus gum boxes, resuming from
the 4 cached p00 galaxy tiles. A2/A3 IN-list caches (none completed)
are not used. No footprint, cut, radius, verdict or novelty criterion
changed at any amendment; no matching had run at any point.
A5 (2026-12-14, retry budget only; seen before this amendment: the
AIP gateway deteriorated, with consecutive tile failures each burning
about 10 minutes in nested retries (2 attempts x 3 tries) at submit
504). Change: per-tile budget cut to a single tapdf call with 2 tries
for cone and gum queries in 02_fetch. Failed tiles are recorded FAIL
in fetch_log and get one clean second pass (fail markers removed,
02_fetch rerun resume-safe) after the first pass completes, before
matching. No footprint, tile geometry, cut, radius or criterion
changed; matching had not run.
A6 (2026-12-14, outage completion; seen before this amendment: after
72 of 156 tile jobs (fields s1020_p00-p09), both endpoints failed
consecutive queries for over 15 minutes (ESA unavailable page; AIP
gateway 504 including on a simple 0.1-deg cone control). Decision:
complete this run on the retrieved tiles with every unretrieved
subfield explicitly NOT CHECKED in the entry claim and body
(completeness derived from the raw cache inventory in 05), rather
than present partial counts as full coverage. Matching, controls,
planted test, novelty screens and pixel vetting run unchanged on the
retrieved subset. The ap_class/grav_lens fetch aborts to NOT CHECKED
on first TAP failure (status recorded in match_summary.json) so the
run cannot burn hours in retries. Rerun instruction when TAP
recovers: rerun 02_fetch.py (resume-safe, completes missing tiles),
then 03-05 unchanged. No cut, radius, verdict or novelty criterion
changed by the outage; no matching had run before this amendment.
A7 (2026-12-14 resume, dated before the completed fetch and before
any re-screened novelty list was seen): the pixel set is frozen to
the 5 rows already vetted in the partial run (source ids
2621405839978754176, 4426937695250905600, 6797485829888409472,
2621429719996715904, 3876161603289163392), intersected with the
re-screened novelty list. No additional row is pixel-vetted in the
completion run (cap stays 5 incl. those rows; rows demoted by the
completed ap_class guard are reported as demoted, not replaced).
04_pixel.py implements this by reading the previous
pixel_verdicts.csv at start; from-scratch reruns without that file
keep the original 5-brightest rule. No threshold changed.
