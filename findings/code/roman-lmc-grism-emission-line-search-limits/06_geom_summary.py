import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
# Per-detector geometry failure/success table from geom csvs + hiermodel_summary.csv.
import glob, numpy as np, pandas as pd
rows=[]
for f in sorted(glob.glob("work/muse_grism_lmc/spec/geom/*.csv")):
    if "_stars" in f: continue
    G=pd.read_csv(f)
    det=int(f.split("_wfi")[1][:2]); exp=f.split("/")[-1][:-4]
    pool=G[(G.scat<0.7)&(G.wrms<0.25)&(G.m_f158<20.0)]
    rows.append(dict(exposure=exp,detector=det,n_star=len(G),n_clean=int(G.clean.sum()) if "clean" in G else 0,
                     n_pool=len(pool),n_isolated=int(G.isolated.sum()) if "isolated" in G else 0,
                     frac_wedge=float(G.wedge.mean()) if len(G) else np.nan,frac_instrip=float(G.in_strip.mean()) if len(G) else np.nan,
                     wrms_med=round(float(G.wrms.median()),3) if len(G) else np.nan,scat_med=round(float(G.scat.median()),3) if len(G) else np.nan))
R=pd.DataFrame(rows); R.to_csv("work/muse_grism_lmc/geom_per_exposure.csv",index=False)
H=pd.read_csv("work/muse_grism_lmc/spec/hiermodel_summary.csv")
print(H.to_string(index=False))
print("\nper-detector pool totals:")
print(R.groupby("detector").n_pool.sum().to_string())
print("\nwrote geom_per_exposure.csv, exposures:",len(R))
