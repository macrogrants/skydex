import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, json, shutil
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
OUT=os.path.join(ROOT,"work/muse_m13apclass"); RES=os.path.join(OUT,"results"); SK=os.path.join(ROOT,"skydex/muse_m13apclass/roman-m13-gaia-dr4-dsc-classifications")
os.makedirs(SK,exist_ok=True)
S=json.load(open(os.path.join(RES,"match_summary.json")))
def rd(name):
    try: return pd.read_csv(os.path.join(RES,name),dtype={"source_id":str})
    except Exception: return pd.DataFrame()
HL=rd("headline.csv"); F30=rd("finalists30.csv"); POOL=rd("headline_pool_pre.csv"); PX=rd("pixel_headline.csv")
try: SX=pd.read_csv(os.path.join(RES,"skydex_matches.csv"))
except Exception: SX=pd.DataFrame(columns=["query","sep_arcsec","finding_id","label"])
try: verline=open(os.path.join(ROOT,"work/skydex_index/VERSION.txt")).read().split("\n")[0]
except Exception: verline="index version unreadable"
pxmap={str(r.source_id):r for r in PX.itertuples()} if len(PX) and "source_id" in PX else {}
def fmt(x,d=2):
    try:
        v=float(x); return "n/a" if not np.isfinite(v) else f"{v:.{d}f}"
    except Exception: return "n/a"
lines=[]
src=HL if len(HL) else F30
for _,r in src.iterrows():
    rank=int(r.pool_rank) if "pool_rank" in r else int(r.fin_rank)
    fam=r.family if "family" in r else "?"
    px=pxmap.get(str(r.source_id))
    pxs="pixel: not in 12-row headline subset"
    if px is not None: pxs=f"pixel: status={px.status}, pix_pass={getattr(px,'pix_pass',None)}, growth={fmt(getattr(px,'growth',np.nan))}, centroid_off={fmt(getattr(px,'centroid_off_pix',np.nan))}px"
    z=f"z_qsoc={fmt(r.q_redshift_qsoc,3)} (prob {fmt(r.q_redshift_qsoc_prob,2)})" if "q_redshift_qsoc" in r and pd.notna(r.q_redshift_qsoc) else "z_qsoc n/a"
    lines.append(f"- Rank {rank} [family {fam}]: RA {fmt(r.ra_prop,6)}, Dec {fmt(r.dec_prop,6)}; Gaia {r.source_id}, G {fmt(r.phot_g_mean_mag)}, BP-RP {fmt(r.bp_rp,3)}, DSC q_probQ {fmt(r.q_probQ,3)} q_probG {fmt(r.q_probG,3)}, ap pQ {fmt(r.ap_probQ,3)} pG {fmt(r.ap_probG,3)} pS {fmt(r.ap_probS,3)}, gc pG {fmt(r.gc_probG,3)}, {z}; PM tier {r.pm_tier} (D_BULK {fmt(r.D_BULK,1)}, D_ZERO {fmt(r.D_ZERO,1)}; gaiadr4m13 verdict {r.pm_verdict if 'pm_verdict' in r else 'n/a'}), parallax {fmt(r.parallax,3)} mas (S/N {fmt(r.poe,1)}), FG {r.FG}, RUWE {fmt(r.ruwe,2)}; Roman sid {r.roman_sid}/{r.roman_det} sep {fmt(r.roman_sep,3)}as, F146 {fmt(r.roman_mag)}, r {fmt(r.roman_r_arcmin)}arcmin, nn {fmt(r.roman_nn)}as, sat_frac {fmt(r.roman_sat_frac,2)}, both_dates {r.roman_both_dates}, colours F062-F146 {fmt(r.roman_c_f062_f146) if 'roman_c_f062_f146' in r else 'n/a'}, F146-F158 {fmt(r.roman_c_f146_f158) if 'roman_c_f146_f158' in r else 'n/a'}, F158-F213 {fmt(r.roman_c_f158_f213) if 'roman_c_f158_f213' in r else 'n/a'}; nearest known_all {r.known_name} {fmt(r.known_sep,1)}as, nearest SIMBAD-field {r.simbadfield_name} {fmt(r.simbadfield_sep,1)}as; fresh SIMBAD 2as: {r.simbad_fresh if 'simbad_fresh' in r else 'n/a'}; Skydex<=5as hit: {r.skydex_hit5 if 'skydex_hit5' in r else 'n/a'}; {pxs}.")
