# muse_gaiadr41043xp RULES - frozen 2026-12-14 (kurn clock), BEFORE any Gaia matching or XP classification count for program 1043

Search: Gaia DR4 XP spectra/parameters (AP-XP/GSP-Phot in gaiadr4.ap_xp and
ap_class) for bright Roman point sources in program 1043 pointings:
XP stellar-class outliers (WD-like / subdwarf-like / giant-like) with Roman
characterisation. Remainder of muse_gaia4xp (deep fields 1049/1062/1084) and
the parallel bulge remainder muse_bulgegaia4xp (1054, tile master). Method
copied from muse_bulgegaia4xp (RULES frozen 2026-12-13 16:05 UTC + A1-A2,
classify_lib, taplib, match, pixel criteria), with the 1043 adaptations
stated below, all dated here before unblinding.

## Novelty gate (done first, 2026-12-14, in 00_audit.py on kurn)
- code/muse_gaiadr41043xp, work/muse_gaiadr41043xp, skydex/muse_gaiadr41043xp
  absent before this agent (verified in audit log).
- muse_gaia4xp: XP classification of 1049/1062/1084 ONLY.
- muse_bulgegaia4xp: XP classification of 1054 ONLY.
- muse_gaiadr4lmcxp: XP x LMC only. muse_gaiadr4m13: PM/var x M13, no AP-XP.
- Program-1043 siblings on disk (deepvar, brightflux, colvar213, nss,
  pmroman, ebls, flare, persistence, cosmic, hotpixels, skyflat,
  crosstalk, readnoise, psfspatial, alert4): none is an AP-XP
  classification (audit greps for ap_xp/GSP-Phot in their RULES/code);
  they enter at dedupe stage as prior-overlap lists.
- Skydex index: match.py --program 1043 and XP-topic grep (audit log).
Verdict recorded in the audit log. If the audit finds a program-1043 AP-XP
classification already done, STOP and report duplicate. No classification
count was taken before this gate or before this freeze. (disclosed
step-zero aggregates only: parent-sample row counts and magnitude
distributions, exposure date/filter census, and the sibling brightflux
Gaia box G<18 row count. No Gaia match, no AP-XP row, no class seen.)

## Machine / access (frozen)
kurn only, NO Mac compute (scripts authored in the synced tree and scp'd;
every execution runs on kurn). 1 computing worker. Gates: wait while
1-min load >=40 before compute steps, never start at >=48.
nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR=1 in os.environ before
numpy in every script; no process above about 20 GB. External TAP
sequential only (1 request at a time, >=0.6 s spacing, exponential-ish
backoff on failure: tries with sleeps 2/8/20 s), generic UA
sky-gaiadr41043xp/1.0, results cached under work/muse_gaiadr41043xp/.
No git/PRs/submissions/external reports. Own folders only:
code/muse_gaiadr41043xp, work/muse_gaiadr41043xp,
skydex/muse_gaiadr41043xp.

## Roman sample (frozen; from cached read-only deepvar parent)
Source: work/muse_1043deepvar/parent.csv (built by muse_1043deepvar 01_build
from F062/F158 compact L4 catalogues; parent already requires
n_f062>=8, n_f158>=8, n_dates>=8, med fluxes >0), read-only here.
Columns used: sid, ra, dec, n, n_dates, nn_med, mag_f062, mag_f158.
Cuts: mag_f158 finite AND 15.0 <= mag_f158 <= 19.0 AND mag_f062 finite
AND nn_med >= 2.0. Rationale: direct analogue of bulgegaia4xp
(15<=ref_F213<=19, nn_d>=2) adapted to the 1043 parent columns:
mag_f158 is the reference (redder, less extinction-sensitive) magnitude;
<15 excluded as saturation-risk (brightflux saturation onset);
nn_med>=2.0 is the point-like/isolation proxy (per-detection
nn_distance median). No sharpness/extended cut beyond the parent's own
(declared: parent inherits deepvar cuts, stated limitation).
Roman colour c062_158 = mag_f062 - mag_f158 where finite.
Roman epoch: median mjd_mid of the deepvar exposure list (inventory:
2026-10-27) -> ROMAN_YR = 2026.82, used for PM propagation (stated).

