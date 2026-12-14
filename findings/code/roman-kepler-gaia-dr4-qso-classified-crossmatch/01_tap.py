import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Gaia DR4 primary DSC qso_candidates TAP x Kepler tile (frozen RULES + A1/A4). Sequential, cached.
# Transport pattern copied from sibling muse_gaiadr41061xp/taplib.py (Amendment A4 there /
# muse_gaiadr4eclipticxp A2): ESA sync first, switch once to AIP partner async TAP on an
# ESA non-CSV/failed response, one endpoint per run, switch logged.
import io, time, datetime
import pandas as pd, requests, numpy as np
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..")); RAW=os.path.join(ROOT,"work/muse_gaiadr4kepqso/raw"); os.makedirs(RAW,exist_ok=True)
LOG=os.path.join(RAW,"tap_log.txt")
if not os.path.exists(LOG): open(LOG,"w").close()
ESA="https://gea.esac.esa.int/tap-server/tap/sync"
AIP="https://gaia.aip.de/tap/async"
HDR={"User-Agent":"sky-gaiadr4kepqso/1.0"}
_S=requests.Session(); _S.headers.update(HDR)
MODE=[None]
QC=chr(39)
def log(m):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+m
    print(line,flush=True)
    with open(LOG,"a") as f: f.write(line+"\n")
def _is_csv200(r):
    body=(r.text or "").strip()
    return r.status_code==200 and body and not body.startswith("<") and "html" not in (r.headers.get("Content-Type") or "").lower()
