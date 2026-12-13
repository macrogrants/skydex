import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Gaia DR4 vari_agn TAP queries (frozen RULES 2026-12-13). Sequential, cached, tiled boxes.
import io, time, datetime, sys
import pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..")); RAW=os.path.join(ROOT,"work/muse_gaiadr4agnvar/raw"); os.makedirs(RAW,exist_ok=True)
LOG=os.path.join(RAW,"tap_log.txt"); open(LOG,"w").close()
TAP="https://gea.esac.esa.int/tap-server/tap/sync"; HDR={"User-Agent":"sky-gaiadr4agnvar/1.0"}
def log(m):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+m
    print(line,flush=True)
    with open(LOG,"a") as f: f.write(line+"\n")
def tap(name,adql,tries=3,timeout=240):
    with open(os.path.join(RAW,name+".adql.txt"),"w") as f: f.write(adql+"\n")
    last="FAILED not attempted"
    for a in range(tries):
        try:
            r=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",MAXREC="500000",QUERY=adql),headers=HDR,timeout=timeout)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                last="FAILED HTTP %d head=%r"%(r.status_code,r.text[:200]); log(name+" :: "+last)
            else:
                df=pd.read_csv(io.StringIO(r.text),dtype={"source_id":str})
                df.to_csv(os.path.join(RAW,name+".csv"),index=False)
                log("%s OK n=%d"%(name,len(df))); return df
        except Exception as e:
            last="FAILED %r"%e; log(name+" :: "+last)
        time.sleep(5*(a+1)*(a+1))
    log(name+" "+last+" :: NOT CHECKED"); return None

VAL="v.source_id,v.qso_variability,v.non_qso_variability,v.anderson_darling,v.beyond1std,v.eta_e,v.fractional_variability_g,v.fraction_obs_near_median_mag,v.g_skew,v.half_range_g,v.linear_trend,v.max_deviation_over_median_mag,v.max_slope,v.mean_variance,v.pair_slope_trend,v.range_cumulative_sum,v.ratio_mid20,v.ratio_mid35,v.ratio_mid50,v.ratio_mid65,v.ratio_mid80,v.solution_id,v.stetson_k,v.stetson_l,v.structure_function_index,v.structure_function_index_scatter,v.trimmed_range_over_median_flux"
GSEL="g.source_id,g.ra,g.dec,g.ref_epoch,g.pmra,g.pmdec,g.parallax,g.phot_g_mean_mag,g.bp_rp,g.ruwe"
def join_query(where):
    return ("SELECT "+GSEL+","+VAL+" FROM gaiadr4.gaia_source AS g JOIN gaiadr4.vari_agn AS v "
            "ON g.source_id=v.source_id WHERE "+where)

# --- canaries ---
t=tap("canary_schema_tables","SELECT table_name FROM TAP_SCHEMA.tables WHERE schema_name='gaiadr4'")
if t is not None:
    names=t.table_name.astype(str).tolist()
    log("CANARY gaiadr4 tables n=%d vari_agn=%s vari_summary=%s"%(len(names),"gaiadr4.vari_agn" in names,"gaiadr4.vari_summary" in names))
tap("canary_cols_vari_agn","SELECT column_name,datatype,unit,description FROM TAP_SCHEMA.columns WHERE table_name='gaiadr4.vari_agn' ORDER BY column_name")
tap("canary_cols_gaia_source","SELECT column_name,datatype,unit,description FROM TAP_SCHEMA.columns WHERE table_name='gaiadr4.gaia_source' ORDER BY column_name")
c=tap("canary_3c273_variagn",join_query("1=CONTAINS(POINT('ICRS',g.ra,g.dec),CIRCLE('ICRS',187.277,2.052,0.1))"))
if c is None:
    log("CANARY 3C273 FAILED - main queries still attempted tilewise and recorded per tile")
elif len(c)==0:
    log("CANARY 3C273 vari_agn cone returned 0 rows (recorded; path itself responded)")

# --- main fields: CIRCLE tiles inside frozen boxes (Amendment A1) ---
BOXES={"pfac1084":(262.0,266.0,72.5,73.7),"cosmos1049":(149.0,153.0,1.5,3.0),"edfs1062":(57.5,60.5,-49.8,-48.2)}
for field,(ra0,ra1,de0,de1) in BOXES.items():
    parts=[]; ntiles=0; nok=0
    cracent=[ra0+0.25+i*0.5 for i in range(int((ra1-ra0)/0.5))]
    cdeccent=sorted(set([de0+0.25+i*0.5 for i in range(int((de1-de0)/0.5)+2) if de0+0.25+i*0.5<de1]+[de1-0.25]))
    for cra in cracent:
        for cdec in cdeccent:
            if cdec>de1: continue
            ntiles+=1
            nm="ctile_%s_ra%.2f_dec%.2f"%(field,cra,cdec)
            df=tap(nm.replace(".","p").replace("-","m"),join_query("1=CONTAINS(POINT('ICRS',g.ra,g.dec),CIRCLE('ICRS',%r,%r,0.36))"%(cra,cdec)),tries=2)
            if df is not None:
                nok+=1
                if len(df): parts.append(df)
    log("FIELD %s tiles ok %d/%d"%(field,nok,ntiles))
    if parts:
        m=pd.concat(parts).drop_duplicates(subset=["source_id"])
        m=m[(m.ra>=ra0)&(m.ra<=ra1)&(m.dec>=de0)&(m.dec<=de1)]
        m.to_csv(os.path.join(RAW,"variagn_%s.csv"%field),index=False)
        log("FIELD %s dedup+clipped n=%d tiles_ok=%d/%d"%(field,len(m),nok,ntiles))
    else:
        log("FIELD %s ALL TILES FAILED :: NOT CHECKED"%field)
# LMC cone (single CIRCLE query, varlmc-proven)
df=tap("variagn_lmc1018cone",join_query("1=CONTAINS(POINT('ICRS',g.ra,g.dec),CIRCLE('ICRS',80.2826,-69.4822,0.65))"))
log("LMC cone done n=%s"%(None if df is None else len(df)))
# --- by-id qso_candidates membership/probabilities for union of matched ids later (02 may add) ---
ids=set()
for field in list(BOXES)+["lmc1018cone"]:
    p=os.path.join(RAW,"variagn_%s.csv"%field)
    if os.path.exists(p):
        try: ids.update(pd.read_csv(p,dtype={"source_id":str}).source_id.astype(str).tolist())
        except Exception: pass
log("union vari_agn ids n=%d"%len(ids))
ids=sorted(ids); parts=[]
for i in range(0,len(ids),100):
    chunk=ids[i:i+100]
    q=("SELECT source_id,vari_agn_membership_score,classprob_dsc_combmod_quasar,classprob_dsc_combmod_galaxy,classlabel_dsc_joint "
       "FROM gaiadr4.qso_candidates WHERE source_id IN ("+",".join(chunk)+")")
    df=tap("qsocand_byid_%04d"%i,q)
    if df is not None and len(df): parts.append(df)
if parts:
    m=pd.concat(parts).drop_duplicates(subset=["source_id"])
    m.to_csv(os.path.join(RAW,"qsocand_byid_all.csv"),index=False)
    log("qsocand by-id union n=%d"%len(m))
else:
    log("qsocand by-id ALL FAILED :: T_STRONG NOT CHECKED")
log("TAP DONE")
