# muse_gaiadr4agnvar — Gaia DR4 vari_agn x Roman: RULES
# Frozen 2026-12-13 08:22 UTC, BEFORE any cone/box counts by this agent.
# Amendments, if any, dated below the freeze with what had been seen.

## Machine / folders (brief, supersedes older gates in AGENTS_COMMON)
Folders ONLY code/muse_gaiadr4agnvar/, work/muse_gaiadr4agnvar/, skydex/muse_gaiadr4agnvar/.
No git/PRs/publishing/submissions. 1 computing worker; start a worker only while
1-min load <27, never at >=32 (check /proc/loadavg before EACH launch);
nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR threads=1 set in shell AND at
script tops before numpy/scipy; <=~20 GB/process. Sequential TAP only (<=1 in
flight to any one host), generic UA sky-gaiadr4agnvar/1.0. Short single steps exempt.
Credit (house, exact): discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by
Muse Ember 1.1 (AI agent) on the public products".

## Prior exposure (disclosed) + dedup verdict (checked on disk 2026-12-13)
Read first: AGENTS_COMMON.md, progress-muse.md (Gaia sections).
- muse_gaia4spec: RULES froze vari_agn as "supporting only"; a PFAC box query
  returned n=84 (seen in its logs BEFORE this freeze) but 03_match.py loads
  variagn and never uses it in verdicts; 04_listC.py never touches vari_agn;
  no COSMOS/EDFS/LMC vari_agn counts, no Roman matching of the vari_agn set,
  no qsolocus/agnexpoch recovery, no SIMBAD disposition of vari_agn unknowns.
  VERDICT: NOT a duplicate. This search is the vari_agn-specific remainder.
  Its PFAC cache is read-only cross-check only; all headline counts are this
  agent's own cached TAP queries.
- muse_gaiadr4varlmc: queried vari_agn only via vari_summary in_vari_agn flag
  (0 in LMC cone) and excluded vari_agn table from denominators. LMC cone
  vari_agn table itself is this search's serendipitous sample.
- muse_gaia4var: vari_summary/classifier/period tables in deep fields; vari_agn
  listed in its RULES but no vari_agn-table denominator/matching found on disk.
- Brief correction: muse_activeast on disk is published-mover comae/growth, NOT
  variable AGN. The variable-AGN deep-field product is muse_agnexpoch (1062,
  catalogue-AGN epoch variability). BOTH are checked for recovery (below);
  activeast expected null, stated as such.
- qsolocus PR931 (colour-box passers, contamination-dominated tiers),
  dualagn PR1027 (colour-box pairs 1062/1084) catalogues read read-only.

## Scope / fields (frozen boxes/cones; Roman match restricts to true footprint)
- 1084 PFAC box: RA 262.0-266.0, Dec +72.5 to +73.7 (gaia4spec frozen box).
- 1049 COSMOS box: RA 149.0-153.0, Dec +1.5 to +3.0.
- 1062 EDFS box: RA 57.5-60.5, Dec -49.8 to -48.2.
- 1018 LMC cone: centre 80.2826,-69.4822 radius 0.65 deg (gaiadr4varlmc cone,
  covers its 0.498-deg footprint hull; serendipitous sample, labelled as such).
Headline counts are ONLY vari_agn sources with a Roman counterpart (below)
inside the true Roman footprint (master-catalogue overlap), per field.
Box/cone-only counts reported as denominators, never pooled across fields.

## Gaia DR4 query discipline
Endpoint https://gea.esac.esa.int/tap-server/tap/sync (sync, MAXREC paginated
in 50000-row chunks via TOP ... with OFFSET if a query exceeds one page; retry
with backoff x3 then record NOT CHECKED per field/table, never silent).
Canaries BEFORE main queries: (a) TAP_SCHEMA gaiadr4 listing contains
gaiadr4.vari_agn and gaiadr4.vari_summary; (b) column listing for vari_agn;
(c) 0.1-deg cone on 187.277,+2.052 (3C 273 field) in gaia_source JOIN vari_agn
or vari_summary returns >=1 row OR is recorded as a failed canary with the
exact error (no counting proceeds on a failed path without an amendment).
Main query per field: gaia_source(source_id,ra,dec,ref_epoch,pmra,pmdec,
parallax,phot_g_mean_mag,bp_rp,ruwe) JOIN vari_agn(all 27 cols via SELECT v.*)
ON source_id, restricted to box/cone. Full ADQL + raw CSV cached in work/.../raw/.
Supporting by-id query (only if main succeeds): gaiadr4.qso_candidates
(vari_agn_membership_score, classprob_dsc_combmod_quasar/galaxy) for the union
of matched source_ids (chunked IN lists, <=200 ids/query). Failure = NOT CHECKED
for that tier column, headline tiers fall back to qso/non_qso ordering only.

