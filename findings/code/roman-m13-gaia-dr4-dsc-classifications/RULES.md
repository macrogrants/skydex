# muse_m13apclass RULES — FROZEN 2026-12-13T22:29Z (kurn clock) BEFORE any ap_class/DSC cone count by this agent
# Amendments must be dated, with reason, and never move a threshold after seeing the count it changes.

Task: Gaia DR4 ap_class / DSC classifications (quasar/galaxy/star probabilities) in the
M13 cone (Roman program 1055 footprint) x Roman. Inventory via TAP_SCHEMA; reuse
muse_gaiadr4m13 cached gaia_source cone + bulk-motion classification READ-ONLY where
present (disclosed below); DSC QSO/galaxy/star frozen tiers; Roman counterpart
characterisation; radial strata (core crowding); fresh SIMBAD cones for finalists;
shifted controls. Headline UNKNOWN-OBJECTS table = classified-but-uncatalogued
associations. No class claim beyond DR4 DSC tier labels + these frozen gates.
Folders ONLY: code/muse_m13apclass/, work/muse_m13apclass/, skydex/muse_m13apclass/.
No git/PRs/publishing. 1 worker, nice -n 19 ionice -c3, OMP/OPENBLAS/MKL/NUMEXPR=1
in shell and os.environ before numpy. Gates per PLAN_BACKGROUND.md: wait while
1-min load >=40 before compute steps, never start at >=48. Generic ESA TAP
User-Agent sky-m13apclass/1.0, sequential (<=1 in flight).

## Novelty gate (done first, 2026-12-13, on disk)
- muse_gaiadr4m13 (PM membership + DR4 vari tables x M13/1055; bulk pmra -3.142,
  pmdec -2.564 mas/yr, pooled MAD s=0.408 floor 0.30; RULES frozen 06:27Z): its
  frozen scope EXCLUDES the DSC tables (vari_agn/compact/flaring etc. not queried;
  ap_class/qso_candidates/galaxy_candidates never queried; gaia_source DSC prob
  columns not selected). This search is the disjoint DSC-probability layer on the
  same cone; its classified cone + Roman matched table are reused read-only.
- muse_gaia4spec (DR4 galaxy/quasar classifications x Roman lists, deep fields
  1049/1062/1084 only) and muse_gaiadr4qsolmc (ap_class/DSC QSO behind LMC cone):
  different footprints; no M13-cone DSC selection. muse_m13xp4 (wave-12, DR4 XP x
  M13) has no folder on disk at this gate. muse_bulgeapclass (wave-17) has
  no folder on disk; bulge footprint distinct in any case.
Verdict: NOVEL as scoped (M13 cone x ap_class/DSC QSO/galaxy/star tiers). Proceed.

## Step-zero audit seen before freeze (aggregates only, 00_stepzero.py)
work/m13/results/startable.parquet 560,789 rows (date1 parent 255,009 rows);
date1 finite fractions m_f062/m_f146/m_f158/m_f213 = 0.77/0.84/0.72/0.78;
r_arcmin median 6.3 (0.9q 24.2); nn_arcsec median 1.23 (0.9q 3.54).
gaiadr4m13 caches read-only: raw/gaia_source_m13.csv 73,466 rows (r<=0.75deg cone,
4 tiles r=0.50deg; cols source_id/ra/dec/pm/parallax/G/BP/RP/bp_rp/ruwe/ref_epoch,
NO DSC prob columns); results/dr4_cone_classified.csv same rows + chi2_pm/pm_offset/
pm_verdict under their frozen bulk model; results/roman_dr4_matched.parquet.
Known lists on disk: work/m13/ext/known_all.csv (693 rows: src/name/ra/dec/type),
work/m13/ext/simbad_field_0p75deg.csv (main_id/ra/dec/otype). No DSC-tier survivor
count was computed before this freeze.

