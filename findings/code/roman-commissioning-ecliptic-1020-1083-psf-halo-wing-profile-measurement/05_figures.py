import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Figures (frozen list in RULES.md): profile per (prog,texp_class,filt) in
# three exposure-time-class columns (never pooled), per-detector, example
# stamps, controls. Ecliptic adaptation of muse_psfhalo PR1061 figures.
import glob, json
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT="work/muse_ecliptichalo"; ID="roman-commissioning-ecliptic-1020-1083-psf-halo-wing-profile-measurement"
SKY=f"skydex/muse_ecliptichalo/{ID}"
os.makedirs(SKY,exist_ok=True)
CLASSES=[("1020","P1020_T307","1020 T307 (306.8 s)"),("1020","P1020_T120","1020 T120 (120.2 s)"),("1083","P1083_T294","1083 T294 (294.1 s)")]
def mu(v):
    v=np.asarray(v,float)/0.0121
    return np.where(v>0,31.4-2.5*np.log10(np.where(v>0,v,np.nan)),np.nan)
def save(fig,name,dpi=105):
    p=f"{SKY}/{name}"; fig.savefig(p,dpi=dpi); plt.close(fig); print(name,os.path.getsize(p),flush=True)
    maybe_quantize(p)
def maybe_quantize(p):
    from PIL import Image
    if os.path.getsize(p)>145000:
        im=Image.open(p).convert("RGB").quantize(colors=128,method=Image.MEDIANCUT)
        im.save(p,optimize=True); print("quantized",p,os.path.getsize(p),flush=True)
