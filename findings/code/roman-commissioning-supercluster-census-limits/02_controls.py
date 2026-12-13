import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Frozen controls (RULES 2026-12-12): (a) uniform shuffle, (b) depth-stratified
shuffle, 20 each per field, identical pipeline; (c) magnitude shuffle diagnostic.
usage: 02_controls.py <prog>"""
import sys, json
sys.path.insert(0,"code/muse_superclusters")
import numpy as np, pandas as pd
from sclib import load_field, analyse_points, draw_uniform, super_stats, SUFFIX
prog=sys.argv[1]
F=load_field(prog); G=F["G"]; XY=F["XY"]
rng=np.random.default_rng(20261212)
summ=json.load(open(f"work/muse_superclusters/census_{prog}{SUFFIX}.json"))
real=analyse_points(F,XY); rs=super_stats(F,real)
print(prog,"real",rs,flush=True)
out=dict(prog=prog,real=rs,real_regions=real["regions"])
for name,stratified in [("uniform",False),("stratified",False)]:
    pass
for name,stratified in [("uniform",False),("stratified",True)]:
    rows=[]; fr=[]; ar=[]
    for i in range(20):
        pts=draw_uniform(F,len(XY),rng,stratified=stratified)
        a=analyse_points(F,pts); s=super_stats(F,a); rows.append(s); fr.append(s["super_frac"]); ar.append(s["area_arcmin2"])
        print(prog,name,i,s["n_super"],round(s["super_frac"],4),s["n_regions_ge5"],flush=True)
    out[name]=dict(super_frac_mean=float(np.mean(fr)),super_frac_sd=float(np.std(fr)),super_frac_list=[float(x) for x in fr],
                   n_super_mean=float(np.mean([r["n_super"] for r in rows])),n_super_sd=float(np.std([r["n_super"] for r in rows])),
                   area_mean=float(np.mean(ar)),area_sd=float(np.std(ar)),
                   n_regions_ge5_mean=float(np.mean([r["n_regions_ge5"] for r in rows])),
                   Nmed_mean=float(np.mean([r["Nmed"] for r in rows])))
# magnitude shuffle diagnostic on real excess union
try:
    vg=pd.read_parquet(f"work/muse_superclusters/excess_galaxies_{prog}{SUFFIX}.parquet")
except Exception:
    vg=pd.DataFrame(columns=["m158"])
# positions of excess galaxies -> indices in G by exact row order is not stored; use counts via dilated mask recompute
mem=real["dilated"][real["iy"],real["ix"]]
idx=np.where(mem)[0]
if len(idx):
    allm=G.m158.values; meds=[]
    for i in range(100):
        perm=rng.permutation(allm); meds.append(float(np.median(perm[idx])))
    out["mag_shuffle"]=dict(n_excess_gal=int(len(idx)),median_m_excess=float(np.median(allm[idx])),
        shuffled_median_mean=float(np.mean(meds)),shuffled_median_sd=float(np.std(meds)))
else:
    out["mag_shuffle"]=dict(n_excess_gal=0)
# random apertures diagnostic (voids c)
Nall=real["N"].ravel(); eidx=np.where(F["eligible"])[0]
nsup=int(real["n_super"]); draws=[]
for i in range(200):
    sel=rng.choice(eidx,size=max(nsup,1),replace=False); draws.append(float(np.mean(Nall[sel])))
out["random_apertures"]=dict(n_super_apertures=nsup,n_draws=200,
    mean_count_mean=float(np.mean(draws)),mean_count_sd=float(np.std(draws)),
    super_mean_count=float(np.mean(Nall[real["super"].ravel()])) if nsup else None,
    eligible_median=float(np.median(Nall[F["eligible"]])))
json.dump(out,open(f"work/muse_superclusters/controls_{prog}{SUFFIX}.json","w"),indent=1)
print(json.dumps(out)[:2000],flush=True)