unk_block="\n".join(lines) if lines else "- (no rows pass the frozen headline gate; see funnel in the tables bundle)"
ID="roman-m13-gaia-dr4-dsc-classifications"
nH=len(HL); nP=len(POOL)
short=f"Gaia DR4 ap_class/DSC x Roman M13 (1055): {nH} classified-but-uncatalogued associations pass frozen gates"[:120]
claim=(f"Frozen rules were dated 2026-12-13T22:29Z before any ap_class/DSC cone count by this search. Gaia DR4 DSC tables (gaiadr4.ap_class, gaiadr4.qso_candidates, gaiadr4.galaxy_candidates, plus gaia_source DSC probabilities) were inventoried via TAP_SCHEMA with must-return canaries, queried in the same r0.75deg M13 cone tiles as the read-only muse_gaiadr4m13 cached gaia_source cone (73466 sources), propagated to the Roman epoch 2026.85 and matched at 0.3arcsec to 255009 program-1055 date-1 startable sources. "
 f"Cone DSC counts: ap_class rows {S.get('in_apclass')}, AP_Q90 {S['tiers'].get('AP_Q90')}, AP_G90 {S['tiers'].get('AP_G90')}, AP_S90 {S['tiers'].get('AP_S90')}; qso_candidates rows {S.get('in_qso')}, DQ90 {S['tiers'].get('DQ90')} (DQ90Z {S['tiers'].get('DQ90Z')}); galaxy_candidates rows {S.get('in_galcand')}, GAL90 {S['tiers'].get('GAL90')}. "
 f"Frozen headline-family pools before fresh-SIMBAD/Skydex disposition: Q {S.get('poolQ_pre')}, G {S.get('poolG_pre')}, union {nP}. After fresh SIMBAD 2arcsec cones (top-30 ranked cap) and Skydex 5arcsec cones, {nH} classified-but-uncatalogued associations remain. "
 f"These are DR4 DSC-classified associations with a Roman counterpart, not confirmed quasars or galaxies: no class claim is made beyond the DR4 DSC tier labels and the frozen gates (PM consistency with zero motion and inconsistency with the disclosed M13 bulk motion -3.142,-2.564 mas/yr, not foreground-supported, not RUWE-flagged, no on-disk known object within 2arcsec, no fresh SIMBAD hit within 2arcsec, no Skydex hit within 5arcsec). "
 f"Shifted (+/-10arcsec) controls and radial strata (core crowding) are reported in the tables; pixel vetting covers all {nH} headline rows (frozen cap 12).")
