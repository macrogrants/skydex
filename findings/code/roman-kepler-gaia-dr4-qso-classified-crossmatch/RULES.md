# muse_gaiadr4kepqso — Gaia DR4 QSO/AGN-classified (ap_class/DSC) sources in the Kepler tile x Roman 1087: RULES
# Frozen 2026-12-14 09:40 UTC (kurn clock) BEFORE any ap_class/DSC cone count by this agent.
# Amendments, if any, dated below the freeze with what had been seen.

## Machine / folders / publishing (brief + PLAN_BACKGROUND.md)
Folders ONLY code/muse_gaiadr4kepqso/, work/muse_gaiadr4kepqso/, skydex/muse_gaiadr4kepqso/.
Compute on kurn ONLY (no Mac compute). No git/PRs/publishing/submissions — coordinator local
check only. 1 computing worker; start a worker only while 1-min load <40, NEVER at >=48
(re-read /proc/loadavg before EACH launch; gated launcher re-checks, never busy-loops);
nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR threads=1 in shell AND at script tops
before numpy/scipy; <=~20 GB/process. Sequential TAP only (<=1 in flight per host),
generic UA sky-gaiadr4kepqso/1.0, read-only queries. Short single steps (writing,
validator, plots) exempt from the load gate per AGENTS_COMMON.md.
House credit EXACTLY: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products".

## Dedup / novelty gate (checked on disk on kurn BEFORE this freeze; disclosed prior exposure)
Read: AGENTS_COMMON.md, progress.md tail (local mirror), PLAN_BACKGROUND.md (kurn),
progress-muse.md tail (kurn, waves to 31), work/muse_gaiadr4qsolmc/RULES.md+HANDOFF.md,
work/muse_kepleragn/RULES.md+HANDOFF.md+summary.txt, work/muse_kepgaia4new/RULES.md (head).
- muse_kepqsocand (wave 12, DR4 DSC quasar/galaxy x Kepler): code/, work/, skydex/ folders
  DO NOT EXIST on kurn at this check (re-confirmed 2026-12-14; Wave12 folder was empty).
  Wave-31 line in progress-muse.md announces THIS gaiadr4kepqso launch as its successor.
- muse_gaiadr4qsolmc (COMPLETE, local-only): PRIMARY gaiadr4.qso_candidates JOIN gaia_source
  in a single 0.65deg LMC cone (80.2826,-69.4822) x Roman 1018/1006, DQ50/DQ90/AP/PM-LMC
  gates. Field is the LMC, not Kepler. This search is its Kepler-tile counterpart (distinct
  field, distinct Roman master/epoch/control population); recipe mirrored, not repeated.
- muse_kepleragn (COMPLETE, held local): PRIMARY gaiadr4.vari_agn x Kepler tile S1 (1087
  pm obj master) + S2 (1043 kepcolvar). Its qso_candidates fetch was BY-ID SUPPORTING for
  the vari_agn tile union only (14,675 ids; probQ>=0.5 n=13,499 reported as a tier column);
  its headline unknown tier is (vari_agn_membership_score>=0.5 OR qso_variability>
  non_qso_variability), NOT a primary DSC probQ cone selection. No Kepler-tile primary
  qso_candidates cone product exists in kepleragn (its raw/ holds variagn tiles + by-id
  qso_candidates for vari_agn ids only), kepvar4 (vari_agn presence-only), or elsewhere
  on disk (grep qso_candidates in code/muse_kep*/muse_gaiadr4*/muse_kepleragn checked).
  VERDICT: proceed — first primary DSC qso_candidates cone search over the Kepler tile.
  Overlap guard (frozen below): source_ids already in kepleragn's pre-disposition unknown
  set cannot enter THIS headline table; overlap is reported, not re-claimed.
- muse_kepgaia4new: DR4-new/DR3-absent Roman matches in 1087 (gaia_source primary); no DSC
  tier selection. muse_gaiadr4agnvar: vari_agn x deep fields + LMC cone n=0. Distinct scopes.
