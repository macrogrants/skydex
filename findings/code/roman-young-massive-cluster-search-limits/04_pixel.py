import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore")
sys.path.insert(0,"code/highz"); import cellwcs
sys.path.insert(0,"code/muse_ymclusters"); import l3io
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
VIS158={"NGC1433":("1089","05033001001001"),"NGC3213":("1020","03002001005001"),"NGC7145":("1020","05017001001001"),"PGC028923":("1049","01001001002002")}
VIS062={"NGC1433":("1089","05033001005001"),"NGC3213":("1020","03002001002001"),"NGC7145":("1020","05057001001001"),"PGC028923":("1049","01001001001001")}
keys=set()
for l in open("data/index/keys.tsv"):
    k=l.split("\t")[0]
    if "/L3/" in k and k.endswith("_coadd.asdf"): keys.add(k)
def stamp_metrics(img,xi,yi):
    st=img[yi-15:yi+16,xi-15:xi+16]
    if st.shape!=(31,31) or not np.isfinite(st).any():
        return dict(status=f"bad stamp shape={st.shape}")
    yy,xx=np.mgrid[-15:16,-15:16]; rr=np.hypot(xx,yy)
    bg=np.nanmedian(st[(rr>=12)&(rr<=15)])
    noise=np.nanstd(st[(rr>=12)&(rr<=15)])
    w=np.clip(st-bg,0,None)
    pk=np.unravel_index(np.nanargmax(np.where(rr<=3,w,-1)),w.shape)
    peakval=w[pk]
    w7=w.copy(); w7[rr>7]=0
    if w7.sum()<=0: return dict(status="no flux")
    cx=(w7*xx).sum()/w7.sum(); cy=(w7*yy).sum()/w7.sum()
    exx=(w7*(xx-cx)**2).sum()/w7.sum(); eyy=(w7*(yy-cy)**2).sum()/w7.sum(); exy=(w7*(xx-cx)*(yy-cy)).sum()/w7.sum()
    tr=exx+eyy; det=exx*eyy-exy**2; disc=np.sqrt(max(tr*tr/4-det,0)); l1=tr/2+disc; l2=max(tr/2-disc,1e-9)
    ell=1-np.sqrt(l2/l1)
    # second peak outside r<=3, inside r<=7
    mask=(rr>3)&(rr<=7)
    second=np.nanmax(w[mask]) if mask.any() else 0.0
    f3=w[rr<=3].sum(); peakfrac3=peakval/f3 if f3>0 else np.nan
    snr3=f3/(noise*np.sqrt(max((rr<=3).sum(),1))) if noise>0 else np.nan
    return dict(status="ok",peak_dx=int(pk[1]-15),peak_dy=int(pk[0]-15),cen_dx=float(cx),cen_dy=float(cy),
                moment_ell=float(ell),rmom_px=float(np.sqrt(tr)),second_ratio=float(second/peakval) if peakval>0 else np.nan,
                peakfrac_r3=float(peakfrac3),stamp_snr_r3=float(snr3),bg=float(bg))
def classify(m,tier,catr50):
    if m.get("status")!="ok": return "artefact_unchecked"
    if abs(m["peak_dx"])>2 or abs(m["peak_dy"])>2: return "artefact"
    if m["second_ratio"]>0.35: return "galaxy_HII_multiple"
    if m["moment_ell"]>0.5: return "galaxy_HII_multiple"
    if m["peakfrac_r3"]>0.70: return "star_point"
    if tier=="B" and not (m["rmom_px"]>=2.0 and catr50>0.15): return "star_point"
    return "cluster_provisional"
