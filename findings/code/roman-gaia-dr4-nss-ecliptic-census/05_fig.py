import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# 05 figs (RULES sec8): 3-panel + mag-period panel. Viewed after generation.
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_eclipticnss")
m=pd.read_csv(os.path.join(W,"disposition_final.csv"),dtype={"source_id":str})
boxes=pd.read_csv(os.path.join(W,"boxes.csv"))
ctrl=pd.read_csv(os.path.join(W,"controls_shifted.csv"))
fig,axes=plt.subplots(1,3,figsize=(15,4.6))
ax=axes[0]
for _,b in boxes.iterrows():
    ax.add_patch(plt.Rectangle((b.ra1,b.dec1),b.ra2-b.ra1,b.dec2-b.dec1,fill=False,ec="0.7",lw=0.6))
for v,col,sz in [("NO_COUNTERPART","tab:red",5),("OUTSIDE_BOX_PROPAGATED","0.5",5),("MATCHED","tab:blue",14)]:
    g=m[m.verdict==v]
    if len(g): ax.scatter(g.ra_prop,g.dec_prop,s=sz,c=col,label="%s (%d)"%(v,len(g)),alpha=0.85,edgecolors="k",linewidths=0.2)
ax.set_xlabel("RA (deg, all subfields)"); ax.set_ylabel("Dec (deg)"); ax.set_title("NSS rows in 1020/1083 boxes by verdict"); ax.legend(fontsize=7,markerscale=2)
ax=axes[1]
lists=sorted(m.list.unique())
x=np.arange(len(lists)); w=0.16
real=m.groupby("list").matched.sum()
for i,(sh,col) in enumerate([("real","k"),("RA+60","tab:orange"),("RA-60","tab:olive"),("Dec+60","tab:cyan"),("Dec-60","tab:purple")]):
    if sh=="real": vals=[real.get(l,0) for l in lists]
    else: vals=[int(ctrl[(ctrl["list"]==l)&(ctrl["shift"]==sh)].n_match_1as.sum()) for l in lists]
    ax.bar(x+(i-2)*w,vals,w,label=sh,color=col)
ax.set_xticks(x); ax.set_xticklabels(lists,rotation=20,ha="right",fontsize=8)
ax.set_ylabel("matches <=1 arcsec"); ax.set_title("Real vs shifted +-60 arcsec"); ax.legend(fontsize=7)
ax=axes[2]
mm=m[m.matched]
ax.hist(mm.sep_arcsec,bins=np.logspace(-3,0,40),color="tab:blue",alpha=0.8)
ax.axvline(0.3,color="r",ls="--",lw=1,label="0.3 arcsec"); ax.axvline(1.0,color="k",lw=1,label="1.0 (primary)")
if len(mm): ax.axvline(float(mm.sep_arcsec.median()),color="g",ls=":",lw=1.5,label="median %.3f\""%mm.sep_arcsec.median())
ax.set_xscale("log"); ax.set_xlabel("propagated separation (arcsec)"); ax.set_ylabel("rows"); ax.set_title("Matched separations"); ax.legend(fontsize=7)
fig.tight_layout(); fig.savefig(os.path.join(W,"fig_main.png"),dpi=110); plt.close(fig)
print("fig_main rows matched=%d"%len(mm))
# panel2: roman best_ab vs period for matched with period
fig,ax=plt.subplots(figsize=(7,4.5))
g=mm[np.isfinite(mm.period.astype(float))&(mm.period.astype(float)>0)].copy()
if len(g):
    ax.scatter(np.log10(g.period.astype(float)),g.roman_best_ab,s=6,alpha=0.6,c=[{"NSS2":"tab:blue","NSS2S":"tab:orange","NSSM":"tab:green","NSSMS":"tab:pink","BH":"r","EXO":"k"}.get(l,"0.5") for l in g.list])
ax.set_xlabel("log10 Gaia period (d)"); ax.set_ylabel("Roman best-filter AB"); ax.set_title("Matched NSS: Roman mag vs Gaia period (n=%d with period)"%len(g))
if len(g):
    for l in sorted(g.list.unique()):
        ax.scatter([],[],c=[{"NSS2":"tab:blue","NSS2S":"tab:orange","NSSM":"tab:green","NSSMS":"tab:pink","BH":"r","EXO":"k"}.get(l,"0.5")],label=l,s=20)
    ax.legend(fontsize=7)
fig.tight_layout(); fig.savefig(os.path.join(W,"fig_magperiod.png"),dpi=110); plt.close(fig)
print("fig_magperiod n=%d"%len(g))
print("FIGS DONE")
