# muse_eclipticnss RULES — frozen 2026-12-13 (kurn date), BEFORE any NSS box/cone count for 1020/1083

Task: Gaia DR4 NSS ORBITAL systems in Roman ecliptic programs 1020/1083 footprints:
per-system disposition table for every in-box orbital-table row, footprint coverage
from exposure indices on disk, Roman counterpart characterization from the on-disk
1020/1083 Roman catalogues, SIMBAD fresh cones for ranked finalists, shifted-cone
controls. Stationary hosts only: SSO/movers EXCLUDED (sibling muse_gaiadr4sso scope =
SSO linkage; sibling muse_eclipticmovers stopped as duplicate of published mover work).
Headline = per-system verdict table; no claim beyond the tables and gates below.

Novelty/dedup (checked on disk 2026-12-13 BEFORE this freeze, no NSS count seen):
- muse_gaiadr4ecliptic (running/complete tail on disk): DR4 gaia_source stationary
  census x 1020/1083 (categories A DR4-only / B vari / C high-PM), RULES frozen with
  1020/1083 halves 0 hits for nss_two_body_orbit/bh_two_body_orbit/nss_multiple_orbits
  (verify by grep in 00_audit, recorded). This agent is the NSS-orbital remainder:
  it joins the ORBITAL tables, not gaia_source/vari. Overlap with its headline IDs is
  flagged per-system, not re-claimed.
- muse_gaia4nss: NSS/BH/EXO x deep fields 1049/1062/1084 ONLY (PR1085). Its cached
  TAP inventory + BH/EXO global lists are REUSED read-only (work/muse_gaia4nss/raw):
  bh_two_body_orbit 126 rows, gaia_exoplanet_candidates joined 9,586 rows, all
  must-return controls PASS (Gaia-BHOI-044 by-id+cone with 1=CONTAINS; EXO/NSSx3
  2-arcsec round-trips); NSS2 5,901,111 / NSS2S 37,603 / NSSM 16,681 global counts;
  gaia_source ref_epoch = 2017.5. No schema re-query here.
- muse_kepnss4 (Kepler 1087), muse_gaiadr4bulgenss (bulge 1054 cone),
  muse_gaiadr4nsslmc (LMC cone): disjoint footprints, distinct remainders.
- muse_eclipticmovers STOPPED at novelty gate (1020/1083 movers already published);
  muse_gaiadr4sso SSO linkage done. Stationary-only here: mover exclusion below.
Verdict: NOT a duplicate. Proceed with 1020/1083 NSS-orbital remainder only.
STOP condition: if disk evidence appears showing another agent has already done
DR4 NSS orbital tables x 1020/1083, stop before drafting and report duplicate.

Machine/house (brief, stricter than AGENTS_COMMON where they differ):
agent muse_eclipticnss on kurn via /usr/bin/ssh kurn ONLY, project the project root.
Folders ONLY code/muse_eclipticnss/, work/muse_eclipticnss/, skydex/muse_eclipticnss/.
No git/PRs/publishing/submissions. Gates: 1 computing worker; start a worker only
while 1-min load <40, NEVER start at >=48; keep >=1 core free; nice -n 19 ionice -c3;
OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=NUMEXPR_NUM_THREADS=1 set in
os.environ BEFORE numpy/scipy in every script and in the shell; <=~20 GB/process.
Credit EXACTLY: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by
Muse Ember 1.1 (AI agent) on the public products". These names never go in any
external request (generic User-Agent sky-eclipticnss/1.0).

## 1. Footprint + coverage (frozen; from on-disk indices before matching)
Subfields (21): s1020_p00..p18 (19 ucd master fields), 1083_orion (irvar mosaic),
1083_303 (single-pointing stare subset). Boxes = sibling footprint_audit.csv extents
(work/muse_gaiadr4ecliptic/footprint_audit.csv, 00_audit.py provenance there)
expanded by 0.1 deg on every side (TAP superset only; in-footprint status for
counting = propagated/catalogue position matched per section 3, not the box alone).
Coverage table (00_audit.py, pre-NSS-fetch): per subfield box area (cos(dec)-corrected),
Roman master rows + quality rows (audit csv), Roman sample rows (sibling
roman_sample_meta.csv), and exposure counts FROM DISK INDICES ONLY:
1020 = data/index/exposures_1020.csv (rows assigned to a subfield iff target_ra/dec
inside its expanded box; unassigned counted), 1083_orion = work/irvar/l4/orion_index.csv
(unique exposures from file stems, filters from instrument.optical_element),
1083_303 = work/trapezium/l2_index_1083.csv (detector-exposures / 18, filters, dates).
Coverage fraction per subfield = Roman-sample extent area / box area (stated
descriptor, never a completeness claim). No downloads for coverage.

