import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, requests, csv, io, urllib.parse, time, subprocess, json
P=pd.read_csv("work/muse_photoz/pixel_quant.csv")
O=pd.read_csv("work/muse_photoz/outliers_all.csv").head(20)
P=P.merge(O[["sid","single_visit","ncov_f158"]],on="sid",how="left")
# visual verdicts from montage viewing (recorded 2026-12-12): all 20 centred on saturated bright stars/spikes
visual={int(s):"FAIL-ARTEFACT saturated bright star (spikes)" for s in P.sid}
visual[2360661]="FAIL-ARTEFACT bright streak, no centred galaxy"
visual[2177358]="FAIL-ARTEFACT saturated elongated bright star"
P["visual_verdict"]=[visual[int(s)] for s in P.sid]
P["verdict_final"]="FAIL-ARTEFACT (pixel)"
def sep_as(ra1,dec1,ra2,dec2):
    return 3600*np.hypot((np.asarray(ra1)-np.asarray(ra2))*np.cos(np.radians(dec2)), np.asarray(dec1)-np.asarray(dec2))
for name,path in [("PR627","work/highz/sel/candidates_final.csv"),("PR745","work/muse_redcompact/candidates.csv")]:
    try:
        T=pd.read_csv(path); ra=T.ra.values if "ra" in T else T[[c for c in T.columns if c.lower()=="ra"][0]].values
        dec=T.dec.values if "dec" in T else T[[c for c in T.columns if c.lower()=="dec"][0]].values
        hits=[]
        for r in P.itertuples():
            d=sep_as(r.ra,r.dec,ra,dec); j=int(np.argmin(d))
            hits.append(f"{name}: {d[j]:.1f}as" if d[j]<5 else f"{name}: none<5as (nearest {d[j]:.1f}as)")
        P[name+"_match_5as"]=hits; print(name,"rows",len(T),"done",flush=True)
    except Exception as e:
        P[name+"_match_5as"]=f"FAIL {e}"; print(name,"FAIL",e,flush=True)
# Skydex index cones via match.py --csv
P[["sid","ra","dec"]].rename(columns={"sid":"id"}).to_csv("work/muse_photoz/top20_coords.csv",index=False)
r=subprocess.run([".venv/bin/python","code/skydex/match.py","--csv","work/muse_photoz/top20_coords.csv","--ra-col","ra","--dec-col","dec","--id-col","id","--radius","10","--out","work/muse_photoz/skydex_top20.csv"],capture_output=True,text=True)
print("skydex rc",r.returncode); print(r.stdout[-2000:]); print(r.stderr[-1000:])
# SIMBAD Harvard TAP, control first
H={"User-Agent":"astro-catalog-client/1.0"}
def tap(q):
    url="https://simbad.harvard.edu/simbad/sim-tap/sync?"+urllib.parse.urlencode({"request":"doQuery","lang":"ADQL","query":q,"format":"csv"})
    rr=requests.get(url,headers=H,timeout=120)
    if rr.status_code!=200: return f"HTTP {rr.status_code}"
    lines=rr.text.strip().splitlines()
    return list(csv.DictReader(io.StringIO(rr.text))) if len(lines)>=1 else []
ctrl=tap("SELECT main_id, ra, dec, otype FROM basic WHERE main_id='NGC 6543'")
print("SIMBAD CONTROL NGC6543:",ctrl,flush=True)
rows=[]
for r in P.itertuples():
    q=f"SELECT TOP 5 main_id, ra, dec, otype FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{r.ra},{r.dec},{10/3600}))"
    try: res=tap(q)
    except Exception as e: res=f"FAIL {e}"
    rows.append(dict(sid=int(r.sid),simbad_10as=res)); print(int(r.sid),res,flush=True); time.sleep(0.3)
P["simbad_10as"]=[str(x) for x in rows] if False else [str(d["simbad_10as"]) for d in rows]
P.to_csv("work/muse_photoz/pixel_verdicts.csv",index=False)
with open("work/muse_photoz/simbad_log.txt","w") as f: f.write(f"control NGC6543: {ctrl}\n"); [f.write(f"{d['sid']}: {d['simbad_10as']}\n") for d in rows]
print("saved pixel_verdicts.csv",len(P))
