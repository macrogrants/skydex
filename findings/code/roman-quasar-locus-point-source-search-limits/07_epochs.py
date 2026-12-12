import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd, glob
BASE="the project root"
M=pd.read_csv(f"{BASE}/work/muse_qsolocus/results/dispositioned_pixel_sample.csv",dtype={"prog":str})
U=M[M.disposition.str.startswith("uncatalogued")].copy()
print("uncatalogued (pre-epoch-check generator run may be absent)",len(U))
metas={}
def meta(prog):
    if prog not in metas:
        m=pd.concat([pd.read_csv(f,dtype={"visit":str}) for f in glob.glob(f"{BASE}/work/muse_redcompact/cat_links/{prog}/meta_*.csv")],ignore_index=True).drop_duplicates(["cell","visit","filt"])
        metas[prog]={(r.cell,str(r.visit),r.filt):str(r.t_mean)[:10] for r in m.itertuples()}
    return metas[prog]
rows=[]
for _,r in U.iterrows():
    prog=str(r.prog); cell=r.cell; x,y=float(r.x),float(r.y)
    cat=pd.read_parquet(f"{BASE}/work/muse_redcompact/cat_links/{prog}/{cell}.parquet")
    cat["visit"]=cat.visit.astype(str); cat["filt"]=cat.filt.astype(str)
    near=cat[(np.hypot(cat.x_centroid-x,cat.y_centroid-y)<=4.5)&(cat.filt=="f158")]
    dates=sorted(set(meta(prog).get((cell,str(v),"f158"),"?") for v in near.visit.unique()))
    rows.append(dict(cid=r.cid,prog=prog,ra=r.ra,dec=r.dec,ndet_f158=r.ndet_f158,nvisits_f158=int(near.visit.nunique()),ndates_f158=len(dates),dates=";".join(map(str,dates))))
    print(rows[-1],flush=True)
pd.DataFrame(rows).to_csv(f"{BASE}/work/muse_qsolocus/results/epochs_uncatalogued.csv",index=False)
