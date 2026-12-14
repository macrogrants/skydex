# muse_gaiadr41061qso — Gaia DR4 QSO/AGN-classified (ap_class/DSC) sources in the 1061 cone x Roman 1061: RULES
# Frozen 2026-12-14 14:07 UTC (kurn clock) BEFORE any ap_class/DSC cone count, ranking, or Roman match count by this agent.
# Amendments, if any, dated below the freeze with what had been seen.

## Machine / folders / publishing (brief + PLAN_BACKGROUND.md)
Folders ONLY code/muse_gaiadr41061qso/, work/muse_gaiadr41061qso/, skydex/muse_gaiadr41061qso/.
Compute on kurn ONLY (no Mac compute; scripts authored as text and scp'd, every execution on
kurn; figure viewing on the Mac is read-only). No git/PRs/publishing/submissions — coordinator
local check only. 1 computing worker; start a worker only while 1-min load <40, NEVER at >=48
(re-read /proc/loadavg before EACH launch; run_all.sh re-checks, never busy-loops);
nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR threads=1 in shell AND at script tops
before numpy/scipy; <=~20 GB/process. Sequential TAP only (<=1 in flight per host),
generic UA sky-gaiadr41061qso/1.0, read-only queries, no personal details in any request.
Short single steps (writing, validator, plots) exempt from the load gate per AGENTS_COMMON.md.
House credit EXACTLY: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products".

## Dedup / novelty gate (checked on disk on kurn BEFORE this freeze; disclosed prior exposure)
Read: AGENTS_COMMON.md, PLAN_BACKGROUND.md (kurn), progress.md tail, progress-muse.md tail
(kurn, waves to 34), work/muse_gaiadr4qsolmc/RULES.md+HANDOFF.md,
work/muse_gaiadr4kepqso/RULES.md+HANDOFF.md, work/muse_gaiadr41061xp/RULES.md+HANDOFF.md,
work/muse_gaiadr41061spec/RULES.md+HANDOFF.md (all on kurn).
- muse_gaiadr4qsolmc (COMPLETE, local-only): PRIMARY gaiadr4.qso_candidates JOIN gaia_source,
  single 0.65deg LMC cone (80.2826,-69.4822) x Roman 1018/1006, DQ50/DQ90/AP/PM-LMC gates,
  NED down -> 0 headline. Field is the LMC, not 1061. Recipe mirrored here.
- muse_gaiadr4kepqso (COMPLETE as NOT CHECKED, ESA TAP down whole run): same primary-DSC
  recipe, Kepler tile x Roman 1087, <=1.0as ROMAN-POINT, D_ZERO PM tiers, NOT CHECKED empty
  path on ESA outage. Distinct field; recipe mirrored here.
- muse_gaiadr41061xp (1061 cone, AP-XP/GSP-Phot stellar classification of bright Roman point
  sources, ext==0 15<=m158<=22 nn>=2 sample): different tables (ap_xp/ap_class teff/logg),
  different selection (Roman-first bright point sources), no DSC QSO tier. Overlap with its
  classified tables, if present at runtime, is reported per row in 02_match.py (column), not a gate.
- muse_gaiadr41061spec (1061 cone, CONCURRENT sibling launched wave 34): PRIMARY
  galaxy_candidates+qso_candidates+gum tables, headline H1-H6 = assigned DSC prob>=0.5 AND
  finite assigned redshift (QSO redshift_qsoc_prob>=0.5 if finite) AND Roman counterpart
  <=1.0as in a snr158>=5 sample with ext/fwhm as diagnostics only AND ap_class star>0.9 veto.
  No DQ90 tier, no AP-AGREE requirement, no PM-XGAL/FG/ruwe gates. This search is the
  disjoint-gate counterpart: DQ90-primary + AP-AGREE + ROMAN-POINT (point-source) +
  PM-XGAL + not-FG + not-ASTRO-BAD, including DQ90-NOZ rows the spec headline excludes.
  Overlap guard (frozen below): source_ids in any spec headline/unknown output table present
  on disk at runtime cannot enter THIS headline; all spec-output overlaps are reported per row,
  timestamped at runtime (coordinator rechecks against the final spec tables before any PR —
  the spec agent was still in its canary step at this freeze).
