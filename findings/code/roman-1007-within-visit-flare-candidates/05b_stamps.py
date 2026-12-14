import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd, sys
sys.path.insert(0,"code/muse_1007flare")
from calio import read_cal
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
W="work/muse_1007flare"; OUT=W+"/results"; FIG=W+"/figs"; os.makedirs(FIG,exist_ok=True)
P=pd.read_csv(OUT+"/pixel_latent.csv")
S=pd.read_parquet(OUT+"/series.parquet")
unk=P[(P.label=="real_headline")&(P.pix_pass==True)]
en=pd.read_csv("work/diff1007/exposure_names_1007.csv")
for _,r in unk.iterrows():
    k=int(r.peak_k); kb=int(r.base_k)
    srow=S[S.sid==int(r.sid)].iloc[0]
    stamps=[]
    for kk in (k,kb):
        ei=int(srow[f"expid{kk}"]); ename=f"{en.visit.values[ei]}_{str(en.expnum.values[ei]).zfill(4)}"
        key=f"roman/public/1007/L2/{ename}_wfi{int(r.det):02d}_{r.filt}_cal.asdf"
        arr,meta=read_cal(key,names=("data",),nchunk=1)
        img=arr["data"].astype(float)*meta["njy_per_pix"]
        xi,yi=int(round(float(srow[f"x{kk}"]))),int(round(float(srow[f"y{kk}"])))
        h=15; stamps.append((img[yi-h:yi+h+1,xi-h:xi+h+1],key))
    (pk,_k1),(bs,_k2)=stamps; vmax=np.percentile(pk,99.9)
    fig,axes=plt.subplots(1,3,figsize=(9,3))
    for ax,img,ttl in zip(axes,[pk,bs,(pk-bs)],["PEAK "+_k1.split("/")[-1][-22:],"BASELINE "+_k2.split("/")[-1][-22:],"PEAK-BASELINE"]):
        ax.imshow(np.arcsinh(np.clip(img,-vmax,vmax)/vmax*2),cmap="viridis",origin="lower",vmin=-0.2,vmax=2.2)
        ax.plot(15,15,"+",color="red",ms=10); ax.set_title(ttl,fontsize=7); ax.set_xticks([]); ax.set_yticks([])
    fig.suptitle(f"ti{int(r.ti)} sid{int(r.sid)} {r.filt} det{int(r.det)} RA {float(r.ra):.6f} Dec {float(r.dec):.6f}  cat amp {float(r.amp_cat):.2f} mag, pixel amp {float(r.pix_amp_r3):.2f} mag (matched stretch)",fontsize=9)
    fig.tight_layout(); fig.savefig(f"{FIG}/stamp_ti{int(r.ti)}_sid{int(r.sid)}.png",dpi=110); plt.close(fig)
    print("wrote ti",int(r.ti))
print("STAMPS DONE")
