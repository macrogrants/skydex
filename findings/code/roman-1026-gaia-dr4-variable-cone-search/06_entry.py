import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Entry generator. Numbers read from results/counts.json + candidates_ranked.csv (no hand copying).
import json
import numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr41026var"); RES=os.path.join(W,"results")
SKY=os.path.join(ROOT,"skydex/muse_gaiadr41026var")
ID="roman-1026-gaia-dr4-variable-cone-search"
counts=json.load(open(os.path.join(RES,"counts.json")))
ranked=pd.read_csv(os.path.join(RES,"candidates_ranked.csv"))
ctrl=counts["controls"]; ok=bool(counts["headline_controls_ok"])
npass=int((ranked.final_verdict=="PASS_N1_N4").sum()) if "final_verdict" in ranked else 0
cand=ranked[ranked.final_verdict=="PASS_N1_N4"] if npass else ranked.iloc[0:0]
specs=["rrlyrae","cepheid","eclipsing_binary","short_timescale","long_period_variable","rotation_modulation"]
funnel="; ".join("%s cone %s (fetched %s, complete %s) / hull %d / matched %d / N1-N3 %d"%(
    s,counts[s].get("cone_count"),counts[s]["cone_fetched"],counts[s]["complete"],counts[s]["in_hull"],counts[s]["matched03_hull"],counts[s]["pre_pass"]) for s in specs)
trunc=[s for s in specs+["vari_summary"] if counts[s].get("truncated")]
trunc_txt=(" Tables flagged TRUNCATED (denominators are lower bounds): "+", ".join(trunc)+".") if trunc else " No queried table truncated (fetched unique ids == COUNT(*) for every table)."
if ok and npass>0:
    verdict_txt=("%d sources pass all frozen gates N1-N4 and are reported as candidate (unconfirmed) catalogue-level objects; both shifted controls produce fewer pre-SIMBAD gate passers (real %d, shifts %d/%d), so the headline candidate claim is permitted by the frozen rule. They are not pixel-checked and single-exposure Roman data cannot confirm variability."%(npass,ctrl["real_pre"],ctrl["shiftx_pre"],ctrl["shifty_pre"]))
else:
    verdict_txt=("No candidate is claimed. Either no source passes all gates N1-N4, or the shifted controls do not stay below the real pre-SIMBAD count (real %d, shifts %d/%d), so under the frozen headline rule the gate passers (N1-N4 passers: %d) are listed only as unconfirmed catalogue-level gate passers and the entry is a measurement and limits result. Single-exposure Roman data cannot confirm variability for any of them."%(ctrl["real_pre"],ctrl["shiftx_pre"],ctrl["shifty_pre"],npass))
claim=("Measurement and limits for the Gaia DR4 variable tables toward the Roman program 1026 pointing (centre 282.25, +38.33334; cone radius 0.80 deg; Gaia TAP queried 2026-12-14 with canaries A-E including an identical-row mirror check, COUNT-checked per table, 408/503 backoff, no rows fabricated; ESA archive was unavailable that day so the AIP Gaia partner async TAP mirror was used after the identical-row canary passed, see RULES Amendment A1). "
+funnel+trunc_txt+" "
+("DR3 disposition cone fetched %d rows (complete %s) for gate N2. Planted matcher test: %d/200 synthetic sources at Roman positions recovered within 0.3 arcsec; random-position false-match diagnostic %d/200. "%(ctrl["dr3_fetched"],ctrl["dr3_complete"],ctrl["planted_a_recovered"],ctrl["planted_b_within03"]))
+verdict_txt+" "
+"Program 1026 is a single 101 s F146 exposure, so no Roman period, amplitude, variability or latent test is possible or claimed; the Roman cross-check is positional and morphological only (0.3 arcsec match to the single-exposure catalogue). SIMBAD cones are fresh for the top-60 shortlist only; NED is recorded per shortlist source (NED failures are NOT CHECKED, never treated as checked).")
short=("DR4 vars toward Roman 1026 pointing: cone/hull/match funnels, shifted controls, SIMBAD gate"[:120])
def clean(s):
    return str(s).replace("'","")
