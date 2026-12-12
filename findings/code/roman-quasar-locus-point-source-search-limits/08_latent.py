import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys
sys.path.insert(0,"code")
import numpy as np, pandas as pd, pyarrow.dataset as ds
from scipy.spatial import cKDTree
import s3util
BASE="the project root"; OUT=f"{BASE}/work/muse_qsolocus/results"; SCR=f"{BASE}/work/muse_qsolocus/scratch_lat"; os.makedirs(SCR,exist_ok=True)
E=pd.read_csv(f"{OUT}/epochs_uncatalogued.csv"); U=E[E.ndates_f158==1].copy()
def sph(ra,dec):
    r=np.radians(np.asarray(ra,float)); d=np.radians(np.asarray(dec,float)); return np.c_[np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)]
mast=pd.read_parquet(f"{BASE}/work/ucd/p1084_p00/master.parquet",columns=["rid","ra","dec"])
tree=cKDTree(sph(mast.ra.values,mast.dec.values)); dist,idx=tree.query(sph(U.ra.values,U.dec.values),k=1)
U["rid"]=mast.rid.values[idx]; U["mast_sep"]=dist*206265
expdf=pd.read_csv(f"{BASE}/work/ucd/p1084_p00/exposures.csv")
print(expdf.columns.tolist(), len(expdf), flush=True)
tab=ds.dataset(f"{BASE}/work/ucd/p1084_p00/det.parquet").scanner(columns=["lab","ie","det","filt","x_psf","y_psf","psf_flux"],filter=ds.field("lab").isin(sorted(U.rid.astype(int).unique().tolist()))).to_table()
det=tab.to_pandas(); print("det rows",len(det),flush=True)
fullexp=pd.read_csv(f"{BASE}/data/index/exposures_1084.csv").sort_values("mjd_mid").reset_index(drop=True)
def l4key(exp,detn,filt):
    base=exp.rsplit("_",1)[0] if exp.rsplit("_",1)[-1].lower() in ("f062","f087","f106","f129","f158","f184","f146","f213") else exp
    return f"roman/public/1084/L4/{base}_wfi{detn:02d}_{filt.lower()}_cat.parquet"
rows=[]
for _,s in U.iterrows():
    g=det[(det.lab==s.rid)&(det.filt.astype(str).str.lower()=="f158")].sort_values("ie")
    if not len(g): g=det[det.lab==s.rid].sort_values("ie")  # fallback: any-filter det row (same source)
    if not len(g):
        rows.append(dict(cid=s.cid,rid=int(s.rid),status="no det f158 row -> latent NOT CHECKED")); continue
    row=g.iloc[0]; ie=int(row.ie); detn=int(row.det); x=float(row.x_psf); y=float(row.y_psf)
    src_flux=float(row.psf_flux) if np.isfinite(row.psf_flux) else np.nan
    emjd=float(expdf.iloc[ie].mjd) if "mjd" in expdf else np.nan
    kk=int(np.argmin(np.abs(fullexp.mjd_mid.values-emjd)))
    k0=int(fullexp.index[kk]); est=0.0; info=[]
    for back in (1,2):
        pr=fullexp.iloc[k0-back]; pexp=str(pr.exp); pfilt=str(pr.filt).lower(); bf=np.nan
        dest=f"{SCR}/latcat.parquet"
        try:
            s3util.get(l4key(pexp,detn,pfilt),dest); pc=pd.read_parquet(dest)
            ddx=np.hypot(pc.x_psf.values-x,pc.y_psf.values-y); sel=(ddx<6)&np.isfinite(pc.psf_flux.values)
            if sel.any(): bf=float(np.max(pc.psf_flux.values[sel]))
            info.append(f"back{back} {pexp} {pfilt} bright6px={bf}")
        except Exception as e:
            info.append(f"back{back} {pexp} {pfilt} FAILED {type(e).__name__}: {e}")
        finally:
            if os.path.exists(dest): os.remove(dest)
        if np.isfinite(bf): est+=(1.2e-4*bf)*(1.0 if back==1 else 0.19)
    frac=est/src_flux if src_flux and np.isfinite(src_flux) else np.nan
    verdict="latent PASS (est <25% of source flux)" if (np.isfinite(frac) and frac<0.25) else ("latent SUSPECT (est >=25% of source flux)" if np.isfinite(frac) else "latent NOT CHECKED (no predecessor flux)")
    rows.append(dict(cid=s.cid,prog=1084,ra=s.ra,dec=s.dec,rid=int(s.rid),ie=ie,det=detn,x_psf=x,y_psf=y,src_psf_flux=src_flux,latent_est_flux=est,latent_frac=frac,verdict=verdict,detail="; ".join(info)))
    print(rows[-1],flush=True)
pd.DataFrame(rows).to_csv(f"{OUT}/latent_single_date.csv",index=False)
print("DONE")
