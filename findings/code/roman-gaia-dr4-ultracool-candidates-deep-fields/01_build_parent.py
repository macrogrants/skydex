import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import glob, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def ab(fl): return 31.4-2.5*np.log10(np.where(fl>0,fl,np.nan))
os.makedirs("work/muse_gaiadr4ucool/parent",exist_ok=True)
for prog,src in [("1049","work/pm/cosmos/roman_master.parquet"),("1062","work/pm/edfs1062/roman_master.parquet")]:
    M=pd.read_parquet(src)
    cols=["rid","ra","dec","mjd","nexp","nep","sharp","ext","fwhm","ell","nn","edge_med","edge_min","snmax"]
    for c in M.columns:
        if (c.startswith("mag_f") or c.startswith("sn_f") or c.startswith("n_f")) and c not in cols: cols.append(c)
    M=M[cols].copy(); M["prog"]=prog
    pt=(M.ext<=0.5)&M.sharp.between(0.5,1.1)
    bright=(M.mag_f158<=21.0)&(M.sn_f158>=10)&np.isfinite(M.mag_f158)
    S=M[pt&bright].copy()
    S.to_parquet(f"work/muse_gaiadr4ucool/parent/roman_{prog}.parquet",index=False)
    print(prog,"master",len(M),"parent<=21 pointlike sn>=10",len(S),flush=True)
# 1084
prog="1084"; files=sorted(glob.glob("work/highz/cat/1084/*.parquet")); print("1084 files",len(files),flush=True)
cols=["ra","dec","psf_flux","psf_flux_err","sharpness","ellipticity","fwhm","is_extended","filt","visit"]
parts=[]; flim=10**((31.4-21.0)/2.5)
for i,f in enumerate(files):
    try: d=pd.read_parquet(f,columns=cols)
    except Exception as e: print("skip",f,e,flush=True); continue
    d=d[np.isfinite(d.psf_flux)&(d.psf_flux>=flim)]
    if len(d): parts.append(d)
    if i%200==0: print(" file",i,flush=True)
D=pd.concat(parts,ignore_index=True); del parts
D["filt"]=D["filt"].astype(str).str.lower()
print("bright rows all filters",len(D),D.filt.value_counts().to_dict(),flush=True)
Dn=D[D.filt=="f158"].copy()
dec0=np.radians(np.median(Dn.dec.values))
xy=np.column_stack([Dn.ra.values*np.cos(dec0),Dn.dec.values])
tree=cKDTree(xy); pr=tree.query_pairs(0.6/3600.0,output_type="ndarray")
print("pairs",len(pr),flush=True)
g=coo_matrix((np.ones(len(pr),np.int8),(pr[:,0],pr[:,1])),shape=(len(Dn),len(Dn)))
lab=connected_components(g,directed=False)[1]; Dn["lab"]=lab
Dn["mag"]=ab(Dn.psf_flux.values); Dn["sn"]=Dn.psf_flux.values/Dn.psf_flux_err.values
agg=Dn.groupby("lab").agg(ra=("ra","median"),dec=("dec","median"),mag_f158=("mag","median"),sn_f158=("sn","median"),sharp=("sharpness","median"),ell=("ellipticity","median"),fwhm=("fwhm","median"),ext=("is_extended","mean"),n_f158=("mag","size"),nvis=("visit","nunique")).reset_index()
agg["prog"]=prog; agg["rid"]=agg["lab"]; agg["nexp"]=agg["n_f158"]; agg["nep"]=agg["nvis"]
print("1084 clusters",len(agg),flush=True)
treeC=cKDTree(np.column_stack([agg.ra.values*np.cos(dec0),agg.dec.values]))
for filt in sorted(set(D.filt)-{"f158"}):
    sub=D[D.filt==filt]; sxy=np.column_stack([sub.ra.values*np.cos(dec0),sub.dec.values])
    dist,idx=treeC.query(sxy); ok=dist<=0.6/3600.0
    mags=ab(sub.psf_flux.values); sns=sub.psf_flux.values/sub.psf_flux_err.values
    for nm,vals in [(f"mag_{filt}",mags),(f"sn_{filt}",sns)]:
        s=pd.Series(vals[ok]); ii=idx[ok]; med=s.groupby(ii).median()
        if f"{nm}" not in agg: agg[nm]=np.nan
        agg.loc[med.index.values,nm]=med.values
    cnt=pd.Series(mags[ok]).groupby(idx[ok]).size()
    agg[f"n_{filt}"]=0; agg.loc[cnt.index.values,f"n_{filt}"]=cnt.values
    print(" ",filt,"matched",len(cnt),flush=True)
for f in ["f062","f087","f106","f129","f184"]:
    for pre in ["mag_","sn_","n_"]:
        if f"{pre}{f}" not in agg: agg[f"{pre}{f}"]=np.nan if pre!="n_" else 0
pt=(agg.ext<=0.5)&(agg.ell<=0.5)&agg.sharp.between(0.3,1.3)
bright=(agg.mag_f158<=21.0)&(agg.sn_f158>=10)
S=agg[pt&bright].copy()
S.to_parquet("work/muse_gaiadr4ucool/parent/roman_1084.parquet",index=False)
print("1084 parent",len(S),"of bright",int(bright.sum()),flush=True)
print("DONE",flush=True)
