# muse_gaiadr4eclipticxp RULES — frozen 2026-12-14 09:42 UTC, BEFORE any Gaia matching/classification for 1020/1083

Search: Gaia DR4 XP spectra/parameters (AP-XP/GSP-Phot in gaiadr4.ap_xp,
DSC in gaiadr4.ap_class) and BP/RP photometry for bright Roman point
sources in the ecliptic programs 1020 (19 ucd fields s1020_p00..p18) and
1083 (Orion mosaic + 303-deg stare): XP stellar-class outliers
(WD-like / subdwarf-like / giant-like) with Roman characterisation.
Method copied from muse_bulgegaia4xp (RULES frozen 2026-12-13 16:05 UTC)
and its parent muse_gaia4xp (RULES frozen 2026-12-13 05:38 UTC + A1-A4);
class definitions, parallax tiers and claimed-subset logic copied unless
an adaptation is stated and dated here, before unblinding.

## Dedup on disk first (done 2026-12-14 before this freeze)
- Wave-12 same-scope agent muse_eclipticxp4: code/, work/ and skydex/
  folders are ABSENT on kurn (checked 2026-12-14; ls returns No such
  file). Nothing was produced there to duplicate.
- muse_gaiadr4ecliptic (stationary remainder, RULES/HANDOFF/entry read):
  observables are (A) DR4-only sources, (B) DR4 vari_summary characterisation,
  (C) high-PM DR4 stars, matched at 1 arcsec to the Roman quality sample,
  with 16 headline UNKNOWN objects dispositioned. DISTINCT OBSERVABLE from
  this search: here the observable is the AP-XP/GSP-Phot spectro-photometric
  classification (teff/logg, DSC combmod probabilities) of bright F158
  point sources matched at 2 arcsec, classified by the frozen gaia4xp
  XP-proxy clauses with shifted-control class counts. The same Gaia source
  can appear in both entries for different measured quantities; headline
  UNKNOWNs from gaiadr4ecliptic are dedupe-flagged below and never
  re-claimed as new objects here (XP objects are known Gaia sources in any
  case). Its cached DR4 cone tiles and Roman quality samples are REUSED
  read-only (below); its frozen thresholds are not changed.
- muse_gaia4xp: XP classification of deep fields 1049/1062/1084 ONLY.
  muse_bulgegaia4xp: bulge 1054 ONLY. muse_gaiadr4lmcxp: LMC only.
- Skydex index (work/skydex_index VERSION e3e4a0e 2026-12-14, 976 findings):
  match.py --program 1020 and --program 1083 listed 2026-12-14; no
  AP-XP-classification entry for 1020/1083 found (entries are movers,
  KBOs, trapezium, TDE limits, widebin/var/orphan remainders, etc.).
  roman-gaia-dr4-ecliptic-stare-search is the gaiadr4ecliptic draft above.
Verdict: ecliptic AP-XP classification NOT substantively covered. Proceed.
Roman-only sample aggregates (parent filter availability, nn quantiles)
were inspected to size the workflow before this freeze, disclosed here;
no Gaia join, match or classification count was taken before the freeze.

## Machine / access (frozen)
Project root on kurn only; no Mac compute. 1 computing
worker; gate before every compute step: start only while 1-min load <40,
wait while >=40, never start at >=48 (launcher in run_all.sh enforces).
nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR=1 in os.environ before
numpy in every script; <=~20 GB/process. ESA TAP sequential only (1 request
at a time, >=0.6 s spacing, generic UA sky-gaiadr4eclipticxp/1.0, backoff
tries with growing sleeps), results cached under
work/muse_gaiadr4eclipticxp/. SIMBAD/NED sequential canary-first (below).
No git/PRs/submissions/external reports.