def _esa(q):
    try:
        r=_S.post(ESA,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",MAXREC="500000",QUERY=q),headers=HDR,timeout=600)
        if _is_csv200(r):
            time.sleep(0.6); return r.text
        log("ESA TAP http %d non-CSV head: %r"%(r.status_code,r.text[:160]))
    except Exception as e:
        log("ESA TAP err: %r"%e)
    return None
def _aip(q):
    try:
        r=_S.post(AIP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",PHASE="RUN",MAXREC="500000",QUERY=q),headers=HDR,timeout=180,allow_redirects=False)
        job=r.headers.get("Location")
        if r.status_code not in (200,303) or not job:
            log("AIP TAP submit http %d: %r"%(r.status_code,r.text[:200])); return None
        for _ in range(180):
            time.sleep(2)
            g=_S.get(job,timeout=180)
            if "COMPLETED" in g.text: break
            if "ERROR" in g.text or "ABORTED" in g.text:
                log("AIP TAP job ERROR: %r"%g.text[:300]); return None
        else:
            log("AIP TAP job timeout after 360s poll"); return None
        res=job.rstrip("/")+"/results/result"
        g=_S.get(res,params={"FORMAT":"csv"},timeout=600)
        if _is_csv200(g):
            time.sleep(0.6); return g.text
        log("AIP TAP result http %d: %r"%(g.status_code,g.text[:200]))
    except Exception as e:
        log("AIP TAP err: %r"%e)
    return None
def tap(name,adql,tries=4):
    out=os.path.join(RAW,name+".csv")
    if os.path.exists(out) and os.path.getsize(out)>10:
        try:
            df=pd.read_csv(out,dtype={"source_id":str}); log("%s EXISTS reuse n=%d"%(name,len(df))); return df
        except Exception: pass
    open(os.path.join(RAW,name+".adql.txt"),"w").write(adql+"\n")
    for k in range(tries):
        txt=None
        if MODE[0]!="aip":
            txt=_esa(adql)
            if txt is not None:
                if MODE[0] is None: log("TAP endpoint: ESA sync")
                MODE[0]="esa"
            else:
                MODE[0]="aip"; log("TAP endpoint: ESA unavailable, switching to AIP partner async TAP (Amendment A4)")
        if txt is None: txt=_aip(adql)
        if txt is not None:
            try:
                df=pd.read_csv(io.StringIO(txt),dtype={"source_id":str})
            except Exception as e:
                log(name+" parse err %r"%e); df=None
            if df is not None:
                df.to_csv(out,index=False); log("%s OK n=%d via %s"%(name,len(df),MODE[0])); return df
        log("%s try%d failed"%(name,k))
        if k<tries-1: time.sleep([5,20,45,90][min(k,3)])
    log(name+" FAILED :: NOT CHECKED"); return None

GSEL=("g.source_id,g.ra,g.dec,g.ref_epoch,g.pmra,g.pmdec,g.pmra_error,g.pmdec_error,"
      "g.parallax,g.parallax_error,g.phot_g_mean_mag,g.phot_bp_mean_mag,g.phot_rp_mean_mag,g.bp_rp,g.ruwe,g.ra_error,g.dec_error")
VSEL=("v.classprob_dsc_combmod_quasar,v.classprob_dsc_combmod_galaxy,v.classlabel_dsc_joint,"
      "v.redshift_qsoc,v.redshift_qsoc_lower,v.redshift_qsoc_upper,v.redshift_qsoc_prob,v.redshiftalt_qsoc,"
      "v.vari_agn_membership_score,v.qso_variability,v.non_qso_variability,v.fractional_variability_g,"
      "v.host_galaxy_detected,v.flags_dsc")
def joinq(where):
    return "SELECT "+GSEL+","+VSEL+" FROM gaiadr4.gaia_source AS g JOIN gaiadr4.qso_candidates AS v ON g.source_id=v.source_id WHERE "+where
def empty_exit(msg):
    log(msg+" :: Gaia DSC counts NOT CHECKED (no tile query sent/trusted)")
    hdr="source_id,ra,dec,ref_epoch,pmra,pmdec,pmra_error,pmdec_error,parallax,parallax_error,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,bp_rp,ruwe,ra_error,dec_error,classprob_dsc_combmod_quasar,classprob_dsc_combmod_galaxy,classlabel_dsc_joint,redshift_qsoc,redshift_qsoc_lower,redshift_qsoc_upper,redshift_qsoc_prob,redshiftalt_qsoc,vari_agn_membership_score,qso_variability,non_qso_variability,fractional_variability_g,host_galaxy_detected,flags_dsc"
    open(os.path.join(RAW,"qso_tileunion.csv"),"w").write(hdr+"\n")
    log("TAP DONE (NOT CHECKED path)"); raise SystemExit(0)
# --- canaries (before any main count) ---
t=tap("canary_schema_tables","SELECT table_name FROM TAP_SCHEMA.tables WHERE schema_name="+QC+"gaiadr4"+QC)
if t is not None:
    names=t.table_name.astype(str).tolist()
    log("CANARY gaiadr4 tables n=%d gaia_source=%s qso_candidates=%s galaxy_candidates=%s ap_class=%s vari_agn=%s"%(
        len(names),"gaiadr4.gaia_source" in names,"gaiadr4.qso_candidates" in names,
        "gaiadr4.galaxy_candidates" in names,"gaiadr4.ap_class" in names,"gaiadr4.vari_agn" in names))
tap("canary_cols_qso_candidates","SELECT column_name,datatype,unit,description FROM TAP_SCHEMA.columns WHERE table_name="+QC+"gaiadr4.qso_candidates"+QC+" ORDER BY column_name")
tap("canary_cols_ap_class","SELECT column_name,datatype,unit,description FROM TAP_SCHEMA.columns WHERE table_name="+QC+"gaiadr4.ap_class"+QC+" ORDER BY column_name")
c=tap("canary_3c273_qso",joinq("1=CONTAINS(POINT("+QC+"ICRS"+QC+",g.ra,g.dec),CIRCLE("+QC+"ICRS"+QC+",187.277,2.052,0.1))"))
if c is None or len(c)==0: empty_exit("CANARY 3C273 cone failed/empty via %s"%MODE[0])
pq=pd.to_numeric(c.get("classprob_dsc_combmod_quasar"),errors="coerce")
log("CANARY 3C273 qso rows=%d probQ>=0.5 n=%d via %s"%(len(c),int((pq>=0.5).sum()),MODE[0]))
# identical-row gate vs ESA-recorded sibling caches (Amendment A4)
def identical_check(newdf,refpath,idcol="source_id"):
    try:
        ref=pd.read_csv(refpath,dtype={"source_id":str})
    except Exception as e:
        log("IDENTICAL canary reference %s unreadable %r :: FAIL"%os.path.basename(refpath),e); return False
    newdf=newdf.copy(); newdf["source_id"]=newdf["source_id"].astype(str)
    ok=True
    for _,rr in ref.iterrows():
        sid=str(rr[idcol]); sel=newdf[newdf.source_id==sid]
        if len(sel)!=1:
            log("IDENTICAL %s row %s found %d times :: FAIL"%(os.path.basename(refpath),sid,len(sel))); ok=False; continue
        nr=sel.iloc[0]; bad=[]
        for col in ref.columns:
            if col==idcol: continue
            rv=rr[col]; nv=nr.get(col,np.nan)
            try:
                rf=float(rv); nf=float(nv)
                if np.isnan(rf) and np.isnan(nf): continue
                if abs(nf-rf)>1e-9*max(1.0,abs(rf)): bad.append((col,rf,nf))
            except Exception:
                if str(rv)!=str(nv): bad.append((col,rv,nv))
        if bad:
            log("IDENTICAL %s row %s MISMATCH %s :: FAIL"%(os.path.basename(refpath),sid,bad[:6])); ok=False
        else:
            log("IDENTICAL %s row %s all %d cols match"% (os.path.basename(refpath),sid,len(ref.columns)-1))
    return ok
refq=os.path.join(ROOT,"work/muse_gaiadr4qsolmc/raw/canary_3c273_qso.csv")
if not identical_check(c,refq): empty_exit("CANARY identical-row gate FAILED (qso cone)")
can_id="3700386905605055360"
a=tap("canary_apclass_byid","SELECT source_id,classprob_dsc_combmod_quasar,classprob_dsc_combmod_galaxy,classprob_dsc_combmod_star,classlabel_dsc_joint FROM gaiadr4.ap_class WHERE source_id="+can_id)
if a is None or len(a)==0: empty_exit("CANARY ap_class by-id failed")
refa=os.path.join(ROOT,"work/muse_gaiadr4qsolmc/raw/canary_apclass_byid.csv")
if not identical_check(a,refa): empty_exit("CANARY identical-row gate FAILED (ap_class by-id)")
log("CANARY identical-row gate PASS via %s; proceeding to tiles"%MODE[0])
# --- main tiles r=2deg step 2.6 (kepleragn/kepvar4 geometry) ---
tiles=[]; dec=36.5; row=0
while dec<=53.01:
    step=2.6/np.cos(np.radians(dec)); ra=279.0; col=0
    while ra<=303.01:
        tiles.append(("tile_r%02d_c%02d"%(row,col),round(float(ra),4),round(float(dec),4),2.0)); ra+=step; col+=1
    dec+=2.6; row+=1
log("tiles n=%d"%len(tiles))
parts=[]; fails=[]
for tag,cra,cdec,rad in tiles:
    df=tap("qso_"+tag,joinq("1=CONTAINS(POINT("+QC+"ICRS"+QC+",g.ra,g.dec),CIRCLE("+QC+"ICRS"+QC+",%r,%r,%r))"%(cra,cdec,rad)))
    if df is None: fails.append(tag)
    elif len(df)>=500000:
        log("%s INCOMPLETE n=%d >= MAXREC :: NOT CHECKED tile"% (tag,len(df))); fails.append(tag)
    elif len(df): parts.append(df)
log("tiles fails=%s"%fails)
ids90=[]
if parts:
    m=pd.concat(parts,ignore_index=True).drop_duplicates(subset=["source_id"])
    m.to_csv(os.path.join(RAW,"qso_tileunion.csv"),index=False)
    log("tileunion unique n=%d tiles_ok=%d/%d via %s"%(len(m),len(tiles)-len(fails),len(tiles),MODE[0]))
    pq=pd.to_numeric(m.get("classprob_dsc_combmod_quasar"),errors="coerce")
    pg=pd.to_numeric(m.get("classprob_dsc_combmod_galaxy"),errors="coerce")
    m90=m[(pq>=0.9)&(pq>pg)]
    ids90=sorted(m90.source_id.astype(str).tolist())
    log("DQ90 union from tiles n=%d (tier count; supporting by-id next)"%len(ids90))
else:
    log("ALL TILES FAILED :: DSC counts NOT CHECKED")
# --- supporting by-id IN-lists (Amendments A1/A6/A7/A9; A8 tile-JOINs abandoned, all 504) ---
def fetch_chunk(name,query_fmt,chunk,depth=0):
    df=tap(name,query_fmt(",".join(chunk)),tries=(3 if depth==0 else 2))
    if df is not None: return ([df] if len(df) else [],[])
    if depth>=1:
        log("BYID leaf %s n_ids=%d FAILED :: NOT CHECKED (ids missing from %s)"%(name,len(chunk),name)); return ([],[chunk])
    h=len(chunk)//2
    log("BYID chunk %s failed; split %d+%d once (A6/A7)"%(name,h,len(chunk)-h))
    p1,f1=fetch_chunk(name+"_a",query_fmt,chunk[:h],depth+1)
    p2,f2=fetch_chunk(name+"_b",query_fmt,chunk[h:],depth+1)
    return (p1+p2,f1+f2)
def byid(prefix,query_fmt,ids,skip_after=None,probe_abort=False):
    parts=[]; fails=[]; failed_ids=[]
    for i in range(0,len(ids),500):
        if skip_after is not None and i>=skip_after:
            log("BYID %s offset %d SKIPPED NOT CHECKED (A9: deterministic AIP failures, offsets>=%d)"%(prefix,i,skip_after))
            fails.append(i); failed_ids.append(ids[i:i+500]); continue
        chunk=ids[i:i+500]
        p,f=fetch_chunk("%s_%05d"%(prefix,i),query_fmt,chunk)
        parts.extend(p)
        if f: fails.append(i); failed_ids.extend(f)
        if probe_abort and i==0 and f:
            log("BYID %s probe chunk 0 FAILED :: supporting table NOT CHECKED, aborting remaining chunks (A10)"%prefix)
            for j in range(500,len(ids),500): fails.append(j); failed_ids.append(ids[j:j+500])
            break
    log("%s byid fails=%s failed_id_count=%d"%(prefix,fails,sum(len(x) for x in failed_ids)))
    if parts:
        u=pd.concat(parts).drop_duplicates(subset=["source_id"])
        u.to_csv(os.path.join(RAW,prefix+"_all.csv"),index=False)
        log("%s by-id union n=%d of %d ids"%(prefix,len(u),len(ids)))
        return u
    log("%s by-id ALL FAILED :: NOT CHECKED"%prefix); return None
if ids90:
    byid("apclass_dq90_byid",lambda s:"SELECT source_id,classprob_dsc_combmod_quasar,classprob_dsc_combmod_galaxy,classprob_dsc_combmod_star,classlabel_dsc_joint FROM gaiadr4.ap_class WHERE source_id IN ("+s+")",ids90,skip_after=12000)
    byid("galcand_dq90_byid",lambda s:"SELECT source_id,classprob_dsc_combmod_galaxy,classprob_dsc_combmod_quasar,redshift_ugc FROM gaiadr4.galaxy_candidates WHERE source_id IN ("+s+")",ids90,probe_abort=True)
    byid("variagn_dq90_byid",lambda s:"SELECT source_id FROM gaiadr4.vari_agn WHERE source_id IN ("+s+")",ids90,probe_abort=True)
log("TAP DONE via %s"%MODE[0])
