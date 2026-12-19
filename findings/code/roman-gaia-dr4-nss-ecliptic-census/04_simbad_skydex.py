import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# 04 (RULES sec6-7): Skydex local cones on ALL matched unique sources; SIMBAD fresh
# cones (10as search, <=2as hit) for ranked finalists cap40. Canary first (Algol field).
import io, time, datetime, json, subprocess, sys
import numpy as np, pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_eclipticnss"); RAW=os.path.join(W,"raw")
LOG=os.path.join(W,"simbad_skydex_log.txt"); Q=chr(39); CAP=40
def log(m):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+m
    print(line,flush=True); open(LOG,"a").write(line+"\n")
HDR={"User-Agent":"sky-eclipticnss/1.0 public-data research read-only TAP"}
SIMS=["https://simbad.harvard.edu/simbad/sim-tap/sync","https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"]
def tap(url,name,adql,tries=2,timeout=120):
    p=os.path.join(RAW,name+".csv")
    if os.path.exists(p):
        try: return pd.read_csv(p)
        except Exception: pass
    with open(os.path.join(RAW,name+".adql.txt"),"w") as f: f.write(adql+"\n")
    last="not attempted"
    for a in range(tries):
        try:
            r=requests.post(url,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=adql),headers=HDR,timeout=timeout)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                last="HTTP %d head=%r"%(r.status_code,r.text[:250]); log(name+" att%d "%(a+1)+last); time.sleep(3); continue
            df=pd.read_csv(io.StringIO(r.text)) if r.text.strip() else pd.DataFrame()
            df.to_csv(p,index=False); log("%s OK n=%d"%(name,len(df))); return df
        except Exception as e:
            last="%s: %s"%(type(e).__name__,e); log(name+" att%d FAIL "%(a+1)+last); time.sleep(3)
    log(name+" UNAVAILABLE :: %s"%last); return None
def sim_cone(name,ra,dec,rad_as,url):
    adql="SELECT TOP 10 main_id, otype, ra, dec FROM basic WHERE CONTAINS(POINT(%sICRS%s, ra, dec), CIRCLE(%sICRS%s, %.6f, %.6f, %.6f)) = 1"%(Q,Q,Q,Q,ra,dec,rad_as/3600)
    return tap(url,name,adql)
def sep_as(ra1,dec1,ra2,dec2):
    return float(np.hypot((ra1-ra2)*np.cos(np.radians(dec1)),dec1-dec2)*3600)

m=pd.read_csv(os.path.join(W,"disposition_pre_simbad.csv"),dtype={"source_id":str})
log("rows=%d"%len(m))
# ---- Skydex on all matched unique ----
mat=m[m.matched].drop_duplicates("source_id")
qdf=mat[["source_id","ra_prop","dec_prop"]].copy()
qpath=os.path.join(W,"skydex_query.csv"); qdf.to_csv(qpath,index=False)
outpath=os.path.join(W,"skydex_matches.csv"); sky_hit=set(); sky_txt=""
try:
    r=subprocess.run([sys.executable,os.path.join(ROOT,"code/skydex/match.py"),"--csv",qpath,
        "--ra-col","ra_prop","--dec-col","dec_prop","--id-col","source_id","--radius","2","--out",outpath],
        cwd=ROOT,capture_output=True,text=True,timeout=900)
    sky_txt=(r.stdout or "")+"\nSTDERR:\n"+(r.stderr or "")
    open(os.path.join(W,"skydex_match_stdout.txt"),"w").write(sky_txt)
    log("skydex rc=%d head=%s"%(r.returncode,sky_txt[:500].replace(chr(10)," | ")))
    if os.path.exists(outpath):
        sm=pd.read_csv(outpath,dtype=str)
        if len(sm) and "query" in sm.columns: sky_hit=set(sm["query"].astype(str))
    log("skydex_2as_hits=%d"%len(sky_hit))
except Exception as e:
    log("skydex FAILED %s: %s"%(type(e).__name__,e))
# control cone (mass-gap BH pair position, kepnss4 pattern)
try:
    c=subprocess.run([sys.executable,os.path.join(ROOT,"code/skydex/match.py"),"120.159656","-68.682173","2"],cwd=ROOT,capture_output=True,text=True,timeout=300)
    log("skydex CONTROL mass-gap: %s"%((c.stdout or "")[-400:].replace(chr(10)," | ")))
except Exception as e:
    log("skydex control FAILED %s"%e)

def bright_key(g):
    # G where carried else roman best_ab; column recorded in finalists file
    gv=g.phot_g_mean_mag.dropna() if "phot_g_mean_mag" in g else pd.Series(dtype=float)
    if len(gv): return float(gv.min()),"phot_g_mean_mag"
    bv=g.loc[g.matched,"roman_best_ab"].dropna() if "roman_best_ab" in g else pd.Series(dtype=float)
    return (float(bv.min()),"roman_best_ab") if len(bv) else (99.0,"none")
def rank_key(sid):
    g=m[m.source_id==str(sid)]
    lists=set(g.list)
    if "BH" in lists: tier=1
    elif "EXO" in lists and bool(g.loc[g.list=="EXO","matched"].any()): tier=2
    elif "EXO" in lists: tier=3
    elif bool(g.loc[g.list.isin(["NSSM","NSSMS"]),"sep_gt_03"].any()): tier=4
    elif bool(g.sep_gt_03.any()): tier=5
    else: tier=6
    b,src=bright_key(g)
    return (tier,b)
