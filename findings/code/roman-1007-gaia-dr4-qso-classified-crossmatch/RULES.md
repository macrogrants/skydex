# muse_gaiadr41007qso — Gaia DR4 QSO/AGN-classified (ap_class/DSC) sources in program 1007 cone x Roman: RULES
# Frozen 2026-12-14 14:05 UTC (kurn clock) BEFORE any ap_class/DSC cone count by this agent.
# Amendments, if any, dated below the freeze with what had been seen.

## Machine / folders / publishing (brief + PLAN_BACKGROUND.md)
Folders ONLY code/muse_gaiadr41007qso/, work/muse_gaiadr41007qso/, skydex/muse_gaiadr41007qso/.
Compute on kurn ONLY (no Mac compute; a figure PNG may be scp-copied to the Mac solely for
viewing with the image reader, as in gaiadr4kepqso). No git/PRs/publishing/submissions —
coordinator local check only. 1 computing worker; start a worker only while 1-min load <40,
NEVER at >=48 (re-read /proc/loadavg before EACH launch; gated launcher re-checks, never
busy-loops); nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR threads=1 in shell AND at script
tops before numpy/scipy; <=~20 GB/process. Sequential TAP only (<=1 in flight per host),
generic UA sky-gaiadr41007qso/1.0, read-only queries. Short single steps (writing, validator,
plots) exempt from the load gate per AGENTS_COMMON.md.
House credit EXACTLY: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products".

## Dedup / novelty gate (checked on disk on kurn BEFORE this freeze; disclosed prior exposure)
Read: AGENTS_COMMON.md, PLAN_BACKGROUND.md (kurn), progress-muse.md tail (kurn, waves to 34;
wave-34 line announces THIS gaiadr41007qso launch), work/muse_gaiadr4qsolmc/RULES.md+HANDOFF.md,
work/muse_gaiadr4kepqso/RULES.md+HANDOFF.md+code, work/muse_gaiadr41007xp/RULES.md+HANDOFF.md
(1007 footprint/sample, ESA outage record), work/muse_kepleragn/RULES.md (via kepqso).
- muse_gaiadr41007qso folders did not exist on kurn at this check (wave-34 folders verified absent).
- muse_gaiadr4qsolmc (COMPLETE local-only): PRIMARY gaiadr4.qso_candidates in LMC cone
  (80.2826,-69.4822,r=0.65deg) x Roman 1018/1006. Distinct field; recipe mirrored.
- muse_gaiadr4kepqso (COMPLETE as NOT CHECKED): same recipe over Kepler-tile TAP tiles x Roman
  1087, but ESA TAP was down its whole run (2026-12-14 09:43-10:47Z observed, zero tile queries,
  headline 0 by construction, pool_pre empty). This search is the program-1007 cone counterpart;
  its source_id overlap is reported (empty pool by its own log) and never re-claimed.
- muse_gaiadr41007xp: Gaia DR4 XP/AP-XP classification x Roman 1007 (AP-XP NOT CHECKED closeout,
  ESA down). No primary DSC qso_candidates cone selection for 1007 exists in it (ap_class was
  by-id supporting for XP-classified matched ids only). Overlap by source_id reported if its
  classified tables exist; its closeout strong_noapxp id is not a DSC selection.
- muse_kepleragn: vari_agn-primary x Kepler tile S1 + 1043/1007-overlap S2/S3 strata. Its
  unknowns_pre_simbad.csv (read-only, exists) is a frozen dedupe gate here (below): ids already
  in its pre-disposition unknown set cannot enter THIS headline. 1007 pointings lie inside the
  Kepler-tile footprint edge (kep213excess pivot), so this guard is load-bearing.
- Other muse_1007* agents (orphan, varnative, nss, pmroman, brightflux, colvar, cosmic, crosstalk,
  ebls, hotpixels, nonlin, persistence, skyflat, widebin, bf): distinct observables, no primary
  DSC-QSO cone selection (per gaiadr41007xp dedup grep + folder listings). Their unknown/passers
  lists are position/source_id dedupe checks below, read-only.
- muse_gaiadr4agnvar: vari_agn x deep fields + LMC cone n=0. muse_gaia4spec: DR4 spec classes in
  deep fields 1049/1062/1084 only. Distinct scopes.
VERDICT: proceed — first primary DSC qso_candidates cone search over program 1007.