## 2. NSS lists frozen (identical provenience to gaia4nss/kepnss4 inventory)
PRIMARY direct box queries (table ra/dec, NEW for these boxes):
 1. gaiadr4.nss_two_body_orbit (NSS2), 2. gaiadr4.nss_two_body_orbit_supp (NSS2S),
 3. gaiadr4.nss_multiple_orbits (NSSM), 4. gaiadr4.nss_multiple_orbits_supp (NSSMS;
    global n=1,153 per gaiadr4nsslmc cached inventory, cited read-only).
 Columns frozen: source_id,solution_id,solution_type,subtype,ra,dec,pmra,pmdec,
 parallax,period,eccentricity,mass_function,significance,gof (+period2 for NSSM/NSSMS).
REUSED global lists (gaia4nss cache, controls PASS there; filter to boxes locally):
 5. BH gaiadr4.bh_two_body_orbit (126, bh_all.csv), 6. EXO gaia_exoplanet_candidates
    joined to gaiadr4.gaia_source (9,586, exo_joined_all.csv).
OUT (stated limitations, NOT cone-queried): rvs_two_body_orbit (no ra/dec;
 by-source_id overlap not run = NOT CHECKED), nss_masses/_supp (no coords;
 annotation only if already cached, else not used), nss_acceleration_astro,
 nss_resolved_pair, gaia_source/vari tables (sibling gaiadr4ecliptic scope).
Orbital class = table membership + solution_type/subtype verbatim; overlaps kept
(rows counted per table, unique source_id union also counted).
Fetch discipline: ESA TAP sync, generic UA, sequential 1 request at a time,
timeout 180 s/attempt x3, backoff 5/10/15 s, 0.5-deg Dec strips per subfield box
(chunking only, gaia4nss-proven), cache ADQL+CSV+log per strip; a failed strip =
that subfield x table cell NOT CHECKED, recorded, no silent reformulation.
Canary before matching counts are trusted: 2-arcsec 1=CONTAINS cone round-trip on
the TOP-1 fetched row of each NEW table (NSS2/NSS2S/NSSM/NSSMS) must return that
source_id; failure = that table NOT CHECKED. Cached gaia4nss controls for BH/EXO
cited as provenance (not re-queried).

## 3. Matching (frozen)
DR4 epoch 2017.5. Roman epoch per subfield = sibling roman_sample_meta.csv mjd_median
-> year = 2000+(mjd-51544.5)/365.25. Propagate catalogue ra/dec with pmra/pmdec:
ra_prop = ra + pmra*dt/(3.6e6*cos(dec)); dec_prop = dec + pmdec*dt/3.6e6.
 Tier P: pm present, propagated. Tier C: pm absent, catalogue position, counted
separately, never merged. Roman reference = sibling quality samples READ-ONLY
(work/muse_gaiadr4ecliptic/roman/sample_<field>.parquet; snmax>=10, 1020 n>=3,
Orion ndet>=2+ext<0.5 somewhere, 303 nfilt>=2+ndet>=3 — sibling RULES s2; columns
rid,ra,dec,mjd,ndet,snmax,best_filt,best_flux,best_ab,ext_best). No re-derivation.
Primary match: nearest Roman sample row within 1.0 arcsec of propagated (Tier P)
or catalogue (Tier C) position (gaia4nss/kepnss4 precedent for sparse fields);
0.3-arcsec subcount also reported. Record unpropagated and propagated separations,
nearest-neighbour separation (to 60 arcsec cap) for every row.
Units sanity: median propagated separation of matches must be <<1 arcsec
(precedent mas-level); if not, stop and diagnose, do not widen.
PLANTED TEST (before real counts are trusted, inside 03_match): 20 synthetic rows
placed at the first 20 Roman sample positions of s1020_p00 with pm=(10,-5) mas/yr,
back-propagated to 2017.5 epoch coordinates, run through the same propagate+match
code; recovery must be 20/20 within 1.0 arcsec (and <0.3 arcsec expected), logged
to work/muse_eclipticnss/planted_test.csv. Failure = matching NOT trusted, stop.

