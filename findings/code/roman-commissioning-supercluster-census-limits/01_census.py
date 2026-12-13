import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Frozen large-scale overdensity census. RULES.md frozen 2026-12-12 BEFORE
this script was run. usage: 01_census.py <prog>"""
import sys, json
sys.path.insert(0,"code/muse_superclusters")
import numpy as np, pandas as pd
from sclib import load_field, analyse_points, R_ARCMIN, THR, SUFFIX
from scipy.stats import ks_2samp
prog=sys.argv[1]
F=load_field(prog); G=F["G"]; XY=F["XY"]
rng=np.random.default_rng(20261212)
print(prog,"parent",len(G),"eligible",int(F["eligible"].sum()),"/",len(F["C"]),
      "cells",F["ny"],F["nx"],"nvis",F["nvis_dist"],flush=True)
def run(mask,label):
    pts=XY[mask]
    a=analyse_points(F,pts)
    vals=a["N"].ravel()[F["eligible"]]
    boots=[np.median(rng.choice(vals,size=len(vals),replace=True)) for _ in range(1000)] if len(vals) else [np.nan]
    # excess-union galaxies (exact rows via binned-cell dilated mask)
    mem_mask=a["dilated"][a["iy"],a["ix"]]
    idx=np.where(mask)[0][mem_mask]
    mag=dict(n=int(len(idx)))
    if len(idx):
        vg=G.m158.values[idx]; allm=G.m158.values[mask]
        ks=ks_2samp(vg,allm)
        mag.update(median_m=float(np.median(vg)),field_median_m=float(np.median(allm)),
                   ks_stat=float(ks.statistic),ks_p=float(ks.pvalue))
    return a,idx,dict(Nmed=float(a["Nmed"]),Nmed_boot_sd=float(np.std(boots)),
        n_super=int(a["n_super"]),super_frac=float(a["n_super"]/max(int(F["eligible"].sum()),1)),
        regions=a["regions"],mag=mag),idx
a_full,idx_full,full,_=run(np.ones(len(G),bool),"full")
a_br,idx_br,bright,_=run(G.m158.values<=22.0,"bright")
def centres_df(a):
    ra,dec=F["inv"](F["C"][:,0],F["C"][:,1])
    return pd.DataFrame(dict(x=F["C"][:,0],y=F["C"][:,1],ra=ra,dec=dec,covfrac=F["covfrac"],
        bright_dist_arcmin=F["bright_dist"],N_full=a_full["N"].ravel(),N_bright=a_br["N"].ravel(),
        eligible=F["eligible"],super_full=a_full["super"].ravel(),super_bright=a_br["super"].ravel(),
        region_full=a_full["lab"].ravel(),region_bright=a_br["lab"].ravel(),
        ratio_full=a_full["N"].ravel()/a_full["Nmed"],ratio_bright=a_br["N"].ravel()/a_br["Nmed"]))
cent=centres_df(a_full); cent.to_csv(f"work/muse_superclusters/centres_{prog}{SUFFIX}.csv",index=False)
pd.DataFrame(full["regions"]).to_csv(f"work/muse_superclusters/regions_{prog}{SUFFIX}.csv",index=False)
pd.DataFrame(bright["regions"]).to_csv(f"work/muse_superclusters/regions_bright_{prog}{SUFFIX}.csv",index=False)
G.iloc[idx_full].to_parquet(f"work/muse_superclusters/excess_galaxies_{prog}{SUFFIX}.parquet",index=False)
summ=dict(prog=prog,ra0=F["ra0"],dec0=F["dec0"],n_parent=int(len(G)),n_cells_f158=F["n_cells_f158"],
    nvis_dist=F["nvis_dist"],grid_nx=F["nx"],grid_ny=F["ny"],eligible=int(F["eligible"].sum()),
    total_centres=int(len(F["C"])),R_arcmin=R_ARCMIN,thr=THR,full=full,
    brightlim=dict(n_sub=int((G.m158.values<=22.0).sum()),**bright))
json.dump(summ,open(f"work/muse_superclusters/census_{prog}{SUFFIX}.json","w"),indent=1)
print(prog,"full Nmed",full["Nmed"],"super",full["n_super"],"regions>=5",len(full["regions"]),"uniongal",full["mag"]["n"],flush=True)
print(prog,"bright Nmed",bright["Nmed"],"super",bright["n_super"],"regions>=5",len(bright["regions"]),"uniongal",bright["mag"]["n"],flush=True)