def main():
    pooled=pd.read_csv(f"{OUT}/stack_pooled.csv",dtype={"prog":str,"texp_class":str,"filt":str}); faint=pd.read_csv(f"{OUT}/stack_faint_scaled.csv",dtype={"prog":str,"texp_class":str,"filt":str})
    offset=pd.read_csv(f"{OUT}/stack_offset.csv",dtype={"prog":str,"texp_class":str,"filt":str}); det=pd.read_csv(f"{OUT}/stack_det.csv",dtype={"prog":str,"texp_class":str,"filt":str})
    fr=pd.read_csv(f"{OUT}/profile_pooled.csv",dtype={"prog":str,"texp_class":str,"filt":str})
    # fig1 profile per texp class (columns) x filt (lines)
    fig,axes=plt.subplots(2,3,figsize=(13,6.4),sharex=True)
    for j,(prog,tc,lab) in enumerate(CLASSES):
        ax=axes[0,j]
        sub=pooled[(pooled.prog==prog)&(pooled.texp_class==tc)]
        for filt,g in sub.groupby("filt"):
            g=g.sort_values("r_cen_as")
            ax.plot(g.r_cen_as,mu(g.mean_njy_pix_med.values),"o-",ms=3,lw=1,label=filt)
            ax.plot(g.r_cen_as,mu(g.median_njy_pix_med.values),":",ms=2,lw=.9,color="0.35")
            go=offset[(offset.prog==prog)&(offset.texp_class==tc)&(offset.filt==filt)].sort_values("r_cen_as")
            if len(go): ax.plot(go.r_cen_as,mu(go.mean_njy_pix_med.values),"o",ms=3,mfc="none",color="0.55")
            gf=faint[(faint.prog==prog)&(faint.texp_class==tc)&(faint.filt==filt)].sort_values("r_cen_as")
            if len(gf): ax.plot(gf.r_cen_as,mu(gf.mean_njy_pix_med.values),"x--",ms=4,lw=.8,color="0.45")
        ax.set_xscale("log"); ax.grid(alpha=.3,which="both"); ax.invert_yaxis(); ax.set_title(lab,fontsize=10)
        ax.legend(fontsize=7,ncol=2); ax.set_xlabel("radius (arcsec)")
        if j==0: ax.set_ylabel("mu_AB (mag/arcsec2)")
        ax2=axes[1,j]
        subf=fr[(fr.prog==prog)&(fr.texp_class==tc)]
        for filt,g in subf.groupby("filt"):
            g=g.sort_values("r_cen_as"); ax2.plot(g.r_cen_as,g.frac_per_arcsec2,"o-",ms=3,lw=1,label=filt)
        ax2.set_xscale("log"); ax2.set_yscale("log"); ax2.grid(alpha=.3,which="both"); ax2.set_xlabel("radius (arcsec)")
        if j==0: ax2.set_ylabel("SB / star flux (1/arcsec2)")
    fig.suptitle("Wing mu (top: mean solid, median dotted, offset open, scaled faint x) and fractional profile (bottom), per exposure-time class",fontsize=11)
    fig.tight_layout(); save(fig,"fig_profile_filter.png")
    # fig2 detector: left = best-populated group per-detector; right = scatter over all groups.
    # Best-populated = largest n_stars in the first annulus of the pooled stack,
    # tie-break by sorted (prog,texp_class,filt). Deterministic mechanics choice
    # made after the measurement; no threshold or profile value is changed.
    bins=[6,9,12,15]; labs={6:"4.4-6.6",9:"13.2-17.6",12:"33-44",15:"82.5-110"}
    fig,axes=plt.subplots(1,2,figsize=(10,4.2))
    best=None
    if len(pooled):
        b0=pooled[pooled.bin==pooled.bin.min()].sort_values(["prog","texp_class","filt"])
        b0=b0.sort_values("n_stars",ascending=False,kind="stable")
        r0=b0.iloc[0]; best=(str(r0.prog),str(r0.texp_class),str(r0.filt))
    sub=det[(det.prog==best[0])&(det.texp_class==best[1])&(det.filt==best[2])].copy() if (len(det) and best) else det
    for b in bins:
        g=sub[sub.bin==b].sort_values("det") if len(sub) else sub
        if len(g): axes[0].plot(g.det,mu(g.mean_njy_pix_med.values),"o-",ms=3,label=f"{labs[b]} as")
    axes[0].invert_yaxis(); axes[0].set_xlabel("detector WFI"); axes[0].set_ylabel("mu_AB"); axes[0].grid(alpha=.3); axes[0].legend(fontsize=7); axes[0].set_title(f"{best[0]} {best[1].split('_')[-1]} {best[2]} per-detector wing mu (best-populated group)" if best else "no eligible group")
    for b in bins:
        g=det[det.bin==b] if len(det) else det
        if len(g):
            mus=mu(g.mean_njy_pix_med.values)
            axes[1].scatter([labs[b]]*len(g),mus,s=8,alpha=.6)
            axes[1].plot([0,1],[np.nanmedian(mus),np.nanmedian(mus)],color="k",lw=2)
    axes[1].invert_yaxis(); axes[1].set_ylabel("mu_AB per (prog,texp,filt,det) stack"); axes[1].set_xlabel("annulus (arcsec)"); axes[1].grid(alpha=.3); axes[1].set_title("Detector scatter, all groups (bar = median)")
    fig.tight_layout(); save(fig,"fig_profile_detector.png")
    # fig3 stamps
    files=sorted(glob.glob(f"{OUT}/example_stamp_*.npz"))
    n=max(1,len(files)); ncol=5; nrow=int(np.ceil(n/ncol))
    fig,axes=plt.subplots(nrow,ncol,figsize=(12.5,2.4*nrow))
    axes=np.atleast_1d(axes).ravel()
    for ax in axes: ax.axis("off")
    for ax,f in zip(axes,files):
        z=np.load(f,allow_pickle=True); im=z["stamp"].astype(float)
        B=10; h,w=im.shape; im=im[:h//B*B,:w//B*B].reshape(h//B,B,w//B,B)
        im=np.nanmean(im,axis=(1,3)); c=im.shape[0]//2
        lo,hi=np.percentile(im[np.isfinite(im)],[1,99.9]) if np.isfinite(im).any() else (0,1)
        disp=np.log10(np.clip(im,1e-4,None))
        ax.imshow(disp,origin="lower",vmin=np.log10(max(lo,1e-4)),vmax=np.log10(max(hi,1e-3)),cmap="inferno")
        for rr,lab in [(4,"4.4\""),(16,"17.6\""),(40,"44\"")]:
            ax.add_patch(plt.Circle((c,c),rr,fill=False,color="cyan",lw=.7)); ax.text(c+rr,c,lab,color="cyan",fontsize=6)
        base=f.split('/')[-1].replace('example_stamp_','').replace('.npz','')
        ax.set_title(f"{base} det{int(z['det'])} AB{float(z['mag']):.1f}",fontsize=8)
        ax.set_xticks([]); ax.set_yticks([])
    fig.tight_layout(); save(fig,"fig_stamps.png",dpi=85); maybe_quantize(f"{SKY}/fig_stamps.png")
    # fig4 controls
    s2=json.load(open(f"{OUT}/summary2.json"))
    fig,axes=plt.subplots(1,2,figsize=(10,4.2))
    for keys,g in offset.groupby(["prog","texp_class","filt"]):
        g=g.sort_values("r_cen_as"); axes[0].plot(g.r_cen_as,g.mean_njy_pix_med,"o-",ms=3,lw=.8,label=f"{keys[0]} {keys[1].split('_')[-1]} {keys[2]}")
    axes[0].set_xscale("log"); axes[0].axhline(0,color="k",lw=1); axes[0].grid(alpha=.3,which="both"); axes[0].legend(fontsize=6,ncol=3)
    axes[0].set_xlabel("radius (arcsec)"); axes[0].set_ylabel("offset stack mean (nJy/pix)"); axes[0].set_title("Offset-centre control stack (expect ~0)")
    axes[1].bar(["aligned\nquadrants","rotated\nquadrants"],[s2.get("quadrant_rms_inner_aligned") or np.nan,s2.get("quadrant_rms_inner_rotated") or np.nan])
    axes[1].set_ylabel("median quadrant RMS deviation"); axes[1].set_title("Quadrant anisotropy, annuli 2.2-6.6 arcsec")
    fig.tight_layout(); save(fig,"fig_controls.png")
if __name__=="__main__": main()
