import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd, glob
from scipy.spatial import cKDTree
BASE="the project root"
def unit(ra,dec):
    r=np.deg2rad(ra); d=np.deg2rad(dec)
    return np.column_stack([np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)])
def mag(f): return 31.4-2.5*np.log10(f)
parents=pd.read_csv(f"{BASE}/work/qsopair/parents.csv")
# masters 1062/1084
for prog,field in [("1062","F09"),("1084","F34")]:
    cols=["ra","dec","cell"]+[f"{p}_{f}" for f in ["f062","f087","f106","f129","f158","f184"] for p in ["psf","f2","e2","ext","r50","fwhm","ndet","nsn5","ncov"]]
    # some cols may not exist for a filter in a prog; intersect later
    frames=[]
    for fn in sorted(glob.glob(f"{BASE}/work/highz/master/{prog}_*.parquet")):
        import pyarrow.parquet as pq
        names=pq.read_schema(fn).names
        use=[c for c in cols if c in names]
        frames.append(pd.read_parquet(fn,columns=use))
    M=pd.concat(frames,ignore_index=True)
    print(prog,"master rows",len(M), "cols", [c for c in M.columns][:8],"...",flush=True)
    tree=cKDTree(unit(M.ra.values,M.dec.values))
    P=parents[(parents.field==field)&(parents.z>=1.0)&(parents.z<=2.5)].copy()
    print(prog,field,"controls z1-2.5",len(P),flush=True)
    if len(P)==0: continue
    dist,idx=tree.query(unit(P.ra.values,P.dec.values),k=1)
    sep=np.rad2deg(dist)*3600.0
    P["sep_arcsec"]=sep
    hit=sep<2.0
    print(prog,"matched<2arcsec",int(hit.sum()),"of",len(P),flush=True)
    R=P[hit].copy(); J=idx[hit]
    for c in M.columns:
        if c not in ("ra","dec"): R["M_"+c]=M[c].values[J]
    R["M_ra"]=M.ra.values[J]; R["M_dec"]=M.dec.values[J]
    out=f"{BASE}/work/muse_qsolocus/results/positive_{prog}.csv"
    R.to_csv(out,index=False); print("wrote",out,len(R),flush=True)
    # colours only for matched controls (clean point-like subset printed)
    def has(f): return f"M_psf_{f}" in R.columns
    for f in ["f062","f087","f106","f129","f158","f184"]:
        if f"M_psf_{f}" in R.columns:
            R[f"m_{f}"]=mag(R[f"M_psf_{f}"].values)
    for a,b in [("f062","f158"),("f087","f158"),("f106","f158"),("f129","f158"),("f158","f184")]:
        if f"m_{a}" in R and f"m_{b}" in R:
            cc=R[f"m_{a}"]-R[f"m_{b}"]; cc=cc[np.isfinite(cc)]
            if len(cc): print(f" {prog} {a}-{b} n={len(cc)} q05/25/50/75/95={np.round(np.nanpercentile(cc,[5,25,50,75,95]),2)}",flush=True)
    if "M_ext_f158" in R and "m_f158" in R:
        ext=R["M_ext_f158"].values; print(prog,"ext_f158<0.2:",int(np.sum(ext<0.2)),"/",len(R)," m158 median",round(float(np.nanmedian(R.m_f158)),2),flush=True)
        sub=R[ext<0.2]
        for a,b in [("f062","f158"),("f087","f158"),("f106","f158"),("f129","f158"),("f158","f184")]:
            if f"m_{a}" in sub:
                cc=sub[f"m_{a}"]-sub[f"m_{b}"]; cc=cc[np.isfinite(cc)]
                if len(cc): print(f"  POINT {prog} {a}-{b} n={len(cc)} q05/25/50/75/95={np.round(np.percentile(cc,[5,25,50,75,95]),2)}",flush=True)
# 1049 single colour via redcompact sample
prog="1049"; field="F19"
S=pd.read_parquet(f"{BASE}/work/muse_redcompact/sample_{prog}.parquet")
print("1049 sample rows",len(S),flush=True)
tree=cKDTree(unit(S.ra.values,S.dec.values))
P=parents[(parents.field==field)&(parents.z>=1.0)&(parents.z<=2.5)].copy()
print("1049 controls z1-2.5",len(P),flush=True)
dist,idx=tree.query(unit(P.ra.values,P.dec.values),k=1); sep=np.rad2deg(dist)*3600.0
P["sep_arcsec"]=sep; hit=sep<2.0; print("1049 matched<2",int(hit.sum()),flush=True)
R=P[hit].copy(); J=idx[hit]
for c in S.columns:
    if c not in ("ra","dec"): R["S_"+c]=S[c].values[J]
R.to_csv(f"{BASE}/work/muse_qsolocus/results/positive_1049.csv",index=False)
EE={"f062":0.80,"f158":0.62}
for f in ["f062","f158"]:
    R[f"m_{f}"]=mag(R[f"S_f_{f}"].values/EE[f])
cc=R.m_f062-R.m_f158; cc=cc[np.isfinite(cc)]
print(f"1049 POINT? all f062-f158 n={len(cc)} q05/25/50/75/95={np.round(np.percentile(cc,[5,25,50,75,95]),2)}",flush=True)
if "S_ext_f158" in R:
    sub=R[R.S_ext_f158.values<0.5]; cc2=sub.m_f062-sub.m_f158; cc2=cc2[np.isfinite(cc2)]
    print(f"1049 ext<0.5 n={len(sub)} f062-f158 q05/25/50/75/95={np.round(np.percentile(cc2,[5,25,50,75,95]),2) if len(cc2) else []}",flush=True)