## Roman sample (frozen)
Parents are the gaiadr4ecliptic quality samples (its RULES section 2,
read-only): work/muse_gaiadr4ecliptic/roman/sample_<field>.parquet for
19 fields s1020_p00..p18, 1083_orion, 1083_303 (quality: 1020 snmax>=10
and n>=3; Orion S/N>=10, ndet>=2, ext<0.5 in >=1 filter; 303 S/N>=10,
>=2 filters, >=3 detections), enriched by read-only join to the parent
masters (work/ucd/s1020_p*/master.parquet by rid; work/irvar/master/
orion_master.parquet by cid; work/muse_gaiadr4ecliptic/master303.parquet
by rid) for F158 flux/error/extent and the short-filter flux.
Cuts (gaia4xp F158 analogue, applied to every field): m_f158 finite AND
15.0 <= m_f158 <= 22.0 (AB = 31.4 - 2.5log10 f_nJy) AND S/N_f158 >= 20
(snmax_f158 for 1020/303; f_f158/e_f158 for Orion) AND ext_f158 finite
AND < 0.2 AND nn_d >= 2.0 arcsec. nn_d: 1020 column from the ucd master
(arcsec); Orion computed within the full orion_master; 303 computed
within master303 (KDTree k=2 tangent plane, workers=1) — adaptation
stated. Roman colours: c062_158 = m_f062 - m_f158 (1020, Orion);
c106_158 = m_f106 - m_f158 (303, no F062 in master303). Roman epoch per
field = decimalyear of the gaiadr4ecliptic roman_sample_meta.csv
mjd_median for that field (per-field propagation, not one global epoch).
Saturation guard: m_f158 >= 15 cut above; sources brighter are excluded
and stated, never claimed.

## Gaia DR4 retrieval (frozen; canary first, sequential, cached)
gaia_source rows are REUSED read-only from the cached gaiadr4ecliptic
DR4 cone-tile survey (work/muse_gaiadr4ecliptic/gaia/dr4_<field>.csv,
21 subfields, its own canaries/backoff recorded there); no re-query of
the gaia_source bulk (ESP quota discipline, bulgegaia4xp precedent).
Own TAP canary (01_canary.py, sequential, before matching) must PASS:
(a) gaia4xp bright control source_id 3836258810193119360 returns its
gaia_source row + 1 ap_xp row + 1 ap_class row; (b) ecliptic cone
(229.45,-3.65,r=0.1deg) TOP 20 returns 20 rows. If canary fails, stop
and record; no empty result trusted.
AP-XP join: for unique matched source_ids (real + both shifted controls),
fetch gaiadr4.ap_xp (teff/logg/mh/feh_gspphot + errors, absmag_g_gspphot,
radius_gspphot, distance_gspphot) and gaiadr4.ap_class
(classprob_dsc_combmod_star/galaxy/quasar) by source_id IN-lists,
chunk 5000 sequential POST, split-on-failure to halves (retrieval only,
pre-stated; splits recorded in log). Cached per chunk under
work/muse_gaiadr4eclipticxp/apxp_chunks/. XP-classifiable iff ap_xp row
exists with finite teff_gspphot+logg_gspphot. No per-source XP
coefficient/spectrum table exists in gaiadr4 TAP (gaia4xp inventory);
full XP spectra NOT CHECKED, stated. No metallicity/distance claimed
from mh/feh/distance_gspphot (recorded only).

## Matching (frozen; epoch propagation mandatory)
Per field: propagate each Gaia source from its ref_epoch to that field's
Roman epoch year (linear PM, cos(dec) RA term; bulgegaia4xp 03_match
method). Nearest neighbour on the unit sphere; match iff propagated
sep < 2.0 arcsec (and 3-D prefilter sep < 5 arcsec as in that code).
Controls: same matching with Roman positions shifted +60 arcsec RA and
-60 arcsec Dec (two shifted controls). Report real vs shifted match and
class counts per field and pooled. Planted test (matching level):
20 synthetic Gaia rows (known PM 10,-5 mas/yr, ref_epoch 2017.5) placed
at the propagated-back positions of 20 named Roman sample rows of the
first field must be recovered 20/20 at <2 arcsec before candidate
counts are trusted (logged in planted_test.csv).

## Classification (frozen; EXACTLY gaia4xp clauses, first match wins)
Parallax tier P3 iff parallax/parallax_error>=3 (MG then usable);
MG = G + 5*log10(parallax_mas/1000) + 5, only if P3.
T=teff_gspphot, g=logg_gspphot, bp=bp_rp (bp_rp computed from
phot_bp_mean_mag - phot_rp_mean_mag; the cached cones store both).
1. WD-like: g>=7.0; OR (P3 AND MG>=7.0 AND bp<1.5 AND g>=6.0)
2. Giant-like: g<=3.5; OR (P3 AND MG<=-0.5 AND bp>=0.7)
3. Subdwarf-like: P3 AND 5.5<=MG<7.0 AND bp>=0.7;
   OR (not P3 AND 5.0<=g<6.5 AND T<=7500 AND bp>=0.7)