## Frozen samples / geometry
- Centre C=(250.4218,+36.4599), cone r<=0.75deg (same as gaiadr4m13). Own DSC cone
  queries use the same 4-tile pattern (centres C+(+/-0.25/cosdec, +/-0.25)deg,
  tile r=0.50deg), deduped by source_id, clipped to r<=0.75deg. A tile failing
  after retries is NOT CHECKED for that tile (coverage loss stated, never empty).
- Roman parent: startable date==1 rows (epoch 2026.85), one row per entry as
  stored; cols sid/det/ra/dec/mag(F146 lc)/r_arcmin/nn/sat_frac/both_dates/
  m_f062/m_f146/m_f158/m_f213/gaia_source_id(DR3). No image-flag cut.
- Gaia denominator: gaiadr4m13 cached gaia_source_m13.csv (73,466) read-only;
  own DSC queries JOIN gaiadr4.gaia_source in the same tiles so positions/PMs in
  DSC tables are self-consistent; source_id union reconciled in 02 (DSC rows not
  in the cached denominator are reported, and vice versa).

## TAP inventory + controls (01_tap.py, before candidate counts)
Endpoint https://gea.esac.esa.int/tap-server/tap/sync, MAXREC=500000, sequential,
3 attempts/backoff, then NOT CHECKED per query. Own TAP_SCHEMA inventory FIRST:
tables gaiadr4.gaia_source, gaiadr4.ap_class, gaiadr4.qso_candidates,
gaiadr4.galaxy_candidates present; column listings for all four (frozen columns
below must be present, else that table is NOT CHECKED).
Canaries (must return, path controls only): (K1) 3C 273 field 0.1deg CIRCLE,
gaia_source JOIN qso_candidates, >=1 row classprob_dsc_combmod_quasar>=0.5;
(K2) ap_class by-id for the K1 source_id(s) returns rows; (K3) Barnard-field
0.1deg cone in gaia_source with ABS(pmdec)>5000 returns |PM|>1000 mas/yr
(same fix as gaiadr4m13 A1). Failed canary = affected table NOT CHECKED.
Cone queries (same tiles): (a) qso_candidates JOIN gaia_source: gaia cols
source_id,ra,dec,ref_epoch,pmra,pmdec,pmra_error,pmdec_error,parallax,
parallax_error,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,bp_rp,ruwe,
ra_error,dec_error + gs_probQ/gs_probG/gs_probStar (gaia_source DSC cols aliased)
+ q cols classprob_dsc_combmod_quasar/galaxy,classlabel_dsc_joint,redshift_qsoc,
redshift_qsoc_lower/upper,redshift_qsoc_prob,redshiftalt_qsoc,
vari_agn_membership_score,qso_variability,non_qso_variability,
fractional_variability_g,host_galaxy_detected,flags_dsc (qsolmc column set);
(b) galaxy_candidates JOIN gaia_source: same gaia cols + cols confirmed by own
schema listing in 01 (classprob_dsc_combmod_galaxy/quasar,classlabel_dsc_joint,
redshift_ugc expected; if a named column is absent the query uses the schema
present subset and the absence is logged as an amendment BEFORE counts);
(c) ap_class JOIN gaia_source: source_id + classprob_dsc_combmod_quasar/galaxy/star,
classlabel_dsc_joint plus any further DSC prob columns the schema listing shows
(logged in 01 log verbatim).

## Frozen DSC tiers (Gaia side; probabilities named pQ/pG/pS per table)
- ap_class: AP_Q90 (pQ>=0.9 & pQ>pG & pQ>pS), AP_Q50 (pQ>=0.5 & pQ>pG & pQ>pS),
  AP_G90/AP_G50 analogously for pG, AP_S90 (pS>=0.9 & pS>pQ & pS>pG; contrast
  population), AP_OTHER/AP-MISSING. AP-agree-Q := AP_Q50; AP-agree-G := AP_G50.
