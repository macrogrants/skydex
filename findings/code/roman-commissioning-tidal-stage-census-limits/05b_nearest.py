"""Supplementary: nearest SIMBAD object separation for highlighted systems. usages 05b_nearest.py"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import io,time,warnings
warnings.simplefilter("ignore")
import numpy as np,pandas as pd,requests
UA={"User-Agent":"sky-research-client/1.0 (public-data research; read-only)"}
URL="https://simbad.harvard.edu/simbad/sim-tap/sync"
def cone(ra,dec,rad):
    q="SELECT main_id, ra, dec, otype FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.6f, %.6f, %.6f)) = 1"%(ra,dec,rad/3600)
    r=requests.post(URL,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=q),headers=UA,timeout=180)
    if r.status_code!=200 or r.text.lstrip().startswith("<"): return None
    return pd.read_csv(io.StringIO(r.text))
H=pd.read_csv("work/muse_tidalstage/highlighted.csv",dtype={"prog":str})
rows=[]
for r in H.itertuples():
    d=cone(float(r.ra),float(r.dec),10); time.sleep(0.3)
    if d is None or len(d)==0:
        rows.append(dict(ts_code=r.ts_code,n=0,nearest_name="",nearest_type="",nearest_sep_arcsec=np.nan)); print(r.ts_code,"none"); continue
    sep=np.hypot((d.ra-r.ra)*np.cos(np.radians(r.dec)),d.dec-r.dec)*3600
    i=int(np.argmin(sep))
    rows.append(dict(ts_code=r.ts_code,n=len(d),nearest_name=str(d.main_id.iloc[i]),nearest_type=str(d.otype.iloc[i]),nearest_sep_arcsec=float(sep.iloc[i])))
    print(r.ts_code,len(d),rows[-1],flush=True)
pd.DataFrame(rows).to_csv("work/muse_tidalstage/simbad_nearest.csv",index=False)
