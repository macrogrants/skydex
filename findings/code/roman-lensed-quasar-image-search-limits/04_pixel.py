import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, glob, numpy as np, pandas as pd
sys.path.insert(0,"code/muse_lensedqso"); import l3io
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
os.makedirs("work/muse_lensedqso/pixel",exist_ok=True)
PASS=pd.read_csv("work/muse_lensedqso/passers_real.csv")
lens_all={p:pd.read_csv(f"work/muse_lensedqso/lens_{p}.csv",low_memory=False) for p in ["1062","1084","1049"]}
imgs_all={p:pd.read_csv(f"work/muse_lensedqso/images_{p}.csv",low_memory=False) for p in ["1062","1084","1049"]}
keys=[]
with open("data/index/keys.tsv") as fh:
    for line in fh:
        k=line.split("\t")[0]
        if "_coadd.asdf" in k: keys.append(k)
def first_key(prog,cell,filt):
    pat=f"/{prog}/L3/"
    cand=sorted([k for k in keys if pat in k and cell in k and f"_{filt}_coadd" in k])
    return cand[0] if cand else None
def aper(img,x,y,r):
    R=int(np.ceil(r))+1; xi,yi=int(round(x)),int(round(y))
    s=img[yi-R:yi+R+1,xi-R:xi+R+1]; yy,xx=np.mgrid[-R:R+1,-R:R+1]
    m=(xx-(x-xi))**2+(yy-(y-yi))**2<=r*r
    return np.nansum(s[m])
def moments(img,x,y,half=6):
    xi,yi=int(round(x)),int(round(y)); s=img[yi-half:yi+half+1,xi-half:xi+half+1].copy()
    yy,xx=np.mgrid[yi-half:yi+half+1,xi-half:xi+half+1]
    bg=np.nanmedian(s); w=np.clip(s-bg,0,None)
    if w.sum()<=0: return np.nan,np.nan,0
    mx=(w*xx).sum()/w.sum(); my=(w*yy).sum()/w.sum()
    vx=(w*(xx-mx)**2).sum()/w.sum(); vy=(w*(yy-my)**2).sum()/w.sum(); vxy=(w*(xx-mx)*(yy-my)).sum()/w.sum()
    tr=vx+vy; det=vx*vy-vxy*vxy; disc=np.sqrt(max(tr*tr/4-det,0)); l1=tr/2+disc; l2=max(tr/2-disc,1e-9)
    return float(np.sqrt(l1)),float(np.sqrt(l2)),float(s.max()-bg)

results=[]
for pi,row in PASS.iterrows():
    prog=str(int(row.prog)); L=lens_all[prog].iloc[int(row.lens_idx)]; I1=imgs_all[prog].iloc[int(row.img1_idx)]; I2=imgs_all[prog].iloc[int(row.img2_idx)]
    sid=f"P{pi}_ra{row.lens_ra:.5f}"
    print("system",pi,prog,L.cell,flush=True)
    panels={}
    for filt in ["f062","f158"]:
        key=first_key(prog,L.cell,filt); print(" ",filt,key,flush=True)
        if not key: continue
        a=l3io.read_array(key,"data")  # MJy/sr, 5000x5000
        # visit identification from key
        lx,ly=float(L.x),float(L.y)
        H=110; xi,yi=int(round(lx)),int(round(ly))
        cut=a[yi-H:yi+H+1,xi-H:xi+H+1].astype(float)
        panels[filt]=cut
        # aperture photometry (nJy: x71.05) r=4px, bg annulus median from cut edges approx via local annulus in full img coords
        for lab,I in [("lens",L),("img1",I1),("img2",I2)]:
            x,y=float(I.x),float(I.y)
            s=aper(a,x,y,4.0)
            # annulus 8-12 px median sampled on a grid
            vals=[]
            for ang in np.linspace(0,2*np.pi,24,endpoint=False):
                for rr in [9.0,11.0]:
                    xx,yy=int(round(x+rr*np.cos(ang))),int(round(y+rr*np.sin(ang))); vals.append(a[yy,xx])
            bg=np.nanmedian(vals); area=np.pi*16
            flux=(s-bg*area)*71.05; maj,minor,peak=moments(a,x,y)
            results.append(dict(system=int(pi),prog=prog,cell=L.cell,filt=filt,visit_key=key,label=lab,ra=float(I.ra),dec=float(I.dec),aper4_njy=float(flux),aper4_mag=float(31.4-2.5*np.log10(flux)) if flux>0 else np.nan,mom_maj_px=maj,mom_min_px=minor,peak_minus_bg=float(peak)))
        del a
    # PNG panel
    fig,axes=plt.subplots(1,3,figsize=(12,4))
    for ax,filt in zip(axes[:2],["f062","f158"]):
        if filt not in panels: continue
        cut=panels[filt]; v=np.nanpercentile(cut,[1,99.5])
        ax.imshow(np.arcsinh(np.nan_to_num(cut)),vmin=np.arcsinh(v[0]),vmax=np.arcsinh(v[1]),cmap="viridis",origin="lower")
        # marks in cut coords: x - (lensx-H)
        H=110; lx,ly=float(L.x),float(L.y)
        for lab,I,c in [("L",L,"red"),("1",I1,"cyan"),("2",I2,"magenta")]:
            ax.plot(float(I.x)-(lx-H),float(I.y)-(ly-H),marker="+",ms=14,mew=2,color=c); ax.text(float(I.x)-(lx-H)+3,float(I.y)-(ly-H)+3,lab,color=c,fontsize=12)
        ax.set_title(f"{filt} {prog} cell {L.cell}"); ax.set_xlim(0,cut.shape[1]); ax.set_ylim(0,cut.shape[0])
    if "f062" in panels and "f158" in panels:
        # simple colour: B=blue(f158 red channel?) use R=f158, G=f129proxy=f158 scaled, B=f062
        def norm(c):
            lo,hi=np.nanpercentile(c,[50,99.8]); return np.clip((c-lo)/(hi-lo+1e-9),0,1)
        rgb=np.dstack([norm(panels["f158"]),norm((panels["f158"]+panels["f062"])/2),norm(panels["f062"])])
        axes[2].imshow(rgb,origin="lower"); axes[2].set_title("colour R=f158 G=avg B=f062")
        H=110; lx,ly=float(L.x),float(L.y)
        for lab,I,c in [("L",L,"red"),("1",I1,"cyan"),("2",I2,"magenta")]:
            axes[2].plot(float(I.x)-(lx-H),float(I.y)-(ly-H),marker="+",ms=14,mew=2,color=c); axes[2].text(float(I.x)-(lx-H)+3,float(I.y)-(ly-H)+3,lab,color=c,fontsize=12)
    fig.tight_layout(); fig.savefig(f"work/muse_lensedqso/pixel/system{pi}.png",dpi=110); plt.close(fig)
    np.savez_compressed(f"work/muse_lensedqso/pixel/system{pi}.npz",**{k:v.astype(np.float32) for k,v in panels.items()},lens_xy=np.array([L.x,L.y]),img1_xy=np.array([I1.x,I1.y]),img2_xy=np.array([I2.x,I2.y]))
pd.DataFrame(results).to_csv("work/muse_lensedqso/pixel/photometry.csv",index=False)
print(pd.DataFrame(results).to_string(index=False))