- Other muse_1061* folders (native variability/orphan/NSS/flare/widebin/colvar/alert/
  brightflux/cosmic/hotpixels/psfspatial/persistence/pm/skyflat/readnoise/bf/nonlin/crosstalk):
  none is a Gaia DR4 DSC QSO search. Skydex findings on disk: roman-1061-abell3128-dropouts
  (high-z dropouts, distinct); no DR4 DSC-QSO cross-match entry for 1061.
VERDICT: proceed — first DQ90/AP-agree DSC-QSO cone search in the 1061 cone with frozen
PM/parallax/point-source gates. (Had a duplicate existed: stop-and-report.)

## Scope / footprint (frozen)
- Gaia cone: centre (52.67917,-52.53056) (1061 target _wcs.asdf target_ra/dec, as adopted
  by muse_gaiadr41061xp/muse_gaiadr41061spec RULES), radius 1.3 deg (encloses the Roman
  master extent RA 52.09-53.33 / Dec -53.11..-52.09 audited by those siblings pre-freeze).
- Headline (TierP-analogue) counts require a ROMAN-POINT Roman counterpart (below); cone-only
  and matched-but-extended counts are denominators/diagnostics, never pooled into the headline.
- No AGN or redshift claim beyond "DR4 DSC-classified (tier)" + frozen gates; DR4
  redshift_qsoc values are quoted only as catalogue provenance if present.

