import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import json, numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT="work/muse_1026orphan"; os.makedirs(f"{OUT}/figs",exist_ok=True)
real=pd.read_csv(f"{OUT}/rates_real.csv"); sh=pd.read_csv(f"{OUT}/rates_shifts.csv")
S=json.load(open(f"{OUT}/select_summary.json"))
order=["S1<=18","S2 18-19","S3 19-19.5","S4 19.5-20","F20-21.5"]
x=np.arange(len(order)); w=0.38
shmean=sh.groupby("stratum").orphan_rate1.mean().reindex(order).values*100
fig,ax=plt.subplots(figsize=(8,4.2))
ax.bar(x-w/2,real.orphan_rate1.values*100,w,label="real positions",color="#2166ac")
ax.bar(x+w/2,shmean,w,label="shifted controls (mean of 4, +-30as)",color="#b2182b")
for i,(r,s) in enumerate(zip(real.orphan_rate1.values*100,shmean)):
    if r>0: ax.annotate(f"{r:.2f}%",(x[i]-w/2,r),ha="center",va="bottom",fontsize=8)
    ax.annotate(f"{int(real.n[i])}",(x[i]-w/2,-4),ha="center",fontsize=8,color="#2166ac")
ax.set_xticks(x); ax.set_xticklabels([f"{o}\nn={int(n)}" for o,n in zip(order,real.n)])
ax.set_ylabel("orphan fraction (%): no Gaia DR3"+("+DR4" if S["gaia_dr4_checked"] else " only (DR4 not checked)")+" within 1as")
ax.set_title("Program 1026 single-exposure Gaia orphan fraction by F146 stratum")
ax.legend(); ax.set_ylim(0,max(105,real.orphan_rate1.max()*100*1.15))
fig.tight_layout(); fig.savefig(f"{OUT}/figs/fig_rates.png",dpi=150); plt.close(fig)
# funnel
B=pd.read_csv(f"{OUT}/orphans_bright.csv")
stages=[("bright parents\nF146<=20",S["bright_parents"]),("orphans (primary 1as)",S["bright_orphan1"]),
        ("G2 far >2as",S["gate_counts"]["G2_far"]),("G3 no catalogue match",S["gate_counts"]["G3_nopm"]),
        ("G4 nn>=2as",S["gate_counts"]["G4_nn"]),("eligible G1-G5",S["eligible"]),("pixel cap",S["cap_n"])]
fig,ax=plt.subplots(figsize=(8,3.6))
ax.barh(range(len(stages))[::-1],[s[1] for s in stages],color="#2166ac")
for i,(_,v) in enumerate(stages): ax.annotate(str(v),(v,len(stages)-1-i),va="center",xytext=(4,0),textcoords="offset points",fontsize=9)
ax.set_yticks(range(len(stages))[::-1]); ax.set_yticklabels([s[0] for s in stages])
ax.set_xlabel("sources"); ax.set_title("Frozen gate funnel (program 1026, single exposure)")
ax.set_xlim(0,max(s[1] for s in stages)*1.18)
fig.tight_layout(); fig.savefig(f"{OUT}/figs/fig_funnel.png",dpi=150); plt.close(fig)
print("figs done")