## Scope / footprint (frozen)
- Gaia cone: single CIRCLE centre (294.425,+46.35), radius 1.0 deg. It covers the frozen 1007
  box RA 293.55-295.30, Dec 45.80-46.90 (corners ~0.89deg projected) with margin, and the
  17-pointing mosaic (RA ~294.3, Dec +46.4, night 2026-11-14/15 per gaiadr41007xp).
- Footprint membership for headline counts is decided ONLY by a Roman 1007 master match
  (below), never by cone membership alone. Cone-only counts are denominators.
- No AGN or redshift claim beyond "DR4 DSC-classified (tier)" + frozen gates; DR4
  redshift_qsoc values quoted only as catalogue provenance if present.

## Gaia DR4 tables + query discipline (frozen)
Endpoint https://gea.esac.esa.int/tap-server/tap/sync (sync POST, MAXREC=500000,
sequential, 3 attempts with backoff 20/80/180s style, then NOT CHECKED per query — never silent).
Full ADQL + raw CSV cached in work/muse_gaiadr41007qso/raw/ with a dated tap_log.txt.
OWN TAP_SCHEMA inventory FIRST (01_tap.py), before any candidate count:
 (a) gaiadr4 table list contains gaiadr4.gaia_source, gaiadr4.qso_candidates,
     gaiadr4.galaxy_candidates, gaiadr4.ap_class, gaiadr4.vari_agn;
 (b) column listings for qso_candidates and ap_class (columns frozen below present);
 (c) must-return canary: 0.1deg CIRCLE on 3C 273 field (187.277,+2.052),
     gaiadr4.gaia_source JOIN gaiadr4.qso_candidates returns >=1 row with
     classprob_dsc_combmod_quasar>=0.5 (known quasar; path control only);
 (d) ap_class by-id canary for a 3C273-field source_id returned by (c).
If (a)-(c) fail after retries, DSC counts are NOT CHECKED and no verdict rests on them.
ESA-outage handling (frozen, gaiadr4kepqso Amendment A2 + gaiadr41007xp precedent): ESA TAP
served HTTP 200 HTML "Temporarily unavailable" through 2026-12-14 ~14:00Z to sibling agents.
01 first runs a spaced preflight on the schema canary (single tries, 120s spacing, <=18 attempts)
before any main query; if still down it writes an empty-header qso_coneunion.csv and exits,
02/04 take a NOT CHECKED empty-table path, 03 still probes SIMBAD/NED canaries, and the entry
reports DSC counts NOT CHECKED with headline 0 by construction (explicitly not a null result).
No substitute endpoint and no cached-cone reuse. Rerun = bash code/muse_gaiadr41007qso/run_all.sh
when ESA recovers (caches resumable; empty header overwritten on success).
PRIMARY table: gaiadr4.qso_candidates JOIN gaiadr4.gaia_source on source_id.
 gaia_source cols: source_id,ra,dec,ref_epoch,pmra,pmdec,pmra_error,pmdec_error,parallax,
  parallax_error,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,bp_rp,ruwe,ra_error,dec_error
 qso_candidates cols: classprob_dsc_combmod_quasar,classprob_dsc_combmod_galaxy,
  classlabel_dsc_joint,redshift_qsoc,redshift_qsoc_lower,redshift_qsoc_upper,
  redshift_qsoc_prob,redshiftalt_qsoc,vari_agn_membership_score,qso_variability,
  non_qso_variability,fractional_variability_g,host_galaxy_detected,flags_dsc
Main query: single CIRCLE r=1.0deg on the frozen centre. No tile fallback (cone is small;
a failed main query after retries = NOT CHECKED cone, logged, never silently re-scoped).
Supporting by-id queries (chunked IN lists, <=500 ids/query, frozen here at the kepqso A1
scale) for the DQ90 union:
 gaiadr4.ap_class (classprob_dsc_combmod_quasar/galaxy/star, classlabel_dsc_joint);
 gaiadr4.galaxy_candidates (classprob_dsc_combmod_galaxy/quasar, redshift_ugc);
 gaiadr4.vari_agn (source_id presence only, supporting overlap column).
Failure of a supporting table = NOT CHECKED for that tier column (headline AP-AGREE falls
back to labelled AP-NOT-CHECKED and the object cannot enter the headline table).

## Gaia-side DSC tiers (FROZEN before counts; mirror gaiadr4qsolmc/gaiadr4kepqso)
- DQ50: qso_candidates row present AND classprob_dsc_combmod_quasar>=0.5 AND probQ>probG.
- DQ90: probQ>=0.9 AND probQ>probG (primary DSC tier). DQ90Z sublabel if finite
  redshift_qsoc AND redshift_qsoc_prob>=0.5; DQ90-NOZ otherwise (labelled, never excluded).