## Gaia DR4 tables + query discipline (frozen)
Endpoint rule (frozen, AIP mirror precedent from muse_gaiadr4eclipticxp A2 /
muse_gaiadr41061xp A4 / muse_gaiadr41061spec taplib): ESA sync TAP
(https://gea.esac.esa.int/tap-server/tap/sync) first; only if the ESA response is non-CSV /
unavailable (HTTP !=200, empty, body starting with '<', or HTML content-type) switch ONCE
per run to the AIP partner async TAP (https://gaia.aip.de/tap/async, PHASE=RUN poll to
COMPLETED, results CSV); switch logged in the tap log. A CSV is accepted only on HTTP 200
with a non-empty body not starting with '<' and non-HTML content-type (NO substring tests
on the body — column names such as parallax_error must never trip rejection; the
muse_gaiadr41061xp taplib "error" substring bug is the stated failure avoided here).
Identical ADQL on either endpoint. If the schema canary fails on both endpoints after the
stated retries, DSC counts are NOT CHECKED: 01 writes an empty-header qso_tileunion.csv,
02/04 take the NOT CHECKED empty-table path, 03 still probes SIMBAD/NED canaries, and the
entry reports headline n=0 by construction (NOT a null). Rows are NEVER fabricated.
Full ADQL + raw CSV cached in work/muse_gaiadr41061qso/raw/ with a dated tap_log.txt.
OWN TAP_SCHEMA inventory FIRST (01_tap.py), before any candidate count:
 (a) gaiadr4 table list contains gaiadr4.gaia_source, gaiadr4.qso_candidates,
     gaiadr4.galaxy_candidates, gaiadr4.ap_class, gaiadr4.vari_agn;
 (b) column listings for qso_candidates and ap_class (columns frozen below present);
 (c) must-return canary: 0.1deg CIRCLE on 3C 273 field (187.277,+2.052),
     gaiadr4.gaia_source JOIN gaiadr4.qso_candidates returns >=1 row with
     classprob_dsc_combmod_quasar>=0.5 (3C 273 is a known quasar; path control only);
 (d) ap_class by-id canary for a 3C273-field source_id returned by (c).
PRIMARY table: gaiadr4.qso_candidates JOIN gaiadr4.gaia_source on source_id.
 gaia_source cols: source_id,ra,dec,ref_epoch,pmra,pmdec,pmra_error,pmdec_error,parallax,
  parallax_error,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,bp_rp,ruwe,ra_error,dec_error
 qso_candidates cols: classprob_dsc_combmod_quasar,classprob_dsc_combmod_galaxy,
  classlabel_dsc_joint,redshift_qsoc,redshift_qsoc_lower,redshift_qsoc_upper,
  redshift_qsoc_prob,redshiftalt_qsoc,vari_agn_membership_score,qso_variability,
  non_qso_variability,fractional_variability_g,host_galaxy_detected,flags_dsc
Main query: tile CIRCLEs r=0.42deg on a 0.6deg tangent-plane grid (dx,dy in -1.2..1.2 step
0.6 about the frozen centre, tile centres within 1.3deg of the centre; muse_gaiadr41061spec
cone geometry reused, stated), union deduplicated by source_id, clipped to angular
separation <=1.3deg from the centre (haversine). A tile failing after retries is a
NOT CHECKED tile (logged in tap_log.txt, coverage stated); no tile geometry/threshold
change to recover it. Denominators use the retrieved union only.
SUPPORTING by-id queries (chunked IN lists, <=500 ids/query) for the DQ90 union:
 gaiadr4.ap_class (classprob_dsc_combmod_quasar/galaxy/star, classlabel_dsc_joint);
 gaiadr4.galaxy_candidates (classprob_dsc_combmod_galaxy/quasar, redshift_ugc);
 gaiadr4.vari_agn (source_id presence only, supporting overlap column).
Failure of a supporting table = NOT CHECKED for that tier column (headline AP-AGREE falls
back to labelled AP-NOT-CHECKED and the object cannot enter the headline table).

## Gaia-side DSC tiers (FROZEN before counts; mirror gaiadr4qsolmc/gaiadr4kepqso exactly)
- DQ50: qso_candidates row present AND classprob_dsc_combmod_quasar>=0.5 AND probQ>probG.
- DQ90: probQ>=0.9 AND probQ>probG (primary DSC tier). DQ90Z sublabel if finite
  redshift_qsoc AND redshift_qsoc_prob>=0.5; DQ90-NOZ otherwise (z missing/low-prob is
  labelled, never excluded or imputed).
- AP-AGREE: ap_class row present AND ap combmod_quasar>=0.5 AND ap quasar>ap galaxy AND
  ap quasar>ap star. AP-DISAGREE-STAR: ap star>=0.5 AND ap star>ap quasar. Else AP-OTHER /
  AP-MISSING / AP-NOT-CHECKED as applicable.
- GAL-PRESENT: galaxy_candidates row present by-id (reported, not a gate).
- VARIAGN-PRESENT: vari_agn row present by-id (supporting overlap column).
Counts reported for every tier and funnel stage. Presence in qso_candidates alone is a
catalogue fact; no source is called an AGN/QSO beyond its DR4 DSC tier label.

## PM / parallax extragalactic-consistency tiers (FROZEN; zero-motion reference, no cluster bulk gate)
The 1061 field is a cluster/foreground field with no single bulk-motion reference for
extragalactic sources; the reference is zero proper motion (mirror gaiadr4kepqso).
D_ZERO = hypot(pmra/max(pmra_error,0.05), pmdec/max(pmdec_error,0.05)) (floor 0.05 stated).
- PM-XGAL: finite PM+errors AND D_ZERO<3 (consistent with zero).
- PM-MOVING: finite PM+errors AND D_ZERO>=3 (resolved motion; foreground-like).
- PM-MISSING: pmra/pmdec or errors non-finite/<=0.
- FG (foreground-supported): parallax_over_error>=3 AND parallax>0.10 mas, with
  parallax_over_error = parallax/parallax_error (finite, parallax_error>0) — context only.
- ASTRO-BAD: ruwe>1.4 (finite). Missing ruwe flagged, not failed.
PM tiers are membership-consistency labels, not measurements of distance or class.

## Roman 1061 matching + photometric cross-check (frozen)
Master (read-only): work/muse_compactgal/master/1061_0.parquet (1,120,645 rows per
muse_gaiadr41061xp sample_counts.json audit; cols incl. ra,dec,f2_f062/e2_f062,f2_f158/
e2_f158,f4_f158,f2_f213/e2_f213,fwhm_f158,ext_f158). AB mags = 31.4-2.5log10(f2) per filter.
Roman sample (frozen; muse_gaiadr41061spec sample mechanics, stated): finite m158 AND
snr158=f2_f158/e2_f158 >=5 (no magnitude cut), then greedy 1.0-arcsec dedupe keeping the
highest snr158 row (grid-bucket implementation, mechanics only). Colours c062_158,
c158_213, c062_213 recorded where finite. Roman epoch 2026.82 (1061xp/spec convention).
Gaia positions propagated ref_epoch (fallback retrieved-union median ref_epoch) -> 2026.82
by (pmra,pmdec) when finite (parallax not applied, <<1as here; flag recorded).
Match: nearest Roman sample row <=1.0 arcsec primary (spec/kepqso radius); <=0.3 arcsec
subset and 1.0-2.0 arcsec ring reported separately, never pooled into headline.
Unit sanity: known-pair separation recomputed in code (joint_catalog sisters
004661-001139, expect ~788 arcsec; NOT CHECKED logged if the file is absent).
Many-to-one Roman duplicates flagged (2nd neighbour <=1.0as); headline uses unique Gaia ids.
Photometric cross-check tiers (frozen, point-source gate is the 1061 analogue of kepqso
ROMAN-POINT / qsolmc TierP):
- ROMAN-POINT: matched <=1.0as AND ext_f158==0 AND fwhm_f158<=0.6 AND finite m158 AND
  snr158>=10. (Point cuts from the muse_gaiadr41061xp frozen sample minus its mag/nn cuts;
  no magnitude range cut is frozen here.) Per-row recorded: m062/m158/m213, colours,
  snr158, fwhm_f158, ext_f158, growth proxy f4_f158/f2_f158 (diagnostic only).
- ROMAN-EXT/other matched rows: reported in the funnel, never headline.
No colour gate is frozen: Gaia bp_rp and Roman colours are characterised in tables/figures,
never used as a post-hoc cut. No epoch-variability gate: 1061 is a single-visit field in the
compactgal master and per-epoch 1061 variability is muse_1061varnative scope — NOT CHECKED
here, stated. No saturation/magnitude tier is frozen beyond the snr158>=10 point gate;
bright-end Roman saturation is characterised per row by m158 only.
Pixel/latent: NOT RUN for any row — headline rests on Gaia catalogue positions propagated
to 2026.82 plus the multi-exposure compactgal master aggregates; no single-epoch or
single-visit claim (qsolmc/kepqso/spec catalogue-level precedent, stated in entry).

## Controls + planted test (frozen, mandatory)
Shifted controls: propagated Gaia positions shifted +60arcsec in Dec AND +60arcsec in
RA/cos(dec) separately, matched identically (<=1.0as funnel; ROMAN-POINT ext/fwhm/snr of the
shifted nearest row is not carried, so shifted funnels stop at matched<=1as, stated).
Real vs shifted counts at every funnel stage (DQ50/DQ90/AP-AGREE/PM-XGAL/matched<=1as).
Planted test: 20 synthetic points at Roman sample positions offset 0.3arcsec through the
matching path must recover 20/20 at <=1.0as (and <=0.3as recovery reported); the same 20
shifted +60arcsec recovery reported (guide <=5/20).

## Prior-selection dedupe (frozen; overlap reported, spec headline excluded)
Runtime scan (02_match.py, timestamped in the log): source_id columns of every CSV in
work/muse_gaiadr41061spec/ whose filename matches *headline* or *unknown* (spec headline
sets), plus every spec CSV (any name) for the overlap column, plus
work/muse_gaiadr41061xp/ classified/matched outputs present at runtime and
work/muse_gaiadr4qsolmc/unknowns_final.csv (disjoint-field guards).
- SPEC-HEADLINE-OVERLAP: in a spec headline/unknown table present at runtime -> cannot
  enter THIS headline (pool_pre excludes them). If no such table exists at runtime, the
  gate reads "no prior spec headline on disk at <timestamp>" (the concurrent spec agent
  was in canary at freeze) and each headline row carries that timestamp — the coordinator
  MUST re-scan the final spec tables before any PR/publish decision.
- Spec/1061xp/qsolmc overlap columns are reported per row whatever the gate outcome.
Skydex-disjointness is handled by the fresh Skydex 5arcsec check below, not by an index rebuild.

## Disposition vs catalogues (frozen)
Fresh cones for the pre-disposition headline pool (after all frozen gates except
SIMBAD/NED/Skydex): SIMBAD Harvard TAP (https://simbad.harvard.edu/simbad/sim-tap/sync;
CDS fallback only if Harvard fails) AND NED TAP (https://ned.ipac.caltech.edu/tap/sync),
radius 10arcsec (2arcsec noted), sequential, per-object queries.
Canaries first: SIMBAD Sirius field (101.287,-16.716) must return rows incl. alf CMa;
NED ULAS J1120+0641 field (170.0062,+6.6901,0.2deg, z>6.3) must return >=1 row.
Failed canary/service/query = NOT CHECKED + reason + date (row kept, never headline).
NED honesty rule (frozen): if NED is down, rows are labelled
SIMBAD-CLEAN-NED-NOT-CHECKED (or NOT-CHECKED), NEVER "uncatalogued", and cannot enter
UNKNOWN-OBJECTS, which requires BOTH services checked clean.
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
the --program 1061 listing is recorded in the log for context.

## Headline UNKNOWN-OBJECTS table (frozen definition)
Row enters ONLY if ALL hold: DQ90 AND AP-AGREE AND <=1.0as ROMAN-POINT Roman match AND
PM-XGAL AND not FG AND not ASTRO-BAD AND not in a spec headline/unknown table on disk at
runtime AND disposition UNCATALOGUED-CANDIDATE (both services checked clean) AND no
Skydex <=5as AND inside the fresh-cone top-60 cap. Every other DQ90 row is listed in the
funnel with its failing gate(s). Headline wording: "DR4 DSC-QSO-classified candidate in
the 1061 cone (unconfirmed)"; no AGN/redshift claim beyond DR4 class + these gates.

## Figures, draft, staging (frozen)
Figures (PNG <=150KB each, non-blank verified; agent views each figure once via a scp copy
(read-only viewing, no Mac compute) and the coordinator views before any use):
(1) sky positions in the cone (DQ90 matched/unmatched, headline pool circled, UNKNOWN
starred, approximate Roman master extent rectangle, retrieved-tile counts in title);
(2) PM plane (pmra,pmdec) with zero point, coloured by PM tier, headline pool marked;
(3) Roman CMD (c062_158 vs m158) for ROMAN-POINT DQ90 matches with headline pool/UNKNOWN
marked (Gaia G/bp_rp characterised in tables).
Draft: skydex/muse_gaiadr41061qso/roman-1061-gaia-dr4-qso-classified-crossmatch.md +
attach/ (code copies, tables_bundle.txt concatenating staged tables/logs incl.
query-cache manifest, figures) + run_all.sh + stage script. claim:/reproduce:/images.figure
complete (reproduce names ALL staged files incl. figures and query caches).
Limits <=95 files, <4MB total, <=500KB/file, <=150KB/image (enforced in 30_stage.py);
leftover-path test as `if grep -rn ...; then exit 1; fi` proven by a planted bad file in a
scratch dry run (planted rc must be 1, clean rc 0); offline validator
(skydex_repo/scripts/check_finding.py --offline) exit 0 on a scratch copy.
Staging limits note: full per-row tables live in work/ and the bundle carries headline
pool + funnel counts + top-ranked rows (stated in entry); scripts rebuild all.
HANDOFF.md in work/muse_gaiadr41061qso/ kept current.

## Amendments
(none yet)

## Amendment A1 (2026-12-14 14:11 UTC, BEFORE 02_match.py has run; mechanics only, no gate change)
Seen before this amendment: only 01 retrieval denominators (canary PASS via AIP; tile row
counts in tap_log.txt). No DQ tier count, Roman match, ranking, or pool row by this search.
Read (sibling method, read-only): muse_gaiadr41061spec code filenames — its H1-H6 passers
are written to headline_candidates_ranked.csv and its disposition verdicts to
known_verdicts.csv. Change: the runtime spec-headline scan pattern additionally includes
known_verdicts.csv (its ids are a subset of the ranked headline candidates, so this only
makes the frozen guard fire on the same set under either filename). No tier, radius,
threshold, cap, or label change.

## Amendment A2 (2026-12-14, AFTER first full chain run; mechanics only, no gate change)
Seen before this amendment (first run, complete): canaries PASS via AIP; tileunion/DQ tiers
and the 7-row pre-disposition pool with all-SIMBAD-clean/NED-NOT-CHECKED dispositions are
in 02_match.log.txt/known_log.txt. Two loader/logging defects, no result affected:
(i) 01_tap.py by-id logger called a successful galcand query returning 0 rows
"ALL FAILED :: NOT CHECKED" and wrote no union file, so 02 logged GAL-PRESENT from an
"ABSENT" file. GAL-PRESENT is not a gate; the query in fact returned n=0. Fix: write a
header-only union on zero-row success and log "queries OK, zero rows returned".
(ii) 03_known.py crashed its Skydex parse with FileNotFoundError because
code/skydex/match.py --csv writes NO output file when there are 0 matches (verified
2026-12-14 by direct rerun: rc=0, stdout "0 match(es) in 0 Skydex finding(s)", no file);
the exception was caught and logged "Skydex NOT CHECKED" although the stdout evidence in
the same log is a checked 0-match result, and sky_hit correctly stayed empty. Fix: missing
output file with rc=0 is read as 0 hits (logged as such).
Full chain rerun from TAP caches after these fixes; pool ids before/after are compared in
HANDOFF.md. No tier, radius, threshold, cap, label, or endpoint change. (Planted-test note,
no change: the frozen planted criterion is 20/20 recovered at <=1.0as, which passed; the
diagnostic <=0.3as sub-count is 0/20 because the planted points sit exactly 0.3as from
their Roman rows — on the boundary of the sub-cut, distances 0.300x arcsec in the planar
metric. The test is not re-run with a smaller offset after seeing this.)

## Amendment A3 (2026-12-14, AFTER Amendment-A2 rerun; mechanics only, no gate change)
Seen before this amendment: A2 rerun reproduced the identical 7 pool ids (diff-verified),
Skydex loader fix verified in log, but its 03 SIMBAD canary FAILED at 14:43Z (Harvard
attempts failed; CDS fallback unresolvable from kurn - DNS NameResolutionError for
tap.cds.unistra.fr, still present at probe time) degrading all 7 rows to NOT-CHECKED,
whereas run 1 at 14:18Z had Harvard PASS (47 rows incl. alf CMa) with 7 no-match cones.
A single fresh Harvard canary probe after the A2 rerun PASSED again (47 rows incl. alf CMa).
Change: rerun the gated chain once from TAP caches (01 cache reuse; 02-05 recomputed).
Mechanics consequences, stated plainly: (i) SIMBAD dispositions are re-measured at the
rerun time, not carried from run 1; NED is re-probed at rerun time (502 in both prior runs);
(ii) the concurrent muse_gaiadr41061spec agent wrote headline_candidates_ranked.csv +
known_verdicts.csv between the A2 rerun and this rerun, so the frozen runtime
spec-headline guard is now evaluated against those files (in_spec_headline may become
nonzero and pool membership may shrink accordingly - that is the frozen guard operating,
not a threshold change). No tier, radius, threshold, cap, label, endpoint, or cone change.

## Amendment A4 (2026-12-14, AFTER Amendment-A3 rerun; mechanics only, no gate change)
Seen before this amendment: A3 rerun pool = 3 rows (spec-headline guard excluded 4 of the
pre-guard 7), SIMBAD Harvard PASS with 3 no-match cones, NED canary FAIL HTTP 502 again,
Skydex 0 hits. One staging defect: the 02 dedupe-scan exception log line printed a full
on-disk path for an unreadable sibling CSV (empty ned_results.csv, EmptyDataError), which
the staging leftover-path test correctly rejects. Fix: log the basename only in that
exception line. Full gated rerun from TAP caches; the runtime spec guard is re-evaluated
at rerun time and its timestamp recorded in 02_match.log.txt. No tier, radius, threshold,
cap, label, endpoint, cone, or dedupe-set change.
