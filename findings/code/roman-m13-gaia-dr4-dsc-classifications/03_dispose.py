import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import io, time, datetime, subprocess, sys
import numpy as np, pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
OUT=os.path.join(ROOT,"work/muse_m13apclass"); RAW=os.path.join(OUT,"raw"); RES=os.path.join(OUT,"results")
L=[]
def log(m):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+m
    print(line,flush=True); L.append(line)
pool=pd.read_csv(os.path.join(RES,"headline_pool_pre.csv"),dtype={"source_id":str})
log(f"pool_pre rows={len(pool)}")
top=pool.head(30).copy(); top["fin_rank"]=np.arange(1,len(top)+1)
log(f"fresh-SIMBAD finalists (ranked cap 30) n={len(top)}")
# ---- fresh SIMBAD cones (Harvard TAP), canary on on-disk field row
TAP="https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"; HDR={"User-Agent":"sky-m13apclass/1.0 public-data research read-only TAP"}
def simtap(name,ra,dec,tries=3):
    cq=chr(39)
    adql="SELECT main_id, otype, ra, dec, DISTANCE(POINT("+cq+"ICRS"+cq+",ra,dec),POINT("+cq+"ICRS"+cq+","+format(float(ra),".6f")+chr(44)+format(float(dec),".6f")+"))*3600 AS sep FROM basic WHERE 1=CONTAINS(POINT("+cq+"ICRS"+cq+",ra,dec),CIRCLE("+cq+"ICRS"+cq+","+format(float(ra),".6f")+","+format(float(dec),".6f")+","+format(2.0/3600,".6f")+")) ORDER BY sep"
    with open(os.path.join(RAW,name+".adql.txt"),"w") as f: f.write(adql+"\n")
    for a in range(tries):
        try:
            r=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=adql),headers=HDR,timeout=90)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                log(name+" FAILED HTTP %d head=%r"%(r.status_code,r.text[:160])); time.sleep(3*(a+1)); continue
            df=pd.read_csv(io.StringIO(r.text)); df.to_csv(os.path.join(RAW,name+".csv"),index=False); log(name+" OK n=%d"%len(df)); return df
        except Exception as e:
            log(name+" FAILED %s %s"%(type(e).__name__,e)); time.sleep(3*(a+1))
    return None
simb=pd.read_csv(os.path.join(ROOT,"work/m13/ext/simbad_field_0p75deg.csv"))
canrow=simb.iloc[0]; can=simtap("simbad_canary_field",float(canrow.ra),float(canrow.dec))
canok=can is not None and len(can)>=1
log("SIMBAD CANARY on-disk-field-row %s (%s) n=%s"%("PASS" if canok else "FAIL",canrow.main_id,None if can is None else len(can)))
rows=[]
if canok and len(top):
    for _,r in top.iterrows():
        sid=str(r.source_id); df=simtap("simbad_"+sid,float(r.ra_prop),float(r.dec_prop))
        if df is None: verdict="NOT_CHECKED"; nhit=np.nan; best=""
        elif len(df):
            verdict="HIT: "+" ; ".join("%s (%s, %.2fas)"%(a,b,c) for a,b,c in zip(df.main_id,df.otype,df.sep))
            nhit=len(df); best=str(df.main_id.iloc[0])
        else:
            verdict="no SIMBAD hit within 2as"; nhit=0; best=""
        rows.append(dict(source_id=sid,fin_rank=int(r.fin_rank),simbad_fresh=verdict,simbad_nhit=nhit,simbad_best=best,
                         simbad_best_otype=str(df.otype.iloc[0]) if (df is not None and len(df)) else ""))
else:
    log("SIMBAD canary failed: finalist cones NOT attempted (NOT_CHECKED)")
SR=pd.DataFrame(rows); SR.to_csv(os.path.join(RES,"simbad_fresh.csv"),index=False)
if len(top):
    top=top.merge(SR,on=["source_id","fin_rank"],how="left")
    top["simbad_fresh"]=top["simbad_fresh"].fillna("NOT_CHECKED")
else:
    top["simbad_fresh"]=[]
# ---- Skydex match (5as) on ALL pool_pre rows, index as found (no rebuild)
pool.to_csv(os.path.join(RES,"pool_pre_for_skydex.csv"),index=False)
verline=""
try:
    verline=open(os.path.join(ROOT,"work/skydex_index/VERSION.txt")).read().split("\n")[0]
except Exception as e: verline=f"VERSION unreadable {e!r}"
log("Skydex index VERSION: %s"%verline)
sx=pd.DataFrame(columns=["query","sep_arcsec","finding_id","label"])
try:
    r=subprocess.run([os.path.join(ROOT,".venv/bin/python"),"code/skydex/match.py","--csv","work/muse_m13apclass/results/pool_pre_for_skydex.csv","--ra-col","ra_prop","--dec-col","dec_prop","--id-col","source_id","--radius","5","--out","work/muse_m13apclass/results/skydex_matches.csv"],cwd=ROOT,capture_output=True,text=True,timeout=600)
    log("match.py rc=%d out_tail=%r"%(r.returncode,(r.stdout or "")[-400:]))
    if r.stderr: log("match.py stderr=%r"%r.stderr[-400:])
    mp=os.path.join(RES,"skydex_matches.csv")
    if os.path.exists(mp): sx=pd.read_csv(mp,dtype={"query":str})
except Exception as e:
    log(f"Skydex match.py FAILED {e!r} -> Skydex gate NOT CHECKED")
sx.to_csv(os.path.join(RES,"skydex_matches.csv"),index=False)
log(f"Skydex matches<=5as rows={len(sx)} findings={sx.finding_id.nunique() if len(sx) else 0}")
sxids=set(sx["query"].astype(str)) if len(sx) else set()
# ---- headline = top30 rows with SIMBAD clean (no hit) and no Skydex hit; overflow NOT CHECKED excluded
if len(top):
    top["skydex_hit5"]=top.source_id.astype(str).isin(sxids)
    top["simbad_clean"]=top.simbad_fresh.astype(str).str.startswith("no SIMBAD hit")
    top["headline_pass"]=top.simbad_clean&(~top.skydex_hit5)
    hl=top[top.headline_pass].copy()
else:
    hl=top.copy(); hl["headline_pass"]=[]
overflow=len(pool)-len(top)
log(f"HEADLINE (pool_pre top30, SIMBAD-clean, no Skydex<=5as) n={len(hl)} ; overflow beyond cap30={overflow} (SIMBAD-NOT-CHECKED, excluded)")
log(f"top30 SIMBAD hits={int((top.simbad_fresh.astype(str).str.startswith('HIT')).sum())} NOT_CHECKED={int((top.simbad_fresh=='NOT_CHECKED').sum())} SkydexHitAmongTop30={int(top.skydex_hit5.sum()) if len(top) else 0}")
hl.to_csv(os.path.join(RES,"headline.csv"),index=False)
top.to_csv(os.path.join(RES,"finalists30.csv"),index=False)
open(os.path.join(RES,"dispose_summary.txt"),"w").write("\n".join(L)+"\n")
print("DISPOSE DONE headline=%d"%len(hl))
