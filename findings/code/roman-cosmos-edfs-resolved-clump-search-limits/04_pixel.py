import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, glob, warnings, numpy as np, pandas as pd, matplotlib
warnings.simplefilter("ignore"); matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0,"code/muse_streams"); sys.path.insert(0,"code/highz")
import l3io, cellwcs
# usage: 04_pixel.py <prog> [start] [end]  renders cutouts for real deduped candidates k in [start,end)
# Outputs work/muse_satclumps/pixel/figs/<prog>_k<k>.png and diagnostics csv (appended per run segment)
prog=sys.argv[1]; k0=int(sys.argv[2]) if len(sys.argv)>2 else 0; k1=int(sys.argv[3]) if len(sys.argv)>3 else 10**9
os.makedirs("work/muse_satclumps/pixel/figs",exist_ok=True)
cand=pd.read_csv(f"work/muse_satclumps/results/candidates_{prog}.csv")
cand=cand[cand["mode"]=="real"].sort_values("S",ascending=False).reset_index(drop=True)
cand=cand.iloc[k0:k1].reset_index(drop=True)
samp=pd.read_parquet(f"work/muse_satclumps/samples/{prog}_point.parquet")
meta=pd.concat([pd.read_csv(f,dtype=str) for f in glob.glob(f"work/highz/cat/{prog}/meta_*.csv")],ignore_index=True).drop_duplicates(["cell","visit","filt"])
meta158=meta[meta.filt.str.lower()=="f158"]
keys_by_cell={}
for cell,g in meta158.groupby("cell"):
    keys_by_cell[cell]=sorted(set(g.key.str.replace("/L4/","/L3/").str.replace("_cat.parquet","_coadd.asdf")))
rows=[]
imgcache={}
for k,r in cand.iterrows():
    kk=k0+k
    ra,dec,R=r.ra,r.dec,r.R
    sub=samp[((samp.ra.values-ra)*np.cos(np.radians(dec))*3600)**2+((samp.dec.values-dec)*3600)**2 <= (R+120)**2].copy()
    cells=list(sub.cell.value_counts().index)  # most-populated cells first (centre cell first)
    # diagnostics: extended neighbours proxy needs linked all - record sample stats only here
    sl=sub[sub.slice==1]
    bright_frac=float((sl.m158<22).mean()) if len(sl) else np.nan
    panels=[]
    for c in cells[:3]:
        if c not in keys_by_cell: continue
        img=None
        if c in imgcache: img=imgcache[c]
        else:
            for kk_ in keys_by_cell[c]:
                try:
                    trial=l3io.read_array(kk_,"data")
                except Exception as e:
                    print("fetchfail",prog,c,e,flush=True); continue
                if np.isfinite(trial).mean()>0.5:
                    img=trial; imgcache[c]=img; break
                else:
                    print("lowfinite",prog,c,kk_,float(np.isfinite(trial).mean()),flush=True)
            if img is None: continue
        s2=sub[sub.cell==c]
        try: px,py=cellwcs.sky2pix(prog,c,s2.ra.values,s2.dec.values)
        except Exception as e: print("wcsfail",c,e,flush=True); continue
        # centre pixel
        try: cxp,cyp=cellwcs.sky2pix(prog,c,np.array([ra]),np.array([dec])); cxp,cyp=float(cxp[0]),float(cyp[0])
        except Exception: cxp,cyp=img.shape[1]/2,img.shape[0]/2
        half=int((R+90)/0.11)  # WFI 0.11 arcsec/pix
        x0,x1=int(cxp-half),int(cxp+half); y0,y1=int(cyp-half),int(cyp+half)
        ox,oy=max(x0,0),max(y0,0)
        cut=img[oy:y1,ox:x1].astype("f8")
        if cut.size<100: continue
        med=np.nanmedian(cut); mad=np.nanmedian(np.abs(cut-med))*1.4826
        p99=np.nanpercentile(cut,99); scale=max(3*mad,(p99-med)/5,1e-30)
        disp=np.arcsinh(np.clip((cut-med)/scale,-2,10))
        fac=max(1,int(np.ceil(disp.shape[1]/900)))
        if fac>1:
            h2,w2=disp.shape[0]//fac*fac,disp.shape[1]//fac*fac
            disp=disp[:h2,:w2].reshape(h2//fac,fac,w2//fac,fac).mean(axis=(1,3))
        panels.append((c,disp,(px-ox)/fac,(py-oy)/fac,s2.slice.values,(cxp-ox)/fac,(cyp-oy)/fac,fac))
    figpath=f"work/muse_satclumps/pixel/figs/{prog}_k{kk}.png"
    if panels:
        n=len(panels); fig,axs=plt.subplots(1,n,figsize=(4.5*n,4.5)); axs=np.atleast_1d(axs).ravel()
        for ax,(c,disp,px,py,slf,cx,cy,fac) in zip(axs,panels):
            ax.imshow(disp,origin="lower",cmap="gray_r",vmin=-1,vmax=3)
            ax.scatter(px[slf==1],py[slf==1],s=60,facecolors="none",edgecolors="red",lw=1.0)
            ax.scatter(px[slf==0],py[slf==0],s=25,facecolors="none",edgecolors="cyan",lw=0.7)
            ax.add_patch(plt.Circle((cx,cy),R/0.11/fac,fill=False,color="yellow",lw=1.5))
            ax.set_title(f"{c} n={len(px)}",fontsize=8); ax.set_xticks([]); ax.set_yticks([])
        fig.suptitle(f"{prog} k{kk} R={R:.0f} S={r.S:.2f} N={int(r.N)} Nt={int(r.Nt)} excess={r.excess:.1f} S_abs={r.S_abs:.2f} medmag={r.median_mag:.2f}",fontsize=9)
        fig.tight_layout(); fig.savefig(figpath,dpi=80); plt.close(fig)
    rows.append(dict(k=kk,prog=prog,ra=ra,dec=dec,R=R,S=r.S,N=int(r.N),Nt=int(r.Nt),excess=r.excess,S_abs=r.S_abs,
                     median_mag=r.median_mag,brightest_mag=r.brightest_mag,bright_frac_m22=bright_frac,
                     ncells=len(cells),cells=";".join(cells[:3]),fig=figpath if panels else "",npanels=len(panels)))
    print(prog,kk,"panels",len(panels),figpath,flush=True)
    if len(imgcache)>6: imgcache.clear()
out=f"work/muse_satclumps/pixel/diag_{prog}_{k0}_{k0+len(cand)}.csv"
pd.DataFrame(rows).to_csv(out,index=False)
print("done",out,flush=True)
