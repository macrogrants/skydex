# muse_gaiadr41026var RULES — FROZEN 2026-12-14T09:30Z (kurn clock) BEFORE any DR4 vari cone count for program 1026

Task: Gaia DR4 variable-star cone search toward the Roman program 1026 pointing.
Cached paginated TAP queries with canaries (ESA 408/503 backoff, never fabricate
rows; denominators are lower bounds if a table truncates), frozen gates fixed in
this file before any ranking, shifted controls, Roman catalogue cross-check
(single exposure: positional/morphology only, NO Roman variability test is
possible), SIMBAD and Skydex cones for finalists, NED attempted and recorded
NOT CHECKED if it fails. No claim beyond the gates; a headline candidate claim
requires the shifted controls to stay below the real count.
Own folders ONLY: code/muse_gaiadr41026var/, work/muse_gaiadr41026var/,
skydex/muse_gaiadr41026var/. No git/PRs/publishing. kurn only, no Mac compute.
1 worker; wait while 1-min load >=40 before a compute step, never start at >=48
(run_all.sh gate refuses >=40; rerun resumes from caches). nice -n 19
ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR threads=1 in shell and os.environ before
numpy. Read-only public TAP queries, generic User-Agent, <=1 concurrent request
per host.
House credit EXACTLY:
discoverer "@pmcao, Anna Cao, Alex Cao"
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"

