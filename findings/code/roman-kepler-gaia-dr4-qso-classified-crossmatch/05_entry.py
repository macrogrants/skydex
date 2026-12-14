import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import glob, shutil, json
import pandas as pd, numpy as np
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..")); ID="roman-kepler-gaia-dr4-qso-classified-crossmatch"
CODE=os.path.join(ROOT,"code/muse_gaiadr4kepqso"); WORK=os.path.join(ROOT,"work/muse_gaiadr4kepqso")
SKY=os.path.join(ROOT,"skydex/muse_gaiadr4kepqso"); ATT=os.path.join(SKY,"attach"); os.makedirs(ATT,exist_ok=True)
def rd(p,d=""):
    try: return open(p).read()
    except Exception: return d
def load(fn):
    p=os.path.join(WORK,fn)
    if not os.path.exists(p) or os.path.getsize(p)<=1: return pd.DataFrame()
    try: return pd.read_csv(p,dtype={"source_id":str})
    except Exception: return pd.DataFrame()
mlog=rd(os.path.join(WORK,"02_match.log.txt"),"02 MISSING"); klog=rd(os.path.join(WORK,"known_log.txt"),"known MISSING")
taplog=rd(os.path.join(ROOT,"work/muse_gaiadr4kepqso/raw/tap_log.txt"),"taplog MISSING")
summ=json.load(open(os.path.join(WORK,"match_summary.json"))) if os.path.exists(os.path.join(WORK,"match_summary.json")) else {}
unk=load("unknowns_final.csv"); pool=load("pool_with_disposition.csv"); poolpre=load("headline_pool_pre.csv")
cand=load("candidates_dq90.csv")
parts=["### 02_match.log.txt\n"+mlog,"### known_log.txt\n"+klog,"### raw/tap_log.txt\n"+taplog]
# pool table staged only if small enough for the 500KB file limit; else top60 rows (stated)
for fn,df in (("unknowns_final.csv",unk),("pool_with_disposition.csv",pool)):
    p=os.path.join(WORK,fn)
    if os.path.exists(p):
        txt=rd(p)
        if len(txt.encode())<=480000:
            parts.append("### %s (rows=%d bytes=%d)\n%s"%(fn,len(df),os.path.getsize(p),txt))
        else:
            head="\n".join(txt.splitlines()[:61])
            parts.append("### %s TRUNCATED to first 60 data rows for staging (full file in work, rebuilt by 03_known.py; rows=%d bytes=%d)\n%s"%(fn,len(df),os.path.getsize(p),head))
man=["### query cache manifest (work/muse_gaiadr4kepqso/raw/) - every TAP cache file"]
for p in sorted(glob.glob(os.path.join(WORK,"raw","*"))):
    if p.endswith(".adql.txt"): continue
    nr=""
    if p.endswith(".csv"):
        try: nr=" rows=%d"%(sum(1 for _ in open(p))-1)
        except Exception: pass
    man.append("%s bytes=%d%s"%(os.path.basename(p),os.path.getsize(p),nr))
parts.append("\n".join(man))
parts.append("### rebuild note\nFull per-row tables matched_all.csv (all DSC tile-union rows), candidates_dq90.csv and headline_pool_pre.csv are rebuilt by 02_match.py from the cached TAP tiles named in the manifest above and are not staged verbatim (500KB per-file staging limit); 03_known.py rebuilds pool_with_disposition.csv and unknowns_final.csv.")
_bundle="\n".join(parts)+"\n"
_bundle=_bundle.replace(ROOT+"/","")  # Amendment A11: no absolute paths in staged bundle
open(os.path.join(ATT,"tables_bundle.txt"),"w").write(_bundle)
for fn in sorted(os.listdir(CODE)):
    if fn.endswith(".py") or fn=="run_all.sh": shutil.copy(os.path.join(CODE,fn),os.path.join(ATT,fn))
shutil.copy(os.path.join(WORK,"RULES.md"),os.path.join(ATT,"RULES.md"))
FIG=os.path.join(WORK,"figs")
if os.path.isdir(FIG):
    for fn in sorted(os.listdir(FIG)):
        if fn.endswith(".png"): shutil.copy(os.path.join(FIG,fn),os.path.join(ATT,fn))
staged=sorted(os.listdir(ATT))
def fmt(v,nd=2):
    try:
        if pd.isna(v): return "NA"
        return ("%.*f"%(nd,float(v)))
    except Exception: return str(v)
