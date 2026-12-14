# muse_gaiadr41043spec — Gaia DR4 spectroscopic search, Roman program 1043 cone: RULES
# Frozen 2026-12-14T14:05Z (kurn clock shown by date -u at freeze), BEFORE any
# program-1043 Gaia DR4 galaxy/quasar-candidate query, match, or count for this
# search. Amendments below the freeze will be dated with what had been seen.

## Method parent and prior exposure (disclosed)
Method copied from muse_gaia4spec (RULES frozen 2026-12-13: TAP_SCHEMA
inventory, must-return controls C1-C4, galaxy_candidates/qso_candidates/gum/
grav_lens/ap_class tables, 1 arcsec primary match with 2 arcsec ring,
+60 arcsec shifted controls, List-C novelty criterion, pixel cap 5), read on
kurn 2026-12-14. Its results (PFAC/COSMOS/EDFS fields) are disjoint from 1043.
Also read on kurn: PLAN_BACKGROUND.md, progress-muse.md tail (wave-34 launch
line for muse_gaiadr41043spec), AGENTS_COMMON.md, and the sibling
muse_gaiadr41043xp RULES/HANDOFF (AP-XP stellar classification of 1043, a
different observable; its ESA-outage waiter and AIP-fallback taplib pattern
are reused here as retrieval mechanics only).
Disclosed step-zero only: two endpoint probes of a single known control
source_id (ESA sync returned HTTP 200 HTML outage page; Gaia@AIP async TAP
returned that one gaia_source row). No 1043-cone DR4 spec row, count, class,
or redshift has been seen by this search before this freeze.
Roman parent inventory seen (counts/positions extent only, from the sibling
deepvar cache): work/muse_1043deepvar/parent.csv 60,266 rows, RA
293.699-294.955, Dec +45.997 to +46.785; exposures.csv 191 rows,
2026-09-20 to 2026-12-06, median MJD 61340.22.

## Novelty / dedup gate (done first, 2026-12-14, on kurn; 00_audit.py repeats it in-chain)
- code/muse_gaiadr41043spec, work/muse_gaiadr41043spec,
  skydex/muse_gaiadr41043spec were absent on kurn before this agent.
- Wave-34 spec siblings are other fields (muse_gaiadr4m13spec folders empty
  at check time; 1061/1007/ecliptic spec folders absent at check time).
- No muse_*1043* RULES.md on kurn mentions qso_candidates or
  galaxy_candidates (targeted grep, this search). Sibling 1043 searches
  (deepvar, brightflux, colvar213, nss, pmroman, ebls, flare, persistence,
  cosmic, hotpixels, skyflat, crosstalk, readnoise, psfspatial, bf, nonlin)
  use other observables; muse_gaiadr41043xp is AP-XP stellar classification
  (ap_xp/ap_class), not the galaxy/quasar candidate redshift tables.
- Skydex index (match.py --program 1043, kurn, index commit shown in audit):
  8 program-1043 entries (trapezium, coverage audit, exomoon, PFAC diff
  transients, dual-nucleus AGN, blazar 1043_42467, T-dwarf candidates,
  transients hendrik); none is a Gaia DR4 galaxy/quasar spec cross-match.
  Per-candidate Skydex 5 arcsec screen is part of the novelty criterion.
If the audit finds a program-1043 galaxy/quasar-candidate DR4 search already
done, STOP and report duplicate. None found at freeze.

## Machine / access (frozen)
kurn only, NO Mac compute (scripts authored in the synced tree, scp'd to
kurn, every execution on kurn; only figure viewing/reading on the Mac).
1 computing worker. Gates: wait while 1-min load >= 40 before each compute
step, never start at >= 48 (gate.py, checked per script launch).
nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR threads=1 in os.environ
before numpy in every script; no process above about 20 GB.
External TAP sequential only (1 request in flight, >=0.6 s spacing),
generic UA sky-gaiadr41043spec/1.0, read-only. No git/PRs/submissions.
Own folders only: code/muse_gaiadr41043spec, work/muse_gaiadr41043spec,
skydex/muse_gaiadr41043spec.

