import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Figures (RULES 2026-12-13): stage counts; folded light curves of pixel
finalists (phase at P_best); in/out-of-eclipse stamps. PNG->WEBP."""
import sys, numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import eblib as E
ROOT=E.ROOT; WORK=os.path.join(ROOT,"work","muse_bulgeebnative")
def savewebp(fig,name):
    png=os.path.join(WORK,name+".png"); fig.savefig(png,dpi=110,bbox_inches="tight"); plt.close(fig)
    im=Image.open(png).convert("RGB"); wp=os.path.join(WORK,name+".webp"); im.save(wp,quality=72,method=6)
    print(name,"png",os.path.getsize(png),"webp",os.path.getsize(wp),flush=True)
def main():
    S=pd.read_csv(os.path.join(WORK,"stage_counts01.csv"))
    C=pd.read_csv(os.path.join(WORK,"candidates_excl.csv"),low_memory=False)
    PX=pd.read_csv(os.path.join(WORK,"pixel_results.csv"),low_memory=False)
    stages=["sample","trigger\nreal","A2\nreal","binned\npass","gates1-8","pass_all\n(+FAP)","unknown","pixel PASS"]
    vals=[int(S.n_sample.sum()),int(S.n_trig.sum()),int(S.n_a2.sum()),int(S.n_binpass.sum()),int(S.n_gates18.sum()),int(S.n_passall.sum()),int(C.unknown.sum()) if len(C) else 0,int(PX.pixel_pass.sum()) if len(PX) else 0]
    fig,ax=plt.subplots(figsize=(8.2,3.8))
    ax.bar(stages,vals,color="#335577")
    for i,v in enumerate(vals): ax.text(i,v,str(v),ha="center",va="bottom",fontsize=9)
    ax.set_ylabel("stars / star-units"); ax.set_yscale("log"); ax.set_ylim(0.5,max(vals)*5+10)
    ax.set_title("1054 EB template search: stage counts (trigger real/inv/scr in tables.txt)",fontsize=10)
    savewebp(fig,"stage_counts")
    show=PX.copy()
    if len(show):
        show=pd.concat([show[show.pixel_pass==True],show[show.pixel_pass!=True]],ignore_index=True).head(6)
        fig,axes=plt.subplots(2,3,figsize=(10,5.2),squeeze=False); axes=axes.ravel()
        cache={}
        for ax,r in zip(axes,show.itertuples()):
            unit=str(r.unit)
            if unit not in cache: cache[unit]=E.load_unit(unit)
            U=cache[unit]; pos={int(s):i for i,s in enumerate(U["selidx"])}
            gi=pos[int(r.star)]; fr=U["f"][gi]; ee=U["e"][gi]
            crow=C[(C.unit==unit)&(C.star==int(r.star))]
            Pb=float(crow.P_best.values[0]) if len(crow) else float(r.P_best)
            t0=float(crow.t0_off.values[0]) if len(crow) else 0.0
            duty=float(crow.duty_best.values[0]) if len(crow) else 0.1
            u=((U["t_day"]-t0)/Pb)%1.0
            ax.errorbar(u,fr*100,yerr=ee*100,fmt=".",ms=4,color="black",ecolor="grey",elinewidth=0.6)
            ax.axvspan(0,duty,color="red",alpha=0.18); ax.axvspan(0.5,0.5+duty,color="blue",alpha=0.15)
            ax.axhline(0,color="grey",lw=0.7)
            ax.set_title("%s %d P=%.4fd d=%.3f %s"%(unit,int(r.star),Pb,float(r.depth_claim) if np.isfinite(r.depth_claim) else np.nan,"PASS" if r.pixel_pass else "fail"),fontsize=8)
            ax.set_xlabel("phase at P_best",fontsize=8); ax.set_ylabel("frac flux %",fontsize=8)
            ax.set_xlim(-0.02,1.02)
        for ax in axes[len(show):]: ax.axis("off")
        fig.suptitle("Folded night-2 light curves of pixel finalists (red=primary window, blue=secondary window)",fontsize=11)
        fig.tight_layout(); savewebp(fig,"finalist_lightcurves")
        n2=len(show)
        fig,axes=plt.subplots(n2,2,figsize=(7.5,2.2*n2),squeeze=False)
        for i,r in enumerate(show.itertuples()):
            pth=os.path.join(WORK,"cutouts","%s_%d.npz"%(r.unit,int(r.star)))
            if not os.path.exists(pth):
                axes[i,0].axis("off"); axes[i,1].axis("off"); continue
            d=np.load(pth)
            for j,lab in enumerate(("in","out1")):
                ax=axes[i,j]; arr=d[lab]
                cy0,cx0=arr.shape[0]//2,arr.shape[1]//2
                sub=arr[max(0,cy0-8):cy0+9,max(0,cx0-8):cx0+9]
                lo,hi=np.nanpercentile(sub,[2,99.5])
                ax.imshow(sub,vmin=lo,vmax=hi,cmap="viridis",origin="lower")
                ax.axhline(sub.shape[0]/2,color="red",lw=0.8); ax.axvline(sub.shape[1]/2,color="red",lw=0.8)
                ax.set_xticks([]); ax.set_yticks([])
                ax.set_title("%s %d %s eclipse"%(r.unit,int(r.star),lab),fontsize=8)
        fig.suptitle("Level-2 F146 cutouts in-eclipse vs out-of-eclipse (red cross = catalogue pixel)",fontsize=11)
        fig.tight_layout(); savewebp(fig,"finalist_stamps")
    print("done",vals,flush=True)
if __name__=="__main__": main()
