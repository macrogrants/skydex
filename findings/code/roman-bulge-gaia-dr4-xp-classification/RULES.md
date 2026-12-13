# muse_bulgegaia4xp RULES — frozen 2026-12-13 16:05 UTC, BEFORE any Gaia matching/classification count for 1054

Search: Gaia DR4 XP spectra/parameters (AP-XP/GSP-Phot in gaiadr4.ap_xp) and
BP/RP photometry for bright Roman point sources in program 1054 (bulge):
XP stellar-class outliers (WD-like / subdwarf-like / giant-like) with Roman
characterisation. Remainder of muse_gaia4xp (deep fields 1049/1062/1084,
PR1211) and parallel muse_gaiadr4lmcxp (LMC 1018/1006). Method read-only
from work/muse_gaia4xp/RULES.md (frozen 2026-12-13 05:38 UTC + A1-A4);
class definitions, parallax tiers and claimed-subset logic copied from it
unless an adaptation is stated and dated here, before unblinding.

## Novelty gate (done first, 2026-12-13, on disk)
- muse_gaia4xp: XP classification of 1049/1062/1084 ONLY (RULES/HANDOFF/
  draft read). No 1054 rows anywhere in its tables (grep 1054 = 0).
- muse_gaiadr4lmcxp: XP outliers x LMC cone only (HANDOFF read). No bulge.
- muse_gaiadr4m13: DR4 PM membership/variables x M13 1055; no AP-XP
  classification (grep ap_xp/gspphot in RULES = 0 substantive hits).
- muse_gaiadr4exobulge: DR4 exoplanet-candidate hosts x 1054 (3 in box,
  1 in footprint, G/bp_rp only in disposition); no AP-XP classification.
- muse_gaiadr4bulgepm: DR4 PM/RUWE screen x 1054 cone; no AP-XP join.
- muse_gaiadr4bulgenew: DR4-only vs DR3 x 1054; no AP-XP classification.
- muse_gaiadr4bulgenss: DR4 NSS orbital tables x 1054; no AP-XP join.
- Skydex index (work/skydex_index, commit in VERSION.txt): checked with
  code/skydex/match.py at candidate stage (below); catalogue-level pre-check
  2026-12-13: no XP-classification bulge entry found in skydex/muse_gaia4xp
  (deep-fields limits entry only).
Verdict: bulge 1054 AP-XP classification NOT substantively covered. Proceed.
No classification count was taken before this gate or before this freeze.
(Sample-size aggregates from the cached Roman tile master were inspected to
size workflow, disclosed in 00 output; no Gaia join/classification seen.)

## Machine / access (frozen)
1 computing worker; launch only while 1-min load <35 and nothing at >=40;
nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR=1 set in os.environ before
numpy in every script; <=~20 GB/process. ESP TAP sequential only (1 request
at a time, >=0.5 s spacing), generic UA sky-bulgegaia4xp/1.0, results cached
under work/muse_bulgegaia4xp/. No git/PRs/submissions/external reports.