## Gaia DR4 retrieval (frozen; canary first, sequential, cached)
Own TAP queries (no bulk reuse: the sibling brightflux box is G<18 only
and lacks parallax; XP work needs the full column set to G~21).
gaiadr4.gaia_source by tiled cones: centres RA 293.65..295.00 step 0.35,
Dec 45.95..46.80 step 0.35, radius 0.32 deg (overlap guarantees coverage;
spacing diagonal 0.247 deg < radius). Columns: source_id, ra, dec, pmra,
pmdec, parallax, parallax_error, ref_epoch, phot_g_mean_mag,
phot_bp_mean_mag, phot_rp_mean_mag, ruwe. Cache per tile CSV under
work/muse_gaiadr41043xp/gaia_tiles/; a tile is fetched only if its cache
is absent (FAILED markers retried on rerun, successes never re-queried).
Union deduplicated by source_id, clipped to RA 293.60-295.05,
Dec 45.80-46.82 (brightflux box, expanded by 0.05 deg around the parent
extent RA 293.70-294.96, Dec 46.00-46.78). bp_rp = phot_bp - phot_rp.
Own TAP canary (01_canary.py, sequential, before matching) must PASS:
(a) gaia4xp bright control source_id 3836258810193119360 returns its
gaia_source row + 1 ap_xp row + 1 ap_class row; (b) 1043-centre cone
(294.37, 46.32, r=0.1 deg) gaia_source TOP 20 returns 20 rows.
If canary fails, stop and record; no empty result trusted.
AP-XP join: for unique matched source_ids (real + both shifted controls),
fetch gaiadr4.ap_xp (teff/logg/mh/feh_gspphot + errors, absmag, radius,
distance) and gaiadr4.ap_class (classprob_dsc_combmod_star/galaxy/quasar)
by source_id IN-lists, POST, chunk 5000 sequential (bulgegaia4xp A1),
split-on-failure to halves down to 200 (retrieval only). Cached per chunk.
XP-classifiable iff ap_xp row exists with finite teff+logg.
No per-source XP coefficient/spectrum table exists in gaiadr4 TAP
(gaia4xp inventory); full XP spectra NOT CHECKED, stated.
No metallicity/distance claimed from mh/feh/distance_gspphot.

## Matching (frozen; epoch propagation mandatory)
Propagate each Gaia source from ref_epoch (2017.5) to ROMAN_YR 2026.82
(linear PM, cos(dec) RA term; bulgegaia4xp 03_match method verbatim).
Nearest neighbour; match iff propagated sep < 2.0 arcsec (and 3-D
pre-filter sep0 < 5 arcsec as in the copied code).
Controls: same matching with Roman positions shifted +60 arcsec RA and
-60 arcsec Dec. Report real vs shifted match counts and class counts.

## Classification (frozen; EXACTLY gaia4xp/bulgegaia4xp clauses, first match wins in code order)
Parallax tier P3 iff parallax/parallax_error>=3 (MG then usable);
MG = G + 5*log10(parallax_mas/1000) + 5, only if P3.
T=teff_gspphot, g=logg_gspphot, bp=bp_rp.
1. WD-like: g>=7.0; OR (P3 AND MG>=7.0 AND bp<1.5 AND g>=6.0)
2. Giant-like: g<=3.5; OR (P3 AND MG<=-0.5 AND bp>=0.7)
3. Subdwarf-like: P3 AND 5.5<=MG<7.0 AND bp>=0.7;
   OR (not P3 AND 5.0<=g<6.5 AND T<=7500 AND bp>=0.7)