- Skydex index: per-pool 5arcsec match.py applied below (no rebuild by this agent);
  program-1087 listing recorded in the disposition log.

## Scope / footprint (frozen)
- Gaia TAP geometry = kepleragn/kepvar4-validated tiles: r=2.0deg CIRCLE tiles, step 2.6deg
  in Dec (36.5 to 53.0) and 2.6/cos(dec) in RA (279 to 303); dedupe by source_id.
  Footprint membership for headline counts is decided ONLY by a Roman 1087 master match
  (below), never by tile membership. Tile-union and per-tile-failure counts are denominators.
- Roman stratum (single, frozen): S1 program 1087 Kepler mega tile, F146 only, master
  work/pm/kepler1087/obj.parquet (11,205,030 PS1-anchored rows; cols incl. rra/rdec,
  mag=F146 AB, n_exp/n_good, sharp, ext, ndate, snr, tR). Stated limit: PS1-anchored
  (Roman sources with no PS1 first-epoch object absent). No 1043/1007 stratum in this
  search (those are kepleragn S2/S3 scope; stated, not pooled).
- No AGN or redshift claim beyond "DR4 DSC-classified (tier)" + frozen gates; DR4
  redshift_qsoc values quoted only as catalogue provenance if present.

## Gaia DR4 tables + query discipline (frozen)
Endpoint https://gea.esac.esa.int/tap-server/tap/sync (sync POST, MAXREC=500000,
sequential, 3 attempts with backoff, then NOT CHECKED per query — never silent).
Full ADQL + raw CSV cached in work/muse_gaiadr4kepqso/raw/ with a dated tap_log.txt.
OWN TAP_SCHEMA inventory FIRST (01_tap.py), before any candidate count:
 (a) gaiadr4 table list contains gaiadr4.gaia_source, gaiadr4.qso_candidates,
     gaiadr4.galaxy_candidates, gaiadr4.ap_class, gaiadr4.vari_agn;
 (b) column listings for qso_candidates and ap_class (columns frozen below present);
 (c) must-return canary: 0.1deg CIRCLE on 3C 273 field (187.277,+2.052),
     gaiadr4.gaia_source JOIN gaiadr4.qso_candidates returns >=1 row with
     classprob_dsc_combmod_quasar>=0.5 (path control only);
 (d) ap_class by-id canary for a 3C273-field source_id returned by (c).
If (a)-(c) fail after retries, DSC counts are NOT CHECKED and no verdict rests on them.
PRIMARY table: gaiadr4.qso_candidates JOIN gaiadr4.gaia_source on source_id.
 gaia_source cols: source_id,ra,dec,ref_epoch,pmra,pmdec,pmra_error,pmdec_error,parallax,
  parallax_error,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,bp_rp,ruwe,ra_error,dec_error
 qso_candidates cols: classprob_dsc_combmod_quasar,classprob_dsc_combmod_galaxy,
  classlabel_dsc_joint,redshift_qsoc,redshift_qsoc_lower,redshift_qsoc_upper,
  redshift_qsoc_prob,redshiftalt_qsoc,vari_agn_membership_score,qso_variability,
  non_qso_variability,fractional_variability_g,host_galaxy_detected,flags_dsc
Main query: per-tile CIRCLE r=2.0deg (frozen geometry above). A tile failing after retries
is a NOT CHECKED tile (logged, coverage stated); no tile geometry/threshold change to
recover it. Supporting by-id queries (chunked IN lists, <=200 ids/query) for the DQ90 union:
 gaiadr4.ap_class (classprob_dsc_combmod_quasar/galaxy/star, classlabel_dsc_joint);
 gaiadr4.galaxy_candidates (classprob_dsc_combmod_galaxy/quasar, redshift_ugc);
 gaiadr4.vari_agn (source_id presence only, supporting overlap column).