## Dedup (done first, on kurn disk, 2026-12-14)
- No folder code/work/skydex muse_gaiadr41026var existed before this task
  (wave-29 launch note in progress-muse.md: "gaiadr41026var ... Folders verified
  absent"). Proceeding is not a duplicate launch.
- No 1026-cone Gaia DR4 vari search exists on disk: the *1026* folders are
  brightflux (bright-star saturation), cosmic (sharp-pixel rate), flare
  (single-exposure spike census), hotpixels, orphan (Roman sources with no
  Gaia counterpart), psfspatial. muse_1026varnative (progress-muse.md
  2026-12-13) was a Roman-native single-exposure PERIOD search with a scoped
  stop (program 1026 has exactly one exposure; searched n=0): different
  observable (Roman light curves vs the Gaia DR4 vari tables queried here).
- Sibling method read on disk: muse_gaiadr4varlmc (PR1078; code/RULES/HANDOFF/
  entry in skydex/muse_gaiadr4varlmc/). Same TAP tables, propagation, hull,
  0.3 arcsec matching, shifted controls, SIMBAD pattern and staging mechanics
  are reused here on a disjoint field (1026 Kepler companion pointing).
  Differences: single-exposure Roman catalogue instead of the LMC multi-epoch
  matched_all product (no HB/strip boxes exist for 1026; N3 is redefined
  below), paginated keyset TAP queries instead of single MAXREC queries, and
  a fresh DR3 vari cone for disposition instead of the LMC-only ext_all file.
- Skydex index check (`code/skydex/match.py --program 1026`, 2026-12-14):
  empty result (no published 1026 entry to duplicate).
- on-disk ext_all (work/lmcvar/ext/) covers only RA 79.3-81.26, Dec
  -70.05..-69.06 (all 8 cats, verified in step-zero probe): field-irrelevant
  for 1026 and NOT used as a disposition source here. Prior-knowledge
  disposition is instead: fresh DR3 vari cone (N2) + fresh SIMBAD cones (N4)
  + Skydex index matches for finalists.

## Step-zero seen before this freeze (Roman aggregates only, no Gaia matching)
- Program 1026: ONE 101.19905 s F146 exposure r0102601001001001001_0001,
  2026-10-23T04:04:01-04:05:45 UTC, 18 detectors, target (282.25, +38.33334)
  (sibling audits muse_1026varnative/brightflux/orphan). Roman parent cache
  (read-only sibling product work/muse_1026brightflux/results/
  catalogue_1026.parquet): 160,795 rows, S/N>=5 156,860, S/N>=10 104,342;
  RA 281.700-282.804, Dec 38.061-38.654; F146 mag (S/N>=5) 12.16-27.02;
  S/N>=10 point-like (sharpness 0.3-1.3, not extended) 43,731.
- DR4 column names verified from the sibling's cached TAP_SCHEMA inventory
  (work/muse_gaiadr4varlmc/raw/tap_schema_columns_*.csv): vari_summary
  in_vari_* flags + range/trimmed_range/median_mag_g_fov/num_selected_g_fov;
  classifier_best_class_name/prob; rrlyrae pf,p1_o,best_classification,
  peak_to_peak_g; cepheid pf,p1_o,type_/mode_best_classification,
  peak_to_peak_g; eclipsing/short_timescale frequency; LPV
  score_lpv,model_phot_frequency; rotation best_rotation_period;
  gaia_source ref_epoch,pmra,pmdec,phot_g_mean_mag,bp_rp,ruwe.
- No DR4 vari count within the 1026 cone had been seen when this file froze.

## Gaia queries (frozen; ESA quota discipline, paginated)
Service: ESA Gaia TAP sync, generic User-Agent, read-only.
Canaries (01_tap_inventory.py) must pass before cone queries: (A) TAP_SCHEMA
lists gaiadr4 vari tables incl. vari_rrlyrae; (B) columns for gaia_source and
the queried vari tables; (C) vari_rrlyrae count in a 0.1-deg cone at the
1026 centre >= 1; (D) pagination test: SELECT TOP 5 ... ORDER BY source_id,
then keyset page source_id > last id, must return 5 disjoint ids.
Main cone: centre (282.25, +38.33334), radius 0.80 deg (covers the detector
bounding-box corners at ~0.54 deg with margin; hull decides footprint
membership, not the cone). Pagination (frozen): keyset pages of 4000 rows
(`SELECT TOP 4000 ... ORDER BY g.source_id`, next page adds
`g.source_id > <last>`), per-table COUNT(*) fetched first (cached). Backoff
on HTTP 408/429/503, timeout, or XML/error body: sleep 5,15,30,60,120 s
between tries (max 6 tries/page); a page that still fails marks the table
TRUNCATED (fetched rows kept, denominator reported as a lower bound equal to
the fetched unique count, never fabricated). A table is COMPLETE only if
unique fetched source_ids == COUNT(*). Every ADQL + CSV page cached in
work/muse_gaiadr41026var/raw/ with a dated query log; cached pages reused.
Tables joined to gaiadr4.gaia_source on source_id (source_id, ra, dec,
ref_epoch, pmra, pmdec, phot_g_mean_mag, bp_rp, ruwe):
1. vari_summary (denominator context): in_vari_* flags for all vari tables,
   range_mag_g_fov, trimmed_range_mag_g_fov, median_mag_g_fov, num_selected_g_fov.
2-7. Specific tables (class membership = row present): vari_rrlyrae,
   vari_cepheid, vari_eclipsing_binary, vari_short_timescale,
   vari_long_period_variable, vari_rotation_modulation (columns as verified
   above).
8. vari_classifier_result re-queried joined to each of the 6 specific tables
   (sibling Amendment A1 fix for the MAXREC truncation); per source keep the
   row with the highest classifier_best_class_prob. Classifier coverage is
   exactly the union of the 6 specific tables.
9. DR3 disposition cone: gaiadr3.vari_summary source_ids only (same cone,
   paginated, COUNT-checked) = the DR3-known-variable set for gate N2.
Class/period definitions as in the tables (no reclassification): period
precedence rrlyrae pf else p1_o; cepheid pf else p1_o; eclipsing
1/frequency; short_timescale 1/frequency; LPV 1/model_phot_frequency;
rotation best_rotation_period. Overlaps kept (source counted in every table
it is present in). Tables NOT queried as denominators: vari_agn,
vari_compact_companion, vari_flaring_star, vari_microlensing,
vari_planetary_transit, vari_pms_oscillator, vari_rad_vel_statistics,
vari_unsupervised, vari_yso and the 3 feature tables (their vari_summary
flags are reported as counts only).

## Propagation, footprint, matching (frozen)
Positions propagated per-row from gaia_source ref_epoch (fallback 2017.5 if
null) to the Roman exposure epoch 2026.811 (2026-10-23 mid-exposure) using
pmra (cos-dec included) / pmdec: ra += pmra*dt/3.6e6/cos(dec),
dec += pmdec*dt/3.6e6 (deg). Rows lacking ra/dec/pm/ref_epoch are counted and
excluded from primary matching (kept in cone denominators).
Footprint: projected convex hull of Roman S/N>=5 rows decimated x10
(projected coords x=(ra-ra0)*cos(dec0), y=dec-dec0, arcsec), centre
(282.25, 38.33334). Detector-bounding-box counts reported alongside.
Matching: nearest neighbour in projected arcsec to ALL Roman catalogue rows;
primary radius 0.3 arcsec, 1.0 arcsec diagnostic only. Roman cross-check
fields per match: F146 mag = 31.4-2.5log10(psf_flux), S/N, sharpness,
is_extended, det, x_psf/y_psf. Single exposure => NO Roman variability,
period, amplitude or latent test is possible or claimed (latent is N/A:
no predecessor exposure in this program; stated, never recorded as a pass).
Planted test (in 03_match.py, same matcher code, BEFORE gates are applied):
(a) 200 synthetic sources placed exactly at randomly chosen Roman S/N>=10
point-like rows (seed 1026) must be recovered within 0.3 arcsec at >=95%;
failure aborts the run (exit 2). (b) 200 synthetic sources at uniform random
bounding-box positions: recovered fraction reported as the chance-match
diagnostic (no threshold).

## Gates (frozen; ALL required for a candidate)
N1 In footprint hull, finite position+PM, present in >=1 of the 6 specific
   vari tables (vari_summary flag alone does not qualify).
N2 Not a DR3-known variable: source_id absent from the fresh DR3 vari cone
   set. If the DR3 cone is truncated/failed, N2 = NOT CHECKED for every
   source and no candidate can pass.
N3 Roman catalogue disposition: either (matched) a Roman row within 0.3 arcsec
   that is point-like catalogue-real (S/N>=10, sharpness 0.3-1.3,
   is_extended False), or (unmatched) no Roman row within 0.3 arcsec
   (nearest Roman S/N>=5 distance reported). A matched row failing the
   point-like cuts fails N3.
N4 Fresh SIMBAD TAP cone (2.0 arcsec, Harvard mirror, canary on a known
   ext_all SIMBAD object passed first) returns no hit. SIMBAD failure for a
   source = NOT CHECKED = cannot pass. NED cones are attempted for the same
   shortlist; NED failure is recorded as NED NOT CHECKED and does not by
   itself pass or fail N4, but every candidate carries the NED status in the
   entry (no NED-checked claim is made unless the log shows a returned hit
   or a clean empty answer).
Ranking tiers (deterministic; within tier classifier_best_class_prob desc
(missing last), then phot_g_mean_mag asc, then source_id asc):
T1 in vari_rrlyrae or vari_cepheid; T2 in vari_eclipsing_binary & N3 pass;
T3 in vari_short_timescale & N3 pass & finite period; T4 in
vari_rotation_modulation & N3 pass; T5 matched point-like (remaining);
T6 unmatched & nearest Roman <=60 arcsec (remaining); T7 in
vari_long_period_variable & N3 pass (remaining); T8 N3 fail (all remaining).
Fresh SIMBAD/NED cones run for the top 60 N1-N3 passers only (the shortlist);
all other sources keep SIMBAD verdict = not freshly checked.
Headline rule: sources passing N1-N4 are called "candidate (unconfirmed)"
in the claim ONLY if BOTH shifted controls (below) produce fewer pre-SIMBAD
gate passers (N1-N3 analogues) than the real N1-N3 count. Otherwise no
candidate is claimed; passers are listed as unconfirmed catalogue-level gate
passers and the entry is a measurement/limits result. Pixel (L2) vetting is
NOT attempted: with one exposure it cannot test variability, and candidates
are labelled "catalogue-level, not pixel-checked" everywhere.

## Controls (frozen)
Shifted positions after propagation: +10 arcsec in projected x (east) and
+10 arcsec in projected y (north) separately, matched identically (0.3 arcsec
to all Roman rows; N3 analogue point-like cuts; N2 identical by source_id;
hull membership from the unshifted position). Real vs shifted counts at every
denominator level and for the N1-N3 gate. SIMBAD is not rerun for controls
(stated limitation of the analogue comparison).

## Stratification, figures, deliverables
Counts per specific table (cone COUNT / fetched / hull+PM / matched /
gate passers), per classifier class, per G bin [<18,18-19,19-20,>=20], per
period class where finite, Roman F146 bins for matched counterparts.
Figures (PNG, viewed by the agent): (1) footprint map: Roman rows/bbox/hull
with DR4 specific-table sources in hull, matched vs unmatched; (2) funnel +
controls: per-table cone->hull->matched->N1-N3 counts and real vs shifted
gate counts; (3) cross-check scatter: Gaia G vs Roman F146 for matched
specific-table sources, coloured by matched subcase/table group.
Entry in skydex/muse_gaiadr41026var/ with claim: and reproduce: naming EVERY
staged file; images.figure set (viewer figure). Staging limits <=95 files,
<4 MB total, <=500 KB/file, <=150 KB/image; staging script fails on limits
and on leftover local paths (if-grep pre-sed test, planted-bad-file proof in
a scratch dry run); offline validator (check_finding.py --offline) exit 0
logged. HANDOFF.md kept current. Query dates in the entry.

## Not checked unless logs say otherwise
Gaia epoch photometry; Roman periods/amplitudes (impossible, one exposure);
L2 pixels; latent test (N/A, one exposure); completeness corrections;
vari tables not queried as denominators (listed above); SIMBAD beyond the
top-60 shortlist; NED beyond the same shortlist (failures = NOT CHECKED);
completeness of the DR3 cone beyond its COUNT check.

## Amendments
(none at freeze; any later change appended dated with reason and what had
already been seen. No gate/threshold change after seeing survivors.)

## Amendment A1 (2026-12-14, retrieval mechanics only; NO gate/threshold change)
Seen before this amendment: ESA TAP returned HTTP 200 with the "Gaia ESA
Archive — Temporarily unavailable" HTML page on every attempt 09:35-14:24Z
(curl-verified POST+GET; frozen chain stopped cleanly at canary A; detached
retry loop ran 12 attempts, all failed at canary A; no science CSV was ever
fetched by the frozen chain, so no count was seen through it). AIP partner
mirror probes (work/muse_gaiadr41026var/probe_aip*.log, service checks only):
identical canary row SID 3836258810193119360 ap_xp teff_gspphot 6130.099 /
logg_gspphot 4.1784 on AIP, identical to the ESA-recorded values in sibling
muse_gaiadr4eclipticxp Amendment A2; AIP gaia_source row for the same SID
returned. Gaia-source-first cone scans time out on AIP (anonymous 30 s
statement timeout, "canceling statement due to statement timeout"), while
vari-table-first joins succeed (RR TOP5, LPV TOP5, eclipsing COUNT=58 and
no-ORDER-BY TOP5, short_timescale TOP5, vari_summary COUNT=6312, DR3
vari_summary COUNT=421, RR r=2deg COUNT=44); ORDER BY source_id on AIP
intermittently exceeds the 30 s timeout (eclipsing, rotation).
Fix (mechanics only): transport tries ESA sync first per run and switches
once to the official Gaia partner TAP at AIP (gaia.aip.de/tap/async, async
jobs) if ESA is non-CSV (switch logged; one endpoint per run); joins are
vari-table-first (same tables/columns/cone/pagination keyset/filter); when a
table COUNT is <9000 rows the fetch is a single vari-first query with no
ORDER BY (completeness still COUNT-checked; mismatch falls back to keyset
pagination; truncated => lower-bound denominator rule unchanged). Canary C
form: r=0.1deg RR count at the 1026 centre is genuinely 0 (AIP returned
n=0 successfully), so canary C requires the r=2.0deg RR count >=1 plus
successful execution of the r=0.1deg count. Canary D form: COUNT-checked
single fetch of the eclipsing cone (replaces disjoint-pages test; pagination
path retained for COUNT>=9000). New canary E: identical ap_xp row check
against the ESA-recorded sibling values; failure stops the run. DR3 schema
listing filters client-side (LIKE form returns HTTP 400 on AIP). No cut,
class, sample, radius, gate or ranking change. Pre-amendment ESA-failure
artefacts (failed-attempt logs in raw/) are moved out of the staged bundle
(raw_failed_esa/) if the search executes via AIP; probe scripts/logs stay in
work/ only and are not staged.

## Amendment A2 (2026-12-14, fetch/matcher mechanics only; NO gate/threshold change)
Seen before this amendment (first A1 run): all six specific tables, vari_summary
(6312) and the DR3 cone (421) fetched COMPLETE via AIP (unique == COUNT). Two
mechanics bugs then appeared before any gate was applied (03_match.py crashed
at the matching loop, before gates/ranking; no survivor count had been seen):
(1) classifier per-table joins were wrongly judged complete by unique source_ids
against a row COUNT (classifier has multiple rows per source) and the pagination
fallback discarded single-fetch rows; (2) 03_match double-mapped KDTree indices
(IndexError). Fix: classifier fetches complete by row count with no source_id
dedup in the cache (max-probability merge unchanged), pagination fallback keeps
single-fetch rows, final completeness is fetched==COUNT either way; 03_match
uses the already-mapped nearest-row indices. Classifier caches from the buggy
run are deleted and refetched; main-table caches (complete) are reused. No
cut, class, sample, radius, gate or ranking change.

## Amendment A3 (2026-12-14, classifier retrieval mechanics only; NO gate change)
Seen before this amendment: main cone tables complete via AIP (Amendment A2
run); classifier 3-way cone joins (specific table x classifier x gaia_source)
repeatedly failed on AIP with HTTP 504 proxy timeouts and 30 s statement
timeouts (02 log: submit/result 504s, ChunkedEncodingError) even with retries.
Classifier rows are a ranking/context auxiliary (best-class name/probability
per source), never a gate denominator. Fix: classifier rows are fetched by
source_id IN-chunks of 250 over the cone ids already fetched for each specific
table (vari_classifier_result primary-key lookups; cone membership is already
established by the specific-table fetch, so no gaia_source join or cone filter
is needed), COUNT-checked per chunk by rows, max-probability merge unchanged.
The stopped A1/A2 classifier attempts produced no staged rows (caches deleted).
No cut, class, sample, radius, gate or ranking change.

## Amendment A4 (2026-12-14, classifier retrieval mechanics only; NO gate change)
Seen before this amendment: AIP submit/result HTTP 504s repeated even for a
7-id classifier IN chunk (02 log 16:08-16:11Z), after earlier AIP queries had
succeeded; ESA still unavailable (curl probe 16:09Z). The classifier is a
ranking/context auxiliary only (never a gate denominator; main tables and the
DR3 cone are already COMPLETE and cached). Fix: classifier IN-chunks are
fetched rows-only with 2 tries (no separate COUNT query per chunk); a chunk
whose job completes is complete (row counts are far below MAXREC), a chunk
failing both tries marks that table's classifier truncated and its sources
keep classifier=missing (ranking then falls back to G/source_id within tier,
as frozen for missing probabilities). No main-table query, cut, gate or
ranking-tier change. Stopped-run classifier caches are deleted and refetched.

## Amendment A5 (2026-12-14, classifier retrieval stops; NO gate change)
Seen before this amendment: classifier IN-chunks for vari_rrlyrae (7 ids) and
vari_eclipsing_binary (58 ids) each failed both tries on the AIP mirror
(HTTP 504 submit/result, ChunkedEncodingError, 16:08-16:24Z logs) exactly as
the earlier 3-way cone joins had; ESA remained unavailable. The classifier is
a ranking/context auxiliary only, never a gate denominator, and the main cone
tables plus DR3 cone are COMPLETE and cached. Fix: classifier fetching stops;
classifier class/probability = NOT CHECKED (missing) for all sources, attempts
retained in the query log, within-tier ranking falls back to G then source_id
(the frozen missing-probability rule). No main-table query, cut, radius, gate
or tier change. The entry states classifier NOT CHECKED wherever it matters.

## Amendment A6 (2026-12-14, status-plumbing mechanics only; NO gate change)
Seen before this amendment: run 7 reused cached cone CSVs but the cached-reuse
branch returned no COUNT/completeness, tap_status.json was rewritten without
them, and 03_match therefore (wrongly) read the DR3 cone as incomplete
(N2 NOT CHECKED) and reported 0 pre-SIMBAD passers. That 0 is an artefact of
the plumbing bug, not a gate result: the underlying fetches were COMPLETE
(main tables and DR3 421/421 in the first A1 run, cached CSVs unchanged).
Fix: cached reuse recomputes count/n_unique/complete/truncated from the
cached COUNT csv and cached rows. Rerun 02 (cache reuse) -> 03 -> 04 -> 05 ->
06. No cut, radius, gate, tier or ranking change; the invalid run-7 counts
are superseded and stated in HANDOFF.

## Amendment A7 (2026-12-14, status-plumbing mechanics only; NO gate change)
Seen before this amendment: Amendment A6's cached-reuse fix still read null
counts, because tap_once never persisted COUNT csvs (only .adql.txt existed).
Run-8 counts are likewise invalid artefacts, superseded. Fix: count results
are saved to *_count.csv on fetch, and the cached-reuse branch refetches and
saves the COUNT when the csv is absent (8 COUNT queries via the AIP mirror;
row caches unchanged). No gate/threshold change.

## Amendment A8 (2026-12-14, count-csv restoration from the query log; NO gate change)
Seen before this amendment: the A7 refetch of COUNTs on the degraded AIP
mirror stalled (504/ChunckedEncodingError on the first count), while the
append-only raw/query_log.txt preserves the original executed COUNT results
and DONE verdicts for every main table and the DR3 cone:
dr4_vari_summary 6312, vari_rrlyrae 7, vari_cepheid 0, vari_eclipsing_binary 58,
vari_short_timescale 154, vari_long_period_variable 22,
vari_rotation_modulation 300, dr3_vari_summary 421 — each with
"DONE unique=<same> count=<same> complete=True" (2026-12-14T14:39-15:31Z).
Fix: *_count.csv files are restored verbatim from those logged COUNT lines
(parsed programmatically, asserted equal to the DONE lines) so cached-reuse
completeness is recomputed from the executed counts; no new query is issued
for counts and no value is invented. Row caches are unchanged. Run-7/8/9
zero-passer outputs remain superseded plumbing artefacts. No gate change.
