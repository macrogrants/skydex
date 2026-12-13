import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import pandas as pd, numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..")); OUT=os.path.join(ROOT,"work/muse_gaiadr4agnvar"); FIG=os.path.join(OUT,"figs"); os.makedirs(FIG,exist_ok=True)
A=pd.read_csv(os.path.join(OUT,"matched_all.csv"),dtype={"source_id":str})
try: U=pd.read_csv(os.path.join(OUT,"unknowns_pre_simbad.csv"),dtype={"source_id":str})
except Exception: U=A.iloc[0:0]
uids=set(U.source_id.astype(str)) if len(U) else set()
fields=[("pfac1084","1084 PFAC"),("cosmos1049","1049 COSMOS"),("edfs1062","1062 EDFS"),("lmc1018cone","1018 LMC cone")]
fig,axes=plt.subplots(2,2,figsize=(9,7))
for ax,(f,lab) in zip(axes.flat,fields):
    d=A[A.field==f]
    un=d[~d.matched]; ma=d[d.matched & ~d.source_id.isin(uids)]; uk=d[d.source_id.isin(uids)]
    ax.scatter(un.ra_prop,un.dec_prop,s=8,marker="x",alpha=0.6,label="vari_agn no Roman<=1as")
    ax.scatter(ma.ra_prop,ma.dec_prop,s=14,alpha=0.8,label="Roman matched, in prior selection")
    if len(uk): ax.scatter(uk.ra_prop,uk.dec_prop,s=60,facecolors="none",edgecolors="red",linewidths=1.2,label="UNKNOWN (QSODOM, outside prior)")
    ax.set_title("%s n=%d matched=%d unknown=%d"%(lab,len(d),int(d.matched.sum()),len(uk)),fontsize=10)
    ax.set_xlabel("RA deg"); ax.set_ylabel("Dec deg"); ax.tick_params(labelsize=8)
h,l=axes.flat[0].get_legend_handles_labels(); fig.legend(h,l,fontsize=8,loc="lower center",ncol=3)
fig.tight_layout(rect=[0,0.05,1,1]); fig.savefig(os.path.join(FIG,"fig_sky.png"),dpi=110); plt.close(fig)
fig,ax=plt.subplots(figsize=(7,5))
ma=A[A.matched]; un=A[~A.matched]
ax.scatter(un.qso_variability,un.non_qso_variability,s=10,alpha=0.5,label="no Roman match")
ax.scatter(ma.qso_variability,ma.non_qso_variability,s=14,alpha=0.8,label="Roman matched")
uk=A[A.source_id.isin(uids)]
if len(uk): ax.scatter(uk.qso_variability,uk.non_qso_variability,s=90,marker="*",edgecolors="red",facecolors="yellow",label="UNKNOWN")
lim=[min(A.qso_variability.min(),A.non_qso_variability.min()),max(A.qso_variability.max(),A.non_qso_variability.max())]
ax.plot(lim,lim,"k--",lw=1); ax.set_xlim(lim); ax.set_ylim(lim)
ax.set_xlabel("qso_variability"); ax.set_ylabel("non_qso_variability"); ax.set_title("DR4 vari_agn variability metrics by Roman match"); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig(os.path.join(FIG,"fig_varscatter.png"),dpi=110); plt.close(fig)
fig,ax=plt.subplots(figsize=(7,5))
d=A[A.matched & A.prog.astype(str).isin(["1062","1084","1049"])].copy()
d["c"]=np.where(d.prog.astype(str)=="1049",d.get("c062_158",np.nan),d.get("c106_158",np.nan))
d=d.dropna(subset=["m_f158","c"])
ax.scatter(d.c,d.m_f158,s=10,alpha=0.5,label="Roman-matched vari_agn (QSODOM+NONQSO)")
uk=d[d.source_id.isin(uids)]
if len(uk): ax.scatter(uk.c,uk.m_f158,s=90,marker="*",edgecolors="red",facecolors="yellow",label="UNKNOWN")
ax.invert_yaxis(); ax.set_xlabel("Roman colour (F106-F158; 1049: F062-F158)"); ax.set_ylabel("m_F158 (AB)"); ax.set_title("Roman colour-magnitude of matched vari_agn sources"); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig(os.path.join(FIG,"fig_cmd.png"),dpi=110); plt.close(fig)
# non-blank + size check
from PIL import Image
for fn in sorted(os.listdir(FIG)):
    p=os.path.join(FIG,fn); im=Image.open(p).convert("L"); arr=np.asarray(im)
    print(fn, os.path.getsize(p), "bytes std=%.2f uniq=%d"%(float(arr.std()),len(np.unique(arr[::7,::7]))))
    if os.path.getsize(p)>150*1024: print("WARNING >150KB",fn)