Failure of a supporting table = NOT CHECKED for that tier column (headline AP-AGREE falls
back to labelled AP-NOT-CHECKED and the object cannot enter the headline table).

## Gaia-side DSC tiers (FROZEN before counts; mirror gaiadr4qsolmc)
- DQ50: qso_candidates row present AND classprob_dsc_combmod_quasar>=0.5 AND probQ>probG.
- DQ90: probQ>=0.9 AND probQ>probG (primary DSC tier). DQ90Z sublabel if finite
  redshift_qsoc AND redshift_qsoc_prob>=0.5; DQ90-NOZ otherwise (labelled, never excluded).
- AP-AGREE: ap_class row present AND ap combmod_quasar>=0.5 AND ap quasar>ap galaxy AND
  ap quasar>ap star. AP-DISAGREE-STAR: ap star>=0.5 AND ap star>ap quasar. Else AP-OTHER /
  AP-MISSING / AP-NOT-CHECKED as applicable.
- GAL-PRESENT: galaxy_candidates row present by-id (reported, not a gate).
- VARIAGN-PRESENT: vari_agn row present by-id (supporting overlap with kepleragn scope).
Counts reported for every tier and funnel stage. Presence in qso_candidates alone is a
catalogue fact; no source is called an AGN/QSO beyond its DR4 DSC tier label.

## PM / parallax extragalactic-consistency tiers (FROZEN)
Kepler field has no cluster bulk motion gate (unlike the LMC search); the reference is zero
proper motion. D_ZERO = hypot(pmra/max(pmra_error,0.05), pmdec/max(pmdec_error,0.05))
(floor 0.05 mas/yr stated, mirror of gaiadr4qsolmc).
- PM-XGAL: finite PM+errors AND D_ZERO<3 (consistent with zero).
- PM-MOVING: finite PM+errors AND D_ZERO>=3 (resolved motion; foreground-like).
- PM-MISSING: pmra/pmdec or errors non-finite/<=0.
- FG (foreground-supported): parallax_over_error>=3 AND parallax>0.10 mas, with
  parallax_over_error = parallax/parallax_error (finite, parallax_error>0) — context only.
- ASTRO-BAD: ruwe>1.4 (finite). Missing ruwe flagged, not failed.
PM tiers are membership-consistency labels, not measurements of distance or class.

## Roman 1087 matching + photometric cross-check (frozen)
Master (read-only): work/pm/kepler1087/obj.parquet (cols idx,rra,rdec,mag,n_exp,n_good,
sharp,ext,ndate,snr,tR). Epoch = median tR over rows with n_good>0 (recomputed in
02_match.py, logged; kepleragn found 2026.8401 on the same master — agreement checked,
not assumed). Gaia positions propagated ref_epoch (fallback tile-union median ref_epoch)
-> Roman epoch by (pmra,pmdec) when finite (parallax not applied, stated).
Match: nearest Roman row <=1.0 arcsec primary (kepleragn S1 radius, same master);
<=0.3 arcsec subset and 1.0-2.0 arcsec ring reported separately, never pooled into headline.
Unit sanity: known-pair separation recomputed in code (joint_catalog sisters
004661-001139, expect ~788 arcsec). Many-to-one Roman duplicates flagged; headline uses
unique Gaia source_ids.
Photometric cross-check tier (characterisation + point-source gate):
- ROMAN-POINT: matched <=1.0as AND ext==False AND finite mag AND snr>=10.
  Per-row recorded: F146 mag, snr, sharp, n_exp, n_good, ndate. No colour gate is possible
  in F146-only S1 (stated); Gaia bp_rp and G vs F146 are characterised in figures/tables,
  never used as a post-hoc cut.
- ROMAN-EXT: matched but ext==True or snr<10 or mag non-finite (reported, not headline).
No epoch-variability gate in S1 beyond the master aggregates (ndate>=1 by construction of
the match; per-epoch 1087 variability is kepvar4 scope and is not re-claimed here).

