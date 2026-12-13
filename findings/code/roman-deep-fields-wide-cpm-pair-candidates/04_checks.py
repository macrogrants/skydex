import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import math, subprocess, time, requests
import numpy as np, pandas as pd
UA={"User-Agent":"muse-deepwidebin/1.0"}
def tap(adql):
    url="https://simbad.harvard.edu/simbad/sim-tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=csv&QUERY="+requests.utils.quote(adql)
    r=requests.get(url,headers=UA,timeout=120); r.raise_for_status(); return r.text
def cone(ra,dec,rad):
    h=rad/3600.0
    adql=f"SELECT TOP 50 main_id, otype, ra, dec FROM basic WHERE ra BETWEEN {ra-h:.6f} AND {ra+h:.6f} AND dec BETWEEN {dec-h:.6f} AND {dec+h:.6f}"
    txt=tap(adql); lines=txt.strip().splitlines()
    if len(lines)<2: return ""
    keep=[]
    for ln in lines[1:]:
        parts=[p.strip().strip("\"") for p in ln.split(",")]
        try: r2=float(parts[2]); d2=float(parts[3])
        except: continue
        if math.hypot((r2-ra)*math.cos(math.radians(dec)),d2-dec)*3600<=rad: keep.append(ln.strip())
    return " | ".join(keep)[:400]
ctrl=cone(290.6801,44.9150,30)  # 2MASS Tabby control (widepairs)
print("CONTROL:",ctrl[:200] if ctrl else "EMPTY",flush=True)
open("work/muse_deepwidebin/simbad_control.txt","w").write(ctrl or "EMPTY\n")
ok=bool(ctrl)
h=pd.read_csv("work/muse_deepwidebin/headline_candidates.csv")
rows=[]
for _,r in h.iterrows():
    lab=f"{int(r.prog)}_{int(r.rank_in_field)}"
    for who,ra,dec,rad in [("comp1",r.ra1,r.dec1,5),("comp2",r.ra2,r.dec2,5),("mid",r.ra_mid,r.dec_mid,min(max(5,r.sep/2),60))]:
        if not ok: s="not checked - control failed"
        else:
            try: s=cone(float(ra),float(dec),float(rad)) or f"no rows within {rad:.0f}arcsec"
            except Exception as e: s=f"query error {e}"
        rows.append(dict(pair=lab,prog=int(r.prog),who=who,ra=float(ra),dec=float(dec),radius=float(rad),simbad=s))
        time.sleep(0.2)
    print(lab,"done",flush=True)
pd.DataFrame(rows).to_csv("work/muse_deepwidebin/simbad_headline.csv",index=False)
# Skydex cones at midpoints+components, radius 10
pts=[]
for _,r in h.iterrows():
    lab=f"{int(r.prog)}_{int(r.rank_in_field)}"
    pts.append(dict(label=lab+"_mid",ra=r.ra_mid,dec=r.dec_mid)); pts.append(dict(label=lab+"_c1",ra=r.ra1,dec=r.dec1)); pts.append(dict(label=lab+"_c2",ra=r.ra2,dec=r.dec2))
pd.DataFrame(pts).to_csv("work/muse_deepwidebin/skydex_query_pts.csv",index=False)
res=subprocess.run([".venv/bin/python","code/skydex/match.py","--csv","work/muse_deepwidebin/skydex_query_pts.csv","--ra-col","ra","--dec-col","dec","--id-col","label","--radius","10","--out","work/muse_deepwidebin/skydex_matches.csv"],capture_output=True,text=True)
print("match.py rc",res.returncode); print(res.stdout[-1500:]); print(res.stderr[-800:])
print("DONE04")
