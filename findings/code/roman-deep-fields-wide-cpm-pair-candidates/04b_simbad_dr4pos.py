import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import math, time, requests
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
        dist=math.hypot((r2-ra)*math.cos(math.radians(dec)),d2-dec)*3600
        if dist<=rad: keep.append(f"{ln.strip()} [d={dist:.1f}]")
    return " | ".join(keep)[:400]
pool=pd.concat([pd.read_parquet(f"work/muse_deepwidebin/pool_{p}.parquet") for p in (1049,1062,1084)])
by={int(r.source_id):r for r in pool.itertuples()}
h=pd.read_csv("work/muse_deepwidebin/headline_candidates.csv")
rows=[]
for _,r in h.iterrows():
    lab=f"{int(r.prog)}_{int(r.rank_in_field)}"
    for who,sid in (("comp1",int(r.sid1)),("comp2",int(r.sid2))):
        g=by[sid]
        try: s=cone(float(g.ra),float(g.dec),10) or "no rows within 10arcsec at DR4pos"
        except Exception as e: s=f"query error {e}"
        rows.append(dict(pair=lab,who=who,sid=sid,simbad_dr4pos=s)); time.sleep(0.2)
    print(lab,"done",flush=True)
pd.DataFrame(rows).to_csv("work/muse_deepwidebin/simbad_dr4pos_headline.csv",index=False)
print("DONE04b")
