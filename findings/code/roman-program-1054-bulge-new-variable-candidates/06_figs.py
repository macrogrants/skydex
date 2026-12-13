import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Figures (RULES 2026-12-13): stage counts real vs global scramble; light curves of
pixel finalists; max/min cutout stamps. PNG converted to WEBP (target under 150 KB)."""
import sys, importlib, numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
WORK=os.path.join(ROOT,"work","muse_bulgevarnew")
sys.path.insert(0,os.path.join(ROOT,"code","bulge"))
def savewebp(fig,name):
    png=os.path.join(WORK,name+".png"); fig.savefig(png,dpi=110,bbox_inches="tight"); plt.close(fig)
    im=Image.open(png).convert("RGB"); wp=os.path.join(WORK,name+".webp"); im.save(wp,quality=72,method=6)
    print(name,"png",os.path.getsize(png),"webp",os.path.getsize(wp),flush=True)
def main():
    R=pd.read_csv(os.path.join(WORK,"refit.csv"),low_memory=False)
    C=pd.read_csv(os.path.join(WORK,"candidates_n1.csv"),low_memory=False)
    PX=pd.read_csv(os.path.join(WORK,"pixel_results.csv"),low_memory=False)
    try:
        summ02=open(os.path.join(WORK,"summary02.txt")).read()
    except Exception:
        summ02=""
    n_screen=len(R); n_g15=int((R.claim!="").sum()); n_pass=int(R.pass_all.sum())
    n_unk=int(C.unknown.sum()) if "unknown" in C else 0
    n_pix=int(PX.pixel_pass.sum()) if len(PX) else 0
    gpass=None
    for line in summ02.splitlines():
        if "global scrambled control" in line:
            gpass=line
    stages=["screen\n(S+H)","gates 1-5","pass_all\n(+scramble)","unknown\n(OGLE excl.)","pixel PASS"]
    vals=[n_screen,n_g15,n_pass,n_unk,n_pix]
    fig,ax=plt.subplots(figsize=(7.2,3.6))
    ax.bar(stages,vals,color="#335577")
    for i,v in enumerate(vals): ax.text(i,v,str(v),ha="center",va="bottom",fontsize=9)
    ax.set_ylabel("stars")
    ax.set_title("Program 1054 night-2 new-variable census: stage counts (global scramble coarse pass: see tables.txt)",fontsize=10)
    ax.set_yscale("log"); ax.set_ylim(0.5,max(vals)*4+10)
    savewebp(fig,"stage_counts")
    # light curves for pixel passers (fallback: selected finalists, max 6)
    S04=importlib.import_module("04_search"); V04=importlib.import_module("04b_varindex")
    show=PX[PX.pixel_pass==True].copy()
    if len(show)==0: show=PX.head(6).copy()
    else: show=show.head(6)
    if len(show):
        fig,axes=plt.subplots(2,3,figsize=(10,5.2),squeeze=False)
        axes=axes.ravel()
        cache={}
        for ax,r in zip(axes,show.itertuples()):
            unit=str(r.unit)
            if unit not in cache:
                z=np.load(os.path.join(ROOT,"work","bulge","lc",unit+".npz"))
                P=S04.prepare(z); sel,f,nbad=V04.clean_f(z,P)
                cache[unit]=(z,P,sel,f)
            z,P,sel,f=cache[unit]
            pos={int(s):i for i,s in enumerate(sel)}
            fr=f[pos[int(r.star)]]
            ax.errorbar(P["t"],fr*100,yerr=np.full(len(P["t"]),np.nan),fmt=".",ms=3,color="black",ecolor="none")
            ax.axhline(0,color="grey",lw=0.7)
            Pt=float(r.P_claim) if "P_claim" in PX.columns else np.nan
            ax.set_title("%s star %d P=%.3f h mag %.2f %s"%(unit,int(r.star),Pt,float(r.mag),r.tier),fontsize=8)
            ax.set_xlabel("hours from first good exposure",fontsize=8); ax.set_ylabel("frac flux %",fontsize=8)
        for ax in axes[len(show):]: ax.axis("off")
        fig.suptitle("Night-2 detrended light curves of pixel finalists (cleaned epochs only)",fontsize=11)
        fig.tight_layout()
        savewebp(fig,"finalist_lightcurves")
        # stamps
        n2=min(len(show),6)
        fig,axes=plt.subplots(n2,2,figsize=(7.5,2.2*n2),squeeze=False)
        for i,r in enumerate(show.itertuples()):
            pth=os.path.join(WORK,"cutouts","%s_%d.npz"%(r.unit,int(r.star)))
            if not os.path.exists(pth):
                axes[2*i,0].axis("off"); axes[2*i,1].axis("off"); continue
            d=np.load(pth)
            for j,lab in enumerate(("max","min")):
                ax=axes[i,j]
                arr=d[lab]
                lo,hi=np.nanpercentile(arr,[2,99.5])
                ax.imshow(arr,vmin=lo,vmax=hi,cmap="viridis",origin="lower")
                ax.axhline(arr.shape[0]/2,color="red",lw=0.8); ax.axvline(arr.shape[1]/2,color="red",lw=0.8)
                ax.set_xticks([]); ax.set_yticks([])
                ax.set_title("%s %d %s phase"%(r.unit,int(r.star),lab),fontsize=8)
        fig.suptitle("Level-2 F146 cutouts at catalogue max/min epochs (red cross = catalogue pixel)",fontsize=11)
        fig.tight_layout()
        savewebp(fig,"finalist_stamps")
    print("done pass=%d unk=%d pix=%d"%(n_pass,n_unk,n_pix),flush=True)
if __name__=="__main__":
    main()
