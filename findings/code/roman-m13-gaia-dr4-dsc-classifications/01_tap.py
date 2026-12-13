import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import io, time, datetime, sys
import numpy as np, pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
RAW=os.path.join(ROOT,"work/muse_m13apclass/raw"); os.makedirs(RAW,exist_ok=True)
LOG=os.path.join(RAW,"tap_log.txt")
if not os.path.exists(LOG): open(LOG,"w").close()
TAP="https://gea.esac.esa.int/tap-server/tap/sync"; HDR={"User-Agent":"sky-m13apclass/1.0 public-data research read-only TAP"}
Q=chr(39); failures=[]
def log(m):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+m
    print(line,flush=True)
    with open(LOG,"a") as f: f.write(line+"\n")
def tap(name,adql,tries=4,timeout=240,resume=True):
    out=os.path.join(RAW,name+".csv")
    if resume and os.path.exists(out):
        try:
            df=pd.read_csv(out,dtype={"source_id":str}); log("%s EXISTS(n cached) n=%d"%(name,len(df))); return df
        except Exception: pass
    with open(os.path.join(RAW,name+".adql.txt"),"w") as f: f.write(adql+"\n")
    last="not attempted"
    for a in range(tries):
        try:
            r=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",MAXREC="500000",QUERY=adql),headers=HDR,timeout=timeout)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                last="FAILED HTTP %d head=%r"%(r.status_code,r.text[:200]); log(name+" :: "+last)
            else:
                df=pd.read_csv(io.StringIO(r.text),dtype={"source_id":str}); df.to_csv(out,index=False)
                log("%s OK n=%d cols=%s"%(name,len(df),",".join(map(str,df.columns[:40])))); return df
        except Exception as e:
            last="FAILED %s %s"%(type(e).__name__,e); log(name+" :: "+last)
        time.sleep(4*(a+1))
    log(name+" NOT_CHECKED "+last); failures.append(name); return None
# ---- schema inventory first
t=tap("tap_schema_tables",f"SELECT table_name,schema_name FROM TAP_SCHEMA.tables WHERE schema_name={Q}gaiadr4{Q} ORDER BY table_name",resume=False)
need=["gaiadr4.gaia_source","gaiadr4.ap_class","gaiadr4.qso_candidates","gaiadr4.galaxy_candidates"]
schema_cols={}
if t is not None:
    names=t.table_name.astype(str).tolist(); log("SCHEMA tables n=%d need=%s"%(len(names),{k:(k in names) for k in need}))
    if not all(k in names for k in need): log("SCHEMA MISSING required table(s) -> affected table NOT CHECKED"); 
else:
    log("SCHEMA tables query failed"); sys.exit(2)
for tb in ["gaia_source","ap_class","qso_candidates","galaxy_candidates"]:
    d=tap("tap_schema_columns_"+tb,f"SELECT column_name,datatype,description FROM TAP_SCHEMA.columns WHERE table_name={Q}gaiadr4.{tb}{Q} ORDER BY column_name",resume=False)
    if d is not None:
        schema_cols[tb]=[str(x) for x in d.column_name]; log("COLUMNS %s (%d): %s"%(tb,len(schema_cols[tb]),",".join(schema_cols[tb])))
# ---- canaries
GSEL="g.source_id,g.ra,g.dec,g.ref_epoch,g.pmra,g.pmdec,g.pmra_error,g.pmdec_error,g.parallax,g.parallax_error,g.phot_g_mean_mag,g.phot_bp_mean_mag,g.phot_rp_mean_mag,g.bp_rp,g.ruwe,g.ra_error,g.dec_error"
GSALIAS="g.classprob_dsc_combmod_quasar AS gs_probQ,g.classprob_dsc_combmod_galaxy AS gs_probG,g.classprob_dsc_combmod_star AS gs_probS"
def joinq(where): return f"SELECT {GSEL},{GSALIAS},q.classprob_dsc_combmod_quasar AS q_probQ,q.classprob_dsc_combmod_galaxy AS q_probG FROM gaiadr4.gaia_source AS g JOIN gaiadr4.qso_candidates AS q ON g.source_id=q.source_id WHERE "+where
c=tap("canary_3c273_qso",joinq(f"1=CONTAINS(POINT({Q}ICRS{Q},g.ra,g.dec),CIRCLE({Q}ICRS{Q},187.277,2.052,0.1))"),resume=False)
canary_ok=False
if c is not None and len(c):
    c.columns=[str(x).lower() for x in c.columns]  # TAP returns aliases lowercased
    probcol="q_probq" if "q_probq" in c.columns else ("gs_probq" if "gs_probq" in c.columns else None)
    hh=c[pd.to_numeric(c[probcol],errors="coerce")>=0.5] if probcol else pd.DataFrame()
    canary_ok=len(hh)>0
    log("K1 3C273 qso n=%d probcol=%s probQ>=0.5 n=%d pass=%s"%(len(c),probcol,len(hh),canary_ok))
    if len(hh):
        ids=hh.source_id.astype(str).tolist()[:20]
        tap("canary_apclass_byid","SELECT source_id,classprob_dsc_combmod_quasar,classprob_dsc_combmod_galaxy,classprob_dsc_combmod_star,classlabel_dsc_joint FROM gaiadr4.ap_class WHERE source_id IN ("+",".join(ids)+")",resume=False)
