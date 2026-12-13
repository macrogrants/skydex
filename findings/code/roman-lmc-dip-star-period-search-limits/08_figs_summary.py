#!/usr/bin/env python
import os,sys
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd, json
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
W="work/muse_lmcdipperiods"
R=pd.read_csv(f"{W}/bls_results.csv"); I=pd.read_csv(f"{W}/injections.csv"); X=pd.read_csv(f"{W}/exclusion_by_periodbin.csv"); U=pd.read_csv(f"{W}/stars_unified.csv")
# fig1 injections
fig,ax=plt.subplots(figsize=(7,4),dpi=110)
for depth,lab in [(0.08,"depth 0.08"),(0.25,"depth 0.25")]:
 g=I[I.depthinj==depth].groupby("Pinj").agg(p=("precise","mean"),pa=("passer","mean"),pp=("pass_precise","mean"))
 ax.plot(g.index,g.p,"o-",label=f"{lab} precise")
 ax.plot(g.index,g.pa,"s--",label=f"{lab} passer")
ax.set_xscale("log"); ax.set_xlabel("Injected period (d)"); ax.set_ylabel("Fraction"); ax.set_ylim(-0.05,1.05); ax.legend(fontsize=8); ax.grid(alpha=.3)
fig.tight_layout(); fig.savefig(f"{W}/injection_recovery.png"); plt.close(fig)
# fig2 exclusion + passer counts
fig,axes=plt.subplots(1,2,figsize=(8,3.6),dpi=110)
axes[0].bar(X.bin,X.frac_excl,color="#257de0",label="excluded"); axes[0].bar(X.bin,X.frac_unc,bottom=X.frac_excl,color="#cccccc",label="unconstrained")
axes[0].set_ylabel("Fraction of star-periods"); axes[0].set_xlabel("Period bin (d)"); axes[0].tick_params(labelrotation=30); axes[0].legend(fontsize=8); axes[0].set_ylim(0,1)
kinds=["real","scr","inv"]; vals=[]; labs=[]
for k,gg in R.groupby("kind"):
 if k=="scr":
  for s,gs in gg.groupby("seed"): pass
  vals.append(int(gg.groupby("seed").passer.sum().mean()*10)/10); labs.append("102 scr*")
 else:
  vals.append(int(gg.passer.sum())); labs.append(k)
# simpler: real, mean scr per 2307, inv
vals=[int(R[(R.kind=="real")].passer.sum()), float(R[R.kind=="scr"].groupby("seed").passer.sum().mean()), int(R[R.kind=="inv"].passer.sum())]
axes[1].bar(["real","scrambled\n(mean of 3)","inverted"],vals,color=["#257de0","#e07b39","#888888"])
axes[1].set_ylabel("Passers (of 2,307)"); axes[1].set_title("Frozen passer counts",fontsize=10)
for j,v in enumerate(vals): axes[1].text(j,v+0.3,f"{v:g}",ha="center")
fig.tight_layout(); fig.savefig(f"{W}/exclusion_and_passers.png"); plt.close(fig)
summ=dict(n_stars=int(len(U)),n_B=int((U.source=="B").sum()),n_Aonly=int((U.source=="Aonly").sum()),
 real_passer=int(R[(R.kind=="real")].passer.sum()), inv_passer=int(R[R.kind=="inv"].passer.sum()),
 scr_passers=[int(x) for x in R[R.kind=="scr"].groupby("seed").passer.sum().values],
 real_maxSNR=float(R[R.kind=="real"].SNR_fold.max()), scr_maxSNR=float(R[R.kind=="scr"].SNR_fold.max()))
for k in ["real","inv"]:
 g=R[R.kind==k]; summ[f"{k}_passer_names"]=g[g.passer].name.tolist()[:20]
print(json.dumps(summ,indent=1))
open(f"{W}/summary.json","w").write(json.dumps(summ,indent=1))
for f in ["injection_recovery.png","exclusion_and_passers.png"]:
 p=f"{W}/{f}"; print(f,os.path.getsize(p))
