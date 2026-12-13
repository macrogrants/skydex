#!/usr/bin/env python
import os,sys
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
sys.path.insert(0,"code/muse_lmcdipperiods")
import numpy as np, pandas as pd
W="work/muse_lmcdipperiods"
U=pd.read_csv(f"{W}/stars_unified.csv"); R=pd.read_csv(f"{W}/bls_results.csv"); Z=np.load(f"{W}/lc_cache.npz")
real=R[(R.kind=="real")].sort_values("SNR_fold",ascending=False)
top=real[real.passer].head(10)
print("n passers real",int(real.passer.sum()))
try: vd=pd.read_csv("work/lmcvar/pix/verify_dips.csv")
except Exception as ex: vd=pd.DataFrame(); print(ex)
rows=[]
def fold_depth(t,y,P,t0,dur):
 ok=np.isfinite(y)&np.isfinite(t); t=t[ok]; y=y[ok]
 ph=((t-t0)/P+0.5)%1-0.5; ine=np.abs(ph)*P<=dur/2
 if ine.sum()<5: return np.nan,np.nan,0
 d=float(-np.median(y[ine])); sig=float(1.4826*np.nanmedian(np.abs(y-np.nanmedian(y))))
 return d, d/(sig/np.sqrt(ine.sum())), int(ine.sum())
for e in top.itertuples():
 u=U[U.name==e.name].iloc[0]; i=int(np.where(U.name.values==e.name)[0][0]); n=int(Z["n"][i])
 t=Z["t"][i,:n]; yap=Z["yap"][i,:n]
 dap,sap,nap=fold_depth(t,yap,e.P,e.t0,e.dur)
 pix=""
 if len(vd):
  mm=vd[(vd.det==u.detB)&(vd.sid==int(u.sidB))]
  if len(mm): pix=f"dip_ok={bool(mm.dip_ok.iloc[0])} on_target={bool(mm.on_target.iloc[0])} depth_pix/depth_cat={mm.depth_pix.iloc[0]/mm.depth_cat.iloc[0]:.2f}"
  else: pix="not_in_strips"
 rows.append(dict(name=e.name,P=e.P,SNR_fold=e.SNR_fold,depth_fold=e.depth_fold,depth_ap=dap,SNR_ap=sap,n_ap=nap,ratio_ap=(dap/e.depth_fold if e.depth_fold else np.nan),pix=pix,n_conf=e.n_conf))
 print(rows[-1])
pd.DataFrame(rows).to_csv(f"{W}/top_passer_checks.csv",index=False)
# also save top10 real diagnostics regardless passer for entry table of closest
real.head(15).to_csv(f"{W}/top_real_diagnostics.csv",index=False)