## 4. Roman counterpart characterization (frozen, catalogue level)
Matched rows: Roman best_ab (sibling best filter), best_filt, snmax, ndet, ext_best,
nearest-neighbour separation. Characterized = matched AND finite best_ab AND
snmax>=5 (samples are already snmax>=10 by construction; both stated).
Point-like (descriptive, sibling definition): ext_best <= 0.5 (finite). AB<17 in
best filter flagged saturation-risk (bright end), never silently headline.
No colour claim: samples carry best-filter only — stated limit. No pixel claim
rests on catalogue match alone: pixel stamps only for SIMBAD-finalist rows that
would be called a candidate (section 6); otherwise stamps NOT DONE with reason
(census of known Gaia systems; no new-object claim from pixels).

## 5. Controls (frozen)
Shifted positions: every in-box row's Tier-P propagated position shifted
+60/-60 arcsec in RA (cos(dec)-corrected) and +/-60 arcsec in Dec (4 shifts),
re-matched to the same Roman sample at 1.0 arcsec, per list per subfield. Real vs
each shift reported beside every count. Expected: real >> shifts (real stars);
shift rate = chance-alignment density, stated as such, no excess claim beyond it.

## 6. Per-system disposition + finalists (frozen verdicts; one verdict per row)
Verdicts (exactly one per fetched/filtered row):
 OUTSIDE_BOX_PROPAGATED: catalogue in expanded box but propagated (Tier P) position
   outside every expanded subfield box (rematched to none; nearest recorded).
 MATCHED: primary-tier match <=1.0 arcsec (tier recorded: P or C).
 NO_COUNTERPART: in expanded box (propagated if Tier P), no Roman sample row
   within 1.0 arcsec (nearest separation recorded).
Plus orthogonal flags (never replacing verdict): pointlike, saturation_risk,
sep_gt_03 (matched but 0.3<sep<=1.0), mover_excl (section 7), skydex_hit2
(section 7), gaiadr4ecliptic_overlap (source_id in sibling headline_shortlist.csv),
bh_refuted (BH rows whose cached table carries a refute flag set, verbatim if present).
Finalists for FRESH SIMBAD cones (ranked, cap 40 unique sources, order frozen):
 (1) BH rows in box (any verdict); (2) EXO MATCHED; (3) EXO NO_COUNTERPART;
 (4) NSSM/NSSMS MATCHED sep_gt_03; (5) NSS MATCHED sep_gt_03 (brightest G first);
 (6) brightest-G MATCHED NSS2 fill. G = phot_g_mean_mag where the fetched/reused
 table carries it, else Roman best_ab ascending (field recorded). Remaining rows:
 SIMBAD NOT fresh-checked (stated, never empty-as-absent).
SIMBAD: fresh TAP cones radius 10 arcsec, canary first (known bright star cone
must return it; Algol-field 0.05-deg cone in SIMBAD basic is the frozen canary,
failure recorded NOT CHECKED + reason), nearest <=2 arcsec = hit, <=10 arcsec
nearest also recorded, query date logged. Generic UA, sequential, timeout 120 s x2.
Post-SIMBAD: a finalist with SIMBAD hit <=2 arcsec gets verdict suffix
_KNOWN_SIMBAD (object type verbatim); no hit keeps verdict + SIMBAD_NO_HIT_10AS.
No row is called a new object on catalogue/SIMBAD alone; NSS/BH/EXO systems are
known Gaia catalogue systems by construction — the measurement is their Roman
characterization/disposition, stated as such.