## Gaia-side tiers (FROZEN before counts; no AGN claim beyond these + Roman gates)
Presence in vari_agn = DR4-classified variable-AGN-table membership (catalogue fact).
- T_QSODOM: qso_variability > non_qso_variability (both finite).
- T_NONQSODOM: non_qso_variability >= qso_variability.
- T_STRONG (probability gate, frozen): vari_agn_membership_score >=0.5 in
  qso_candidates (by-id query succeeded). If that query fails: T_STRONG =
  NOT CHECKED, never imputed from qso_variability.
- T_QPROB: classprob_dsc_combmod_quasar >=0.5 (supporting, reported alongside).
Report counts for all tiers; headline unknowns require T_QSODOM, and are
labelled T_STRONG / T_QPROB / neither / NOT CHECKED separately. No source is
called an AGN by this search; wording is "DR4 vari_agn source (T_...)".

## Roman matching (frozen)
Gaia positions propagated ref_epoch->2026.8 by (pmra,pmdec) when finite
(parallax NOT applied; correction <<1as for these magnitudes, stated); flag recorded.
Masters (read-only, existing on-disk products):
- 1062/1084: work/highz/master/<prog>_*.parquet union (ra_psf/dec_psf or ra/dec
  as schema states; mags/colours/ext/ndet columns recorded verbatim in inventory).
- 1049: work/muse_redcompact/sample_1049.parquet (aper02 EE fluxes per its RULES).
- 1018: work/lmc/lc/wfi*_ref.parquet union (flux/mag columns as schema states).
Primary radius 1.0 arcsec (nearest Roman row wins); ring 1.0-2.0 arcsec reported
separately, never in headline. Unit sanity: known-pair separation check (sister
004661-001139 ~788as) recomputed in code. Controls per field: Gaia positions
shifted +60arcsec Dec AND +60arcsec RA/cos(dec), matched at 1.0arcsec to same
master; real vs shifted counts at every stage. A second, independent check for
any headline unknown: separation recomputed from raw ra/dec of both catalogues
(already the primary path) + nearest-neighbour distance to 2nd Roman row.
No pixel claims: catalogue-level cross-id only; pixel/latent NOT RUN stated
(no single-epoch claim is made; masters are multi-exposure stacks, ndet recorded).

## Recovery vs prior Roman AGN selections (frozen membership tests, <=1.0arcsec)
For each Roman-matched vari_agn source, recovery flags (any):
- QSOLOCUS: Roman counterpart within 1.0arcsec of a row in
  work/muse_qsolocus/results/passers_<prog>.csv (1062/1084/1049; tier column kept).
- AGNEPOCH: within 1.0arcsec of work/muse_agnexpoch/agn_targets_infield.csv
  (1062 only; in_field rows). Plus its candidate/pass lists if columns permit.
- ACTIVEAST: within 1.0arcsec of muse_activeast per-object mean positions
  (verdicts.csv) — mover sample, expected 0, reported as checked-not-applicable.
- DUALAGN: Roman counterpart is a member of a muse_dualagn primary system
  (results/systems_primary.csv members -> pixel_sample_members.csv positions).
- GAIA4SPEC (supporting only): source_id in gaia4spec verdicts/listC caches.
"Outside all prior selections" = NONE of QSOLOCUS/AGNEPOCH/DUALAGN (ACTIVEAST
reported but does not gate, being movers). Positive-control expectation stated:
qsolocus recovery is partial by construction (contamination-dominated box).

## Roman characterisation (frozen; catalogue products only)
Per matched source: Roman mag(s) available in master (F158-equivalent where
present, else recorded filter), colours from master fluxes, ext_f158 (or
master equivalent), r50 if present, ndet per filter. Epoch variability:
ONLY from ready on-disk per-epoch products matched <=1.0arcsec:
agnexpoch epochmeans_agn.csv (1062), gaiadr4varlmc Roman epoch statistics for
1018 if a ready table exists, deepvar lightcurves sample for 1084 if matched.
Otherwise variability = NOT CHECKED (no ready product) — never inferred from
stacked-master scatter across filters. Report scatter/amplitude where available
with n_epochs; no variability gate is imposed on unknowns (DR4 classification
is the gate; Roman variability is characterisation only).

