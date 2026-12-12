import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, glob, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

def ab(fl): return 31.4-2.5*np.log10(np.where(fl>0,fl,np.nan))

# --- 1049 / 1062 from pm roman_master (read-only) ---
for prog, src in [("1049","work/pm/cosmos/roman_master.parquet"),
                  ("1062","work/pm/edfs1062/roman_master.parquet")]:
    cols=["rid","ra","dec","mjd","nexp","nep","sharp","ext","fwhm","ell","nn","edge_med","edge_min","snmax"]
    M=pd.read_parquet(src)
    filts=[c[4:] for c in M.columns if c.startswith("mag_")]
    for f in filts:
        for c in [f"mag_{f}",f"sn_{f}",f"n_{f}"]:
            if c in M: cols.append(c)
    M=M[cols].copy()
    M["prog"]=prog
    pt=(M.ext<=0.5)&M.sharp.between(0.5,1.1)
    bright=(M.mag_f158<=20.0)&(M.sn_f158>=10)
    S=M[pt&bright].copy()
    S.to_parquet(f"work/muse_gaiaorphans/sample_{prog}.parquet",index=False)
    print(prog,"master rows",len(M),"f158<=20 & sn>=10:",int(bright.sum()),
          "pointlike of those:",int((pt&bright).sum()),"saved sample",len(S),flush=True)
    print("  mag_f158 range", S.mag_f158.min(), S.mag_f158.max(),
          "nep dist", S.nep.value_counts().sort_index().head(8).to_dict(),flush=True)

# --- 1084 from cached L3 sky-cell cats (read-only), bright-filtered ---
prog="1084"
files=sorted(glob.glob("work/highz/cat/1084/*.parquet"))
print("1084 files",len(files),flush=True)
cols=["ra","dec","psf_flux","psf_flux_err","sharpness","ellipticity","fwhm","is_extended","filt","visit"]
parts=[]
flim=10**((31.4-20.5)/2.5)   # AB 20.5
for i,f in enumerate(files):
    try: d=pd.read_parquet(f,columns=cols)
    except Exception as e: print("skip",f,e); continue
    d=d[np.isfinite(d.psf_flux)&(d.psf_flux>=flim)]
    if len(d): parts.append(d)
    if i%200==0: print(" file",i,flush=True)
D=pd.concat(parts,ignore_index=True); del parts
D["filt"]=D["filt"].astype(str).str.lower()
print("bright rows all filters",len(D), D.filt.value_counts().to_dict(),flush=True)
Dn=D[D.filt=="f158"].copy()
dec0=np.radians(np.median(Dn.dec.values))
xy=np.column_stack([Dn.ra.values*np.cos(dec0),Dn.dec.values])
tree=cKDTree(xy); pr=tree.query_pairs(0.6/3600.0,output_type="ndarray")
g=coo_matrix((np.ones(len(pr),np.int8),(pr[:,0],pr[:,1])),shape=(len(Dn),len(Dn)))
lab=connected_components(g,directed=False)[1]
Dn["lab"]=lab
Dn["mag"]=ab(Dn.psf_flux.values); Dn["sn"]=Dn.psf_flux.values/Dn.psf_flux_err.values
agg=Dn.groupby("lab").agg(ra=("ra","median"),dec=("dec","median"),mag_f158=("mag","median"),
    sn_f158=("sn","median"),sharp=("sharpness","median"),ell=("ellipticity","median"),
    fwhm=("fwhm","median"),ext=("is_extended","mean"),n158=("mag","size"),nvis=("visit","nunique")).reset_index()
agg["prog"]=prog; agg["rid"]=agg["lab"]; agg["nexp"]=agg["n158"]; agg["nep"]=agg["nvis"]
print("1084 f158 clusters",len(agg),"sharp median dist:",np.nanpercentile(agg.sharp,[5,25,50,75,95]).round(3),flush=True)
# match other filters to cluster centres within 0.6"
treeC=cKDTree(np.column_stack([agg.ra.values*np.cos(dec0),agg.dec.values]))
for filt in sorted(set(D.filt)-{"f158"}):
    sub=D[D.filt==filt]
    sxy=np.column_stack([sub.ra.values*np.cos(dec0),sub.dec.values])
    dist,idx=treeC.query(sxy)
    ok=dist<=0.6/3600.0
    mags=ab(sub.psf_flux.values)
    s=pd.Series(mags[ok]); ii=idx[ok]
    med=s.groupby(ii).median()
    agg[f"mag_{filt}"]=np.nan; agg.loc[med.index.values,f"mag_{filt}"]=med.values
    cnt=s.groupby(ii).size()
    agg[f"n_{filt}"]=0; agg.loc[cnt.index.values,f"n_{filt}"]=cnt.values
    print(" ",filt,"matched clusters",len(med),flush=True)
agg["mag_f106"]=agg.get("mag_f106",np.nan)
pt=(agg.ext<=0.5)&(agg.ell<=0.5)&agg.sharp.between(0.3,1.3)
bright=(agg.mag_f158<=20.0)&(agg.sn_f158>=10)
S=agg[pt&bright].copy()
S.to_parquet("work/muse_gaiaorphans/sample_1084.parquet",index=False)
print("1084 sample (bright<=20,sn>=10,pointlike):",len(S),"of bright",int(bright.sum()),flush=True)
print("  nvis dist",S.nvis.value_counts().sort_index().head(10).to_dict(),flush=True)
# per-visit median positions for 1084 sample clusters (for motion triage)
pv=Dn.groupby(["lab","visit"]).agg(ra=("ra","median"),dec=("dec","median"),mag=("mag","median"),n=("mag","size")).reset_index()
pv=pv[pv.lab.isin(set(S.lab))].copy(); pv["prog"]=prog
pv.to_parquet("work/muse_gaiaorphans/pervisit_1084.parquet",index=False)
print("pervisit rows",len(pv),flush=True)
for prog in ("1049","1062","1084"):
    S=pd.read_parquet(f"work/muse_gaiaorphans/sample_{prog}.parquet")
    print(prog,"FINAL sample",len(S),"ra",S.ra.min(),S.ra.max(),"dec",S.dec.min(),S.dec.max(),flush=True)
