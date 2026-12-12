import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd, glob
A=pd.read_csv("work/muse_spin/tracklets.csv")
ctxy={}
for f in glob.glob("work/movers/candidates/CT1-*_astrometry.csv"):
    d=pd.read_csv(f)
    for r in d.itertuples(): ctxy[r.exp]=(r.x_psf,r.y_psf)
rows=[]
for r in A.itertuples():
    x,y=(r.x,r.y) if np.isfinite(r.x) else ctxy.get(r.exp_id,(np.nan,np.nan))
    if not np.isfinite(x): continue
    prog="1049" if r.exp_id.startswith("r01049") else "1020"
    f1=f"work/movers/cat/{prog}/{r.exp_id}_{r.filt}.parquet"; f2=f"work/transients/cat/{prog}/{r.exp_id}_{r.filt}.parquet"
    f=f1 if os.path.exists(f1) else (f2 if os.path.exists(f2) else None)
    if not f: continue
    c=pd.read_parquet(f,columns=["x_psf","y_psf","psf_flux","det"])
    c=c[c.det==int(r.det)]
    d=np.hypot(c.x_psf.values-x,c.y_psf.values-y)
    order=np.argsort(d)
    # nearest is the mover itself; next nearest is neighbour
    if len(order)<2: continue
    j=order[1]
    rows.append(dict(object=r.object,visit=r.visit,exp=r.exp_id,filt=r.filt,nearest_other_px=float(d[j]),
                     nearest_other_arcsec=float(d[j]*0.11),neighbour_flux=float(c.psf_flux.values[j]),
                     flux_ratio=float(c.psf_flux.values[j]/r.flux) if r.flux>0 else np.nan))
N=pd.DataFrame(rows); N.to_csv("work/muse_spin/track_neighbours.csv",index=False)
S=N.groupby("object").agg(n=("exp","size"),min_sep_arcsec=("nearest_other_arcsec","min"),
                          med_sep_arcsec=("nearest_other_arcsec","median"),
                          max_flux_ratio=("flux_ratio","max")).reset_index()
S.to_csv("work/muse_spin/neighbour_summary.csv",index=False)
print(S.to_string(index=False))
print(N.nsmallest(8,"nearest_other_arcsec").to_string(index=False))