- qso_candidates: DQ90 (pQ>=0.9 & pQ>pG), DQ50 (pQ>=0.5 & pQ>pG); DQ90Z sublabel
  if finite redshift_qsoc and redshift_qsoc_prob>=0.5 else DQ90-NOZ (labelled,
  never excluded/imputed). No AGN/redshift claim beyond these labels.
- galaxy_candidates: GAL90 (pG>=0.9 & pG>pQ), GAL50 (pG>=0.5 & pG>pQ); presence
  alone reported as GAL-PRESENT.
- gaia_source DSC probs (gs_*): GS_Q90/GS_G90/GS_S90 at >=0.9 dominant, recorded
  as a cross-check column only (never a headline gate by itself).
Counts reported for every tier, in cone and after Roman matching.

## PM / parallax consistency tiers (FROZEN; bulk disclosed from gaiadr4m13)
Bulk B=(-3.142,-2.564) mas/yr and pooled scatter s=0.408 mas/yr are TAKEN from
muse_gaiadr4m13 frozen B1/B2 (same cone; value disclosed in their HANDOFF before
this search counts anything; NOT re-estimated from DSC candidates). Per-source
per-component variance = err^2 + s^2. D_BULK = sqrt(chi2_pm) (identical model to
their dr4_cone_classified.csv). D_ZERO = hypot(pmra/max(err,0.05),
pmdec/max(err,0.05)) (floor stated, qsolmc pattern).
- PM-XGAL: finite PM+errors AND D_BULK>3 AND D_ZERO<3 (zero-consistent,
  cluster-inconsistent: extragalactic-consistent label only).
- PM-MEMBER: finite PM+errors AND D_BULK<=3 (cluster-like; DSC extragalactic
  classification is then suspect in the core — stated, not silently dropped).
- PM-AMBIG: finite, neither above. PM-MISSING: PM or errors non-finite/<=0.
- FG (foreground-supported): parallax/parallax_error>=3 AND parallax>0.10 mas.
- ASTRO-BAD: ruwe>1.4 finite. gaiadr4m13 pm_verdict (member/outlier/grey/no_pm)
  carried as a column for cross-reference; headline uses the tiers above.

## Roman matching + characterisation (frozen)
Propagate DSC-cone Gaia positions ref_epoch(->2026.85) with pmra/pmdec when
finite (pmra* convention); no-PM rows at catalogue position, flagged.
Primary: nearest Roman date1 row <=0.3 arcsec. Ring 0.3-1.0as reported, never
headline. Ambiguity (2nd neighbour <=0.3as) flagged. Units verified in code on a
known separated pair before counts (gaiadr4m13 periodic object with DR3 id, or
linesynth sisters recipe). Per matched row record: roman sid/det, sep, F146 mag,
r_arcmin, nn (blend: nn<1as flagged blend-suspect, never promoted silently),
sat_frac, both_dates, colours m_f062-m_f146 / m_f146-m_f158 / m_f158-m_f213 when
finite. Roman counterpart characterisation = these catalogue quantities only;
no morphology claim from catalogue rows (pixel stage below for finalists).

## Radial strata (frozen)
Annuli [0-2,2-5,5-8,8-15,15-30,30-45] arcmin from C: per annulus report cone
denominator (cached gaia_source), each DSC tier count, Roman-matched count,
headline-pool count, and DSC-tier fraction; plus Roman date1 rows per annulus
and matched fraction vs F146 mag bin. Core (r<2arcmin) crowding stated plainly:
Gaia DSC probabilities there are blend-prone; core rows carry nn/sat flags and
are never extrapolated.

## Controls / planted test (frozen)
Shifted matching: DSC propagated positions shifted +10,-10 arcsec in RA
(/cosdec) and +10,-10 arcsec in Dec (4 shifts), identical tiers/gates; every
headline-family count reported real vs shifted (mean/range).
Planted: 20 synthetic points at random Roman date1 positions offset 0.15arcsec
through the matching path must recover 20/20 at <=0.3as; same 20 shifted +60as
recovery reported (guide <=5/20; dense-field caution stated if exceeded).
Positive control: 3C 273 canary K1 (above); gaiadr4m13 C3 disclosed, not reused
as a DSC claim.