4. Dwarf-like: P3 AND 2.5<=MG<5.5; OR (not P3 AND 3.5<g<=5.0)
5. Unclassified: everything else, incl. no ap_xp row / non-finite T,g.
Claimed subset additionally requires DSC combmod galaxy<=0.5 AND
quasar<=0.5 when ap_class present; classprob_dsc_combmod_star recorded,
no star-probability cut.
Supplementary diagnostics (gaia4xp A3, pre-stated, do NOT replace
xp_class): hr_wd_candidate = P3 AND MG>=7.0 AND bp_rp<1.5;
hr_subdwarf_candidate = P3 AND 5.5<=MG<7.0 AND bp>=0.7. Frozen WD-like
may be zero because GSP-Phot logg max in the gaia4xp calibration sample
was 5.43 (method failure mode stated). No distance/membership claim
beyond parallax tier P3.

## Roman colour consistency (frozen adaptation, gaia4xp clauses)
For c062_158 fields (1020, Orion): blue iff colour<0.5, red iff
colour>1.0, intermediate otherwise (gaia4xp 1049/1062 exact).
For 303 (c106_158, shorter baseline): blue iff colour<0.3, red iff
colour>0.7, intermediate otherwise (gaia4xp 1084 c087_158 thresholds,
stated adaptation). Consistent iff: blue AND bp_rp<1.5; red AND
bp_rp>0.6; intermediate always; missing colour = neutral (flagged
count). Discrepant objects retained in tables, never claimed.
Claimed-unusual = xp_class in {WD-like, subdwarf-like, giant-like} AND
Roman-consistent AND NOT (ap_class galaxy>0.5 or quasar>0.5 when
present) AND XP-classifiable.

## HR tiers / pixel subset (frozen, incl. bulgegaia4xp A2 quality gate)
Pixel set (needed only, capped 30, ranked): (i) strong supplementary HR
WD diagnostics: P3 AND MG>=10 AND bp_rp<=1.0 AND xp_ok AND ruwe<=1.4,
non-overlapping (dedupe below), ranked by plxsn desc; then (ii) top
non-overlapping claimed subdwarf-like with ruwe<=1.4 by plxsn desc
until cap 30. Giant-like census not pixel-claimed (gaia4xp precedent).
Pixel criteria (bulgegaia4xp, adapted to ranged L2 cutouts after
gaiadr4ecliptic 07b_pixels/pixlib): in the best-S/N detection exposure
of the Roman source (det tables per field type): source present at
catalogue position in a 91x91 px cutout, centroid offset <=0.30 arcsec,
aperture growth (r=0.4/r=0.2 arcsec) within 0.60-1.30x the same-exposure
growth of a nearby brighter star measured in its own cutout from the
same L2 file, no brighter neighbour within 1.2 arcsec (det table, same
exposure/detector) with spike-wedge asymmetry (wedge toward neighbour
>3x opposite). FAIL removes from pixel-verified subset (flagged).
Catalogue-level latent/predecessor screen (gaiadr4ecliptic 07b method)
recorded per pixel object; claims rest on the multi-exposure catalogue
parents, so the latent test is a recorded screen, not the claim basis
(stated). No det row / no L2 coverage => PIXEL_NOT_CHECKED, not pass.

## Dedupe (frozen, read-only, <2 arcsec on ra/dec where present,
## else by gaia source_id where present; else NOT_CHECKED inventory)
Against: gaiadr4ecliptic headline_shortlist.csv +
dispositioned_shortlist.csv (its 16 headline UNKNOWNs flagged, never
re-claimed); muse_gaia4xp classified_unique_dedupe; muse_bulgegaia4xp
classified_unique_dedupe; muse_gaiadr4lmcxp result tables with ra/dec;
muse_wdseq passers, muse_metalpoorstars final claims, muse_bluecompact
candidates (deep fields, geographically disjoint, expected 0);
ecliptic siblings muse_eclipticpm (gaia_verdicts),
muse_eclipticvar (dispositioned), muse_eclipticorphan
(finalists/disposition), muse_eclipticnss result tables — each used
only if ra/dec or source_id columns exist, else recorded NOT_CHECKED
with columns. Skydex: code/skydex/match.py --csv 2 arcsec on
pixel-verified + claimed-nonoverlap + strongHR-nonoverlap subsets.

