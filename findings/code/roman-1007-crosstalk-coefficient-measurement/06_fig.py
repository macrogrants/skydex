import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys, json
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work","muse_1007crosstalk")+os.sep
SK=os.path.join(ROOT,"skydex","muse_1007crosstalk","assets")+os.sep; os.makedirs(SK,exist_ok=True)
P=pd.read_csv(W+"pairs.csv"); G=pd.read_csv(W+"groups.csv"); PL=json.load(open(W+"planted_summary.json"))
maps=["same","xmirror","ymirror","both"]
fig,ax=plt.subplots(2,2,figsize=(10,8))
for a,m in zip(ax.ravel(),maps):
    z=np.full((18,18),np.nan); d=np.zeros((18,18),bool)
    for r in P[P.mapping==m].itertuples():
        z[int(r.src_det)-1,int(r.vic_det)-1]=r.coeff; d[int(r.src_det)-1,int(r.vic_det)-1]=bool(r.gate)
    a.imshow(np.where(np.isfinite(z),z*1e4,np.nan),cmap="RdBu_r",vmin=-3,vmax=3)
    ys,xs=np.where(d)
    if len(xs): a.plot(xs,ys,"ko",ms=5)
    a.set_title(f"{m}: median coeff x1e4 (dots = pass frozen gate)")
    a.set_xlabel("victim detector"); a.set_ylabel("source detector")
    a.set_xticks(range(0,18,3)); a.set_yticks(range(0,18,3))
fig.suptitle("Program 1007 detector-to-detector crosstalk, bright sources, clean rows\n%d pair-mapping groups pass the frozen gate; planted recovery PASS=%s"%(int(P.gate.sum()),PL.get("PASS")))
fig.tight_layout(rect=[0,0,1,0.94]); fig.savefig(SK+"crosstalk_1007.png",dpi=110)
fig2,ax2=plt.subplots(1,3,figsize=(11,3.8),sharey=True)
for a,grp,lab,key in [(ax2[0],"per_filter","filter","filt"),(ax2[1],"per_pointing_subset","pointing subset","pointing_subset"),(ax2[2],"per_sample","source sample controls","sample")]:
    sub=G[G.group==grp]
    for m in maps:
        s=sub[sub.mapping==m].reset_index(drop=True).sort_values(key)
        a.errorbar(np.arange(len(s)),s.coeff.values*1e4,yerr=s.se_coeff.values*1e4,fmt="o-",ms=3,capsize=2,label=m)
        a.set_xticks(np.arange(len(s))); a.set_xticklabels([str(v) for v in s[key]],rotation=45,ha="right",fontsize=7)
    a.axhline(0,color="k",lw=0.8); a.set_title(lab); a.set_ylabel("coeff x1e4")
ax2[0].legend(fontsize=7)
fig2.suptitle("Crosstalk coefficient splits under the frozen groups (tables.txt has gate outcomes)")
fig2.tight_layout(rect=[0,0,1,0.88]); fig2.savefig(SK+"crosstalk_splits.png",dpi=110)
for f in ("crosstalk_1007.png","crosstalk_splits.png"): print(f,os.path.getsize(SK+f))
print("DONE fig")
