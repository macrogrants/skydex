import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
BASE="the project root"; OUT=f"{BASE}/work/muse_qsolocus/results"
def mag(f): return 31.4-2.5*np.log10(np.where(np.asarray(f)>0,np.asarray(f),np.nan))
fig,axes=plt.subplots(1,2,figsize=(10,4.5))
# 1062
P=pd.read_csv(f"{OUT}/passers_1062.csv")
ax=axes[0]
ax.scatter(P.iloc[:,0]*0+P["c1_f062-f158"],P["c2_f106-f158"],s=2,alpha=0.25,label="1062 passers (6671)")
ax.add_patch(plt.Rectangle((-0.40,-0.35),1.45,0.85,fill=False,ls="--",color="k"))
R=pd.read_csv(f"{OUT}/positive_1062.csv")
for f in ["f062","f106","f158"]: R[f"m_{f}"]=mag(R[f"M_psf_{f}"].values)
sel=R.M_ext_f158.values<0.2
ax.scatter((R.m_f062-R.m_f158)[sel],(R.m_f106-R.m_f158)[sel],s=28,marker="+",color="r",label="known QSO controls z1-2.5 point-like")
ax.set_xlabel("F062-F158"); ax.set_ylabel("F106-F158"); ax.set_title("1062 (EDFS) locus box"); ax.legend(fontsize=7); ax.set_xlim(-1,2.5); ax.set_ylim(-1,1.2)
# 1084A
P=pd.read_csv(f"{OUT}/passers_1084.csv"); P=P[P.tier=="1084A"]
ax=axes[1]
ax.scatter(P["c1_f087-f158"],P["c2_f106-f158"],s=2,alpha=0.25,label="1084A passers")
ax.add_patch(plt.Rectangle((-0.50,-0.35),1.10,0.85,fill=False,ls="--",color="k"))
R=pd.read_csv(f"{OUT}/positive_1084.csv")
for f in ["f087","f106","f158"]: R[f"m_{f}"]=mag(R[f"M_psf_{f}"].values if f"M_psf_{f}" in R else np.nan)
sel=(R.M_ext_f158.values<0.2)&np.isfinite(R.m_f087.values)
ax.scatter((R.m_f087-R.m_f158)[sel],(R.m_f106-R.m_f158)[sel],s=28,marker="+",color="r",label="known QSO controls point-like")
ax.set_xlabel("F087-F158"); ax.set_ylabel("F106-F158"); ax.set_title("1084 (PFAC) Tier A locus box"); ax.legend(fontsize=7); ax.set_xlim(-1.5,1.5); ax.set_ylim(-1,1.2)
fig.tight_layout(); fig.savefig(f"{OUT}/colour_colour.webp",dpi=110)
print("wrote colour_colour.webp")
# funnel chart: real vs shift+0.7 vs scramble per tier A/B
F=pd.read_csv(f"{OUT}/funnel.csv")
fig,ax=plt.subplots(figsize=(10,3.8))
labs=[f"{r.prog}/{r.tier}/{r.magtier}" for r in F.itertuples()]
x=np.arange(len(F)); w=0.27
ax.bar(x-w,F.real,w,label="real"); ax.bar(x,F["shift+0.7"],w,label="shift +0.7"); ax.bar(x+w,F.scramble_mean,w,label="scrambled mean")
ax.set_xticks(x); ax.set_xticklabels(labs,rotation=45,fontsize=7); ax.set_yscale("log"); ax.set_ylabel("count (log)"); ax.legend(fontsize=8)
ax.set_title("Frozen-box counts: real vs shifted vs scrambled (clean point-like, ndet>=2)")
fig.tight_layout(); fig.savefig(f"{OUT}/funnel_counts.webp",dpi=110)
print("wrote funnel_counts.webp")