def unk_lines():
    if not len(unk): return "No row passes every headline gate (see funnel in 02_match.log.txt and dispositions in known_log.txt, both in tables_bundle.txt). The pre-disposition pool, its failing gates and the SIMBAD/NED disposition of its top 60 are in pool_with_disposition.csv in the bundle; rows beyond the cap are NOT CHECKED by the frozen rule."
    out=[]
    for _,r in unk.iterrows():
        out.append("- sid=%s RA=%.6f Dec=%+.6f probQ=%.4f probG=%.4f apQ=%s apG=%s apStar=%s Gmag=%s bp_rp=%s z_qsoc=%s(zprob=%s) pm=(%s,%s) D_ZERO=%s parallax=%s(poe=%s) ruwe=%s Roman F146=%s snr=%s sep=%.3fas in_kepleragn_unk=%s SIMBAD[%s] NED[%s]"%(
            r.source_id,float(r.roman_ra),float(r.roman_dec),float(r.classprob_dsc_combmod_quasar),float(r.classprob_dsc_combmod_galaxy),
            fmt(r.get("ap_probQ"),3),fmt(r.get("ap_probG"),3),fmt(r.get("ap_probStar"),3),fmt(r.get("phot_g_mean_mag")),fmt(r.get("bp_rp"),3),
            fmt(r.get("redshift_qsoc"),3),fmt(r.get("redshift_qsoc_prob"),3),fmt(r.get("pmra"),3),fmt(r.get("pmdec"),3),fmt(r.get("D_ZERO")),
            fmt(r.get("parallax"),3),fmt(r.get("parallax_over_error")),fmt(r.get("ruwe")),
            fmt(r.get("m_f146")),fmt(r.get("roman_snr"),1),float(r.roman_sep),r.get("in_kepleragn_unk",""),
            r.get("simbad","NOT CHECKED"),r.get("ned","NOT CHECKED")))
    return "\n".join(out)
nunk=len(unk)
disp_counts=pool.disposition.value_counts().to_dict() if len(pool) and "disposition" in pool else {}
files_yaml=[]
for fn in staged:
    path="findings/assets/%s/%s"%(ID,fn) if fn.endswith(".png") else "findings/code/%s/%s"%(ID,fn)
    files_yaml.append("    - path: %s\n      label: \"staged file %s\""%(path,fn))