else:
    log("K1 FAILED/EMPTY")
b=tap("canary_barnard","SELECT TOP 20 source_id,ra,dec,pmra,pmdec,phot_g_mean_mag FROM gaiadr4.gaia_source WHERE ABS(pmdec)>5000 AND 1=CONTAINS(POINT("+Q+"ICRS"+Q+",ra,dec),CIRCLE("+Q+"ICRS"+Q+",269.454,4.734,0.2))",resume=False)
if b is not None and len(b):
    pm=np.hypot(pd.to_numeric(b.pmra,errors="coerce"),pd.to_numeric(b.pmdec,errors="coerce"))
    log("K3 Barnard max|PM|=%.1f pass=%s"%(np.nanmax(pm),bool(np.nanmax(pm)>1000)))
else:
    log("K3 FAILED")
# ---- cone queries (same 4 tiles as gaiadr4m13)
CRA,CDEC=250.4218,36.4599
def tiles():
    dra=0.25/max(np.cos(np.radians(CDEC)),0.05)
    return [(CRA+dx*dra,CDEC+dy*0.25) for dx in (-1,1) for dy in (-1,1)]
def sep_deg(ra,dec):
    return np.hypot((np.asarray(ra)-CRA)*np.cos(np.radians(CDEC)),np.asarray(dec)-CDEC)
def cone(tag,table,extra_sel):
    parts=[]
    for i,(ta,td) in enumerate(tiles()):
        adql=f"SELECT {GSEL},{GSALIAS},{extra_sel} FROM gaiadr4.gaia_source AS g JOIN gaiadr4.{table} AS s ON g.source_id=s.source_id WHERE 1=CONTAINS(POINT({Q}ICRS{Q},g.ra,g.dec),CIRCLE({Q}ICRS{Q},{ta:.5f},{td:.5f},0.50))"
        df=tap(f"{tag}_{i}",adql)
        if df is not None and len(df): parts.append(df)
        elif df is None: failures.append(f"{tag}_{i}")
    if not parts: log(f"{tag} ALL TILES FAILED -> NOT CHECKED"); return None
    M=pd.concat(parts,ignore_index=True).drop_duplicates("source_id")
    M=M[sep_deg(M.ra.values.astype(float),M.dec.values.astype(float))<=0.75].copy()
    M.to_csv(os.path.join(RAW,tag+"_m13cone.csv"),index=False)
    log(f"{tag} TOTAL unique r<=0.75 n={len(M)}")
    return M
# qso candidates columns (verify vs schema, drop absent with log)
qwant=["classprob_dsc_combmod_quasar","classprob_dsc_combmod_galaxy","classlabel_dsc_joint","redshift_qsoc","redshift_qsoc_lower","redshift_qsoc_upper","redshift_qsoc_prob","redshiftalt_qsoc","vari_agn_membership_score","qso_variability","non_qso_variability","fractional_variability_g","host_galaxy_detected","flags_dsc"]
qhave=[c for c in qwant if c in schema_cols.get("qso_candidates",qwant)]
log("qso_candidates selected cols=%s missing=%s"%(qhave,[c for c in qwant if c not in qhave]))
cone("qso","qso_candidates",",".join("s."+c+" AS q_"+c for c in qhave))
# galaxy candidates: dynamic from schema
gwant=["classprob_dsc_combmod_galaxy","classprob_dsc_combmod_quasar","classprob_dsc_combmod_star","classlabel_dsc_joint","redshift_ugc"]
gcols=schema_cols.get("galaxy_candidates",gwant)
ghave=[c for c in gwant if c in gcols]
if not ghave:
    extra=[c for c in gcols if c.startswith("classprob") or c.startswith("redshift") or "label" in c]
    ghave=extra[:20]
log("galaxy_candidates selected cols=%s (schema n=%d)"%(ghave,len(gcols)))
if ghave: cone("galcand","galaxy_candidates",",".join("s."+c+" AS gc_"+c for c in ghave))
else: log("galaxy_candidates no selectable cols -> NOT CHECKED")
# ap_class: dynamic classprob/label cols from schema
acols=schema_cols.get("ap_class",[])
asubmit=[c for c in acols if c.startswith("classprob") or c in ("classlabel_dsc_joint",)]
if not asubmit: asubmit=["classprob_dsc_combmod_quasar","classprob_dsc_combmod_galaxy","classprob_dsc_combmod_star","classlabel_dsc_joint"]
log("ap_class selected cols=%s (schema n=%d)"%(asubmit,len(acols)))
cone("apclass","ap_class",",".join("s."+c+" AS ap_"+c for c in asubmit))
log("TAP01 DONE failures=%s canary_ok=%s"%(failures if failures else "none",canary_ok))
if failures: log("FAILED queries (NOT CHECKED tiles/tables): %s"%failures)