4. Dwarf-like: P3 AND 2.5<=MG<5.5; OR (not P3 AND 3.5<g<=5.0)
5. Unclassified: everything else, incl. no ap_xp row / non-finite T,g.
Claimed subset additionally requires DSC combmod galaxy<=0.5 AND
quasar<=0.5 when ap_class present; star probability recorded, no cut.
Supplementary diagnostics (gaia4xp A3): hr_wd_candidate = P3 AND MG>=7.0
AND bp_rp<1.5; hr_subdwarf_candidate = P3 AND 5.5<=MG<7.0 AND bp>=0.7.
They do NOT replace frozen xp_class. Frozen WD-like may be zero because
GSP-Phot logg in gaia4xp maxed at 5.43 (method failure mode stated).
No distance/membership claim beyond P3 stated.

## Roman colour consistency (frozen adaptation for 1043)
Bulge c062_213 thresholds do not transfer. Pre-stated for c062_158
(F062-F158; normal stars span roughly 0 to +3, hot stars near 0, cool
stars positive): DISCREPANT_ROMAN iff (c062_158 < -0.5 AND bp_rp > 2.0)
OR (c062_158 > 4.0 AND bp_rp < 0.5); otherwise consistent (missing
colour = neutral, flagged count). Discrepant objects retained in
tables, never claimed.
Claimed-unusual (pre-pixel/pre-dedupe) = xp_class in
{WD-like, subdwarf-like, giant-like} AND Roman-consistent AND NOT
(ap_class galaxy>0.5 or quasar>0.5 when present) AND XP-classifiable.

## HR-diagram tiers / pixel subset (frozen)
Pixel set (capped 30, ranked): (i) strong supplementary HR WD
diagnostics: P3 AND MG>=10 AND bp_rp<=1.0, non-overlapping (dedupe
below), xp_ok AND gaia_ruwe<=1.4 (bulgegaia4xp A2 quality gate), ranked
by parallax_snr desc; then (ii) top non-overlapping subdwarf-like
claimed (also ruwe<=1.4) by parallax_snr desc until cap 30.
Pixel measurement (bulgegaia4xp criteria adapted to 1043 F158):
in an F158 Level-2 exposure covering the source (detection taken from
the read-only deepvar clusters.parquet sid row; L2 cal fetched from the
public bucket and deleted after): source present, centroid offset
<=0.30 arcsec, aperture growth (r=0.4/r=0.2) within 0.60-1.30x the
same-exposure stellar growth of a nearby brighter clustered star
(200-2000 px away), no brighter neighbour within 1.2 arcsec with
spike-wedge asymmetry (wedge toward neighbour >3x opposite).
FAIL removes from pixel-verified subset (flagged). Pixel stamps are
verification only; claim rests on the multi-exposure parent catalogue
position, so the latent/persistence single-date test is inapplicable
as frozen (stated; no pixel-only claim). If no L2 exposure/detection
covers a candidate, PIXEL_NOT_CHECKED, not pass.

## Dedupe (frozen, read-only, <2 arcsec on ra/dec where columns exist,
## else by source_id where present)
Against: work/muse_1043deepvar/verdicts.csv + unknown_objects.csv,
work/muse_1043brightflux/outlier_table.csv (+bright_measurements if
present), work/muse_1043nss master/finalist tables if present,
work/muse_1043pmroman/passers.csv, work/muse_1043colvar213 final tables
if present, work/muse_gaia4xp/classified_unique_dedupe.parquet,
work/muse_bulgegaia4xp/classified_unique_dedupe.parquet (both
geographically disjoint by construction - listed, expected 0),
work/muse_wdseq/results/passers_*.parquet,
work/muse_metalpoorstars/final_claims.csv, work/muse_bluecompact
candidates, work/bulge2/known_variables.csv.
Any <2 arcsec (or same source_id) overlap: overlap_any_prior, never
re-claimed. Missing files / no ra-dec columns recorded NOT_CHECKED in
the dedupe inventory, not silently passed.

## Known-object checks (frozen; after pixel tier)
Skydex: code/skydex/match.py --csv 2 arcsec on claimed-nonoverlap,
strongHR-nonoverlap and pixel-pass sets (queries cached).
SIMBAD (Harvard TAP primary, CDS fallback) and NED TAP cones, 10 arcsec,
for the union of pixel-pass and strongHR-nonoverlap, ranked by
parallax_snr desc, capped 60. Each service canary-gated first (300 arcsec
cone at 1043 centre must return >=1 row); canary/endpoint failure =
NOT CHECKED with reason, never a pass. Query date recorded. Sequential,
>=0.5 s spacing, generic UA, no personal details in any request.

