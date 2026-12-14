import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calio
ROOT="the project root"; W=ROOT+"/work/muse_lmccrosstalk/"; A=W+"assets/"; os.makedirs(A,exist_ok=True)
C=pd.read_csv(W+"coefficients_inter.csv"); R=pd.read_parquet(W+"measurements.parquet")
rng=np.random.default_rng(20261214)
def boot_se(v):
    v=np.asarray(v,float); v=v[np.isfinite(v)]
    if len(v)<3: return np.nan
    idx=rng.integers(0,len(v),size=(300,len(v))); return float(np.std(np.median(v[idx],axis=1),ddof=1))
# --- fig1 heatmap: per pair med_c of top-DOM_c transform ---
M=np.full((18,18),np.nan); DET=np.zeros((18,18),bool); LAB=np.empty((18,18),dtype=object)
short={"same":"S","xmirror":"X","ymirror":"Y","bothmirror":"B","transpose":"T","transpose_xmirror":"TX","transpose_ymirror":"TY","transpose_bothmirror":"TB"}
for (ad,vd),g in C.groupby(["aggr_det","victim_det"]):
    top=g.sort_values("dom_c",ascending=False).iloc[0]
    M[int(ad)-1,int(vd)-1]=float(top.med_c); DET[int(ad)-1,int(vd)-1]=bool(top.detected); LAB[int(ad)-1,int(vd)-1]=short.get(str(top["transform"]),"?")
v=np.nanpercentile(np.abs(M),97) if np.isfinite(M).any() else 1e-4
fig,ax=plt.subplots(figsize=(7.2,6.2))
im=ax.imshow(np.ma.masked_invalid(M),cmap="RdBu_r",vmin=-v,vmax=v)
for i in range(18):
    for j in range(18):
        if np.isfinite(M[i,j]):
            ax.text(j,i,LAB[i,j]+("*" if DET[i,j] else ""),ha="center",va="center",fontsize=6,color="black")
ax.set_xticks(range(18)); ax.set_xticklabels([f"{i+1:02d}" for i in range(18)],fontsize=7)
ax.set_yticks(range(18)); ax.set_yticklabels([f"{i+1:02d}" for i in range(18)],fontsize=7)
ax.set_xlabel("victim detector"); ax.set_ylabel("aggressor detector")
ax.set_title("LMC crosstalk median c per pair (top-DOM transform)\nS/X/Y/B flips, T transposes, * = detection",fontsize=11)
fig.colorbar(im,ax=ax,label="median c (victim/aggressor L2 aper02)")
fig.tight_layout(); fig.savefig(A+"coeff_heatmap.png",dpi=110); plt.close(fig)
# --- fig2 pooled per transform + intra ---
Ric=R[(R.kind=="inter")&(R.clean)]; Ruc=R[(R.kind=="intra")&(R.clean)]
labels=[]; meds=[]; ses=[]
order=["same","xmirror","ymirror","bothmirror","transpose","transpose_xmirror","transpose_ymirror","transpose_bothmirror"]
for tr in order:
    g=Ric[Ric["transform"]==tr]; mm=np.isfinite(g.fagg_L2.values)&(g.fagg_L2.values>0); c=g.f_corr.values[mm]/g.fagg_L2.values[mm]
    labels.append(tr); meds.append(float(np.median(c))); ses.append(boot_se(c))
for tr in ["channel_same","channel_mirror"]:
    g=Ruc[Ruc["transform"]==tr]; mm=np.isfinite(g.fagg_L2.values)&(g.fagg_L2.values>0); c=g.f_corr.values[mm]/g.fagg_L2.values[mm]
    labels.append("intra_"+tr); meds.append(float(np.median(c))); ses.append(boot_se(c))
meds=np.array(meds); ses=np.array(ses)
fig,ax=plt.subplots(figsize=(8.6,3.8))
x=np.arange(len(labels)); cols=["#8aa8c8"]*8+["#c8a887"]*2
ax.bar(x,meds,yerr=ses,color=cols,capsize=3,error_kw=dict(lw=1))
ax.axhline(0,color="black",lw=1); ax.set_xticks(x); ax.set_xticklabels(labels,rotation=35,ha="right",fontsize=8)
ax.set_ylabel("pooled median coefficient c"); ax.set_title("Pooled median crosstalk coefficient by transform",fontsize=11)
fig.tight_layout(); fig.savefig(A+"transform_pooled.png",dpi=110); plt.close(fig)
# --- fig3 stamps for top clean inter rows ---
def read_det(prog,exp,filt,det):
    key=f"roman/public/{prog}/L2/{exp}_wfi{det:02d}_{filt}_cal.asdf"
    arr,meta=calio.read_cal(key,names=("data",),nchunk=4)
    return arr["data"].astype(np.float64)*meta["njy_per_pix"]
top=pd.read_csv(W+"top_clean_rows.csv")
seen=[]; picks=[]
for _,r in top.iterrows():
    k=(r.exp,int(r.aggr_row))
    if k in seen: continue
    seen.append(k); picks.append(r)
    if len(picks)>=6: break
fig,axes=plt.subplots(len(picks),3,figsize=(7.5,2.2*len(picks)))
cache={}
for i,r in enumerate(picks):
    prog=str(r.prog); exp=str(r.exp); filt=str(r.filt)
    for det in {int(r.aggr_det),int(r.victim_det)}:
        if (exp,det) not in cache: cache[(exp,det)]=read_det(prog,exp,filt,det)
    panels=[(cache[(exp,int(r.aggr_det))],int(r.aggr_x),int(r.aggr_y),f"aggressor wfi{int(r.aggr_det):02d} ({int(r.aggr_x)},{int(r.aggr_y)})"),
            (cache[(exp,int(r.victim_det))],int(r.cx),int(r.cy),f"victim wfi{int(r.victim_det):02d} {r["transform"]} ({int(r.cx)},{int(r.cy)})"),
            (cache[(exp,int(r.victim_det))],int(r.cx)+37,int(r.cy)-29,"shift control (+37,-29)")]
    for j,(img,px,py,lab) in enumerate(panels):
        ax=axes[i,j]; st=img[py-7:py+8,px-7:px+8]
        lo,hi=np.nanpercentile(st,[2,99.5])
        ax.imshow(st,cmap="inferno",vmin=lo,vmax=hi if hi>lo else lo+1); ax.set_title(lab,fontsize=7); ax.axis("off")
        if j==1: ax.set_ylabel(f"c={float(r.cval):.2g}\nFcorr={float(r.f_corr):.3g} nJy",fontsize=7)
fig.suptitle("Strongest symmetric-clean inter rows (diagnostics only)",fontsize=11)
fig.tight_layout(); fig.savefig(A+"stamps.png",dpi=100); plt.close(fig)
for f in ("coeff_heatmap.png","transform_pooled.png","stamps.png"):
    print(f,os.path.getsize(A+f),flush=True)
print("DONE fig",flush=True)
