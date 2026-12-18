# muse_gaiadr4m13spec RULES — frozen 2026-12-14 (kurn clock), BEFORE any M13-cone
# spectroscopic matching/classification count by this agent

Task: Gaia DR4 spectroscopic-classification search in the M13 cone only
(centre 250.4218,+36.4599, r<=0.75 deg; Roman program 1055 footprint):
DR4 galaxy/QSO spectroscopic entries (galaxy_candidates/gum_galaxy with
redshift_ugc, qso_candidates/gum_qso with redshift_qsoc, grav_lens_redshift
supporting, ap_class supporting stellar check) matched to Roman M13 sources,
following muse_gaia4spec (deep fields 1049/1062/1084) method adapted to M13
as stated here before unblinding. Folders ONLY code/muse_gaiadr4m13spec,
work/muse_gaiadr4m13spec, skydex/muse_gaiadr4m13spec. No git/PRs/submissions.
1 worker. Gates: wait while 1-min load >=40, never start >=48. nice -n 19
ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR=1 before numpy in every script.
Sequential TAP only, generic UA sky-gaiadr4m13spec/1.0, results cached here.

## Dedup gate (done first, 2026-12-14, in 00_audit.py on kurn; no spec count taken)
- Own folders absent before this agent (kurn ls verified).
- muse_gaia4spec: DR4 spec cross-match in 1049/1062/1084 boxes ONLY.
- muse_gaiadr4m13xp: AP-XP/GSP-Phot x M13 (stellar parameters; no spec tables).
- muse_gaiadr4m13: DR4 PM membership + vari tables x M13 (spec tables excluded).
- muse_m13apclass (COMPLETE 2026-12-13): DR4 ap_class/DSC probability tiers x
  M13 cone. It queried qso_candidates/galaxy_candidates cone tiles (cached
  raw/qso_m13cone.csv 1232 rows, raw/galcand_m13cone.csv, raw/apclass_m13cone.csv;
  canaries K1-K3 PASS recorded in its HANDOFF) but its headline criterion was
  DSC tiers + PM gates, NOT finite spectroscopic redshift; only 11 headline
  associations, pixel-pass 1. This search is the disjoint spectroscopic-redshift
  slice (finite qsoc/ugc redshift + redshift probability) with gaia4spec
  verdicts; ANY object <2 arcsec from its 11 headline rows (or its pool) is
  overlap_any_prior and never re-claimed (dedupe stage, frozen below).
  Its cached cone tables are reused READ-ONLY because ESA TAP is down at
  freeze time (live probe 2026-12-14 returned HTTP200 HTML maintenance page;
  same outage logged by muse_gaiadr41043xp/muse_gaiadr4m13xp). Per-chunk
  provenance (cache_m13apclass_20261213 vs own live TAP) recorded; a cached
  table is MATCH-READY only if audit verifies file/headers/tap_log and the
  recorded canaries; otherwise NOT CHECKED. gum_galaxy/gum_qso/
  grav_lens_redshift have no M13 cache: own live queries attempted (3 tries,
  backoff); failure = NOT CHECKED per table, with a waiter chain to fetch
  them unchanged when ESA recovers. No empty result trusted.
- Wave-34 siblings muse_gaiadr41061spec/muse_gaiadr41007spec/
  muse_gaiadr41043spec/muse_gaiadr4eclipticspec: other footprints by name;
  audit greps for M13/1055 in any present.
- Skydex index: match.py --program 1055 + spec-topic grep in audit log.
Verdict recorded in audit log. Prior exposure disclosed: m13apclass/gaiadr4m13
aggregate counts seen in their HANDOFFs (DQ90Z 160 etc.); no new M13 spec
match, redshift count, or Roman-counterpart count computed before this freeze.

