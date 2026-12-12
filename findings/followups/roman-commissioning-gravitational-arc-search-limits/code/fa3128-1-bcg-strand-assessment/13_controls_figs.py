import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import json
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
RES="work/muse_bcglens/results"
RA0,DEC0=52.7352,-52.4706
def sky_off(ra,dec,ra0=RA0,dec0=DEC0): return (ra-ra0)*np.cos(np.radians(dec0))*3600,(dec-dec0)*3600
cen=json.load(open(f"{RES}/centres.json"))
pooled={}
for filt in ["f158","f062"]:
    Es=[];Ns=[];Vs=[]
    files=[f"work/muse_bcglens/stamps/stamp_{filt}.npz"]+[f"work/muse_bcglens/stamps/stamp_{filt}_{c}.npz" for c in ["054m53x62y39","054m53x62y40","054m53x63y39"]]
    for fn in files:
        z=np.load(fn); st=z["stamp"]; J=z["J"]; x0=int(z["x0"]); y0=int(z["y0"]); cx=float(z["cx_pix"]); cy=float(z["cy_pix"])
        ny,nx=st.shape; yy,xx=np.mgrid[0:ny,0:nx]
        E=(J[0,0]*(xx+x0-cx)+J[0,1]*(yy+y0-cy)).ravel(); N=(J[1,0]*(xx+x0-cx)+J[1,1]*(yy+y0-cy)).ravel(); V=st.ravel()
        ok=np.isfinite(V)&(np.hypot(E,N)<75)
        Es.append(E[ok]); Ns.append(N[ok]); Vs.append(V[ok])
    pooled[filt]=dict(E=np.concatenate(Es),N=np.concatenate(Ns),V=np.concatenate(Vs))
def polar(filt,cra,cdec):
    s=pooled[filt]; ce,cn=sky_off(cra,cdec)
    E=s["E"]-ce; N=s["N"]-cn; R=np.hypot(E,N); PA=(np.degrees(np.arctan2(E,N)))%360.0; V=s["V"]
    rb=np.arange(0,40.0001,0.11); rc=0.5*(rb[:-1]+rb[1:]); pb=np.arange(0,360.0001,5.0); pc=0.5*(pb[:-1]+pb[1:])
    prof=np.full((len(pc),len(rc)),np.nan)
    ri=np.digitize(R,rb)-1; pi=np.digitize(PA,pb)-1
    m=(ri>=0)&(ri<len(rc))&(pi>=0)&(pi<len(pc))
    key=pi[m]*1000+ri[m]; order=np.argsort(key); ks=key[order]; vs=V[m][order]
    uniq,start=np.unique(ks,return_index=True); ends=np.append(start[1:],len(vs))
    for u,a,b in zip(uniq,start,ends): prof[u//1000,u%1000]=np.median(vs[a:b])
    bg=np.nanmedian(prof[:,(rc>=25)&(rc<=35)],axis=1,keepdims=True); sub=prof-bg
    sel=sub[:,(rc>=3)&(rc<=25)]; sigma=1.4826*np.nanmedian(np.abs(sel-np.nanmedian(sel)))
    return rc,pc,sub,float(sigma)
def longest_run(filt,cra,cdec):
    rc,pc,sub,sig=polar(filt,cra,cdec)
    hits=[]
    for i,p in enumerate(pc):
        m=(rc>=5)&(rc<=9)&np.isfinite(sub[i])
        if not m.any(): hits.append(False); continue
        j=np.where(m)[0][np.argmax(sub[i][m])]
        hits.append(sub[i][j]>5*sig)
    hits=np.array(hits)
    # longest run allowing single-bin gaps
    best=0; cur=0; gap=0
    for h in hits:
        if h: cur+=1; gap=0; best=max(best,cur)
        else:
            gap+=1
            if gap>1: cur=0; gap=0
    return int(hits.sum()),best*5,int(best)
out=[]
for c in cen["centres"]:
    if not c["name"].startswith("CTRL"): continue
    for filt in ["f158","f062"]:
        n,span,nb=longest_run(filt,c["ra"],c["dec"])
        out.append(f"{c['name']} {filt}: PA bins (of 72) with >5sig peak in r[5,9]as window = {n}; longest run (<=1-bin gaps) = {nb} bins ~{span} deg")
        print(out[-1],flush=True)
b=cen["nucleus"]
for filt in ["f158","f062"]:
    n,span,nb=longest_run(filt,b["ra"],b["dec"])
    out.append(f"BCG {filt} (same machinery, all 360deg): bins={n}; longest run={nb} bins ~{span} deg (strand PA178-292)")
    print(out[-1],flush=True)
open(f"{RES}/controls_ridgewindow.txt","w").write("\n".join(out)+"\n")

# polar fig standalone
z=np.load(f"{RES}/polar_f158_BCG.npz"); rc,pc,sub=z["rc"],z["pc"],z["sub"]; sig=float(z["sigma"])
tr=pd.read_csv(f"{RES}/cleanridge_f158.csv")
fig,axes=plt.subplots(1,2,figsize=(12,4.2),gridspec_kw=dict(width_ratios=[1.6,1]))
ax=axes[0]; m=(rc>=2)&(rc<=16)
ax.imshow(np.clip(sub[:,m]/(8*sig),-1,6),aspect="auto",origin="lower",extent=[float(rc[m][0]),float(rc[m][-1]),0,360],cmap="magma",vmin=-0.5,vmax=4)
ax.plot(tr.r.values,tr.pa.values,"o",color="cyan",ms=3)
ax.set_xlabel("r from BCG (arcsec)"); ax.set_ylabel("PA (deg)"); ax.set_title("f158 polar profile; dots=clean ridge")
ax=axes[1]
for p in [247.5,252.5]:
    i=int(np.argmin(np.abs(pc-p))); ax.plot(rc,sub[i],label=f"PA {p:.0f}")
ax.axhline(5*sig,color="k",lw=0.8,ls="--",label="5 sigma")
ax.set_xlim(2,16); ax.set_xlabel("r from BCG (arcsec)"); ax.set_ylabel("MJy/sr bg-subtracted"); ax.set_title("f158 radial profiles"); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig("work/muse_bcglens/figs/polar_f158.png",dpi=85); plt.close(fig)
print("polar fig done",flush=True)
for fn in ["five_filter_ridge.png","polar_f158.png"]:
    p=f"work/muse_bcglens/figs/{fn}"; im=Image.open(p)
    print(fn,im.size,os.path.getsize(p),flush=True)
    im2=im.copy(); im2.thumbnail((1100,1100))
    outp=p.replace(".png","_small.png")
    im2.save(outp,optimize=True)
    print(" ->",outp,os.path.getsize(outp),flush=True)
print("DONE")