## Controls + planted test (frozen, mandatory)
Shifted controls: propagated Gaia positions shifted +60arcsec in Dec AND +60arcsec in
RA/cos(dec) separately, matched identically (<=1.0as, ROMAN-POINT funnel, PM/AP tiers
unchanged per source). Real vs shifted counts at every funnel stage (DQ50/DQ90/AP-AGREE/
PM-XGAL/ROMAN-POINT).
Planted test: 20 synthetic points at Roman master positions offset 0.3arcsec through the
matching path must recover 20/20 at <=1.0as (and <=0.3as recovery reported); the same 20
shifted +60arcsec recovery reported (guide <=5/20).

## Prior-selection dedupe (frozen; "outside prior selections")
UNKNOWN-OBJECTS = headline tier (below) AND NOT already in kepleragn's pre-disposition
unknown set (work/muse_kepleragn/unknowns_pre_simbad.csv source_ids, read-only; if that
file is absent the gate is NOT CHECKED and no row enters the headline). Overlap with
kepleragn (pre-disposition set, and its known_unknowns disposition where present) and
with kepvar4 (work/muse_kepvar4/results/disposition.csv ids where present) is reported
per row as columns, whatever the gate outcome. Skydex-disjointness is handled by the
fresh Skydex 5arcsec check below, not by an index rebuild.