## SIMBAD / NED (frozen; pixel-pass subset only, canary-first)
SIMBAD Harvard TAP (simbad.cfa.harvard.edu/simbad/sim-tap/sync and the
harvard.edu alias, generic UA, serial, backoff): Sirius-field cone
canary must return Sirius before any candidate cone is trusted;
10 arcsec cones per pixel-pass object; nearest within 2 arcsec flagged
known-match, 2-10 arcsec listed. NED TAP (ned.ipac.caltech.edu/tap):
Antennae-field (180.48,-18.52, 60 arcsec) canary must return rows;
10 arcsec cones per pixel-pass object. Failures recorded NOT CHECKED
with canary outcome; an empty cone is never reported as absence without
a passing canary. Query dates recorded in the log.

## Draft rule (frozen)
Draft skydex/muse_gaiadr4eclipticxp/roman-ecliptic-gaia-dr4-xp-classification/:
scoped measurement/limits entry (known Gaia sources; no new-object
claim unless a pixel-verified non-overlapping unknown survives, which
the dedupe/SIMBAD/NED gates would have to support). Entry carries
claim:, reproduce: naming EVERY staged file, images.figure (viewer
figure). Staging: if-grep leftover-path test proven with a planted bad
file in a scratch dry-run (must trip, rc!=0; clean rc=0); <=95 files,
<4MB total, <=500KB/file, <=150KB/image enforced in stage script;
short_description <=120 chars; offline validator exit 0 recorded.
Credit (house EXACT): discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Amendments: dated entries appended below; none at freeze time.

## Amendment A1 (2026-12-14, retrieval order only, after freeze, before any matching)
First canary attempt (2026-12-14 ~09:45 UTC) returned HTTP 200 with the ESA
"Gaia ESA Archive — Temporarily unavailable" HTML page on every try (POST
and GET, curl-verified on kurn); the canary correctly failed and the chain
was stopped by the agent before matching. No cut, class or sample change:
steps 02 (cached-cone union) and 03 (matching/planted test on cached
gaia_source) proceed first, and 01_canary + 04_fetch_apxp are retried when
the service returns. An empty result is never trusted while the canary
fails, per the frozen rule above.

## Amendment A2 (2026-12-14, retrieval endpoint only, before any AP-XP fetch)
ESA Gaia Archive remained "Temporarily unavailable" through canary attempts
1-5 (09:48-11:11 UTC, curl-verified POST+GET). Retrieval therefore also
accepts the official Gaia partner mirror at AIP (Leibniz-Institut für
Astrophysik Potsdam, listed as a Gaia partner data centre on ESA's
data-access page): its TAP_SCHEMA/tables list gaiadr4.gaia_source,
gaiadr4.ap_xp and gaiadr4.ap_class (fetched 2026-12-14), its async TAP
returns the must-return control source_id 3836258810193119360 ap_xp row
identical to the ESA values recorded by gaia4xp (teff_gspphot 6130.099,
logg_gspphot 4.1784), a TOP 5000 gaia_source query returns 5000 rows, and
the ecliptic-cone TOP 20 query returns 20 rows. taplib tries ESA sync
first and, only if the ESA response is non-CSV/unavailable, switches once
to AIP async TAP for the rest of the run (switch logged; one endpoint per
run). Identical canary queries gate all matching/fetching either way.
No cut, class, sample or threshold change.

## Amendment A3 (2026-12-14, retrieval chunk size only, before any AP-XP row used)
AIP async submit returns HTTP 504 (proxy timeout ~60 s) for 2000-id IN-lists
(probed 2026-12-14: 250 ids 28 s, 500 ids 31 s, 1000 ids 53 s, 2000 ids 504;
the 5000-id chunk split path was stopped by the agent with no chunk files
written). Fetch chunk size is therefore 1000 ids (was 5000 at freeze for
ESA sync). Split-on-failure to halves retained. No id is dropped: the union
(real + both controls) is unchanged and completeness is checked by chunk
count in the fetch log. No cut/class/sample change.
