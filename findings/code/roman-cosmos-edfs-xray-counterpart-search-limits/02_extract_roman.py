import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import glob, json, time
import numpy as np, pandas as pd
import pyarrow.parquet as pq
from scipy.spatial import cKDTree
OUT="work/muse_xray"
COLS=["ra","dec","psf_flux","psf_flux_err","kron_flux","kron_flux_err","det_significance","is_extended","semimajor","semiminor","sharpness","image_flags","warning_flags","psf_flags","visit","filt"]
def unit(ra,dec):
    r=np.deg2rad(ra); d=np.deg2rad(dec)
    return np.column_stack([np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)])
R35=2*np.sin(np.deg2rad(35/3600)/2)
for prog in ["1049","1062"]:
    x=pd.read_csv(f"{OUT}/xray_in_footprint_{prog}.csv")
    rows=[]
    for i,r in x.iterrows():
        rows.append(dict(xidx=int(i),shift=0,ra=r.ra,dec=r.dec,main_id=r.main_id))
        for si,(dra,ddec) in enumerate([(40,0),(-40,0),(0,40),(0,-40)],start=1):
            rows.append(dict(xidx=int(i),shift=si,ra=r.ra+dra/3600/np.cos(np.deg2rad(r.dec)),dec=r.dec+ddec/3600,main_id=r.main_id))
    pos=pd.DataFrame(rows); pos.to_csv(f"{OUT}/target_positions_{prog}.csv",index=False)
    tree=cKDTree(unit(pos.ra.values,pos.dec.values))
    files=sorted(glob.glob(f"work/highz/cat/{prog}/*.parquet"))
    print(prog,"targets",len(pos),"files",len(files),flush=True)
    t0=time.time(); kept=[]
    for fi,f in enumerate(files):
        try:
            t=pq.read_table(f,columns=COLS)
        except Exception as e:
            print("read fail",f,e,flush=True); continue
        ra=t.column("ra").to_numpy(zero_copy_only=False); dec=t.column("dec").to_numpy(zero_copy_only=False)
        if len(ra)==0: continue
        # quick bbox prefilter: targets bbox expanded
        # tree query
        dist,idx=tree.query(unit(ra,dec),k=1)
        m=dist<=R35
        if m.sum():
            d=t.slice(0,0)  # placeholder
            sub=t.take(np.where(m)[0]).to_pandas()
            sub["target_row"]=idx[m]; sub["cellfile"]=os.path.basename(f)
            kept.append(sub)
        if fi%50==0: print(prog,fi,"elapsed",round(time.time()-t0,1),"kept",sum(len(k) for k in kept),flush=True)
    K=pd.concat(kept,ignore_index=True) if kept else pd.DataFrame()
    K.to_parquet(f"{OUT}/roman_near_{prog}.parquet",index=False)
    print(prog,"DONE kept rows",len(K),"in",round(time.time()-t0,1),"s",flush=True)