- AP-AGREE: ap_class row present AND ap combmod_quasar>=0.5 AND ap quasar>ap galaxy AND
  ap quasar>ap star. AP-DISAGREE-STAR: ap star>=0.5 AND ap star>ap quasar. Else AP-OTHER /
  AP-MISSING / AP-NOT-CHECKED as applicable.
- GAL-PRESENT: galaxy_candidates row present by-id (reported, not a gate).
- VARIAGN-PRESENT: vari_agn row present by-id (supporting overlap column).
Counts reported for every tier and funnel stage. Presence in qso_candidates alone is a
catalogue fact; no source is called an AGN/QSO beyond its DR4 DSC tier label.

## PM / parallax extragalactic-consistency tiers (FROZEN)
Program 1007 has no cluster bulk-motion gate; the reference is zero proper motion.
D_ZERO = hypot(pmra/max(pmra_error,0.05), pmdec/max(pmdec_error,0.05))
(floor 0.05 mas/yr stated, mirror of gaiadr4qsolmc/gaiadr4kepqso).
- PM-XGAL: finite PM+errors AND D_ZERO<3 (consistent with zero).
- PM-MOVING: finite PM+errors AND D_ZERO>=3 (resolved motion; foreground-like).
- PM-MISSING: pmra/pmdec or errors non-finite/<=0.
- FG (foreground-supported): parallax_over_error>=3 AND parallax>0.10 mas, with
  parallax_over_error = parallax/parallax_error (finite, parallax_error>0) — context only.
- ASTRO-BAD: ruwe>1.4 (finite). Missing ruwe flagged, not failed.
PM tiers are membership-consistency labels, not measurements of distance or class.

## Roman 1007 matching + photometric cross-check (frozen)
Master (read-only): work/muse_1007orphan/sample_1007.parquet (F146 multi-exposure clusters;
cols rid,ra,dec,mag=F146 median,sharp_med,epoch_mjd,n_det,n_exp,n_visits,n_first,best_exp,
best_det,best_x,best_y,nn_arcsec). Epoch = median epoch_mjd converted to fractional year
(recomputed in 02_match.py and logged). Gaia positions propagated ref_epoch (fallback cone
median ref_epoch) -> Roman epoch by (pmra,pmdec) when finite (parallax not applied, stated).
Match: nearest Roman row <=1.0 arcsec primary (gaiadr4kepqso radius analogue; orphan DR4
planted audit median propagated sep ~0.05as); <=0.3 arcsec subset and 1.0-2.0 arcsec ring
reported separately, never pooled into headline.
Unit sanity: known-pair separation recomputed in code (joint_catalog sisters 004661-001139,
expect ~788 arcsec). Many-to-one Roman duplicates flagged; headline uses unique Gaia source_ids.
Photometric cross-check tier (characterisation + point-source gate):
- ROMAN-POINT: matched <=1.0as AND finite mag>=15.0 (below 15 excluded as saturation-risk,
  gaiadr41007xp rationale) AND 0.3<=sharp_med<=1.3 AND nn_arcsec>=2.0 AND n_det>=3.
  Per-row recorded: F146 mag, sharp_med, nn_arcsec, n_det, n_exp, n_visits, rid, best_exp/det/x/y.
  No upper mag cut beyond the master sample construction (stated); no Roman colour gate is
  possible in this F146-cluster master (stated NOT CHECKED for colour; Gaia bp_rp and G vs
  F146 are characterised in figures/tables, never used as a post-hoc cut).
- ROMAN-NONPOINT: matched but failing any ROMAN-POINT clause (reported, not headline).
No epoch-variability gate (single-night mosaic; 1007varnative is the variability scope).

## Controls + planted test (frozen, mandatory)
Shifted controls: propagated Gaia positions shifted +60arcsec in Dec AND +60arcsec in
RA/cos(dec) separately, matched identically (<=1.0as; ROMAN-POINT funnel applied to the
shifted nearest row with its own sharp/nn/mag/n_det, PM/AP tiers unchanged per source).
Real vs shifted counts at every funnel stage (DQ50/DQ90/AP-AGREE/PM-XGAL/ROMAN-POINT).
Planted test: 20 synthetic points at Roman master positions offset 0.3arcsec through the
matching path must recover 20/20 at <=1.0as (and <=0.3as recovery reported); the same 20
shifted +60arcsec recovery reported (guide <=5/20).

