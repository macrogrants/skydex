#!/usr/bin/env python
import os,sys
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
sys.path.insert(0,"code/muse_lmcdipperiods")
import numpy as np, pandas as pd
from blslib import PERIODS, cadence
W="work/muse_lmcdipperiods"
U=pd.read_csv(f"{W}/stars_unified.csv"); Z=np.load(f"{W}/lc_cache.npz")
bins=np.array([0.25,0.5,1,2,4,8,12.0]); bidx=np.digitize(PERIODS,bins)-1
agg=np.zeros((len(bins)-1,3)) # excluded, unconstrained, consistent per star-period
perstar=[]
for i in range(len(U)):
 n=int(Z["n"][i]); t=Z["t"][i,:n]; y=Z["y"][i,:n].copy(); dy=Z["dy"][i,:n]
 ok=np.isfinite(y); t=t[ok]; y=y[ok]; dy=dy[ok]
 meddy=float(np.median(dy)); cad=cadence(t,None)
 depth0=float(U.depth_cat[i]); dur=float(U.dur_h[i])/24.0; t0=float(U.t_anchor[i])
 yy=np.where(np.isfinite(y),y,0.0); cs=np.r_[0,np.cumsum(yy)]; cn=np.r_[0,np.cumsum(np.isfinite(y).astype(float))]
 half=0.75*dur; expn=2*half/cad
 excl=np.zeros(len(PERIODS),bool); unc=np.zeros(len(PERIODS),bool)
 for pi,P in enumerate(PERIODS):
  kmin=int(np.ceil((t.min()-t0)/P)); kmax=int(np.floor((t.max()-t0)/P))
  ks=np.arange(kmin,kmax+1); ks=ks[ks!=0]
  if len(ks)==0: unc[pi]=True; continue
  cen=t0+ks*P
  lo=np.searchsorted(t,cen-half); hi=np.searchsorted(t,cen+half)
  cnt=cn[hi]-cn[lo]; cov=cnt>=max(8,0.4*expn)
  if not cov.any(): unc[pi]=True; continue
  dw=np.full(len(cen),np.nan); dw[cov]=-(cs[hi[cov]]-cs[lo[cov]])/np.maximum(cnt[cov],1)
  sw=meddy/np.sqrt(np.maximum(cnt,1))
  bad=cov&(dw<0.35*depth0)&((depth0-dw)>5*sw)
  excl[pi]=bool(bad.any())
 for bi in range(len(bins)-1):
  m=bidx==bi; agg[bi,0]+=int(excl[m].sum()); agg[bi,1]+=int((unc[m]).sum()); agg[bi,2]+=int((~excl[m]&~unc[m]).sum())
 rec=dict(name=U.name[i],source=U.source[i],frac_excl=float(excl.mean()),frac_unc=float(unc.mean()))
 for bi in range(len(bins)-1):
  m=bidx==bi; rec[f"excl_bin{bi}"]=float(excl[m].mean()); rec[f"unc_bin{bi}"]=float(unc[m].mean())
 perstar.append(rec)
 if i%400==0: print(i,flush=True)
A=pd.DataFrame(agg,columns=["excluded","unconstrained","consistent"]); A["bin"]=[f"{bins[i]}-{bins[i+1]}d" for i in range(len(bins)-1)]; A["n_starperiod"]=A[["excluded","unconstrained","consistent"]].sum(axis=1); A["frac_excl"]=A.excluded/A.n_starperiod; A["frac_unc"]=A.unconstrained/A.n_starperiod
A.to_csv(f"{W}/exclusion_by_periodbin.csv",index=False); pd.DataFrame(perstar).to_csv(f"{W}/exclusion_perstar.csv",index=False)
print(A.to_string()); print("overall excl frac",agg[:,0].sum()/agg.sum())