## Endpoint rule (frozen mechanics; ESA outage path)
Endpoint order per query: ESA TAP sync
(https://gea.esac.esa.int/tap-server/tap/sync), falling back to the Gaia@AIP
partner async TAP (https://gaia.aip.de/tap/async) — the pattern of
muse_gaiadr4eclipticxp taplib (A2) adopted by muse_gaiadr41061xp (A4),
both verified on kurn. One endpoint per run once a query succeeds on it;
every switch is logged. HTML/non-CSV bodies are failures, never parsed.
Must-return controls C1-C4 (below) must PASS on the endpoint actually used
before any 1043 tile query is trusted. If neither endpoint passes controls
in a run: the search is NOT CHECKED for every spec table in that run
(explicitly not a null); 06_figs_entry.py then writes a NOT CHECKED draft,
HANDOFF records it, and work/muse_gaiadr41043spec/wait_esa_chain.sh
(single probe every 10 min, up to 24 probes, then the gated chain) is the
rerun path. Tile caches are per-query and resumable: a cached success is
never re-queried; failures are retried on rerun.

## Tables and controls (frozen; copied from muse_gaia4spec)
Inventory first via TAP_SCHEMA for schema gaiadr4. MATCH-READY tables:
gaiadr4.gaia_source, gaiadr4.galaxy_candidates, gaiadr4.qso_candidates,
gaiadr4.gum_galaxy, gaiadr4.gum_qso, gaiadr4.grav_lens_redshift,
gaiadr4.ap_class, gaiadr4.vari_agn. A table is MATCH-READY only if
TAP_SCHEMA lists it (or its columns query succeeds), its control/footprint
query completes, and rows return. Otherwise NOT CHECKED for that table.
Must-return controls, run FIRST on the chosen endpoint:
 C1 gaia_source cone 0.1 deg on 3C 273 field (187.277,+2.052) returns >=1 row;
 C2 qso_candidates joined to gaia_source, cone 0.1 deg on 3C 273 returns >=1;
 C3 galaxy_candidates joined cone 1.0 deg on M31 (10.684,+41.269) returns >=1;
 C4 2-arcsec round-trip on first C1 row returns that source_id.
gaiadr4.astrophysical_parameters was absent in the parent search inventory;
if absent again it is NOT CHECKED (no AP-XP claim either way; AP-XP is the
sibling XP agent's scope).

## Footprint: the 1043 cone (frozen)
Box RA 293.60-295.05, Dec +45.80 to +46.82 (the sibling XP agent's box:
deepvar parent extent 293.70-294.96 / +46.00 to +46.78 expanded; disclosed
parent products, not a DR4 result). Retrieval by tiled cones joined to
gaia_source: centres RA 293.65 step 0.35 while <=295.00, Dec 45.95 step 0.35
while <=46.80, radius 0.32 deg (spacing diagonal ~0.247 deg < radius, so
coverage is complete with overlap), clipped to the box, deduped by
source_id. gum_galaxy/gum_qso by direct box query (supporting tables).
grav_lens_redshift, ap_class, vari_agn fetched afterwards by source_id
IN-lists for matched candidates only (supporting; chunks of 5000, sequential).

## DR4 class assignment and redshifts (frozen, verbatim from muse_gaia4spec)
QSO if in qso_candidates with classprob_dsc_combmod_quasar >= galaxy prob
(or gum_qso only); GALAXY if in galaxy_candidates with galaxy prob >= quasar
prob (or gum_galaxy only); BOTH/AMBIG if in both tables with probs tied
within 0.1 (redshift then qso first if redshift_qsoc_prob finite, else ugc,
ambiguity stated); STELLAR (supporting check only) if ap_class star prob
>0.9 and galaxy+quasar probs <0.1 and no spec-table entry.
Redshifts are catalogue values only: redshift_ugc (galaxies),
redshift_qsoc (quasars), with lower/upper where present. No new redshift
is measured by this search.

## Roman counterpart sample and matching (frozen)
Roman sample: work/muse_1043deepvar/parent.csv (60,266 rows; requires
n_f062>=8, n_f158>=8, n_dates>=8 in its own build), read-only. Columns:
sid, ra, dec, n, n_dates, nn_med, mag_f062, mag_f158. No sharpness/extended
column exists in this parent (stated limitation; nn_med is the isolation
proxy carried into tables). Roman epoch 2026.82 (median deepvar MJD
61340.22, inherited from the sibling XP freeze).
Propagation: where a gaia_source row has |pmra| or |pmdec| > 10 mas/yr,
propagate linearly from ref_epoch (column fetched; 2017.5 if absent) to
2026.82 before separations; flag recorded. gum rows carry direct pmra/pmdec
where present and are treated the same way. Primary match radius 1.0 arcsec,
secondary ring 1.0-2.0 arcsec reported separately. Nearest DR4 entry wins.
Controls: the same matching with Roman positions shifted +60 arcsec in Dec
and +60 arcsec in RA/cos(dec); real vs shifted counts reported per class
at 1.0 and 2.0 arcsec. A planted offline test (04_planted.py: synthetic
Roman positions planted exactly on DR4 rows, and offset +30 arcsec) must
recover the on-position plants and reject the offset ones before any
novelty candidate is trusted (mechanics only; no threshold change).

## Novelty criterion (frozen; muse_gaia4spec List-C adapted to the 1043 parent)
A DR4 entry is claimable as a potential new DR4-classified Roman cross-id
ONLY if ALL hold:
 (1) it is a qso_candidates entry (not gum-only) with
     classprob_dsc_combmod_quasar >= 0.5, finite redshift_qsoc, and
     redshift_qsoc_prob >= 0.5 (finite required; column is match-ready);
 (2) Roman parent counterpart within 1.0 arcsec with mag_f158 in 19-25
     (recorded; parent sample adaptation disclosed here — the parent is a
     point-source multi-date catalogue, so no extended-source cut is
     applied and none is claimed);
 (3) no Skydex index match within 5 arcsec (match.py, current index);
 (4) not within 2 arcsec of any prior-overlap row in the read-only dedupe
     lists that exist: work/muse_1043deepvar/unknown_objects.csv,
     work/muse_1043deepvar/verdicts.csv positions, and
     work/muse_gaiadr4xp / muse_gaiadr41043xp classified tables if present
     (missing lists recorded NOT CHECKED in the dedupe inventory, never
     silently passed; a missing list does not block candidates already
     passing (1)-(3), but the NOT CHECKED statement travels with them).
GALAXY and BOTH/AMBIG matches, and QSO matches failing any criterion, are
catalogue cross-identifications reported as counts/tables only, with no
novelty claim. STELLAR ap_class rows are a supporting check only.

## Pixel vet (frozen adaptation of muse_gaiadr41043xp 08_pixel criteria)
Pixel-check only the 5 brightest novelty candidates (smallest mag_f158;
truncation stated if more pass). For each: take its highest-S/N F158
detection (x_psf, y_psf, det, exp) from the read-only deepvar
clusters.parquet sid row, fetch that one L2 cal image from the public
bucket, measure, delete the image. PASS requires BOTH: centroid offset
<=0.30 arcsec (0.3 arcsec circle, positive flux) AND aperture growth
(r=0.4/r=0.2 arcsec) within 0.60-1.30x the same-exposure growth of a nearby
brighter clustered star (200-2000 px away). Neighbour wedge asymmetry and
bright-neighbour counts are recorded, not fatal (a quasar/galaxy
counterpart may legitimately sit near neighbours; the claim rests on the
multi-date parent catalogue position, so the single-date latent test is
inapplicable as frozen — stated, not silently skipped). No covering
detection or failed fetch = PIXEL_NOT_CHECKED, never a pass.
If zero novelty candidates pass (1)-(4), pixel vet is not triggered and
the entry is a limits/catalogue draft (coordinator decides publication).

## Draft, staging, credit (frozen)
Entry id roman-gaia-dr4-spec-search-1043 in skydex/muse_gaiadr41043spec/.
claim: states counts searched, real vs shifted, tables/endpoints used,
novelty rows with pixel verdicts, and every NOT CHECKED item; no new
redshift or class measurement claimed beyond catalogue facts + Roman
counterpart positions/magnitudes. reproduce: lists every staged file.
Images: figure required (viewer figure), pixel montage as cutout only if
pixel vet ran. Staging limits enforced by 30_stage.py (fails): <=95 files,
<4 MB total, <=500 KB per file, <=150 KB per image, short_description
<=120 chars; leftover-path test written as `if grep ...; then exit 1; fi`
pattern inside the stage check, proven by a planted bad file in a scratch
dry run. Offline validator (scripts/check_finding.py --offline in a scratch
checkout on kurn) must exit 0. House credit EXACT:
discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
HANDOFF.md in work/muse_gaiadr41043spec/ kept current. No git/PRs.

## Amendment A1 (dated 2026-12-14, mechanics only; no cut/radius/verdict change)
Seen before this amendment: first run 01_inventory on kurn via AIP async
(ESA sync returned the HTML outage page). Controls: C1 PASS (5 rows),
C2 PASS (2 rows), C3 PASS (10 rows); C4 FAIL with n=0 because the C1
source_id was parsed as float64 (printed 3.7003853937777976e+18) and the
round-trip query therefore used a corrupted id; the cached C1 CSV itself
carries the exact integer 3700385393777797760. No 1043 tile query had run
(02 aborted on the FAIL verdict, by design) and no 1043 DR4 row had been
seen. Fix: taplib.tapdf parses source_id as string by default, and the C4
query/comparison use the exact string id. Endpoint verdict, controls, and
all frozen criteria unchanged; inventory rerun follows.

## Amendment A2 (dated 2026-12-14, mechanics only; no criterion change)
Seen before this amendment: first full match run on kurn. Novelty prefilter
(criteria 1-2) gave 5 candidates; the Skydex screen (criterion 3) ran with
rc=0 and stdout "0 match(es) in 0 Skydex finding(s)", but this search's
parser treated the missing --out file as a parse failure and set
novelty_pass=0 for all five. Reading code/skydex/match.py shows the --out
file is written only when len(matches)>0 (`if len(o): ... o.to_csv(...)`),
so an absent file with rc=0 is a definitive no-match. Fix: absent file +
rc=0 => no Skydex match within 5 arcsec (stdout saved to
work/muse_gaiadr41043spec/novelty_skydex_stdout.txt as evidence); a present
file is parsed as before. Criteria (1)-(4), radii, and the pixel cap are
unchanged. Steps 03-06 rerun (tile/support caches reused); the five
prefilter candidates are then subject to criteria (3)-(4) and pixel vet
exactly as frozen.