## Prior-selection dedupe (frozen; outside prior selections)
UNKNOWN candidates must NOT already be in a prior headline/unknown selection:
 (a) source_id in muse_kepleragn unknowns_pre_simbad.csv (read-only; if that file is absent
     or unreadable the dedupe gate is NOT CHECKED and no row enters the headline);
 (b) Roman rid in muse_1007orphan unknown_objects.csv (read-only; same NOT CHECKED rule).
Overlap reported per row (whatever the gate outcome) with: muse_gaiadr4kepqso headline pool
(source_id; its pool is the empty NOT CHECKED pool by its log), muse_1007nss disposition.csv
(source_id), muse_gaiadr41007xp classified/dedupe tables if present (source_id; absent = logged
NOT CHECKED for that list only), muse_1007varnative results/unknown_objects.csv (position
<=1.0arcsec). Skydex-disjointness via the fresh Skydex 5arcsec check below, no index rebuild.

## Pixel vet (frozen; capped finalists)
After 03 disposition, the pre-pixel unknown set (headline gates incl. both-services-clean and
no Skydex, before pixel) is pixel-vetted: cap 30 ranked (probQ desc, Roman sep asc, G asc,
source_id asc) — the 03 top-60 pool order. Test adapted from muse_gaiadr41007xp 08_pixel.py
(pixel rules copied, adapted only in input columns): in the F146 L2 exposure of the matched
row best_exp/best_det/best_x/best_y (public bucket, fetched per exposure and deleted after),
source present, centroid offset <=0.30 arcsec, aperture growth (r=0.4/r=0.2) within
0.60-1.30x the same-exposure growth of a nearby brighter star (200-2000 px away, from
work/muse_1007orphan/det_1007.parquet rows of that exp/det), no brighter neighbour within
1.2 arcsec (neighbour mag < candidate mag + 2.0) with spike-wedge asymmetry (wedge toward
neighbour >3x opposite). pixel_pass = centroid+growth pass AND no such neighbour.
L2 fetch failure = PIXEL_NOT_CHECKED, never a pass. Final UNKNOWN-OBJECTS require pixel_pass.
Pre-pixel unknowns beyond the cap 30 are labelled PIXEL-NOT-CHECKED (cap) and cannot be final.
The claim rests on Gaia catalogue positions + the multi-exposure F146 cluster (n_det>=3) +
this stamp check; it is not a single-pixel discovery, so the latent test is stated
inapplicable as frozen for any row (best_exp stamp only, never a discovery epoch).

