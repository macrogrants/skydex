import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import glob, json, time
import numpy as np, pandas as pd
import pyarrow.parquet as pq
from scipy.spatial import cKDTree
OUT="work/muse_radiocounter"
COLS=["ra","dec","psf_flux","psf_flux_err","kron_flux","det_significance","is_extended","semimajor","semiminor","image_flags","visit","filt"]
def unit(ra,dec):
    r=np.deg2rad(np.asarray(ra,float)); d=np.deg2rad(np.asarray(dec,float))
    return np.column_stack([np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)])
R85=2*np.sin(np.deg2rad(85/3600)/2)
SHIFTS=[(0,0),(30,0),(-30,0),(0,30),(0,-30),(60,0),(-60,0),(0,60),(0,-60)]
for prog,cats in [("1062",["racs_low"]),("1084",["vlass"])]:
    frames=[]
    for cat in cats:
        d=pd.read_csv(f"{OUT}/radio_clean_{prog}_{cat}.csv")
        for i,r in d.iterrows():
            for si,(dra,ddec) in enumerate(SHIFTS):
                frames.append(dict(ridx=int(i),cat=cat,shift=si,ra=float(r.ra_deg)+dra/3600/np.cos(np.deg2rad(float(r.dec_deg))),dec=float(r.dec_deg)+ddec/3600,radio_id=str(r.radio_id),flux_mJy=float(r.flux_mJy)))
    pos=pd.DataFrame(frames); pos.to_csv(f"{OUT}/target_positions_{prog}.csv",index=False)
    print(prog,"targets",len(pos),flush=True)
    tree=cKDTree(unit(pos.ra.values,pos.dec.values))
    files=sorted(glob.glob(f"work/highz/cat/{prog}/*.parquet"))
    print(prog,"files",len(files),flush=True)
    t0=time.time(); kept=[]; denom=[]
    colour_filt="f062" if prog=="1062" else "f106"
    for fi,f in enumerate(files):
        try: t=pq.read_table(f,columns=COLS)
        except Exception as e: print("readfail",f,e,flush=True); continue
        ra=t.column("ra").to_numpy(zero_copy_only=False); dec=t.column("dec").to_numpy(zero_copy_only=False)
        if len(ra)==0: continue
        dist,idx=tree.query(unit(ra,dec),k=1); m=dist<=R85
        if m.sum():
            sub=t.take(np.where(m)[0]).to_pandas(); sub["target_row"]=idx[m]; sub["cellfile"]=os.path.basename(f); kept.append(sub)
        # denominator prim rows for f158 + colour filter (full footprint scan)
        filt=t.column("filt").to_pandas().astype(str).str.lower()
        sel=filt.isin(["f158",colour_filt]).values
        if sel.sum():
            sub2=t.take(np.where(sel)[0]).to_pandas()
            prim=(sub2.det_significance>=5)&(sub2.psf_flux>0)&(sub2.psf_flux/sub2.psf_flux_err>=3)
            if prim.sum(): denom.append(sub2[prim])
        if fi%50==0: print(prog,fi,"elapsed",round(time.time()-t0,1),"kept",sum(len(k) for k in kept),"denomrows",sum(len(k) for k in denom),flush=True)
    K=pd.concat(kept,ignore_index=True) if kept else pd.DataFrame(columns=COLS)
    K.to_parquet(f"{OUT}/roman_near_{prog}.parquet",index=False)
    D=pd.concat(denom,ignore_index=True) if denom else pd.DataFrame()
    D.to_parquet(f"{OUT}/roman_denom_rows_{prog}.parquet",index=False)
    print(prog,"DONE kept",len(K),"denomrows",len(D),"elapsed",round(time.time()-t0,1),flush=True)
print("ALLDONE")