## Disposition vs catalogues (frozen)
Fresh cones for the pre-disposition headline pool (after all frozen gates except
SIMBAD/NED/Skydex): SIMBAD Harvard TAP (https://simbad.harvard.edu/simbad/sim-tap/sync;
CDS fallback only if Harvard fails) AND NED TAP (https://ned.ipac.caltech.edu/tap/sync),
radius 10arcsec (2arcsec noted), sequential, per-object queries.
Canaries first: SIMBAD Sirius field (101.287,-16.716) must return rows incl. alf CMa;
NED ULAS J1120+0641 field (170.0062,+6.6901,0.2deg, z>6.3) must return >=1 row.
Failed canary/service/query = NOT CHECKED + reason + date (row kept, never headline).
NED honesty rule (frozen, from the brief): if NED is down (canary or query failure),
rows are labelled SIMBAD-CLEAN-NED-NOT-CHECKED (or NOT-CHECKED), NEVER "uncatalogued",
and cannot enter UNKNOWN-OBJECTS, which requires BOTH services checked clean.
Cap (frozen, mechanical): if the pre-disposition headline pool exceeds 60, fresh-cone
only the top 60 ranked by (probQ desc, Roman sep asc, phot_g asc, source_id asc); the
rest are labelled SIMBAD/NED-NOT-CHECKED and cannot enter the headline table.
Labels: KNOWN-QSO/AGN (SIMBAD QSO/AGN/Seyfert otype <=2as, or NED QSO phytype <=2as),
KNOWN-GALAXY (<=2as galaxy type; NED-only star symbol is NOT stellar), KNOWN-STAR
(SIMBAD stellar otype <=2as), KNOWN-OTHER<=2as, FIELD-NEIGHBOUR (>2as hits only),
UNCATALOGUED-CANDIDATE (no hit <=10as in BOTH checked services — both canaries passed
and both per-object queries succeeded), SIMBAD-CLEAN-NED-NOT-CHECKED,
NED-CLEAN-SIMBAD-NOT-CHECKED, NOT-CHECKED.
Skydex index (code/skydex/match.py, no rebuild) at 5arcsec for pool rows: a hit <=5as
excludes the row from headline unknowns (labelled SKYDEX-KNOWN, listed separately);
the --program 1087 listing is recorded in the log for context.

## Headline UNKNOWN-OBJECTS table (frozen definition)
Row enters ONLY if ALL hold: DQ90 AND AP-AGREE AND <=1.0as ROMAN-POINT Roman match AND
PM-XGAL AND not FG AND not ASTRO-BAD AND NOT in kepleragn pre-disposition unknown set AND
disposition UNCATALOGUED-CANDIDATE (both services checked clean) AND no Skydex <=5as AND
inside the fresh-cone top-60 cap. Every other DQ90 row is listed in the funnel with its
failing gate(s). Headline wording: "DR4 DSC-QSO-classified candidate in the Kepler tile
(unconfirmed)"; no AGN/redshift claim beyond DR4 class + these gates.

## Figures, draft, staging (frozen)
Figures (PNG <=150KB each, non-blank verified; agent does not view images, coordinator
views): (1) sky positions over the tile grid (DQ90 matched/unmatched, headline pool,
shifted-control counts in title); (2) PM plane (pmra,pmdec) with zero point, coloured by
PM tier, headline pool marked; (3) photometric cross-check: Gaia G vs Roman F146 for
ROMAN-POINT DQ90 matches with headline pool marked (bp_rp characterised in tables).
Draft: skydex/muse_gaiadr4kepqso/roman-kepler-gaia-dr4-qso-classified-crossmatch/ entry
.md + attach/ (code copies, tables_bundle.txt concatenating staged tables/logs incl.
query-cache manifest, figures) + run_all.sh + stage script. claim:/reproduce: must name
ALL staged files incl. figures. Limits <=95 files, <4MB total, <=500KB/file, <=150KB/image;
stage script fails over limits; leftover-path test as if grep -rn ...; then exit 1; fi
proven by planted bad file in scratch dry-run; offline validator
(skydex_repo/scripts/check_finding.py --offline) exit 0 on scratch copy.
Staging limits note: if the DQ90/pool tables are large, full per-row tables live in work/
and the bundle carries headline pool + funnel counts + top-ranked rows (stated in entry);
scripts rebuild all.
Pixel/latent: NOT RUN for any row — headline rests on Gaia catalogue positions + the
multi-exposure Roman master aggregates (n_good/ndate recorded per row), no single-epoch
or single-visit claim (qsolmc/kepleragn catalogue-level precedent, stated in entry).

## Amendments
(none yet)

## Amendment A1 (2026-12-14, BEFORE any TAP query by this agent; mechanics only)
Seen: nothing of this search (no cone count, no by-id result). Scale prior only:
kepleragn by-id chunk was raised 200->1000 there (its A1) for a 14,675-id union;
the DQ90 union here is unknown until the tiles return. Change: supporting by-id
chunk size <=200 -> <=500 ids/query (all three supporting tables). No tier,
radius, gate, cap, or label change.

## Amendment A2 (2026-12-14, AFTER first 01 launch canary failures; mechanics + honest NOT CHECKED path only)
Seen: ESA TAP (gea.esac.esa.int/tap-server/tap/sync) returned HTTP 200 HTML
"Gaia ESA Archive - Temporarily unavailable" on canary POST and GET probes
2026-12-14T09:43Z (service-side outage, same endpoint that succeeded for
siblings 2026-12-13). First 01 worker stopped by PID before any tile count.
Change (mechanics only, no tier/radius/gate/label change): (i) tap() backoff
20/80/180s; (ii) spaced preflight loop on the schema canary (single tries,
120s spacing, <=18 attempts ~36 min window) before any main query; (iii) if
the service is still down, 01 writes an empty-header qso_tileunion.csv and
exits, 02/04 take a NOT CHECKED empty-table path, 03 still probes
SIMBAD/NED canaries, and the entry reports DSC counts NOT CHECKED with
headline n=0. No substitute endpoint and no cached-tile reuse (no primary
Kepler DSC cone exists on disk; kepleragn by-id caches are vari_agn-scope).

## Amendment A3 (2026-12-14, AFTER 04 crash on the NOT CHECKED path; mechanics only)
Seen: 04_figs.py crashed with pandas EmptyDataError on the 1-byte
unknowns_final.csv written by 03 on the empty-pool path (no result affected;
03 had already completed). Change: load() helpers in 04_figs.py/05_entry.py
return an empty DataFrame for missing/<=1-byte/unparseable CSVs. 04+05 were
rerun (gated, load 16.2); 01-03 outputs unchanged. No tier/gate/label change.

## Amendment A4 (2026-12-14, retrieval endpoint only, before any retry query by this agent; resume)
Seen: ESA TAP sync returned HTML "temporarily unavailable" through the whole
first run (09:43-10:47Z, HANDOFF). Sibling precedent on disk: muse_gaiadr4eclipticxp
Amendment A2/A3 and muse_gaiadr41061xp Amendment A4 switch, after an ESA
non-CSV/unavailable response, once per run to the official Gaia partner mirror
at AIP (Leibniz-Institut fuer Astrophysik Potsdam, gaia.aip.de TAP async),
logging the switch; identical canary queries gate all fetching either way.
Change (retrieval mechanics only; NO tier/radius/gate/cap/label change):
endpoint order ESA sync -> AIP async (PHASE=RUN submit, poll job, fetch
results/result as CSV), switching once only on an ESA non-CSV/failed response,
one endpoint per run thereafter. MAXREC=500000 retained on both endpoints;
a tile returning >=MAXREC rows is flagged INCOMPLETE/NOT CHECKED. By-id chunk
size stays 500 (A1). Identical-row canary gate (new check, same queries): the
3C273-cone qso_candidates rows AND the ap_class by-id row for source_id
3700386905605055360 must match the ESA-recorded sibling caches
(work/muse_gaiadr4qsolmc/raw/canary_3c273_qso.csv probQ=0.99901074 etc. and
canary_apclass_byid.csv) value-for-value (floats to 1e-9 rel/abs) before any
tile is trusted; failure = NOT CHECKED path, no counts. If the search executes
via AIP, the A2 fallback artefacts (empty tileunion/tables, placeholder figs,
NOT CHECKED entry) are discarded and regenerated; the NOT CHECKED draft in
HANDOFF remains the fallback record only if AIP also fails.

## Amendment A5 (2026-12-14, parser-guard bugfix only, before any tile trusted)
Seen: AIP async returned the 3C273 canary CSV correctly (14:18Z), but this
agent _is_csv200 rejected it because the header contains ra_error/dec_error
columns ("error" substring in first 300 chars). No tile query had been sent
and no count taken (canary correctly failed closed). Fix: CSV acceptance =
HTTP 200 + non-HTML content-type + body not starting "<" (VOTABLE errors
start with "<"); drop the substring test. Query, endpoint order, MAXREC,
identical-row gate and all tiers unchanged.

## Amendment A6 (2026-12-14, by-id retrieval mechanics only, before any AP tier count or matching)
Seen: tiles 49/49 via AIP (tileunion 45,041; DQ90 union 20,317 — counts only);
ap_class by-id chunks 12000 and 12500 FAILED after 4 tries (AIP result
response ended prematurely) and are NOT CHECKED as fetched. No AP-AGREE/DQ90
funnel count has been computed or seen. Change (cf. eclipticxp A3
split-on-failure): a failed by-id chunk is retried as two half chunks
(recursively, floor 50 ids); a sub-chunk still failing stays NOT CHECKED for
its ids (AP-MISSING / supporting-column missing, labelled per row). Chunk
identity is by id-list content, union unchanged, no id dropped silently.
No tier/gate/cap/label change. 01 restarted; cached tiles/chunks reused.

## Amendment A7 (2026-12-14, by-id retrieval bound only, before any AP tier count)
Seen: A6 recursion grinding on apclass chunk 12000 (sorted-id range): 500->250
->125->62 levels each failing after 4 tries (~6-9 min/level, 16:02-16:17Z);
no AP funnel count computed or seen. Change: split-on-failure limited to ONE
level (500 -> 250+250, leaf tries=2); a leaf still failing is NOT CHECKED for
its ids (AP-MISSING etc., labelled). Primary chunks keep tries=4. No id is
dropped silently (failed leaf ids counted in tap_log). No tier/gate change.

## Amendment A8 (2026-12-14, supporting-table retrieval only, before any AP/DQ90 funnel count)
Seen: AIP ap_class IN-list chunks at sorted-DQ90 offsets 12000, 12500, 13000
(and 13500 in progress) fail deterministically (result transfer ended
prematurely / remote disconnect) through primary tries and A6/A7 split leaves,
while offsets 0-11500 (24 chunks) succeeded and all 49 primary tile JOIN
queries succeeded. No AP-AGREE or funnel count has been computed or seen.
Change: supporting tables (ap_class, galaxy_candidates, vari_agn) are fetched
by per-tile JOIN queries over the SAME 49 tile centres/radius, restricted to
the same DQ90 condition (probQ>=0.9 AND probQ>probG), deduped by source_id
into the same *_all.csv unions 02_match.py reads. A tile failing after tries
is NOT CHECKED for its ids (labelled AP-MISSING etc.). The 24 cached IN-list
ap_class chunks are superseded by the tile-JOIN union (kept on disk as raw
cache, not used by 02). Same columns per table as frozen. No tier/gate/
radius/cap/label change; DQ90 id set unchanged (from primary tiles).

## Amendment A9 (2026-12-14, supporting retrieval only, before any AP/DQ90 funnel count)
Seen: A8 tile-JOIN supporting queries all fail at AIP submit (HTTP 504 proxy
timeout, 3-way join) for tiles r00_c00-c02, tries=3 each, zero rows fetched;
tile-JOIN path abandoned before any supporting count. AIP IN-list ap_class
failures at sorted-DQ90 offsets 12000/12500/13000 were deterministic across
primary tries and A6/A7 split leaves (15:43-17:20Z), while offsets 0-11500
succeeded (24 cached chunks on disk). Change: supporting retrieval returns to
IN-list chunks (500 ids, one split level 250+250 with leaf tries=2, primary
tries=3; A6/A7 mechanics otherwise). For ap_class offsets >=12000 no further
query is sent: those ids are logged "AP NOT CHECKED (A9, deterministic AIP
IN-list failures documented)" and enter 02 as AP-MISSING (no ap row fetched),
so they cannot headline; ap coverage is stated as 12,000 of 20,317 DQ90 ids
in every count. galaxy_candidates and vari_agn run the full IN-list range.
No tier definition/gate/cap/label change (AP-AGREE still requires a fetched
ap_class row); no funnel count has been computed yet.