## Headline UNKNOWN-OBJECTS gate (frozen; ALL required)
Family Q row: DQ90 AND AP-agree-Q AND Roman primary match (<=0.3as) AND PM tier
in {PM-XGAL, PM-AMBIG} AND not FG AND not ASTRO-BAD AND no on-disk known hit
<=2arcsec (known_all OR simbad_field_0p75deg) AND fresh SIMBAD cone clean
(no hit <=2arcsec; see disposition) AND no Skydex hit <=5arcsec.
Family G row: GAL90 AND AP-agree-G AND same Roman/PM/FG/astro/known/SIMBAD/
Skydex gates. Headline table = union (one row per Gaia source_id), ranked by
(probability of its family tier desc, Roman sep asc, source_id asc), capped at
30 for fresh SIMBAD cones (mechanical; overflow labelled SIMBAD-NOT-CHECKED and
excluded from headline). Wording: "DR4 DSC-QSO/GALAXY-classified candidate
(unconfirmed)"; a row is a classified-but-uncatalogued ASSOCIATION, never a
confirmed QSO/galaxy. Pixel subset: first 12 headline rows in rank order
(latent catalogue-level estimate as in gaiadr4m13 05; numeric predecessor test
stated not run unless done). PM-MEMBER rows failing the PM gate are listed in
the funnel with failing gate(s), never promoted.

## Disposition (frozen)
On-disk: known_all + simbad_field nearest-row sep/name for every tier row.
Fresh: SIMBAD TAP (Harvard sim-tap) 2arcsec cones for ranked finalists (above),
canary first on an on-disk simbad_field row exact position (gaiadr4m13 A4
lesson); canary fail = NOT CHECKED, no finalist cone attempted. Hits labelled
by otype (stellar/galaxy/QSO-like/other); <=2arcsec hit excludes from headline.
Skydex: code/skydex/match.py --csv at 5arcsec on headline-pool rows (index as
found on disk, no rebuild; commit/date stated). TNS: not applicable (stellar/
extragalactic-classification scope) — stated. NED: not queried (brief scope is
SIMBAD fresh cones); recorded NOT CHECKED in entry.

## Figures (frozen; PNG <=150KB each, viewed before drafting claims)
(1) sky map: cone DSC tiers (AP_Q90/AP_G90/headline) + annuli circles;
(2) PM plane: DSC Q/G tier rows coloured by PM tier, bulk cross + zero point;
(3) radial strata: tier counts/fractions by annulus (core crowding).

## Draft / staging (frozen)
Own skydex/muse_m13apclass/roman-m13-gaia-dr4-dsc-classifications/ entry.
Credit EXACTLY: discoverer "@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao,
Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"; measured_by "@pmcao,
Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI
agent) on the public products". claim:/reproduce: files naming ALL staged
files incl. query caches. Stage limits <=95 files, <4MB total, <=500KB/file,
<=150KB/image; stage script fails if exceeded; leftover-path test as
if grep -rn ...; then exit 1; fi proven by planted bad file in scratch dry
run; offline validator exit 0 required. Figures viewed (not just generated).

## Amendments
## Amendment A1 2026-12-13T22:40Z (canary select + TAP alias case; mechanics only, before any DSC count)
Seen in 01 first run before any tier count: (i) TAP returns column aliases lowercased
(gs_probq etc.), so 01/02 column handling is made case-insensitive (names lowercased
on load); (ii) canary K1 as first coded selected only the gaia_source DSC probs and
returned 0 rows at prob>=0.5 in the 3C 273 0.1deg field (n=2 qso_candidates rows),
failing the path control. Fix: K1 select adds qso_candidates classprob columns
(qsolmc pattern) and checks those; cone queries unchanged (they already selected
q_/gc_/ap_ probability columns). No tier, radius or gate changed; no DSC survivor
count had been computed.