## Geometry, Roman parent, matching (frozen)
Cone C=(250.4218,+36.4599), r<=0.75deg (tangent-plane), same as gaiadr4m13.
Roman parent (read-only): work/m13/results/startable.parquet date==1 rows
(epoch 2026.85); columns ra/dec/sid/det/m_f146/m_f062/nn/r_arcmin/is_ext/
both_dates used. Gaia positions from the joined spec-table caches (gaia_source
ra/dec/ref_epoch/pmra/pmdec in those files). Extragalactic: no propagation,
EXCEPT if |pmra| or |pmdec|>10 mas/yr propagate by (2026.85-ref_epoch)*pm
and flag (gaia4spec). Primary radius 1.0 arcsec, ring 1.0-2.0 reported
separately; nearest spec entry wins per Roman source for counterpart tests.
Controls: spec positions shifted +60 arcsec Dec and +60 arcsec RA/cosdec,
same radii/criteria (except Skydex, stated), real vs shifted reported.

## DR4 tables and verdicts (frozen gaia4spec clauses)
Tables: qso_candidates (pQ/pG, redshift_qsoc/lower/upper/prob, alt),
galaxy_candidates (pG/pQ, redshift_ugc), ap_class (pS/pG/pQ supporting),
gum_galaxy/gum_qso/grav_lens_redshift (own live; NOT CHECKED if outage).
Own live canaries first (01_canary.py): C1 gaia_source cone 3C273 >=1 row;
C2 qso JOIN cone 3C273 >=1 with finite z; C3 galaxy JOIN cone M31 1deg >=1;
C4 cached-table round-trip (a cached source_id present in cone cache).
If live canary fails (outage), live tables NOT CHECKED; cached tables proceed
only under the provenance rule above. Class order: QSO if in qso_candidates
pQ>=pG (or gum_qso only); GALAXY if in galaxy_candidates pG>=pQ (or gum_galaxy
only); BOTH/AMBIG if both present tie within 0.1 (z qsoc first if finite else
ugc); STELLAR if ap_class pS>0.9 and pG+pQ<0.1 and no spec entry.
Verdicts: CONFIRM (entry <=1as; z agrees within max(0.10,0.15(1+z)) with any
Roman tentative branch — no Roman z exists for M13 cone sources, so CONFIRM
here means DR4 entry + Roman counterpart only, subtypes QSO/GALAXY/-NOZ),
CONTRADICT (stellar-dominated entry at <=1as for a spec candidate, or z
disagreement where a Roman z exists: none), NO-DR4-ENTRY, NOT-CHECKED per
table/object. No new redshift measured; DR4 z quoted with provenance only.

## Novelty criterion (frozen; claimed subset, pre-pixel/pre-dedupe)
An object is claimed-novel ONLY if ALL hold:
(1) DR4 QSO entry (qso_candidates pQ>=0.5 and pQ>=pG, or gum_qso only) with
    finite redshift_qsoc AND finite redshift_qsoc_prob>=0.5;
(2) Roman counterpart <=1.0 arcsec (propagated as above) in startable date1
    with finite m_f146 AND 15.0<=m_f146<=25.0 (<15 saturation-risk excluded);
(3) no Skydex index match <=5 arcsec (match.py);
(4) not <2 arcsec from any m13apclass headline/pool row, gaiadr4m13 finalist,
    known_all (work/m13/ext/known_all.csv 693), or simbad_field row.
Galaxy entries with finite ugc z meeting (2)-(4) are reported as catalogue
cross-ids/counts only, NOT claimed novel (gaia4spec List-C rule kept).
If >5 claimed pass, pixel-check only 5 brightest (smallest m_f146), stated.

## Pixel subset (frozen)
Cap 5 brightest claimed non-overlap. L2 calcut stamp (read-only import
code/muse_m13apclass/calcut.py, pattern of its 04_pixel.py): exposure from
work/m13/lc/{det}_d1_exposures.csv (index 100 as there), position from
{det}_d1_ref.parquet sid row (x_psf/y_psf). PASS requires centroid offset
<2.7px AND peak offset <=2.5px AND aperture growth (r6/r2) within 35% of
median growth of up to 3 nearby brighter comparison stars (>2000 nJy? use
their psf_flux 2e4-3e5, nn_distance>5, as in sibling) AND aper4>0.
Fetch failure = PIXEL_NOT_CHECKED. Latent: catalogue-level predecessor
fraction (1.2e-4 * brightest neighbour within 6px psf_flux / aper4) reported;
claim rests on multi-exposure date1 parent catalogue, stated per object.

