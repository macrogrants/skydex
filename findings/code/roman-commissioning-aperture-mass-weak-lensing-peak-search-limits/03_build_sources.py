import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import glob, shutil, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
# 1062/1084: read-only copy-in of muse_shear2pt frozen source products (provenance in RULES sec.1)
for prog in ["1062","1084"]:
    src=f"work/muse_shear2pt/results/sources_{prog}.parquet"
    dst=f"work/muse_weakpeak/results/sources_{prog}.parquet"
    shutil.copyfile(src,dst); print(prog,"copied",dst,os.path.getsize(dst),flush=True)
# 1049: build with the same logic/cuts as muse_shear2pt 03_build_sources.py
def e_components(d):
    phi=np.deg2rad(90.0-d.orientation_sky.values.astype(float))
    ev=d.ellipticity.values.astype(float)*np.exp(2j*phi)
    return ev.real,ev.imag
prog="1049"
S=pd.read_parquet(f"work/muse_clusters/cat/sample2_{prog}.parquet").reset_index(drop=True)
S["sidx"]=np.arange(len(S))
files=sorted(glob.glob(f"work/muse_weakpeak/slim/{prog}/*.parquet"))
print(prog,"sample2",len(S),"slim files",len(files),flush=True)
dec0=np.radians(np.median(S.dec.values))
def xy(ra,dec): return np.column_stack([np.asarray(ra)*np.cos(dec0),np.asarray(dec)])
tree=cKDTree(xy(S.ra.values,S.dec.values))
psf_rows=[]; match_rows=[]; parts=[]
for f in files:
    d=pd.read_parquet(f)
    if len(d)==0: continue
    e1,e2=e_components(d); d["e1u"]=e1; d["e2u"]=e2
    flux=d.psf_flux.values.astype(float); ferr=d.psf_flux_err.values.astype(float)
    with np.errstate(all="ignore"):
        magpsf=31.4-2.5*np.log10(np.where(flux>0,flux,np.nan)); snr=flux/np.where(ferr>0,ferr,np.nan)
    d["magpsf"]=magpsf; d["snrpsf"]=snr
    m=(~d.is_extended.fillna(False).values.astype(bool))&(magpsf>=17.5)&(magpsf<=21.5)&(snr>30)&(d.nn_distance.values>1.0)&(d.x_psf.values>=20)&(d.x_psf.values<=4060)&(d.y_psf.values>=20)&(d.y_psf.values<=4060)&np.isfinite(e1)&np.isfinite(e2)
    if m.sum()>=20: p1,p2=float(np.median(e1[m])),float(np.median(e2[m]))
    else: p1,p2=0.0,0.0
    psf_rows.append(dict(prog=prog,exp=d.exp.iloc[0],det=int(d.det.iloc[0]),n_psf=int(m.sum()),psf_e1=p1,psf_e2=p2,psf_abs=float(np.hypot(p1,p2))))
    d["e1c"]=e1-p1; d["e2c"]=e2-p2
    dist,idx=tree.query(xy(d.ra.values,d.dec.values),k=1)
    ok=dist<=0.6/3600.0
    match_rows.append(dict(prog=prog,exp=d.exp.iloc[0],det=int(d.det.iloc[0]),n_file=len(d),n_match=int(ok.sum())))
    dd=d[ok].copy(); dd["sidx"]=idx[ok]
    parts.append(dd[["sidx","e1u","e2u","e1c","e2c","ellipticity","orientation_sky","semimajor","nn_distance","is_extended","psf_flags","magpsf"]])
D=pd.concat(parts,ignore_index=True) if parts else pd.DataFrame()
print(prog,"matched detections",len(D),flush=True)
if len(D):
    D["is_extended"]=D.is_extended.fillna(False).astype(float)
    g=D.groupby("sidx").agg(n_det=("e1c","size"),e1c=("e1c","median"),e2c=("e2c","median"),e1u=("e1u","median"),e2u=("e2u","median"),ell_med=("ellipticity","median"),semi_med=("semimajor","median"),nn_med=("nn_distance","median"),frac_ext=("is_extended","mean"),magpsf_med=("magpsf","median")).reset_index()
    phi=np.degrees(0.5*np.arctan2(g.e2u.values,g.e1u.values)); g["pa_sky_med"]=(90.0-phi)%180.0
    g["eabs_c"]=np.hypot(g.e1c,g.e2c); g["eabs_u"]=np.hypot(g.e1u,g.e2u)
    M=S.merge(g,on="sidx",how="inner")
else:
    M=S.iloc[0:0].copy()
M.to_parquet(f"work/muse_weakpeak/results/sources_{prog}.parquet",index=False)
pd.DataFrame(psf_rows).to_csv("work/muse_weakpeak/results/psf_vectors_1049.csv",index=False)
pd.DataFrame(match_rows).to_csv("work/muse_weakpeak/results/match_log_1049.csv",index=False)
prim=(M.m158.values>=20.0)&(M.m158.values<=24.0)&np.isfinite(M.m158.values)&(M.frac_ext.values>=0.5)&(M.semi_med.values>=0.20)&(M.nn_med.values>=1.0)&(M.eabs_c.values<0.9)&(M.n_det.values>=1)
star=(M.frac_ext.values<0.5)&(M.m158.values>=17.5)&(M.m158.values<=21.5)&(M.eabs_c.values<0.9)&(M.n_det.values>=1)
row=dict(prog=prog,n_with_shapes=len(M),n_primary=int(prim.sum()),n_star=int(star.sum()),ndet_med=float(np.median(M.n_det.values)) if len(M) else np.nan)
print(row,flush=True)
pd.DataFrame([row]).to_csv("work/muse_weakpeak/results/source_counts_1049.csv",index=False)
