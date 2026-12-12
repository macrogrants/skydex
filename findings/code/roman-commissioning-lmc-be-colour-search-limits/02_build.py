import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Build the matched multi-filter catalogue for ONE program-1006 pointing (chosen in
# 00_stepzero.py as nearest to the 1018 centre): per detector, F146 catalogue sources
# matched to the other seven filters at 0.5 arcsec. No colour cut is applied here.
import sys, re, json, numpy as np, pandas as pd
sys.path.insert(0,"code/lmc")
from common import read_remote_parquet_columns
from scipy.spatial import cKDTree
ROOT="the project root"; W=f"{ROOT}/work/muse_lmcbe"
ch={}
for tok in open(f"{W}/chosen_pointing.txt").read().split():
    if "=" in tok:
        k,v=tok.split("=",1); ch[k]=v
VIS=ch["vis"]; IDX=ch["idx"]
print("chosen",VIS,IDX,ch,flush=True)
keys={}
for line in open(f"{ROOT}/data/index/keys.tsv"):
    if "public/1006/L4/" in line and "_cat.parquet" in line:
        m=re.search(r"r01006(\d{8})(\d{3})(\d{3})_\d{4}_wfi(\d\d)_(f\d+)_cat",line)
        if m and m.group(1)==VIS and m.group(3)==IDX:
            k,_,sz=line.rstrip("\n").split("\t")
            keys[(m.group(4),m.group(5))]=(k,int(sz))
print("keys found",len(keys),"expected 18x8=144",flush=True)
FILTS=["f062","f087","f106","f129","f146","f158","f184","f213"]
COLS=["ra","dec","psf_flux","psf_flux_err","sharpness","is_extended","fluxfrac_radius_50","psf_flags","x_psf","y_psf"]
def tangent(ra,dec,ra0,dec0):
    return np.c_[(np.asarray(ra)-ra0)*np.cos(np.radians(dec0)),np.asarray(dec)-dec0]*3600.0
def get(det,filt):
    k,sz=keys[(det,filt)]
    c,meta,nb=read_remote_parquet_columns(k,sz,COLS)
    return c,meta.get("roman.meta.exposure.start_time","")
out=[]; times={}
for det in [f"{i:02d}" for i in range(1,19)]:
    seed,meta_t=get(det,"f146"); times[f"wfi{det}_f146"]=meta_t
    ra=seed["ra"]; dec=seed["dec"]; n=len(ra)
    df=pd.DataFrame(dict(det=int(det),ra=ra.astype("f8"),dec=dec.astype("f8"),
        x_psf=seed.get("x_psf",np.full(n,np.nan)).astype("f4"),y_psf=seed.get("y_psf",np.full(n,np.nan)).astype("f4"),
        sharp_f146=seed["sharpness"].astype("f4"),ext_f146=seed["is_extended"].astype("f4"),
        r50_f146=seed["fluxfrac_radius_50"].astype("f4"),psff_f146=seed["psf_flags"].astype("f4")))
    for f in FILTS:
        c,t0=get(det,f); times[f"wfi{det}_{f}"]=t0
        sxy=tangent(c["ra"],c["dec"],ra[n//2],dec[n//2]); qxy=tangent(ra,dec,ra[n//2],dec[n//2])
        d,i=cKDTree(sxy).query(qxy,distance_upper_bound=0.5)
        ok=np.isfinite(d); fl=np.full(n,np.nan); er=np.full(n,np.nan)
        fl[ok]=c["psf_flux"][i[ok]]; er[ok]=c["psf_flux_err"][i[ok]]
        df[f"f_{f}"]=fl.astype("f4"); df[f"e_{f}"]=er.astype("f4")
        if f=="f146":
            df["matchdist_f146"]=d.astype("f4")
        print(det,f,"rows",len(c["ra"]),"matched",int(ok.sum()),t0,flush=True)
    out.append(df)
S=pd.concat(out,ignore_index=True)
# flag: inside the 1018 footprint (convex hull of the 1018 date-B search stars, read-only)
try:
    from scipy.spatial import ConvexHull
    from matplotlib.path import Path
    ras=[]; decs=[]
    for det in range(1,19):
        g=pd.read_parquet(f"{ROOT}/work/lmc/search/wfi{det:02d}_d1_stars.parquet",columns=["ra","dec"])
        ras.append(g.ra.to_numpy()); decs.append(g.dec.to_numpy())
    P=np.c_[np.concatenate(ras),np.concatenate(decs)]
    hull=P[ConvexHull(P).vertices]
    S["in1018"]=Path(hull).contains_points(np.c_[S.ra,S.dec])
    print("in1018 hull area pts",int(S.in1018.sum()),"of",len(S),flush=True)
except Exception as ex:
    S["in1018"]=np.nan; print("in1018 hull failed",type(ex).__name__,ex,flush=True)
S.to_parquet(f"{W}/sample_{VIS}_{IDX}.parquet",index=False)
json.dump(times,open(f"{W}/exposure_times.json","w"),indent=1)
print("done rows",len(S),"saved sample parquet + exposure_times.json")