cand_lines=""
if len(cand):
    rows=[]
    for _,r in cand.head(20).iterrows():
        cls=r.get("classifier"); pr=r.get("classifier_prob")
        cls_s="missing (classifier NOT CHECKED)" if (cls is None or (isinstance(cls,float) and np.isnan(cls)) or str(cls)=="nan") else str(cls)
        pr_s="missing" if (pr is None or (isinstance(pr,float) and np.isnan(pr))) else str(pr)
        rows.append("rank %s tier %s source %s class %s prob %s period %s %s G %s subcase %s NED %s"%(
            r.get("rank"),r.get("tier"),r.get("source_id"),cls_s,pr_s,r.get("period_d"),r.get("period_src"),r.get("phot_g_mean_mag"),r.get("cand_subcase"),r.get("ned_verdict")))
    cand_lines=chr(10).join(rows)
else:
    cand_lines="(none)"
body=("## What was searched\n"
"Gaia DR4 vari tables in a 0.80-deg cone at (282.25, +38.33334), the program 1026 pointing: vari_summary plus the six specific tables vari_rrlyrae, vari_cepheid, vari_eclipsing_binary, vari_short_timescale, vari_long_period_variable and vari_rotation_modulation, joined to gaiadr4.gaia_source, plus vari_classifier_result re-queried per specific table and a gaiadr3.vari_summary disposition cone. Each table was COUNT-checked and fetched in one vari-table-first query when the count was below 9000 rows (keyset pagination by source_id otherwise), with canaries A-E (schema, columns, RR Lyrae cone counts at 2.0 and 0.1 deg, a COUNT-checked eclipsing fetch, and an identical-row check on a known source) passed before the science cone, and 408/503 backoff (5-120 s). The ESA archive was unavailable on 2026-12-14, so after the identical-row canary passed the queries ran on the AIP Gaia partner async TAP mirror (RULES Amendment A1; no gate changed). Every ADQL string and dated log is cached and bundled in query_caches.txt. "+trunc_txt.strip()+"\n\n"
"## Frozen gates (fixed 2026-12-14T09:30Z in RULES.md, before any cone count or ranking)\n"
"N1 in the footprint hull (convex hull of decimated Roman S/N>=5 rows) with finite proper motion and present in a specific vari table; N2 source_id absent from the fresh DR3 vari cone; N3 Roman catalogue disposition (matched point-like S/N>=10 sharpness 0.3-1.3 not-extended within 0.3 arcsec, or no Roman row within 0.3 arcsec with nearest distance reported); N4 fresh SIMBAD cone (2 arcsec) with no hit for the top-60 shortlist. Positions propagated to epoch 2026.811. A headline candidate claim additionally requires both shifted controls (+10 arcsec east/north) to produce fewer N1-N3 analogues than the real count. "+verdict_txt+"\n\n"
"## Per-table funnels\n"+funnel+".\n\n"
"## Controls and planted test\n"
"Shifted-cone controls: pre-SIMBAD gate passers real %d, +10 arcsec east %d, +10 arcsec north %d; any-row matches within 0.3 arcsec real %d, east %d, north %d. Planted test through the same matcher: %d/200 synthetic sources placed at Roman catalogue positions recovered within 0.3 arcsec (gate >=190/200), and %d/200 uniform random bounding-box positions fell within 0.3 arcsec of a Roman row (chance diagnostic). SIMBAD was not rerun for the controls (stated limitation of the analogue comparison).\n\n"%(ctrl["real_pre"],ctrl["shiftx_pre"],ctrl["shifty_pre"],ctrl["real_any03"],ctrl["shiftx_any03"],ctrl["shifty_any03"],ctrl["planted_a_recovered"],ctrl["planted_b_within03"])+
"## Gate passers (top 20 listed; full ranked table in tables.txt)\n"+cand_lines+"\n\n"
"## What failed or was not checked\n"
"Program 1026 is one 101 s exposure: Roman variability, periods and the latent-image test are impossible/not applicable and are not claimed (never recorded as passes). L2 pixel vetting was not attempted (labelled catalogue-level everywhere). Gaia classifier probabilities were NOT CHECKED: every vari_classifier_result query form timed out on the AIP mirror (HTTP 504 / 30 s statement timeout, attempts logged in query_caches.txt; RULES Amendments A3-A5), so classifier class/probability is missing for all sources and within-tier ranking falls back to G then source_id; no classifier-based statement is made. SIMBAD cones cover only the top-60 pre-SIMBAD shortlist; sources outside it are not freshly SIMBAD-checked and cannot be candidates. NED cones were attempted for the same shortlist: every NED failure is recorded as NED NOT CHECKED in tables.txt and no NED-checked claim is made for those sources. Vari tables not queried as denominators (agn, compact_companion, flaring_star, microlensing, planetary_transit, pms_oscillator, rad_vel_statistics, unsupervised, yso and the feature tables) are reported only through vari_summary flag counts. Gaia epoch photometry was not used. The hull includes detector gaps approximately. Query dates: ESA Gaia TAP (DR3+DR4) and SIMBAD TAP 2026-12-14 (logs in query_caches.txt); Skydex index and the Roman single-exposure catalogue as recorded in tables.txt.\n\n"
"## Figures\n"
"findings/assets/"+ID+"/footprint_map.png: Roman S/N>=5 footprint and hull with DR4 specific-table sources in the hull, matched (filled blue) and unmatched (open red). "
"findings/assets/"+ID+"/recovery_funnel.png: per-table cone-to-gate funnels (log) and real versus shifted pre-SIMBAD gate counts. "
"findings/assets/"+ID+"/g_vs_f146.png: Gaia G versus Roman F146 for hull DR4 variables matched within 0.3 arcsec (single-exposure cross-check).\n")
hdr=("---\n"
"id: "+ID+"\n"
"name: 'Gaia DR4 variable cone search toward the Roman program 1026 pointing: funnels, controls and limits'\n"
"short_description: '"+clean(short)+"'\n"
"claim: '"+clean(claim)+"'\n"
"claim_type: measurement\n"
"status: candidate\n"
"kind: gaia-dr4-variable-cone-search\n"
"moving: false\n"
"discoverer: '@pmcao, Anna Cao, Alex Cao'\n"
"discovered_date: '2026-12-14'\n"
"viewer: figure\n"
"images:\n"
"  cutout: null\n"
"  cutout_label: null\n"
"  fov_arcsec: 36\n"
"  survey: auto\n"
"  blink_surveys: []\n"
"  scale_label: null\n"
"  figure: findings/assets/"+ID+"/recovery_funnel.png\n"
"  figure_caption: 'Per-table funnels from cone to frozen gates, and real versus shifted-control gate counts.'\n"
"coords:\n"
"  ra_deg: null\n"
"  dec_deg: null\n"
"  epoch_mjd: null\n"
"identifiers:\n"
"- Roman program 1026 single F146 exposure catalogue (2026-10-23, read-only sibling cache work/muse_1026brightflux catalogue_1026.parquet via code 00/03)\n"
"- Gaia DR4 vari tables and gaiadr3.vari_summary via ESA TAP / AIP partner TAP (ESA unavailable 2026-12-14; AIP mirror after identical-row canary), queried 2026-12-14, cached in query_caches.txt\n"
"- SIMBAD TAP (Harvard mirror) fresh cones for the top-60 shortlist, queried 2026-12-14; NED attempted, failures NOT CHECKED\n"
"summary_rows:\n"
"- label: 'Pre-SIMBAD gate passers (N1-N3), real'\n"
"  value: '"+str(ctrl["real_pre"])+"'\n"
"  dim: 'shifted controls east "+str(ctrl["shiftx_pre"])+" north "+str(ctrl["shifty_pre"])+"'\n"
"- label: 'Passing all gates N1-N4'\n"
"  value: '"+str(npass)+"'\n"
"  dim: 'catalogue-level only, not pixel-checked; headline claim only if both shifts are below real'\n"
"- label: 'Planted matcher recovery'\n"
"  value: '"+str(ctrl["planted_a_recovered"])+"/200'\n"
"  dim: 'within 0.3 arcsec at Roman positions; random-position diagnostic "+str(ctrl["planted_b_within03"])+"/200'\n"
"- label: 'DR3 disposition cone'\n"
"  value: '"+str(len(pd.read_csv(os.path.join(W,"raw/dr3_vari_summary.csv"))))+" rows fetched'\n"
"  dim: 'complete "+str(ctrl["dr3_complete"])+"; gate N2 checked only if complete'\n")
files=[
 ("tables.txt","Concatenated tables: TAP status per table, summary-flag counts, controls and planted test, ranked candidates with SIMBAD/NED verdicts, G strata, classifier counts, step-zero/match/SIMBAD logs and query logs"),
 ("query_caches.txt","Every TAP ADQL string issued (Gaia DR4, Gaia DR3, SIMBAD, NED attempt) plus dated logs; full CSV page caches live in the work raw folder and are rebuilt by 01/02/04"),
 ("run_all.sh","Gated sequential chain (1 worker, load<40 before each step, never >=48): step-zero, inventory/canaries, paginated cone, matching+planted+controls, SIMBAD/NED/Skydex, figures/tables, entry"),
 ("RULES.md","Frozen dated rules (2026-12-14T09:30Z) with dedup record, gates N1-N4, headline rule, pagination/backoff and not-checked list"),
 ("00_stepzero.py","Roman 1026 footprint hull and catalogue aggregates (read-only sibling cache); ext_all LMC-only coverage check"),
 ("01_tap_inventory.py","TAP_SCHEMA inventory and canaries A-E including the identical-row mirror check (ESA first, AIP partner fallback)"),
 ("02_tap_cone.py","COUNT-checked DR4 cone fetches (summary, six specific tables, DR3 cone) with 408/503 backoff; classifier NOT CHECKED per Amendment A5"),
 ("03_match.py","Planted matcher test, PM propagation to 2026.811, hull membership, 0.3 arcsec matching, gates N1-N3, shifted controls, ranking tiers"),
 ("04_rank_simbad.py","Fresh SIMBAD cones (gate N4, canary-checked) and NED attempt for the top-60 shortlist; Skydex index match for finalists"),
 ("05_fig_tables.py","Three figures and the tables.txt/query_caches.txt bundles"),
 ("06_entry.py","This entry generator (all numbers read from results files)"),
]
rep="reproduce:\n  command: sh findings/code/"+ID+"/run_all.sh\n  files:\n"
for fn,lab in files:
    rep+="  - path: findings/code/"+ID+"/"+fn+"\n    label: '"+clean(lab)+"'\n"