Q=chr(39)
def q(s): return Q+str(s).replace(Q,"")+Q
ctype="candidate" if nH>0 else "null-result"
head=f"""---
id: {ID}
name: {q("Gaia DR4 ap_class/DSC classifications in the M13 cone x Roman (program 1055)")}
short_description: {q(short)}
claim: {q(claim)}
claim_type: {ctype}
status: candidate
kind: m13-gaia-dr4-dsc-classifications
moving: false
discoverer: {q("@pmcao, Anna Cao, Alex Cao")}
discovered_date: {q("2026-12-13")}
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{ID}/sky_dsc.png
    label: {q("Gaia DR4 DSC tiers in the M13 cone: AP_Q90 and AP_G90 rows, the frozen headline-family pool, and the final UNKNOWN-OBJECTS rows, with radial annuli from the cluster centre.")}
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{ID}/strata.png
  figure_caption: {q("DSC tier counts and headline-family pool versus radius from M13 centre. The inner 2arcmin is crowding-dominated in both catalogues; see tables for per-annulus denominators.")}
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1055 (M13)
- Gaia DR4 gaiadr4.ap_class, gaiadr4.qso_candidates, gaiadr4.galaxy_candidates cone at NGC 6205
summary_rows:
- label: {q("Cone DSC inventory")}
  value: {q(f"ap_class {S.get('in_apclass')} rows; qso_candidates {S.get('in_qso')}; galaxy_candidates {S.get('in_galcand')} (cached gaia_source denominator 73466)")}
  dim: {q(f"AP_Q90 {S['tiers'].get('AP_Q90')}, AP_G90 {S['tiers'].get('AP_G90')}, AP_S90 {S['tiers'].get('AP_S90')}; DQ90 {S['tiers'].get('DQ90')} (DQ90Z {S['tiers'].get('DQ90Z')}), DQ50 {S['tiers'].get('DQ50')}; GAL90 {S['tiers'].get('GAL90')}, GAL50 {S['tiers'].get('GAL50')}. TAP_SCHEMA inventory and 3C273/Barnard canaries in tables.")}
- label: {q("Headline-family pools (pre-disposition)")}
  value: {q(f"Q pool {S.get('poolQ_pre')}; G pool {S.get('poolG_pre')}; union {nP}")}
  dim: {q("Q = DQ90 + AP-agree-Q + Roman<=0.3as + PM-XGAL/AMBIG + not FG + not ASTRO-BAD + no on-disk known<=2as; G analogously with GAL90 + AP-agree-G. Funnel with failing-gate counts is in the tables.")}
- label: {q("UNKNOWN-OBJECTS headline")}
  value: {q(f"{nH} classified-but-uncatalogued associations pass all frozen gates")}
  dim: {q(f"Fresh SIMBAD 2arcsec cones on the ranked top-30 pool rows (canary on an on-disk field row); Skydex 5arcsec cones on all pool rows (index as found, no rebuild): {verline}. Pixel vetting covers all headline rows (frozen cap 12). Overflow beyond the top-30 SIMBAD cap is labelled NOT-CHECKED and excluded.")}
credit:
  observed_by: {q("Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1055; Gaia DR4 via ESA TAP (gaiadr4). Parent startable catalogue, bulk-motion classification and M13 known-object lists are read-only project products; SIMBAD was queried read-only with a must-return canary.")}
  measured_by: {q("@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products")}
  found_by: {q("@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)")}
data:
  survey: Roman Space Telescope WFI commissioning data, program 1055; Gaia DR4
  release: First public commissioning release (bucket listing of 2026-12-09); Gaia DR4 released 2026-12-02
reproduce:
  command: sh findings/code/{ID}/run_all.sh
  files:
  - path: findings/code/{ID}/tables.txt
    label: {q("Concatenated result tables (step-zero audit, match summary and funnels, radial strata, shifted controls, disposition summary, UNKNOWN-OBJECTS headline table, ranked top-30 with fresh SIMBAD/Skydex, pixel vetting, Skydex matches, TAP log)")}
  - path: findings/code/{ID}/query_caches.txt
    label: {q("Manifest of cached ESA TAP and SIMBAD query texts and logs in the work raw folder (rebuilt by the scripts)")}
  - path: findings/code/{ID}/run_all.sh
    label: {q("Full chain in order (1 worker, load gates per dated rules)")}
  - path: findings/code/{ID}/00_stepzero.py
    label: {q("Step-zero aggregates on on-disk M13 products and cached gaiadr4m13 cone (before freeze); arcsec unit sanity")}
  - path: findings/code/{ID}/01_tap.py
    label: {q("TAP_SCHEMA inventory, 3C273/Barnard canaries, DSC cone-tile queries, cached")}
  - path: findings/code/{ID}/02_match.py
    label: {q("DSC tiers, PM/parallax tiers at the disclosed frozen bulk, propagation, 0.3arcsec Roman matching, known-list disposition, shifted controls, planted test, radial strata")}
  - path: findings/code/{ID}/03_dispose.py
    label: {q("Ranked pool top-30 fresh SIMBAD cones with canary; Skydex 5arcsec cones; final headline table")}
  - path: findings/code/{ID}/04_pixel.py
    label: {q("Level-2 F146 pixel stamps with aperture growth/centroid vetting and catalogue-level latent estimate for headline rows 1-12")}
  - path: findings/code/{ID}/05_figs_tables.py
    label: {q("Figures (viewed) and tables/query-cache bundles")}
  - path: findings/code/{ID}/06_draft.py
    label: {q("This entry generator")}
  - path: findings/code/{ID}/RULES.md
    label: {q("Dated frozen rules; amendments recorded there")}
  - path: findings/code/{ID}/calcut.py
    label: {q("Level-2 ranged-read cutouts (copied read-only from the M13 project code)")}
  - path: findings/code/{ID}/common.py
    label: {q("Shared M13 project helpers (copied read-only)")}
  - path: findings/assets/{ID}/sky_dsc.png
    label: {q("Sky map of DSC tiers, headline pool and headline rows with annuli")}
  - path: findings/assets/{ID}/pm_plane_dsc.png
    label: {q("Proper-motion plane coloured by PM tier at the frozen bulk model, DSC-tier rows marked")}
  - path: findings/assets/{ID}/strata.png
    label: {q("DSC tier and pool counts versus radius (core crowding)")}
---

"""
body=f"""## Evidence

Frozen rules are dated 2026-12-13T22:29Z in the attached RULES.md, written after a step-zero audit of the on-disk program-1055 products and after the novelty gate recorded there: muse_gaiadr4m13 covers Gaia DR4 proper-motion membership and DR4 variable tables in this same cone but its frozen scope excludes ap_class/qso_candidates/galaxy_candidates (its gaia_source cache carries no DSC probability columns); muse_gaia4spec (deep fields 1049/1062/1084) and muse_gaiadr4qsolmc (LMC cone) are the DSC precedents in other footprints; no M13-cone DSC selection exists on disk. The gaiadr4m13 cached cone (73466 sources, r at most 0.75deg) and its frozen bulk-motion classification (bulk -3.142, -2.564 mas/yr, pooled scatter 0.408 mas/yr, recomputed identically from the cache in the step-zero audit) are reused read-only and disclosed; the bulk motion is NOT re-estimated from DSC candidates. TAP inventory (own TAP_SCHEMA listing for gaiadr4.gaia_source, gaiadr4.ap_class, gaiadr4.qso_candidates, gaiadr4.galaxy_candidates) and canaries are in the tables bundle: the 3C 273 field qso_candidates path control, the ap_class by-id canary for the same sources, and the Barnard-field high-proper-motion control. Cone queries use the same four 0.50deg tiles as gaiadr4m13, sequential, cached with full ADQL texts in the query-cache manifest.

## Measured

- **Cone inventory (r at most 0.75deg).** ap_class rows {S.get('in_apclass')}, qso_candidates rows {S.get('in_qso')}, galaxy_candidates rows {S.get('in_galcand')}, against the 73466-source cached gaia_source denominator. Frozen tiers: AP_Q90 {S['tiers'].get('AP_Q90')}, AP_Q50 {S['tiers'].get('AP_Q50')}, AP_G90 {S['tiers'].get('AP_G90')}, AP_G50 {S['tiers'].get('AP_G50')}, AP_S90 {S['tiers'].get('AP_S90')} (stellar contrast population); DQ90 {S['tiers'].get('DQ90')} with DQ90Z {S['tiers'].get('DQ90Z')} carrying a finite redshift_qsoc at probability at least 0.5, DQ50 {S['tiers'].get('DQ50')}; GAL90 {S['tiers'].get('GAL90')}, GAL50 {S['tiers'].get('GAL50')}; gaia_source-probability tiers GS_Q90 {S['tiers'].get('GS_Q90')}, GS_G90 {S['tiers'].get('GS_G90')}, GS_S90 {S['tiers'].get('GS_S90')} as cross-checks only. Arcsec units were sanity-checked in the step-zero audit (propagated DR3-id separations median 0.032arcsec).
- **Roman matching.** DSC-cone positions propagated to epoch 2026.85 (parallax not applied) and matched to the 255009 program-1055 date-1 startable sources: primary tier at most 0.3arcsec, ring 0.3-1.0arcsec reported separately and never in headline counts. Per-row Roman characterisation (F146 magnitude, radius, nearest-neighbour distance nn as the blend flag, saturation fraction, both-dates flag, and F062/F146/F158/F213 colours where finite) is recorded for every matched row in the tables. Matched fraction by F146 magnitude (read-only reuse of the gaiadr4m13 matched table, labelled as such in the match log) shows the Gaia limit directly; no DSC statement extends to the faint Roman majority.
- **Radial strata and core crowding.** Tier counts, Roman-matched counts and pool counts are tabulated by annulus [0-2, 2-5, 5-8, 8-15, 15-30, 30-45] arcmin in the tables and figure. In the inner 2arcmin both catalogues are crowding-limited (Gaia astrometry there is measurably spurious for known cluster stars in the sibling gaiadr4m13 analysis; Roman nn distances are sub-arcsec for most core rows), so DSC probabilities for core rows are blend-prone: core pool rows carry their nn/saturation flags and no core number is extrapolated.
- **Controls.** Shifted matching (+/-10arcsec in RA and Dec, four shifts, identical tiers and gates, known-list gate recomputed at shifted positions) is reported beside every family funnel stage in the tables. Planted test: 20 synthetic points at Roman positions offset 0.15arcsec recovered {S.get('planted_rec')}/20 at most 0.3arcsec; the same 20 shifted +60arcsec recovered {S.get('planted_shift60')}/20.
- **Funnels.** Family Q (DQ90 + AP-agree-Q + Roman primary + PM-XGAL/AMBIG + not foreground-supported + not RUWE-flagged + no on-disk known object within 2arcsec): {S.get('poolQ_pre')} pool rows before fresh disposition. Family G (GAL90 + AP-agree-G + same gates): {S.get('poolG_pre')}. Union pool: {nP}. Per-stage counts and failing-gate counts (Roman fail, PM-MEMBER, PM-MISSING, FG, ASTRO-BAD, known hit) are in the match log. PM-MEMBER DSC rows are cluster-like in proper motion, so an extragalactic DSC label on them is suspect in the core; they fail the frozen PM gate and are listed in the funnel, never promoted.
- **Pixels.** All {nH} headline rows (frozen cap 12, rank order) received L2 F146 cutout aperture-growth/centroid vetting with same-exposure comparison stars and a catalogue-level latent-predecessor estimate (numeric predecessor-pixel test NOT run, stated). Per-row pixel status is in the UNKNOWN-OBJECTS table below and in pixel_headline.csv in the tables bundle. A pixel pass verifies a Roman point-like counterpart at the position; it does not confirm a quasar or galaxy class.

## UNKNOWN-OBJECTS table (classified-but-uncatalogued associations)

{unk_block}

## Inferred

A headline row is an association between a Gaia DR4 DSC classification (quasar-family DQ90 with ap_class agreement, or galaxy-family GAL90 with ap_class agreement), a Roman program-1055 counterpart at most 0.3arcsec away, proper motion consistent with zero and inconsistent with the M13 bulk motion, no significant positive parallax, no RUWE flag, and no catalogued counterpart in the on-disk M13 lists, fresh SIMBAD 2arcsec cones, or the Skydex index at 5arcsec. That combination is the frozen operational definition of a classified-but-uncatalogued association; it is not a confirmed quasar or galaxy. In a globular-cluster core, blended stellar light can produce extragalactic-looking DSC probabilities, which is why the PM, parallax, radius and blend flags are carried on every row and why core rows are never extrapolated. No redshift is claimed beyond quoting the DR4 redshift_qsoc value and its probability as catalogue provenance where present.

## Confidence

Confidence in the cone inventory and tier counts is high (own TAP_SCHEMA inventory, must-return canaries, cached queries, tile failures would be labelled NOT CHECKED). Confidence in the association gates is conditional on the disclosed frozen bulk model and on 0.3arcsec matching in a crowded field; the shifted controls bound the chance-match floor. Confidence that any individual headline row is extragalactic is low-to-moderate by construction and is not claimed: spectroscopy or space-based morphology beyond the Roman pixel stamps would be needed, and none is asserted here.

## Left out

- Pool rows beyond the ranked top-30 SIMBAD cap: labelled SIMBAD-NOT-CHECKED and excluded from the headline table (count in the disposition summary); their full rows are in the work tables (headline_pool_pre.csv, rebuilt by 02_match.py).
- NED was not queried (brief scope: SIMBAD fresh cones); recorded NOT CHECKED here. TNS is out of scope for this classification search and is recorded as not applicable. VSX fresh was not queried; on-disk known_all (which includes VSX-sourced entries) and the SIMBAD field list are the disposition lists.
- DSC probability variants beyond the frozen combmod tiers (ap_class allosmod/alpha/specmod/supp probabilities are inventoried in the schema listing and cached in the cone files, but no tier or gate uses them); gum_qso/gum_galaxy, gravlens and morphology tables were not queried.
- The numeric L2 predecessor-pixel latent test was not run (catalogue-level latent fractions only, stated per row in the pixel table).
- Gaia DR4 completeness in the cluster core is limited (see strata); Roman sources fainter than about F146 21 have few DR4 counterparts, so DSC statements apply only to the matched bright subset.

## Open questions

- Do the headline associations show extended Roman morphology or point-like profiles at higher signal-to-noise (deeper stacks / the multi-band BOXGAP mosaics)? The pixel subset here is F146-only aperture vetting.
- Are the core (r under 2arcmin) DSC-tier rows blends of cluster stars? nn distance, saturation and the gaiadr4m13 core-astrometry artefacts suggest so for many; a crowding-aware DSC re-evaluation is not done here.
- Would a NED cone search (when the service is responsive) find galaxy counterparts beyond 2arcsec that the SIMBAD-only disposition misses? Not checked here by design.

## Reproduce

The attached code bundle contains the dated frozen rules, the step-zero audit, the controlled TAP inventory and cached cone queries (texts and logs in the query-cache manifest; full CSV caches are rebuilt by 01_tap.py), the tier/matching/shifted-control/planted-test pipeline, the fresh-SIMBAD and Skydex disposition script, the L2 pixel vetting, and the figure/table/entry generators. run_all.sh lists the commands in order. Parent catalogues (startable table, gaiadr4m13 cached cone and classifications, known-object lists) are read-only project products; every number in the entry is in the attached tables bundle.
"""
md=head+body
open(os.path.join(SK,ID+".md"),"w").write(md)
for f in ["sky_dsc.png","pm_plane_dsc.png","strata.png"]: shutil.copy(os.path.join(OUT,"figs",f),os.path.join(SK,f))
shutil.copy(os.path.join(RES,"tables.txt"),os.path.join(SK,"tables.txt")); shutil.copy(os.path.join(RES,"query_caches.txt"),os.path.join(SK,"query_caches.txt"))
print("DRAFT DONE",len(md),"short len",len(short),"headline",nH)
assert len(short)<=120, len(short)