## Amendment A10 (2026-12-14, supporting-table retrieval bound only, before any funnel count)
Seen: galaxy_candidates IN-list chunk 0 (500 ids) failed all primary tries and
both A7 split leaves (AIP submit HTTP 504 proxy timeouts, 17:38-17:48Z);
chunk 500 try0 also 504. galaxy_candidates (GAL-PRESENT) and vari_agn
(VARIAGN-PRESENT) are SUPPORTING-ONLY columns, never gates (frozen). Change:
for those two tables only, chunk offset 0 is attempted (tries=3 + one split);
if it yields no rows, the whole supporting table is declared NOT CHECKED
(logged) and no further chunks are sent. If chunk 0 succeeds, all remaining
chunks run as before. ap_class (a gate) is unaffected (A9 status stands:
12,000 ids fetched, 8,317 NOT CHECKED). No tier/gate/label change.

## Amendment A11 (2026-12-14, staging mechanics only, after first validator run on real data)
Seen: offline validator hard-fail (exit 1) and clean-stage leftover grep trip:
tables_bundle.txt contained absolute repo paths from tap_log IDENTICAL lines
(full sibling-cache paths logged by 01). No count/tier affected. Fix: 05_entry
strips the repo-root prefix from all bundled text; 01 identical-check logs
basenames only henceforth. Rerun 05 + restage + revalidate required.