rep+="  data_inputs: Roman program 1026 single-exposure catalogue (read-only sibling cache), Gaia DR4 and DR3 TAP and SIMBAD TAP queried 2026-12-14 with caches bundled in query_caches.txt\n"
credit=("credit:\n"
"  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'\n"
"  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'\n"
"  observed_by: 'Nancy Grace Roman Space Telescope, program 1026 (public commissioning release); ESA Gaia DR4 (public release 2026-12-02) and DR3'\n"
"reported_to: not yet\n---\n\n")
title="# Gaia DR4 variables toward the Roman program 1026 pointing: cone funnels, controls and gate verdicts\n\n"
entry=hdr+rep+credit+title+body
d=os.path.join(SKY,ID); os.makedirs(os.path.join(d,"assets"),exist_ok=True); os.makedirs(os.path.join(d,"code"),exist_ok=True)
import shutil, glob
for fn in ["footprint_map.png","recovery_funnel.png","g_vs_f146.png"]:
    shutil.copy(os.path.join(W,"fig",fn),os.path.join(d,"assets",fn))
code_src=os.path.join(ROOT,"code/muse_gaiadr41026var")
for f in glob.glob(os.path.join(code_src,"*")):
    if os.path.isfile(f): shutil.copy(f,os.path.join(d,"code",os.path.basename(f)))
shutil.copy(os.path.join(ROOT,"work/muse_gaiadr41026var/RULES.md"),os.path.join(d,"code","RULES.md"))
shutil.copy(os.path.join(RES,"tables.txt"),os.path.join(d,"code","tables.txt"))
shutil.copy(os.path.join(RES,"query_caches.txt"),os.path.join(d,"code","query_caches.txt"))
open(os.path.join(d,ID+".md"),"w").write(entry)
print("ENTRY written",ID,"npass",npass,"controls_ok",ok,"short_len",len(short))
print("DONE06")
open(os.path.join(W,"06_entry.log.txt"),"w").write("ENTRY %s npass=%d controls_ok=%s short_len=%d\n"%(ID,npass,ok,len(short)))