## 7. Known-object / mover exclusion (frozen)
Skydex: local code/skydex/match.py cones (index version/commit recorded from its
output; index NOT rebuilt) on ALL matched unique sources (2 arcsec hit recorded).
Mover exclusion: any matched/candidate row within 2.0 arcsec of a tracklet position
from work/muse_gaiadr4sso/tracklets.csv propagated linearly to the subfield Roman
epoch (sibling gaiadr4ecliptic s6 pattern); if that file is absent at run time,
record NOT CHECKED with reason and set mover_excl=NOT_CHECKED (never assume clean).
Dedupe vs gaiadr4ecliptic: source_id in work/muse_gaiadr4ecliptic/headline_shortlist.csv
flagged per row; those rows are sibling-census objects first, NSS disposition second.
Dedupe vs gaia4nss/kepnss4/bulgenss/nsslmc matched sets: footprints disjoint by
construction; checked by source_id intersection at draft time and stated (expected 0).

## 8. Figures (frozen set; every figure viewed before drafting)
Three-panel PNG: (left) sky map of subfield boxes + in-box NSS rows coloured by
verdict (decimated if needed, decimation stated); (centre) real vs 4 shifted
match counts per list; (right) propagated separation histogram (log) with 0.3/1.0
arcsec lines + median. Second PNG if legible: Roman best_ab vs Gaia G (or period)
for matched rows. Empty/blank = failure: regenerate or drop with reason stated.

## 9. Draft, staging, credit (frozen)
Draft ONLY in skydex/muse_eclipticnss/roman-gaia-dr4-nss-ecliptic-census/ :
entry leads with the headline per-system verdict table (counts per verdict x list x
subfield + finalist table), then coverage, characterization, controls, failures.
claim:/reproduce: blocks name ALL staged files incl. query caches (manifest in
tables.txt) and figures. Staging script must FAIL if >95 files or >=4 MB total or
any file >500 KB or image >150 KB; leftover-path test in if-grep-then-exit-1 form
(never "! grep" under set -e), PROVEN with a planted bad file in a scratch dry run
(exit 1 pre-sed), then clean stage; offline validator
(skydex_repo/scripts/check_finding.py --offline) exit 0, logged. No git/PR.
HANDOFF.md kept current in work/muse_eclipticnss/. Latency note: catalogue-level
census over multi-epoch masters — latent/persistence test INAPPLICABLE with reason
stated (no single-exposure claim); pixel stamps per section 4.

## Amendments
(none at freeze. Later changes dated here with reason and what had been seen;
no gate loosened after seeing survivors without stating it.)

## What was seen before this freeze (provenance honesty)
Sibling gaiadr4ecliptic gaia_source/vari counts and its headline IDs (on disk);
gaia4nss/kepnss4/bulgenss/lmc NSS counts for OTHER footprints (on disk);
footprint_audit.csv extents and roman_sample_meta.csv (sibling, pre-NSS here).
NOT seen: any NSS/BH/EXO count inside the 1020/1083 boxes, any Roman match here.

## Amendment A1 (2026-12-13, coverage-descriptor conformance; NO NSS count seen)
00_audit first run counted unique exposure stems including the Orion visit rows
carried in work/trapezium/l2_index_1083.csv (r0108303... prefixes) in the 1083_303
row, and used a stem regex that did not strip _wfiNN_<filt> for Orion. Fix: 1083_303
coverage restricted to r0108301... prefixes (the 303 stare visits in that index);
Orion stem regex strips _wfiNN_<filt>. Seen at amendment time: exposure-index +
Roman-sample counts only; no NSS/BH/EXO box count, no matching. Gates unchanged.

## Amendment A2 (2026-12-13, canary syntax conformance; fetch counts seen, NO matching yet)
First 02_canary run failed HTTP400 on all four tables: query ended `CONTAINS(...))=1`
(trailing =1). Fixed to the gaia4nss/kepnss4-proven form
`WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',ra,dec,r))` (no trailing =1;
kepnss4 hit and fixed the identical fault, its log on disk). Seen at amendment time:
01_fetch per-field counts (NSS2 1271 / NSS2S 16 / NSSM 7 / NSSMS 2 in-box rows,
0 unavailable strips); no Roman matching, no candidate statistics. Gates/radii unchanged.
