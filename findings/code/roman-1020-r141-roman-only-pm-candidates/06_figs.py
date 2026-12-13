import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[v]="1"
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np, pandas as pd
root="."; W=f"{root}/work/muse_eclipticpm"
pm=pd.read_parquet(f"{W}/pm_p04.parquet")
V=pd.read_csv(f"{W}/gaia_verdicts.csv").set_index("id")
vet=pd.read_csv(f"{W}/passer_vet_p04.csv").set_index("id")
def cat(r):
    if r.id not in V.index: return "other eligible"
    v=V.loc[r.id]; 
    if v.gate and v.verdict=="ABSENT" and r.id in vet.index and vet.loc[r.id].split_diff_sig<3: return "HEADLINE unknown"
    if v.gate and v.verdict=="ABSENT": return "ABSENT gate, rejected A3"
    if v.gate: return "gate, Gaia "+str(v.verdict)
    return "S/mu only, Gaia "+str(v.verdict)
pm["cat"]=pm.apply(cat,axis=1)
fig,ax=plt.subplots(figsize=(6.5,5.2))
lim=1600
oth=pm[pm.cat=="other eligible"]
ax.scatter(oth.pmE,oth.pmN,s=3,c="0.8",label=f"eligible, not S/mu passer ({len(oth)})")
for c,col,mk in [("S/mu only, Gaia ABSENT","tab:blue","o"),("S/mu only, Gaia INCONSISTENT","tab:purple","o"),
                 ("gate, Gaia INCONSISTENT","tab:red","s"),("gate, Gaia ABSENT","tab:orange","D"),
                 ("ABSENT gate, rejected A3","tab:orange","x"),("HEADLINE unknown","tab:green","*")]:
    s=pm[pm.cat==c]
    if "INCONSISTENT" in c and c.startswith("S/mu"): s=pm[pm["cat"].str.startswith("S/mu only, Gaia INCONSIST")|pm["cat"].str.startswith("S/mu only, Gaia AMBIG")|pm["cat"].str.startswith("S/mu only, Gaia NOPM")]
    if len(s): ax.scatter(s.pmE,s.pmN,s=55 if mk=="*" else 28,c=col,marker=mk,label=f"{c} ({len(s)})",edgecolors="k",linewidths=0.3)
ax.axhline(0,color="k",lw=0.6); ax.axvline(0,color="k",lw=0.6)
th=np.linspace(0,2*np.pi,200); ax.plot(250*np.cos(th),250*np.sin(th),"k--",lw=0.7,label="mu=250 mas/yr")
ax.set_xlim(-lim,lim); ax.set_ylim(-lim,lim); ax.set_xlabel("pmE (mas/yr)  [east, Roman-only, 7.70 d]"); ax.set_ylabel("pmN (mas/yr)")
ax.set_title("1020 r141 (s1020_p04) Roman-only PMs: eligible + passers by Gaia DR4 verdict\nmedian frame PM (+4.7,-2.6) mas/yr; shuffle mean 6.0 vs 27 gated")
ax.legend(fontsize=7,loc="upper left"); fig.tight_layout(); fig.savefig(f"{W}/fig_pm_diagram.png",dpi=110); plt.close(fig)
# sigma fig: recompute bin sigmas from detections+clusters (p04)
d=pd.read_parquet(f"{W}/detections_p04.parquet"); cl=pd.read_parquet(f"{W}/clusters_p04.parquet").set_index("id")
em=d.groupby(["id","epoch"]).agg(mx=("xic","mean"),my=("etac","mean")).reset_index()
d2=d.join(em.set_index(["id","epoch"]),on=["id","epoch"]); d2["rx"]=(d2.xic-d2.mx)*1000; d2["ry"]=(d2.etac-d2.my)*1000
abcol="ab_use" if "ab_use" in cl else "abmed"; d2["abb"]=np.floor(d2.id.map(cl[abcol])*2)/2
def ms(x): x=np.asarray(x); return 1.4826*np.median(np.abs(x-np.median(x)))
bins=sorted(d2.abb.dropna().unique()); sx=[ms(d2[d2.abb==b].rx) for b in bins]; sy=[ms(d2[d2.abb==b].ry) for b in bins]; nn=[int((d2.abb==b).sum()) for b in bins]
fig,axes=plt.subplots(1,2,figsize=(8,3.4))
axes[0].plot(bins,sx,"o-",label="E (xi)"); axes[0].plot(bins,sy,"s-",label="N (eta)")
axes[0].set_xlabel("cluster median AB bin"); axes[0].set_ylabel("repeat scatter sigma_pos (mas)"); axes[0].set_title("Error model: repeat scatter\n(residuals about epoch-group means)"); axes[0].legend()
axes[0].set_ylim(0,8)
axes[1].scatter(pm.ab_use,pm.sE,s=3,c="tab:blue",label="sigma_pmE"); axes[1].scatter(pm.ab_use,pm.sN,s=3,c="tab:orange",label="sigma_pmN")
axes[1].set_xlabel("cluster ab_use (F158 median where avail.)"); axes[1].set_ylabel("sigma_pm (mas/yr, dt=7.70 d)"); axes[1].set_title(f"Per-cluster PM errors\nmedian {np.median(pm.sE):.0f} / {np.median(pm.sN):.0f} mas/yr"); axes[1].legend(); axes[1].set_ylim(0,220)
fig.tight_layout(); fig.savefig(f"{W}/fig_sigma.png",dpi=110); plt.close(fig)
# Gaia diff fig
m=pd.read_csv(f"{W}/gaia_matched_all.csv")
fig,axes=plt.subplots(1,2,figsize=(8,3.4))
axes[0].scatter(m.g_pmE,m.pmE,s=4,c="0.5"); lo=[-300,-300]; hi=[300,300]; axes[0].plot(lo,hi,"k--",lw=0.8)
axes[0].set_xlabel("Gaia DR4 pmra (mas/yr)"); axes[0].set_ylabel("Roman-only pmE (mas/yr)"); axes[0].set_title(f"Matched, Gaia SNR>=5 (n={len(m)})\ndiff MAD 57 (E) / 72 (N) mas/yr")
axes[1].hist((m.pmE-m.g_pmE)/m.sE,bins=np.linspace(-8,8,33),label="E z"); axes[1].hist((m.pmN-m.g_pmN)/m.sN,bins=np.linspace(-8,8,33),alpha=0.6,label="N z")
axes[1].set_xlabel("(Roman-Gaia)/formal sigma"); axes[1].set_ylabel("clusters"); axes[1].set_title("Formal errors low by ~1.3x (MAD z)\n7.7% |z|>3 vs 0.3% Gaussian"); axes[1].legend()
fig.tight_layout(); fig.savefig(f"{W}/fig_gaia_diff.png",dpi=110); plt.close(fig)
print("figs done",flush=True)
for f in ("fig_pm_diagram.png","fig_sigma.png","fig_gaia_diff.png"):
    p=f"{W}/{f}"; print(f,os.path.getsize(p),flush=True)