rows=[]
os.makedirs("work/muse_ymclusters/pixel",exist_ok=True)
targets=["NGC1433","NGC3213","NGC7145","PGC028923"]
for name in targets:
    A=pd.read_csv(f"work/muse_ymclusters/results/{name}_tierA_disc.csv") if os.path.exists(f"work/muse_ymclusters/results/{name}_tierA_disc.csv") else pd.DataFrame()
    B=pd.read_csv(f"work/muse_ymclusters/results/{name}_tierB_disc.csv") if os.path.exists(f"work/muse_ymclusters/results/{name}_tierB_disc.csv") else pd.DataFrame()
    if len(B): B=B.sort_values("mag_158").head(30)
    frames=[]
    if len(A): A=A.copy(); A["tier"]="A"; frames.append(A)
    if len(B): frames.append(B)
    C=pd.concat(frames,ignore_index=True) if frames else pd.DataFrame()
    print(name,f"pixel input TierA={len(A)} TierBprobe={len(B)}",flush=True)
    prog158,visit158=VIS158[name]; prog062,visit062=VIS062[name]
    cache158={}; cache062={}
    passers=[]
    for i,r in C.iterrows():
        rec=dict(target=name,tier=r.tier,ra=r.ra,dec=r.dec,cell=r.cell,mag158=r.mag_158,M158=r.M158,col=r.col_062_158,r_kpc=r.r_kpc,cat_r50_158=r.fluxfrac_radius_50_158,cat_r50_062=r.fluxfrac_radius_50_062,sec_flag=r.sec_flag if "sec_flag" in r else "")
        for filt,prog,visit,cache in [("158",prog158,visit158,cache158),("062",prog062,visit062,cache062)]:
            key=f"roman/public/{prog}/L3/r0{prog}_p_v{visit}_{r.cell}_f{filt}_coadd.asdf"
            try:
                if key not in keys: rec[f"status{filt}"]="L3 not in index"; continue
                if r.cell not in cache:
                    cache[r.cell]=l3io.read_array(key,"data")
                img=cache[r.cell]
                x,y=cellwcs.sky2pix(prog,r.cell,r.ra,r.dec); xi,yi=int(round(x)),int(round(y))
                mm=stamp_metrics(img,xi,yi)
                for k,v in mm.items(): rec[f"{k}_{filt}"]=v
            except Exception as e:
                rec[f"status{filt}"]="FAILED "+repr(e)[:100]
        m158={k.replace("_158",""):v for k,v in rec.items() if k.endswith("_158")}
        rec["class_auto"]=classify(m158,r.tier,r.fluxfrac_radius_50_158)
        # F062 absence -> artefact unless star (already)
        if rec["class_auto"]=="cluster_provisional":
            if rec.get("status_062")!="ok" and rec.get("stamp_snr_r3_062",0)<3:
                rec["class_auto"]="artefact_noF062"
            passers.append(rec)
        rows.append(rec)
        if i%50==0: print(name,i,rec.get("class_auto"),flush=True)
    # montage of provisional passers F158
    P=[x for x in passers if x["class_auto"]=="cluster_provisional"]
    if P:
        ncol=6; nrow=int(np.ceil(len(P)/ncol))
        fig,axes=plt.subplots(nrow,ncol,figsize=(ncol*2.2,nrow*2.2))
        axes=np.atleast_1d(axes).ravel()
        for ax in axes: ax.axis("off")
        for ax,rec in zip(axes,P):
            prog,visit=VIS158[name]; cell=rec["cell"]
            img=cache158.get(cell)
            if img is None: continue
            x,y=cellwcs.sky2pix(prog,cell,rec["ra"],rec["dec"]); xi,yi=int(round(x)),int(round(y))
            st=img[yi-15:yi+16,xi-15:xi+16]
            lo,hi=np.nanpercentile(st,[5,99.5])
            ax.imshow(st,vmin=lo,vmax=hi,cmap="inferno",origin="lower"); ax.plot(15,15,"+",color="cyan",ms=8)
            ax.set_title(f"{rec['tier']} {rec['ra']:.4f},{rec['dec']:+.3f}\nmag{rec['mag158']:.1f} r{rec['r_kpc']:.1f}k",fontsize=7); ax.axis("off")
        fig.suptitle(f"{name} TierA/B provisional cluster stamps F158 ({len(P)})")
        fn=f"work/muse_ymclusters/pixel/{name}_montage.png"; fig.savefig(fn,dpi=110,bbox_inches="tight"); plt.close(fig)
        print(name,"montage",fn,len(P),flush=True)
    # individual stamps for passers (small)
    for j,rec in enumerate(P[:40]):
        prog,visit=VIS158[name]; cell=rec["cell"]; img=cache158.get(cell)
        if img is None: continue
        x,y=cellwcs.sky2pix(prog,cell,rec["ra"],rec["dec"]); xi,yi=int(round(x)),int(round(y))
        st=img[yi-15:yi+16,xi-15:xi+16]
        fig,ax=plt.subplots(figsize=(3,3)); lo,hi=np.nanpercentile(st,[5,99.5])
        ax.imshow(st,vmin=lo,vmax=hi,cmap="inferno",origin="lower"); ax.plot(15,15,"+",color="cyan",ms=10); ax.set_title(f"{name} pass{j}",fontsize=8); ax.axis("off")
        fig.savefig(f"work/muse_ymclusters/pixel/{name}_pass{j}.png",dpi=100,bbox_inches="tight"); plt.close(fig)
R=pd.DataFrame(rows)
R.to_csv("work/muse_ymclusters/results/pixel_all.csv",index=False)
print(R.groupby(["target","tier","class_auto"]).size())
print("done pixel")