## Planted test (frozen)
Synthetic rows with known (T, g, MG via parallax, bp_rp, Roman colour,
ap_class probabilities) fed through the copied classify_lib.classify
with synthetic AP-XP/ap_class dicts substituted in-memory (real caches
untouched): cases WD-like (g=7.2), giant-like (g=3.0), subdwarf-like
(P3, MG=6.0, bp=1.0), dwarf-like (P3, MG=4.0), unclassified (no ap_xp),
claimed-unusual blocked by galaxy prob 0.9, claimed-unusual blocked by
discrepant Roman colour. Plus a match() planted test: a synthetic Gaia
source with PM such that its propagated position lands <2 arcsec from a
synthetic Roman position at ROMAN_YR but >2 arcsec at ref_epoch must be
recovered as a real match. Report pass/fail per case; a planted failure
is reported as pipeline lacking power, not silently fixed post-hoc
(mechanics fixes allowed and dated).

## Draft rule (frozen)
Draft skydex/muse_gaiadr41043xp/ : novel-class candidates first if a
pixel-verified, non-overlap claimed subset survives; else scoped limits
entry (house rule: no "null result" in title). Entry has claim:,
claim_type, viewer figure with images.figure, reproduce: naming every
staged file. Staging: if-grep leftover-path test proven with planted
bad file in a scratch dry run; <=95 files, <4MB total, <=500KB/file,
<=150KB/image enforced in stage script; offline validator exit 0 recorded.
Credit EXACT: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Every figure viewed. HANDOFF.md kept current. Agents never git/PR.
Amendments: dated entries appended below; none at freeze time.

## Amendment A0 (2026-12-14, dedup audit result, before any matching)
00_audit.py on kurn found additional XP folders: muse_gaiadr41007xp (1007),
muse_gaiadr4eclipticxp, muse_gaiadr4m13xp, muse_kepxp4, muse_gaiadr4lmcxp,
muse_bulgegaia4xp, muse_gaia4xp. None covers program 1043 (1043 mentions=0
in gaia4xp and bulgegaia4xp HANDOFFs; no 1043 sibling file mentions
ap_xp/gspphot/xp_class). Skydex --program 1043 lists transient/AGN/T-dwarf
entries, no XP classification. Novelty verdict stands: proceed.

## Amendment A1 (2026-12-14, mechanics only, before any matching)
First canary attempt: ESA TAP returned HTTP 200 with an HTML
"temporarily unavailable" page; the copied taplib parsed it as CSV and
failed. taplib now treats HTML responses as failures and retries with
longer backoff (5/15/30/60/60 s, 6 tries). No cut/class/sample change;
canary must still PASS before any tile query is trusted.

## Amendment A2 (2026-12-14, mechanics only, after first chain, disclosed)
First chain completed (canary PASS after ESA recovery 20:20Z; sample 8757,
matched unique 8730, classes dwarf 4406 / unclassified 2953 / subdwarf 1102 /
giant 269 / WD 0; strong-HR 0). Dedupe diagnostic then seen: the first
07_dedupe run globbed extra 1043nss/1043colvar213 CSVs beyond the frozen
source list, including bulk intermediate tables (colvar213 amended_stats
82863 rows, gatepass_A1A5 21113 rows) covering most of the field; they
marked 8692 unique sources overlap_any_prior and collapsed claimed
non-overlap to 8. Correction: dedupe uses exactly the frozen list above
(plus wdseq passers glob, also frozen), and files without ra/dec but with
a Gaia source_id column (brightflux tables) are checked by source_id as
frozen. Steps 07-11 rerun; no class, pixel-rank, cap or threshold changed.
NED cone timeout raised to 120 s x3 tries (retrieval mechanics; canary
must still pass or NED is NOT CHECKED).