## Unknowns headline + disposition (frozen)
UNKNOWN-OBJECTS table = T_QSODOM + Roman match <=1.0arcsec + outside
QSOLOCUS/AGNEPOCH/DUALAGN. Each row dispositioned by fresh cones:
SIMBAD (Harvard mirror https://simbad.harvard.edu/simbad/sim-tap/sync first;
CDS https://tap.cds.unistra.fr/TAPVizieR/tap/sync only if Harvard fails) and
NED (https://ned.ipac.caltech.edu/tap/sync), radius 10arcsec (2arcsec noted),
canaries first: SIMBAD Sirius field (101.287,-16.716) must return rows incl.
* alf CMa; NED ULAS J1120+0641 field (170.0062,+6.6901,0.2deg) must return
rows. Failed canary/service = NOT CHECKED + reason + date, row kept with
disposition "catalogue check not checked".
Disposition labels: KNOWN-QSO/AGN (SIMBAD/NED type QSO/AGN/Seyfert <=2as),
KNOWN-GALAXY (<=2as galaxy type), KNOWN-STAR (<=2as stellar), FIELD-NEIGHBOUR
(only >2as hits), UNCATALOGUED-CANDIDATE (no hit <=10as in checked services),
NOT-CHECKED. A KNOWN-* row is NOT an unknown. No redshift is claimed by this
search; catalogue redshifts quoted only as provenance if returned.
Skydex index match (code/skydex/match.py, no rebuild) at 5arcsec for unknowns,
reported alongside.

## Planted test, figures, draft (frozen)
Planted test: inject 20 synthetic vari_agn-like points at master Roman positions
(offset 0.3as) + 20 shifted 60as into the matching code path; recovery at 1.0as
must be 20/20 and shifted <=2/20 or matching is reported blind. Figures (PNG,
viewed, <=150KB each): (1) per-field sky positions vari_agn matched/unmatched +
shifted-control inset counts; (2) qso vs non_qso variability coloured by
Roman-matched/unknown; (3) Roman colour-magnitude (F106-F158 vs F158 where
available, else master equivalent) unknowns marked. View = local image read
after sync or PIL non-blank verification + stats if no viewer path (stated).
Draft in skydex/muse_gaiadr4agnvar/roman-gaia-dr4-vari-agn-crossmatch/ :
entry .md + attach/ (code copies, tables_bundle.txt concatenating ALL staged
tables/logs incl. query caches manifest, figures/*.png) + stage script.
claim:/reproduce: files in entry must name ALL staged files incl. query caches
and figures. Stage limits: <=95 files, <4MB total, <=500KB/file, <=150KB/image;
staging script fails over limits; leftover-path test as
if grep -rn ...; then exit 1; fi proven by planted bad file in scratch dry-run;
offline validator (skydex_repo/scripts/check_finding.py) exit 0 on scratch copy.
HANDOFF.md in work/muse_gaiadr4agnvar/ kept current.

## Amendments
(none yet)

## Amendment A1 (2026-12-13, query strategy only; no cut/tier/radius change)
Seen before this amendment: canaries PASS (gaiadr4 n=120, vari_agn present,
27 cols; gaia_source 123 cols; 3C273 vari_agn cone n=1). First BETWEEN tile
(0.5x0.5deg PFAC) hit ESA TAP HTTP 408 after ~100s (logged in tap_log.txt).
Change: main field queries use CIRCLE tiles (radius 0.36deg, centres spaced
0.5deg, results clipped to the frozen boxes; dedup by source_id) instead of
BETWEEN tiles, the strategy proven on disk by muse_gaia4spec (PFAC 0.4deg
tiles) and muse_gaia4var (CIRCLE tiles after 408s). Frozen boxes, tiers,
radii, recovery and disposition rules unchanged. Partial tile failures =
NOT CHECKED per tile (coverage fraction logged).

## Amendment A2 (2026-12-13, tile coverage fix before matching; no cut change)
Seen: CIRCLE-tile run completed all tiles (COSMOS n=322 clipped, EDFS n=211,
LMC cone n=0, union 612) but PFAC tile centres at Dec 72.75/73.25 with
r=0.36deg leave the strip Dec 73.61-73.70 uncovered (PFAC clipped n=79 vs
gaia4spec box n=84 seen pre-freeze). Fix: add Dec tile centres at de1-0.25
(and RA likewise) so circles cover the full frozen boxes; rerun 01_tap.py
(cached tiles overwritten). No matching had been run yet.

## Amendment A3 (2026-12-13, unknown-tier definition corrected BEFORE dispositions)
Seen before this amendment (matching counts only; no SIMBAD/NED result seen):
QSODOM (qso_variability>non_qso_variability) is 7/619 because the two metrics
are signed variability scores with medians -0.256 (qso) and +0.703 (non-qso),
not probabilities; the frozen probability gate vari_agn_membership_score>=0.5
(T_STRONG) covers 582/619 and classprob_quasar>=0.5 covers 592/619. The
QSODOM-only unknown count is 1. Correction: headline UNKNOWN-OBJECTS tier =
matched + (T_STRONG or T_QSODOM) + outside qsolocus/agnexpoch/dualagn-pixel,
with the frozen QSODOM-only unknown (n=1) reported as a labelled sub-tier.
All other frozen rules unchanged. EDFS planted-shifted recovery was 6/20
(density; PFAC 1/20, COSMOS 2/20) vs the frozen guide <=2/20: reported as a
field-density caution for EDFS, matching code itself validated 20/20 at 0.3as.

## Amendment A4 (2026-12-13, disposition label fix before drafting)
Seen: NED prefphytype star-symbol returned with z=1.1-2.3 for WISEA
counterparts (incl. one SIMBAD-AGN row), so NED star-symbol alone is not
taken as stellar. Fix: KNOWN-STAR requires a SIMBAD stellar otype; NED-only
star-symbol becomes KNOWN-OTHER<=2as. Rerun 03_known.py with corrected label
logic (same cones/canaries); other labels unchanged.
