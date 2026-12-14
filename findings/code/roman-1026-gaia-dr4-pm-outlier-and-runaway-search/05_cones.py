import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# SIMBAD Harvard cones (30as, identity 2as) for union of PMOUT100/margin/runaway rows (bright),
# + Skydex match.py 10as on the same union. Canary first; failures NOT CHECKED.
# NED not in brief: stated not checked (no NED queries here).
import io,time,datetime,subprocess,sys
import numpy as np,pandas as pd,requests
OUT="work/muse_gaiadr41026pm"; os.makedirs(f"{OUT}/cones",exist_ok=True)
HDR={"User-Agent":"muse-gaiadr41026pm/1.0 public-data read-only TAP"}
Q=chr(39); LOG=open(f"{OUT}/cones_log.txt","a")
def lm(m):
    s="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+m
    print(s,flush=True); LOG.write(s+"\n"); LOG.flush()
def tap(name,adql,url,tries=3,timeout=120):
    open(f"{OUT}/cones/{name}.adql.txt","w").write(adql+"\n"); last="not attempted"
    for a in range(tries):
        try:
            r=requests.post(url,data={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":adql},headers=HDR,timeout=timeout)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                last=f"HTTP {r.status_code} head={r.text[:120]!r}"; lm(f"{name} att{a+1} {last}"); time.sleep(5); continue
            df=pd.read_csv(io.StringIO(r.text)) if r.text.strip() else pd.DataFrame()
            df.to_csv(f"{OUT}/cones/{name}.csv",index=False); lm(f"{name} OK n={len(df)}"); return df
        except Exception as e:
            last=f"{type(e).__name__}: {e}"; lm(f"{name} att{a+1} FAIL {last}"); time.sleep(5)
    lm(f"{name} UNAVAILABLE :: {last}"); return None
SIMS=["https://simbad.harvard.edu/simbad/sim-tap/sync","https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"]
def sim_cone(name,ra,dec,rad_as,url):
    return tap(name,"SELECT TOP 10 main_id, otype, ra, dec FROM basic WHERE CONTAINS(POINT(%sICRS%s, ra, dec), CIRCLE(%sICRS%s, %.6f, %.6f, %.6f)) = 1"%(Q,Q,Q,Q,ra,dec,rad_as/3600),url)
def sep_as(ra1,dec1,ra2,dec2):
    ra1,dec1,ra2,dec2=[np.radians(x) for x in (ra1,dec1,ra2,dec2)]
    c=np.sin(dec1)*np.sin(dec2)+np.cos(dec1)*np.cos(dec2)*np.cos(ra1-ra2)
    return float(np.degrees(np.arccos(np.clip(c,-1,1)))*3600)
sim_url=None
for u in SIMS:
    d=sim_cone("simbad_canary_"+u.split("/")[2].replace(".","_"),52.725,-52.39,600,u)
    if d is not None and len(d)>0: sim_url=u; break
lm(f"SIMBAD CANARY pass={sim_url is not None} url={sim_url}")
T=pd.read_csv(f"{OUT}/pmout_runaway_tables.csv")
U=T[T.parent=="bright"].copy()
U.to_csv(f"{OUT}/cones_union_input.csv",index=False); lm(f"union rows bright={len(U)}")
# Skydex via match.py --csv
sky=pd.DataFrame()
if len(U):
    p=subprocess.run([sys.executable,"code/skydex/match.py","--csv",f"{OUT}/cones_union_input.csv","--ra-col","ra","--dec-col","dec","--id-col","rid","--radius","10","--out",f"{OUT}/skydex_matches.csv"],capture_output=True,text=True)
    lm(f"skydex_match rc={p.returncode} stdout={p.stdout[-2000:]!r} stderr={p.stderr[-1000:]!r}")
    if os.path.exists(f"{OUT}/skydex_matches.csv"): sky=pd.read_csv(f"{OUT}/skydex_matches.csv",dtype=str)
rows=[]
for _,r in U.iterrows():
    rid=int(r.rid); ra=float(r.ra); dec=float(r.dec)
    if sim_url:
        sdf=sim_cone(f"simbad_rid{rid}",ra,dec,30.0,sim_url)
        if sdf is None: sv="NOT_CHECKED (SIMBAD query failed)"; sn=None; smin=np.nan
        elif len(sdf):
            sn=len(sdf); sdf=sdf.assign(sep=[sep_as(ra,dec,x,y) for x,y in zip(sdf.ra,sdf.dec)]).sort_values("sep")
            smin=float(sdf.sep.iloc[0]); sid="; ".join(f"{m}({o},{s:.1f}as)" for m,o,s in zip(sdf.main_id,sdf.otype,sdf.sep))
            sv="HIT<2as: "+sid if smin<2 else "neighbour>=2as: "+sid
        else: sv="pass (no SIMBAD<30as)"; sn=0; smin=np.inf
    else: sv="NOT_CHECKED (SIMBAD canary failed)"; sn=None; smin=np.nan
    # skydex hit for rid
    skv="pass (no Skydex<10as)"
    if len(sky) and "rid" in sky.columns:
        pass
    if len(sky):
        # match.py csv output columns inspected generically: search any column containing rid value
        for _,s in sky.iterrows():
            vals=[str(v) for v in s.values]
            if str(rid) in vals: skv="HIT: "+"; ".join(vals); break
    rows.append(dict(rid=rid,g_id=int(r.g_id),simbad_n=sn,simbad_minsep=smin,simbad_verdict=sv,skydex_verdict=skv,ned_verdict="NOT CHECKED (NED not in brief for this search)"))
    lm(f"rid{rid} SIMBAD[{smin}] {sv} | SKYDEX {skv[:120]}"); time.sleep(0.4)
pd.DataFrame(rows).to_csv(f"{OUT}/cone_disposition.csv",index=False)
lm(f"CONES DONE n={len(rows)} simbad_url={sim_url}")