uniq=m.source_id.unique().tolist()
ranked=sorted(uniq,key=rank_key)
finalists=ranked[:CAP]
frow=[]
for i,sid in enumerate(finalists):
    g=m[m.source_id==str(sid)]; b,src=bright_key(g)
    frow.append(dict(rank=i+1,source_id=str(sid),tier=rank_key(sid)[0],bright=b,bright_src=src,
                     lists=";".join(sorted(g.list.unique())),verdicts=";".join(sorted(g.verdict.unique()))))
pd.DataFrame(frow).to_csv(os.path.join(W,"finalists.csv"),index=False)
log("finalists n=%d head=%s"%(len(finalists),finalists[:5]))

# ---- SIMBAD canary: Algol field 0.05deg cone must return >=1 ----
sim_url=None; sim_ok=False; canary_note=""
for u in SIMS:
    d=sim_cone("simbad_canary_algol",46.8197,40.9560,0.05*3600,u)
    if d is not None and len(d)>0: sim_url=u; sim_ok=True; canary_note="n=%d url=%s"%(len(d),u); break
    canary_note="fail url=%s n=%s"%(u,None if d is None else len(d))
log("SIMBAD CANARY Algol ok=%s %s"%(sim_ok,canary_note))
firstpos=m.drop_duplicates("source_id").set_index("source_id")
rows=[]
for sid in finalists:
    ra=float(firstpos.loc[sid,"ra_prop"]); dec=float(firstpos.loc[sid,"dec_prop"])
    if not sim_ok:
        rows.append(dict(source_id=str(sid),ra=ra,dec=dec,simbad_n=np.nan,simbad_nearest_as=np.nan,
                         simbad_main_id="",simbad_otype="",simbad_verdict="NOT_CHECKED (SIMBAD canary failed: %s)"%canary_note)); continue
    sdf=sim_cone("simbad_"+str(sid),ra,dec,10.0,sim_url)
    if sdf is None:
        rows.append(dict(source_id=str(sid),ra=ra,dec=dec,simbad_n=np.nan,simbad_nearest_as=np.nan,
                         simbad_main_id="",simbad_otype="",simbad_verdict="NOT_CHECKED (SIMBAD query failed)")); continue
    if len(sdf)==0:
        rows.append(dict(source_id=str(sid),ra=ra,dec=dec,simbad_n=0,simbad_nearest_as=np.nan,
                         simbad_main_id="",simbad_otype="",simbad_verdict="NO_HIT_10AS")); continue
    seps=[sep_as(ra,dec,float(r),float(d)) for r,d in zip(sdf.ra,sdf.dec)]
    j=int(np.argmin(seps)); near=float(seps[j])
    verd="HIT_LE2AS" if near<=2.0 else "NO_HIT_LE2AS_NEAREST_%.2fAS"%near
    rows.append(dict(source_id=str(sid),ra=ra,dec=dec,simbad_n=len(sdf),simbad_nearest_as=near,
                     simbad_main_id=str(sdf.main_id.iloc[j]),simbad_otype=str(sdf.otype.iloc[j]),simbad_verdict=verd))
    log("sid=%s %s nearest=%.3f %s"%(sid,verd,near,sdf.main_id.iloc[j])); time.sleep(0.5)
sr=pd.DataFrame(rows); sr.to_csv(os.path.join(W,"simbad_disposition.csv"),index=False)

# merge final verdicts
m["skydex_hit2"]=m.source_id.astype(str).isin(sky_hit)
smap=sr.set_index("source_id") if len(sr) else pd.DataFrame()
def final_verdict(r):
    v=str(r.verdict)
    if str(r.source_id) in smap.index:
        sv=str(smap.loc[str(r.source_id),"simbad_verdict"])
        if sv.startswith("HIT_LE2AS"): return v+"_KNOWN_SIMBAD"
        if sv.startswith("NO_HIT"): return v+"_SIMBAD_NO_HIT"
        return v+"_SIMBAD_NOT_CHECKED"
    return v
m["verdict_final"]=m.apply(final_verdict,axis=1)
m["simbad_verdict"]=m.source_id.astype(str).map(smap["simbad_verdict"].to_dict() if len(smap) else {})
m["simbad_main_id"]=m.source_id.astype(str).map(smap["simbad_main_id"].to_dict() if len(smap) and "simbad_main_id" in smap else {})
m["simbad_nearest_as"]=m.source_id.astype(str).map(smap["simbad_nearest_as"].to_dict() if len(smap) and "simbad_nearest_as" in smap else {})
m.to_csv(os.path.join(W,"disposition_final.csv"),index=False)
# dedupe vs other NSS matched sets (disjoint expected)
ovl={}
for name,path,col in [("gaia4nss","work/muse_gaia4nss/matches_all.csv","source_id"),
                      ("kepnss4","work/muse_kepnss4/matches_all.csv","source_id")]:
    p=os.path.join(ROOT,path)
    if os.path.exists(p):
        try:
            d=pd.read_csv(p,dtype={"source_id":str},usecols=[col]); s=set(d[col].astype(str))
            ovl[name]=sorted(set(m.source_id.astype(str))&s)
        except Exception as e: ovl[name]="read failed %s"%e
json.dump({"skydex_hit2_unique":sorted(sky_hit),"simbad_canary_ok":bool(sim_ok),"simbad_canary_note":canary_note,
           "simbad_url":sim_url,"overlap_other_nss":ovl,"skydex_stdout_head":sky_txt[:800]},
          open(os.path.join(W,"flags_summary.json"),"w"),indent=1,default=str)
log("DONE finalists=%d skydex_hits=%d simbad_ok=%s overlaps=%s"%(len(finalists),len(sky_hit),sim_ok,ovl))
