import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import io, time, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd, requests
UA={"User-Agent":"sky-gaiadr4ucool/1.0"}; URL="https://simbad.harvard.edu/simbad/sim-tap/sync"
def tap(q):
    for a in range(3):
        try:
            r=requests.post(URL,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=q),headers=UA,timeout=120)
            if r.status_code==200 and not r.text.lstrip().startswith("<"): return pd.read_csv(io.StringIO(r.text))
        except Exception as e: print(e,flush=True)
        time.sleep(3)
    return None
p=pd.read_csv("work/muse_gaiadr4ucool/results/preliminary_passers.csv")
ids=[3836266197536506880,3836160232104039552,4829801946825947520,3836369311111664128,4830012881259162880]
rows=[]
for sid in ids:
    r=p[p.source_id==sid].iloc[0]; ra=float(r.romx_ra); dec=float(r.romx_dec)
    q=f"SELECT main_id, ra, dec, otype FROM basic WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},0.002778))=1"
    d=tap(q); print(sid, "rows", 0 if d is None else len(d),flush=True)
    if d is None: continue
    d["sep"]=np.hypot((d.ra-ra)*np.cos(np.radians(dec)), d.dec-dec)*3600
    d=d.sort_values("sep")
    for _,x in d.iterrows():
        rows.append(dict(source_id=sid,prog=int(r.prog),rom_rid=int(r.rom_rid),main_id=x.main_id,otype=x.otype,ra=float(x.ra),dec=float(x.dec),sep_arcsec=float(x.sep)))
        print(f" {sid} sep={x.sep:.2f} {x.main_id} ({x.otype})",flush=True)
    time.sleep(0.5)
pd.DataFrame(rows).to_csv("work/muse_gaiadr4ucool/results/simbad_separations_headline.csv",index=False)