## Disposition vs catalogues (frozen)
Fresh cones for the pre-disposition headline pool (after all frozen gates except
SIMBAD/NED/Skydex/pixel): SIMBAD Harvard TAP (https://simbad.harvard.edu/simbad/sim-tap/sync;
CDS fallback only if Harvard fails) AND NED TAP (https://ned.ipac.caltech.edu/tap/sync),
radius 10arcsec (2arcsec noted), sequential, per-object queries.
Canaries first: SIMBAD Sirius field (101.287,-16.716) must return rows incl. alf CMa;
NED ULAS J1120+0641 field (170.0062,+6.6901,0.2deg, z>6.3) must return >=1 row.
Failed canary/service/query = NOT CHECKED + reason + date (row kept, never headline).
NED honesty rule (frozen): if NED is down, rows are labelled SIMBAD-CLEAN-NED-NOT-CHECKED
(or NOT-CHECKED), NEVER uncatalogued, and cannot enter UNKNOWN-OBJECTS, which requires
BOTH services checked clean.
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
the --program 1007 listing is recorded in the log for context.

## Headline UNKNOWN-OBJECTS table (frozen definition)
Row enters ONLY if ALL hold: DQ90 AND AP-AGREE AND <=1.0as ROMAN-POINT Roman match AND
PM-XGAL AND not FG AND not ASTRO-BAD AND dedupe gates (a)+(b) pass (outside prior selections)
AND disposition UNCATALOGUED-CANDIDATE (both services checked clean) AND no Skydex <=5as AND
inside the fresh-cone top-60 cap AND pixel_pass (cap 30). Every other DQ90 row is listed in
the funnel with its failing gate(s). Headline wording: "DR4 DSC-QSO-classified candidate in
program 1007 (unconfirmed)"; no AGN/redshift claim beyond DR4 class + these gates.

## Figures, draft, staging (frozen)
Figures (PNG <=150KB each, non-blank verified; agent views at least the headline figure via an
scp copy with the image reader, or states plainly if it did not): (1) sky positions in cone
(DQ90 matched/unmatched, headline pool, UNKNOWN final, shifted-control counts in title);
(2) PM plane (pmra,pmdec) with zero point, coloured by PM tier, headline marked;
(3) photometric cross-check: Gaia G vs Roman F146 for ROMAN-POINT DQ90 matches, headline marked.
Draft: skydex/muse_gaiadr41007qso/roman-1007-gaia-dr4-qso-classified-crossmatch/ entry .md +
attach/ (code copies, tables_bundle.txt concatenating staged tables/logs incl. query-cache
manifest, figures) + run_all.sh + stage script. claim:/reproduce: must name ALL staged files
incl. figures (images.figure required, viewer figure). Limits <=95 files, <4MB total,
<=500KB/file, <=150KB/image enforced by the stage script (fails over limits); leftover-path
test as if grep -rn ...; then exit 1; fi proven by a planted bad file in a scratch dry run;
offline validator (skydex_repo/scripts/check_finding.py --offline) exit 0 on a scratch copy.
Staging limits note: full per-row tables live in work/; the bundle carries pool/disposition/
pixel tables (truncated only with the stated 60-row rule if the 500KB file limit triggers)
plus the query-cache manifest; scripts rebuild all.
HANDOFF.md in work/muse_gaiadr41007qso/ kept current.

## Amendments
(none yet)

## Amendment A1 (2026-12-14, retrieval endpoint only, before any retry query by this agent; resume)
Seen: ESA TAP sync returned HTML "temporarily unavailable" through this search whole first run
(18 spaced preflight attempts 14:06-14:47Z, zero cone queries, NOT CHECKED draft fallback).
Sibling precedent on disk: muse_gaiadr4eclipticxp Amendment A2/A3 (taplib.py transport) and
muse_gaiadr4kepqso Amendments A4/A5 switch, after an ESA non-CSV/unavailable response, once per
run to the official Gaia partner mirror at AIP (Leibniz-Institut fuer Astrophysik Potsdam,
gaia.aip.de TAP async), logging the switch; identical canary queries gate all fetching either way.
Change (retrieval mechanics only; NO tier/radius/gate/cap/label change):
endpoint order ESA sync -> AIP async (PHASE=RUN submit, poll job, fetch results/result as CSV),
switching once only on an ESA non-CSV/failed response, one endpoint per run thereafter.
MAXREC=500000 retained on both endpoints; a cone returning >=MAXREC rows is flagged
INCOMPLETE/NOT CHECKED. By-id chunk size stays 500.
Identical-row canary gate (new check, same queries): the 3C273-cone qso_candidates rows AND the
ap_class by-id row for source_id 3700386905605055360 must match the ESA-recorded sibling caches
(work/muse_gaiadr4qsolmc/raw/canary_3c273_qso.csv probQ=0.99901074 for that id, and
canary_apclass_byid.csv) value-for-value (floats to 1e-9 rel/abs) before the cone is trusted;
failure = NOT CHECKED path, no counts.
If the search executes via AIP, the first-run NOT CHECKED artefacts (empty tables, placeholder
figs, NOT CHECKED entry) are discarded and regenerated downstream; a snapshot is kept in
work/muse_gaiadr41007qso/fallback_notchecked/ as the fallback record only if AIP also fails.
CSV acceptance (kepqso A5 mechanics): HTTP 200 + non-HTML content-type + body not starting "<".

## Amendment A2 (2026-12-14, AFTER first executed chain run; mechanics only, no gate change)
Seen before this amendment (first executed run via AIP, complete): cone n=411, DQ90=179,
pool_pre=11 (saved as pool_pre_run1.csv), dispositions SIMBAD-CLEAN-NED-NOT-CHECKED 7 /
FIELD-NEIGHBOUR 2 / KNOWN-GALAXY 1 / KNOWN-OTHER 1 (NED canary HTTP 502), prepixel unknowns 0.
One loader defect in 03_known.py, no result affected: code/skydex/match.py --csv writes NO
output file when there are 0 matches; stdout in known_log.txt shows rc=0 and
"0 match(es) in 0 Skydex finding(s)" (11 query positions, 5arcsec), but the parse raised
FileNotFoundError, caught and logged "Skydex NOT CHECKED" although sky_hit correctly stayed
empty (muse_gaiadr41061qso Amendment A2(ii) precedent, same defect there).
Fix: missing output file is read as 0 hits (logged as such, rc=0 stdout evidence cited).
Full chain rerun from TAP caches after this fix; pool ids before/after compared in HANDOFF.md.
No tier, radius, threshold, cap, label, or endpoint change.
