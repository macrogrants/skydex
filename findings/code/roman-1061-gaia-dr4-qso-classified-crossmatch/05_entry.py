import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import glob, shutil, json
import pandas as pd, numpy as np
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..")); ID="roman-1061-gaia-dr4-qso-classified-crossmatch"
CODE=os.path.join(ROOT,"code/muse_gaiadr41061qso"); WORK=os.path.join(ROOT,"work/muse_gaiadr41061qso")
SKY=os.path.join(ROOT,"skydex/muse_gaiadr41061qso"); ATT=os.path.join(SKY,"attach"); os.makedirs(ATT,exist_ok=True)
def rd(p,d=""):
    try: return open(p).read()
    except Exception: return d
def load(fn):
    p=os.path.join(WORK,fn)
    if not os.path.exists(p) or os.path.getsize(p)<=1: return pd.DataFrame()
    try: return pd.read_csv(p,dtype={"source_id":str})
    except Exception: return pd.DataFrame()
mlog=rd(os.path.join(WORK,"02_match.log.txt"),"02 MISSING"); klog=rd(os.path.join(WORK,"known_log.txt"),"known MISSING")
taplog=rd(os.path.join(ROOT,"work/muse_gaiadr41061qso/raw/tap_log.txt"),"taplog MISSING")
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
man=["### query cache manifest (work/muse_gaiadr41061qso/raw/) - every TAP cache file"]
for p in sorted(glob.glob(os.path.join(WORK,"raw","*"))):
    if p.endswith(".adql.txt"): continue
    nr=""
    if p.endswith(".csv"):
        try: nr=" rows=%d"%(sum(1 for _ in open(p))-1)
        except Exception: pass
    man.append("%s bytes=%d%s"%(os.path.basename(p),os.path.getsize(p),nr))
parts.append("\n".join(man))
parts.append("### rebuild note\nFull per-row tables matched_all.csv (all DSC tile-union rows), candidates_dq90.csv and headline_pool_pre.csv are rebuilt by 02_match.py from the cached TAP tiles named in the manifest above and are not staged verbatim (500KB per-file staging limit); 03_known.py rebuilds pool_with_disposition.csv and unknowns_final.csv.")
open(os.path.join(ATT,"tables_bundle.txt"),"w").write("\n".join(parts)+"\n")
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
        out.append("- sid=%s RA=%.6f Dec=%+.6f probQ=%.4f probG=%.4f apQ=%s apG=%s apStar=%s Gmag=%s bp_rp=%s z_qsoc=%s(zprob=%s) pm=(%s,%s) D_ZERO=%s parallax=%s(poe=%s) ruwe=%s Roman F158=%s snr158=%s sep=%.3fas c062_158=%s in_spec_headline=%s in_spec_any=%s SIMBAD[%s] NED[%s]"%(
            r.source_id,float(r.roman_ra),float(r.roman_dec),float(r.classprob_dsc_combmod_quasar),float(r.classprob_dsc_combmod_galaxy),
            fmt(r.get("ap_probQ"),3),fmt(r.get("ap_probG"),3),fmt(r.get("ap_probStar"),3),fmt(r.get("phot_g_mean_mag")),fmt(r.get("bp_rp"),3),
            fmt(r.get("redshift_qsoc"),3),fmt(r.get("redshift_qsoc_prob"),3),fmt(r.get("pmra"),3),fmt(r.get("pmdec"),3),fmt(r.get("D_ZERO")),
            fmt(r.get("parallax"),3),fmt(r.get("parallax_over_error")),fmt(r.get("ruwe")),
            fmt(r.get("m158")),fmt(r.get("snr158"),1),float(r.roman_sep),fmt(r.get("c062_158"),3),r.get("in_spec_headline",""),r.get("in_spec_any",""),
            r.get("simbad","NOT CHECKED"),r.get("ned","NOT CHECKED")))
    return "\n".join(out)
nunk=len(unk)
disp_counts=pool.disposition.value_counts().to_dict() if len(pool) and "disposition" in pool else {}
files_yaml=[]
for fn in staged:
    path="findings/assets/%s/%s"%(ID,fn) if fn.endswith(".png") else "findings/code/%s/%s"%(ID,fn)
    files_yaml.append("    - path: %s\n      label: \"staged file %s\""%(path,fn))