## Known-object / dedupe checks (frozen)
Skydex match.py 5as on claimed pre-dedupe set (cached). On-disk known_all +
simbad_field <2as flags. SIMBAD Harvard TAP cone 2as, canary-gated on an
on-disk field row, for pixel-pass + claimed sets (cap 30 by m_f146);
failure = NOT CHECKED per row, never pass. NED: same canary gate; NED is
tied to pixel-pass finalists only; failure NOT CHECKED. Query dates logged.

## Planted test (frozen)
Synthetic rows through the verdict/novelty functions in-memory (real caches
untouched): QSO finite z+zprob0.9+Roman15-25 -> claimed; QSO no-z blocked;
QSO zprob0.3 blocked; GALAXY finite ugc -> catalogue-only (not claimed);
STELLAR ap_class -> CONTRADICT-STELLAR path; mag14.5 blocked (saturation);
tie pQ~pG -> BOTH/AMBIG. Plus match planted: synthetic PM source propagated
to <1as must match, at ref_epoch >1as must not be the nearest claimed.
Report per case; failure = pipeline lacking power, stated, not fixed post-hoc
(mechanics fixes dated).

## Draft rule (frozen)
Draft skydex/muse_gaiadr4m13spec/: novel claimed pixel-pass first if any
survive; else scoped limits/measurement entry (no "null result" in title;
wave-12: limits-only stays local). Entry: claim:, claim_type, viewer figure
with images.figure, reproduce: naming EVERY staged file. Staging: if-grep
leftover-path test proven with planted bad file in scratch dry run; <=95
files, <4MB, <=500KB/file, <=150KB/image enforced in stage script; offline
validator exit 0 recorded. Credit EXACT: discoverer "@pmcao, Anna Cao, Alex
Cao"; found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI
agent)"; measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis
carried out by Muse Ember 1.1 (AI agent) on the public products".
Every figure viewed. HANDOFF.md current. No git/PRs.
Amendments: dated entries below; none at freeze time.

## Amendment A1 (2026-12-14, mechanics only, before any match/novelty count)
First 02_build attempt crashed: source_id was parsed as float by pandas
(1.327e18) and int() failed, before any Roman matching. Fix: read
source_id as str and int(float()) guard. No sample/match/class/gate change.
Canary record stands: live ESA TAP FAIL (HTML outage), cached tables only.

## Amendment A2 (2026-12-14, mechanics only, before staging; v1 entry superseded, never staged)
Inspection of v1 outputs found two service-query bugs: (i) Skydex match keys were
taken from finding_id instead of the query column, so criterion (3) was not
actually applied in v1 claimed set (68->22 was driven by known lists); fixed to
key on "query" and rerun 03/04/06. (ii) SIMBAD endpoint/table form returned HTTP
400 and NED timed out at 90 s; SIMBAD now uses the sibling-proven Harvard
endpoint/query form (simbad.cfa.harvard.edu, basic table, DISTANCE ordering)
with an on-disk field-row canary, NED timeout raised to 180 s. No threshold,
radius, verdict or novelty criterion changed. V1 claimed/pixel/entry numbers
are superseded and stated in HANDOFF.

## Amendment A3 (2026-12-14, mechanics only, before staging)
A2's SIMBAD endpoint change alone still returned HTTP 400: the Harvard TAP
rejects the SELECT TOP form used in 03. Sibling-exact query form (no TOP,
canary on on-disk simbad_field row SDSS J164227.89+362045.3) returns 200.
03b_simbad.py applies that form to the claimed set; NED remains NOT CHECKED
(HTTP 502 at run time). A2 wording corrected here: the endpoint change was
not by itself the fix. No criterion/threshold changed.