## Roman sample (frozen; from cached read-only tile master)
Source: work/muse_gaiadr4bulgepm/tables/roman_tiles_sample.parquet
(built by muse_gaiadr4bulgepm 03 from work/bulge2/tiles/*.npz masters;
read-only here), columns ra, dec, tile, ref_F213, ref_F184, ref_F062,
ref_F146, ref_F087, nn_d (Roman nearest-neighbour arcsec), crowd05.
Cuts: ref_F213 finite AND 15.0 <= ref_F213 <= 19.0 AND nn_d >= 2.0.
Rationale: direct analogue of gaia4xp bright point sample
(15<=m<=22, nn>=2.0, S/N>=20, ext<0.2) adapted to tile-master columns:
ref_F213 is the least-extincted reference magnitude; <15 excluded as
saturation-risk (bulgenew rule: ref_F213<15 saturation-risk); tile master
has no ext/SNR/sharpness columns (stated limitation, NOT CHECKED for
sharpness/extinction per source). nn_d>=2.0 is the point-like/isolation
proxy. Crowding is intrinsically severe in 1054: sample counts reported
by nn_d strata [2,3),[3,5),>=5 and ref_F213 bins; no source with
nn_d<2.0 is in the sample and none is claimed. Roman colours recorded
where finite: c062_213=ref_F062-ref_F213, c184_213=ref_F184-ref_F213.
Tile-master epoch taken as 2026.76 (bulgepm/bulgenss convention, stated).

## Gaia DR4 retrieval (frozen; canary first, sequential, cached)
gaia_source rows are REUSED read-only from the cached muse_gaiadr4bulgenew
DR4 cone-tile survey (work/muse_gaiadr4bulgenew/gaia_dr4/dr4_*.csv, tile
list tiles_dr4_final.csv status=ok): columns source_id, ra, dec, pmra,
pmdec, parallax, parallax_error, ref_epoch, phot_g/bp/rp_mean_mag, ruwe.
bp_rp = phot_bp_mean_mag - phot_rp_mean_mag computed here (tile survey did
not store bp_rp). Union deduplicated by source_id, clipped to
ra 264.2-269.6, dec -31.5..-26.7. Reuse is read-only; no re-query of
gaia_source bulk (ESP quota discipline, as gaia4xp A1 cone-tile retrieval).
Own TAP canary (01_canary.py, sequential, before matching) must PASS:
(a) gaia4xp bright control source_id 3836258810193119360 returns its
gaia_source row + 1 ap_xp row + 1 ap_class row; (b) bulge cone
(266.9,-29.3,r=0.1deg) gaia_source TOP 20 returns 20 rows. If canary fails,
stop and record; no empty result trusted.
AP-XP join: for unique matched source_ids (real + both shifted controls),
fetch gaiadr4.ap_xp (teff/logg/mh/feh_gspphot + errors, absmag_g_gspphot,
radius_gspphot, distance_gspphot) and gaiadr4.ap_class
(classprob_dsc_combmod_star/galaxy/quasar) by source_id IN-lists,
chunk 2000 sequential, split-on-failure to 500 then 200 (retrieval only,
pre-stated here at freeze; any split recorded in log). Cached per chunk.
XP-classifiable iff ap_xp row exists with finite teff_gspphot+logg_gspphot.
No per-source XP coefficient/spectrum table exists in gaiadr4 TAP
(gaia4xp inventory, re-verified by canary schema probe only if cheap);
full XP spectra NOT CHECKED, stated. No metallicity/distance claimed from
mh/feh/distance_gspphot (recorded only).

## Matching (frozen; epoch propagation mandatory)
Propagate each Gaia source from its ref_epoch (2017.5) to Roman epoch
2026.76 (linear PM, cos(dec) RA term; gaia4xp 05_match.py method).
Nearest neighbour; match iff propagated sep < 2.0 arcsec.
Controls: same matching with Roman positions shifted +60 arcsec RA and
-60 arcsec Dec (two shifted cones per gaia4xp). Report real vs shifted
match counts and class counts. Crowding stated: bulge source density is
orders above deep fields, so 2-arcsec matches include chance blends;
nn_d>=2.0 sample cut + pixel subset are the mitigations, and candidates
are never claimed on catalogue match alone.

## Classification (frozen; EXACTLY gaia4xp clauses, first match wins)
Parallax tier P3 iff parallax/parallax_error>=3 (MG then usable);
MG = G + 5*log10(parallax_mas/1000) + 5, only if P3.
T=teff_gspphot, g=logg_gspphot, bp=bp_rp.
1. WD-like: g>=7.0; OR (P3 AND MG>=7.0 AND bp<1.5 AND g>=6.0)
2. Giant-like: g<=3.5; OR (P3 AND MG<=-0.5 AND bp>=0.7)
3. Subdwarf-like: P3 AND 5.5<=MG<7.0 AND bp>=0.7;
   OR (not P3 AND 5.0<=g<6.5 AND T<=7500 AND bp>=0.7)
4. Dwarf-like: P3 AND 2.5<=MG<5.5; OR (not P3 AND 3.5<g<=5.0)
5. Unclassified: everything else, incl. no ap_xp row / non-finite T,g.
P(class) cuts (stated): claimed subset additionally requires DSC
combmod galaxy<=0.5 AND quasar<=0.5 when ap_class present (gaia4xp rule);
classprob_dsc_combmod_star recorded per object, no star-probability cut.
Supplementary diagnostics pre-stated now (gaia4xp A3, moved before
unblinding): hr_wd_candidate = P3 AND MG>=7.0 AND bp_rp<1.5;
hr_subdwarf_candidate = P3 AND 5.5<=MG<7.0 AND bp>=0.7. Diagnostics do NOT
replace frozen xp_class; frozen WD-like may be zero because GSP-Phot
logg max in gaia4xp sample was 5.43 (method failure mode stated).
No distance/membership claim beyond parallax tier P3 stated.

## Roman colour consistency (frozen adaptation for bulge extinction)
gaia4xp deep-field blue/red thresholds do not transfer to the extincted
bulge. Pre-stated: colour c062_213 where finite. DISCREPANT_ROMAN iff
(c062_213<0.5 AND bp_rp>2.0) OR (c062_213>4.0 AND bp_rp<0.5);
otherwise consistent (incl. missing colour = neutral, flagged count).
Discrepant objects retained in tables, never claimed.
Claimed-unusual (pre-pixel/pre-dedupe) = xp_class in
{WD-like, subdwarf-like, giant-like} AND Roman-consistent AND NOT
(ap_class galaxy>0.5 or quasar>0.5 when present) AND XP-classifiable.

## HR-diagram tiers / pixel subset (frozen)
Pixel set (needed only, capped 30, ranked): (i) strong supplementary HR WD
diagnostics: P3 AND MG>=10 AND bp_rp<=1.0, non-overlapping (dedupe below),
ranked by plxsn desc; then (ii) top non-overlapping subdwarf-like by
plxsn desc until cap 30. Giant-like census not pixel-claimed (gaia4xp).
Pixel criteria (gaia4xp, adapted to bulge L2 single-epoch verification):
in an F213 Level-2 exposure covering the source (from
data/index/exposures_1054.csv + _wcs.asdf geometry, _cal.asdf fetched per
exposure and deleted after): source present at catalogue position,
centroid offset <=0.30 arcsec, aperture growth (r=0.4/r=0.2) within
0.60-1.30x the same-exposure stellar growth of a nearby brighter star,
no brighter neighbour within 1.2 arcsec with spike-wedge asymmetry
(wedge toward neighbour >3x opposite). FAIL removes from pixel-verified
subset (flagged). Pixel stamps are verification only; claim rests on the
multi-exposure tile-master catalogue position, so latent/persistence
single-date test is inapplicable as frozen (stated; no pixel-only claim).
If no L2 exposure covers a candidate, verdict = PIXEL_NOT_CHECKED, not pass.

## Dedupe (frozen, read-only, <2 arcsec on ra/dec where columns exist,
## else by source_id where present)
Against: muse_wdseq passers (deep fields, geographically disjoint from
1054 — run anyway), muse_metalpoorstars final claims, muse_bluecompact
candidates (disjoint), muse_gaia4xp classified_unique_dedupe.parquet
(disjoint), muse_gaiadr4lmcxp results (disjoint), muse_gaiadr4m13 draft
tables if ra/dec present (disjoint), muse_gaiadr4bulgepm
tables/candidates_tier1_simbad.csv + tier1_for_skydex.csv,
muse_gaiadr4exobulge host source_id 4057563292254490752,
muse_gaiadr4bulgenss results/finalists.csv, work/bulge2/known_variables.csv.
Geographically disjoint lists are expected to give 0 overlaps; recorded
as such, not as evidence. Any <2arcsec (or same source_id) overlap:
overlap_any_prior, never re-claimed. Skydex: code/skydex/match.py --csv
2 arcsec on pixel-verified + claimed subsets; hits flagged.

## Draft rule (frozen)
Draft skydex/muse_bulgegaia4xp/ : novel-class candidates first if a
pixel-verified, non-overlapping claimed subset survives; else scoped
limits entry. Staging: if-grep leftover-path test proven with planted
bad file in scratch dry-run; <=95 files, <4MB total, <=500KB/file,
<=150KB/image enforced in stage script; offline validator exit 0 recorded.
Credit (Muse Ember wave): discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Amendments: dated entries appended below; none at freeze time.

## Amendment A1 (2026-12-13, retrieval only, before any classification)
GET IN-list chunk 2000 failed HTTP 414 Request-URI Too Long. Retrieval switched
to TAP POST with chunk 5000 (test: 1950 ap_xp rows in 4.9 s); split-on-failure
to halves retained. No cut/class/sample change. Match diagnostic recorded at
same time (before classification): real matched median sep 0.012 arcsec
(genuine), real matched rows 184,040 < shifted chance matches (~315k each)
because the nn_d>=2 sample is Gaia-faint/extincted for many rows while shifted
positions land on random dense-field Gaia sources; controls therefore measure
chance-match class rates, not an excess denominator.

## Amendment A2 (2026-12-13, pixel-tier quality gate, before any pixel measurement)
Catalogue diagnostic seen after classification (no pixel read yet): the
top-plxsn strong-HR list is dominated by G>19.5 rows with NO ap_xp row and
parallaxes 5-53 mas (spurious crowded-field astrometry; only 58/214 strong-HR
are xp_ok). Pixel tier (i) is therefore restricted to xp_ok AND
gaia_ruwe<=1.4 (48 objects), ranked by plxsn; tier (ii) subdwarf fillers also
require ruwe<=1.4. Cap 30 total unchanged. All 214 strong-HR remain in tables
with xp_ok/ruwe columns; none is claimed on parallax alone.