claim=("Catalogue cross-identification only; no AGN or redshift is claimed by this search beyond DR4 DSC tier labels plus the frozen gates in RULES.md (frozen 2026-12-14 before cone counts). Primary gaiadr4.qso_candidates JOIN gaia_source over 1061-cone TAP tiles (r=0.42deg tiles on a 0.6deg grid clipped to 1.3deg of 52.67917,-52.53056; ESA sync with the frozen AIP partner-tap fallback, canaries and failures cached and logged): DQ90 = classprob_dsc_combmod_quasar>=0.9 and exceeds galaxy. Headline UNKNOWN-OBJECTS further require ap_class agreement, a <=1.0arcsec ROMAN-POINT Roman 1061 compactgal counterpart (ext_f158==0, fwhm_f158<=0.6, snr158>=10, finite F158; sample finite m158 snr158>=5 with 1arcsec dedupe, epoch 2026.82), proper motion consistent with zero (D_ZERO<3), not foreground-parallax, ruwe not >1.4, not in any muse_gaiadr41061spec headline/unknown table on disk at runtime (concurrent sibling, prob>=0.5 plus redshift gates; overlap reported per row and the coordinator must re-scan its final tables), fresh SIMBAD and NED 10arcsec cones both checked clean within 10arcsec (top-60 cap ranked probQ desc; if NED is down rows are SIMBAD-CLEAN-NED-NOT-CHECKED, never uncatalogued), and no Skydex hit <=5arcsec. Shifted +60arcsec controls and a 20-point planted test are in 02_match.log.txt. Per-row tables, funnel, disposition log and the full query-cache manifest are in tables_bundle.txt; figures fig_sky.png, fig_pmplane.png and fig_cmd.png are attached. Staged files are this entry plus every file under reproduce.files (code copies, RULES.md, run_all.sh, tables_bundle.txt including the query-cache manifest, three PNG figures).")
F=[]
F.append("---"); F.append("id: %s"%ID)
F.append("name: \"Gaia DR4 DSC/AP-class QSO-classified sources in the 1061 cone cross-matched to Roman 1061\"")
F.append("short_description: \"DR4 DSC/AP QSO tiers in 1061 cone x Roman compactgal, shifted controls, dispositioned pool\"")
F.append("claim: \"%s\""%claim)
F.append("claim_type: measurement"); F.append("status: candidate"); F.append("kind: gaia-dr4-qso-classified-1061-crossmatch"); F.append("moving: false")
if nunk>=2: F.append("batch_count: %d"%nunk)
F.append("discoverer: \"@pmcao, Anna Cao, Alex Cao\""); F.append("discovered_date: \"2026-12-14\"")
F.append("coords:"); F.append("  ra_deg: null"); F.append("  dec_deg: null"); F.append("  epoch_mjd: null")
F.append("credit:")
F.append("  observed_by: \"Nancy Grace Roman Space Telescope WFI commissioning program 1061 (compactgal master); Gaia DR4 TAP ESA sync with AIP partner fallback (gaia_source/qso_candidates/ap_class/galaxy_candidates/vari_agn), read-only sequential queries\"")
F.append("  found_by: \"@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)\"")
F.append("  measured_by: \"@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products\"")
F.append("data:"); F.append("  survey: Roman commissioning + Gaia DR4"); F.append("  release: First public Roman commissioning release; Gaia DR4 (2026-12)")
F.append("images:"); F.append("  cutouts: []"); F.append("  figure: findings/assets/%s/fig_sky.png"%ID)
F.append("  figure_caption: \"DR4 DSC DQ90 sources in the 1061 cone: Roman-matched vs unmatched, headline pool circled, UNKNOWN final starred (counts in tables_bundle.txt).\"")
F.append("reproduce:"); F.append("  command: \"sh findings/code/%s/run_all.sh\""%ID); F.append("  files:"); F.extend(files_yaml)
F.append("  data_inputs: \"Gaia DR4 TAP sequential read-only ESA sync with AIP partner fallback (UA sky-gaiadr41061qso/1.0, caches in tables_bundle.txt manifest); on-disk Roman 1061 compactgal master read-only; Harvard SIMBAD (CDS fallback) and NED TAP fresh cones (top-60 cap); Skydex match.py no rebuild\"")
F.append("viewer: figure"); F.append("---"); F.append("")
F.append("## Headline: UNKNOWN-OBJECTS table (frozen definition)")
F.append("")
F.append("Headline unknowns n=%d (DQ90 cone n=%s; pre-disposition pool n=%s; pool dispositions %s). Wording is DR4 DSC-QSO-classified candidate in the 1061 cone (unconfirmed); no AGN/redshift beyond the DR4 tier + gates stated in RULES.md. Distinct scope from muse_gaiadr4qsolmc (same recipe, LMC cone), muse_gaiadr4kepqso (same recipe, Kepler tile), muse_gaiadr41061xp (AP-XP stellar classes in this cone) and the concurrent muse_gaiadr41061spec (prob>=0.5 plus finite-redshift headline gates in this cone; runtime overlap guard and per-row overlap columns in 02_match.log.txt). If NED was down, no row can be UNCATALOGUED-CANDIDATE here and n=0 by the frozen honesty rule, with SIMBAD-clean rows labelled SIMBAD-CLEAN-NED-NOT-CHECKED."%(nunk,summ.get("DQ90","NA"),summ.get("pool_pre","NA"),str(disp_counts)))
F.append(""); F.append(unk_lines()); F.append("")
F.append("## Funnel, controls, planted test")
F.append(""); F.append("```"); F.append(mlog.strip()); F.append("```"); F.append("")
F.append("## Disposition log (SIMBAD/NED canaries and cones, Skydex)")
F.append(""); F.append("```"); F.append(klog.strip()[:8000]); F.append("```"); F.append("")
F.append("## Not checked / failed / limits")
F.append("")
F.append("- Pixel/latent test NOT RUN: every row rests on Gaia catalogue positions propagated to epoch 2026.82 plus multi-exposure compactgal master aggregates (snr158/fwhm/ext/colours recorded per row); no single-epoch or single-visit claim is made, so the predecessor-exposure latent test is inapplicable as frozen.")
F.append("- No Roman colour gate and no epoch-variability gate (Gaia bp_rp and Roman F062/F158/F213 colours are characterised per row, never cut post-hoc; 1061 is a single-visit field in this master and per-epoch 1061 variability is muse_1061varnative scope, NOT CHECKED here). No magnitude-range cut is frozen; Roman saturation is characterised only by the per-row m158/snr158 values.")
F.append("- Spec dedupe is a runtime scan (timestamped in 02_match.log.txt) against the concurrent muse_gaiadr41061spec tables; if that agent had not yet written headline/unknown tables, the guard reads no prior spec headline on disk at runtime and the coordinator must re-scan its final tables before any PR.")
F.append("- Fresh SIMBAD/NED cones cover only the frozen top-60 of the pre-disposition pool (ranked probQ desc, sep asc, G asc); pool rows beyond 60 are SIMBAD/NED-NOT-CHECKED and cannot be headline.")
F.append("- Supporting-table failures are NOT CHECKED per query in raw/tap_log.txt; partial ap_class coverage is labelled per row (AP-MISSING/AP-NOT-CHECKED) and such rows cannot be headline.")
F.append("- Tiles failing after retries are NOT CHECKED tiles (logged in tap_log.txt); tile geometry was not changed to recover them.")
F.append("- No redshift is measured; redshift_qsoc values in headline rows are DR4 catalogue provenance only.")
F.append("- Full per-row tables (matched_all.csv, candidates_dq90.csv, headline_pool_pre.csv) live in work/ and are rebuilt by the staged scripts; tables_bundle.txt carries the pool/disposition tables (truncated at 60 rows only if the file-limit truncation stated there triggered) plus the query-cache manifest.")
F.append("")
open(os.path.join(SKY,ID+".md"),"w").write("\n".join(F)+"\n")
print("entry written unknowns=%d staged=%d"%(nunk,len(staged)))
for fn in staged: print(" ",fn,os.path.getsize(os.path.join(ATT,fn)))