claim=("Catalogue cross-identification only; no AGN or redshift is claimed by this search beyond DR4 DSC tier labels plus the frozen gates in RULES.md (frozen 2026-12-14 before cone counts; retrieval-only Amendments A1-A11 in RULES.md). Primary gaiadr4.qso_candidates JOIN gaia_source over Kepler-tile TAP tiles (r=2deg, step 2.6deg, RA 279-303 Dec 36.5-53; ESA sync was unavailable, so queries ran via the AIP Gaia partner async TAP mirror after an identical-row canary gate matched ESA-recorded sibling canary values exactly; canaries and failures cached and logged): DQ90 = classprob_dsc_combmod_quasar>=0.9 and exceeds galaxy. Headline UNKNOWN-OBJECTS further require ap_class agreement (ap_class fetched for 12,000 of 20,317 DQ90 ids; the remaining 8,317 are AP-MISSING after deterministic AIP failures, Amendment A9, and cannot headline; galaxy_candidates and vari_agn supporting tables are NOT CHECKED, Amendment A10), a <=1.0arcsec ROMAN-POINT (not extended, snr>=10) Roman 1087 F146 master counterpart (11,205,030 PS1-anchored rows, median epoch recomputed), proper motion consistent with zero (D_ZERO<3), not foreground-parallax, ruwe not >1.4, not already in the muse_kepleragn pre-disposition unknown set (vari_agn-primary scope, overlap reported not re-claimed), fresh SIMBAD and NED 10arcsec cones both checked clean within 10arcsec (top-60 cap ranked probQ desc; if NED is down rows are SIMBAD-CLEAN-NED-NOT-CHECKED, never uncatalogued), and no Skydex hit <=5arcsec. Shifted +60arcsec controls and a 20-point planted test are in 02_match.log.txt. Per-row tables, funnel, disposition log and the full query-cache manifest are in tables_bundle.txt; figures fig_sky.png, fig_pmplane.png and fig_gvf146.png are attached. Staged files are this entry plus every file under reproduce.files (code copies, RULES.md, run_all.sh, tables_bundle.txt including the query-cache manifest, three PNG figures).")
F=[]
F.append("---"); F.append("id: %s"%ID)
F.append("name: \"Gaia DR4 DSC/AP-class QSO-classified sources in the Kepler tile cross-matched to Roman 1087\"")
F.append("short_description: \"DR4 DSC/AP QSO tiers in Kepler tile x Roman 1087 F146, shifted controls, dispositioned pool\"")
F.append("claim: \"%s\""%claim)
F.append("claim_type: measurement"); F.append("status: candidate"); F.append("kind: gaia-dr4-qso-classified-kepler-crossmatch"); F.append("moving: false")
if nunk>=2: F.append("batch_count: %d"%nunk)
F.append("discoverer: \"@pmcao, Anna Cao, Alex Cao\""); F.append("discovered_date: \"2026-12-14\"")
F.append("coords:"); F.append("  ra_deg: null"); F.append("  dec_deg: null"); F.append("  epoch_mjd: null")
F.append("credit:")
F.append("  observed_by: \"Nancy Grace Roman Space Telescope WFI commissioning program 1087 (F146 Kepler tile master); ESA Gaia DR4 TAP (gaia_source/qso_candidates/ap_class/galaxy_candidates/vari_agn), read-only sequential queries\"")
F.append("  found_by: \"@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)\"")
F.append("  measured_by: \"@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products\"")
F.append("data:"); F.append("  survey: Roman commissioning + Gaia DR4"); F.append("  release: First public Roman commissioning release; Gaia DR4 (2026-12)")
F.append("images:"); F.append("  cutouts: []"); F.append("  figure: findings/assets/%s/fig_sky.png"%ID)
F.append("  figure_caption: \"DR4 DSC DQ90 sources over the Kepler tile TAP grid: Roman-matched vs unmatched, headline pool circled, UNKNOWN final starred (counts in tables_bundle.txt).\"")
F.append("reproduce:"); F.append("  command: \"sh findings/code/%s/run_all.sh\""%ID); F.append("  files:"); F.extend(files_yaml)
F.append("  data_inputs: \"ESA Gaia DR4 TAP sequential read-only (UA sky-gaiadr4kepqso/1.0, caches in tables_bundle.txt manifest); on-disk Roman 1087 pm obj master read-only; Harvard SIMBAD (CDS fallback) and NED TAP fresh cones (top-60 cap); Skydex match.py no rebuild\"")
F.append("viewer: figure"); F.append("---"); F.append("")
F.append("## Headline: UNKNOWN-OBJECTS table (frozen definition)")
F.append("")
F.append("Headline unknowns n=%d (DQ90 cone n=%s; pre-disposition pool n=%s; pool dispositions %s). Wording is DR4 DSC-QSO-classified candidate in the Kepler tile (unconfirmed); no AGN/redshift beyond the DR4 tier + gates stated in RULES.md. Distinct scope from muse_gaiadr4qsolmc (same recipe, LMC cone), muse_kepleragn (vari_agn-primary x Kepler, dedupe gate above) and wave-12 kepqsocand (no folder on disk at freeze). If NED was down, no row can be UNCATALOGUED-CANDIDATE here and n=0 by the frozen honesty rule, with SIMBAD-clean rows labelled SIMBAD-CLEAN-NED-NOT-CHECKED."%(nunk,summ.get("DQ90","NA"),summ.get("pool_pre","NA"),str(disp_counts)))
F.append(""); F.append(unk_lines()); F.append("")
F.append("## Funnel, controls, planted test")
F.append(""); F.append("```"); F.append(mlog.strip()); F.append("```"); F.append("")
F.append("## Disposition log (SIMBAD/NED canaries and cones, Skydex)")
F.append(""); F.append("```"); F.append(klog.strip()[:8000]); F.append("```"); F.append("")
F.append("## Not checked / failed / limits")
F.append("")
F.append("- Supporting-table coverage (Amendments A9/A10): ap_class fetched for 12,000 of 20,317 DQ90 ids (sorted-id offsets >=12000 NOT CHECKED after deterministic AIP IN-list failures; those ids are AP-MISSING here and cannot headline); galaxy_candidates and vari_agn by-id tables NOT CHECKED (probe chunk failed at AIP submit, Amendment A10) — GAL-PRESENT/VARIAGN-PRESENT columns are absent, never passed.")
F.append("- Pixel/latent test NOT RUN: every row rests on Gaia catalogue positions propagated to the Roman epoch plus multi-exposure Roman master aggregates (n_good/ndate/snr/sharp/ext recorded per row); no single-epoch or single-visit claim is made.")
F.append("- Roman 1087 F146 only: no Roman colour gate exists in S1 (Gaia bp_rp and G vs F146 are characterised, never cut post-hoc); per-epoch 1087 variability is kepvar4 scope and is not re-claimed. PS1-anchored master limit stated in RULES.md.")
F.append("- Fresh SIMBAD/NED cones cover only the frozen top-60 of the pre-disposition pool (ranked probQ desc, sep asc, G asc); pool rows beyond 60 are SIMBAD/NED-NOT-CHECKED and cannot be headline.")
F.append("- Supporting-table failures are NOT CHECKED per query in raw/tap_log.txt; partial ap_class coverage is labelled per row (AP-MISSING/AP-NOT-CHECKED) and such rows cannot be headline.")
F.append("- Tiles failing after retries are NOT CHECKED tiles (logged in tap_log.txt); tile geometry was not changed to recover them.")
F.append("- No redshift is measured; redshift_qsoc values in headline rows are DR4 catalogue provenance only.")
F.append("- Full per-row tables (matched_all.csv, candidates_dq90.csv, headline_pool_pre.csv) live in work/ and are rebuilt by the staged scripts; tables_bundle.txt carries the pool/disposition tables (truncated at 60 rows only if the file-limit truncation stated there triggered) plus the query-cache manifest.")
F.append("")
open(os.path.join(SKY,ID+".md"),"w").write("\n".join(F)+"\n")
print("entry written unknowns=%d staged=%d"%(nunk,len(staged)))
for fn in staged: print(" ",fn,os.path.getsize(os.path.join(ATT,fn)))
