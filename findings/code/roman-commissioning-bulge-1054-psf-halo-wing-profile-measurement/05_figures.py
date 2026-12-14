import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Figures (frozen list in RULES.md): profile per filter, per-detector,
# example stamps, controls. Bulge adaptation of muse_psfhalo PR1061 figures.
import glob, json
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT="work/muse_bulgehalo"; SKY="skydex/muse_bulgehalo/roman-commissioning-bulge-1054-psf-halo-wing-profile-measurement"
os.makedirs(SKY,exist_ok=True)
def mu(v):
    v=np.asarray(v,float)/0.0121
    return np.where(v>0,31.4-2.5*np.log10(np.where(v>0,v,np.nan)),np.nan)
def save(fig,name,dpi=105):
    p=f"{SKY}/{name}"; fig.savefig(p,dpi=dpi); plt.close(fig); print(name,os.path.getsize(p),flush=True)
def maybe_quantize(p):
    from PIL import Image
    if os.path.getsize(p)>145000:
        im=Image.open(p).convert("RGB").quantize(colors=128,method=Image.MEDIANCUT)
        im.save(p,optimize=True); print("quantized",p,os.path.getsize(p),flush=True)
def main():
    pooled=pd.read_csv(f"{OUT}/stack_pooled.csv"); faint=pd.read_csv(f"{OUT}/stack_faint_scaled.csv")
    offset=pd.read_csv(f"{OUT}/stack_offset.csv"); det=pd.read_csv(f"{OUT}/stack_det.csv")
    fr=pd.read_csv(f"{OUT}/profile_pooled.csv")
    # fig1 profile per filter
    fig,axes=plt.subplots(1,2,figsize=(10,4.2))
    for filt,g in pooled.groupby("filt"):
        g=g.sort_values("r_cen_as"); lab=f"1054 {filt}"
        axes[0].plot(g.r_cen_as,mu(g.mean_njy_pix_med.values),"o-",ms=3,lw=1,label=lab)
        axes[0].plot(g.r_cen_as,mu(g.median_njy_pix_med.values),":",ms=2,lw=.9,color="0.35")
        go=offset[offset.filt==filt].sort_values("r_cen_as")
        if len(go): axes[0].plot(go.r_cen_as,mu(go.mean_njy_pix_med.values),"o",ms=3,mfc="none",color="0.55")
        gf=faint[faint.filt==filt].sort_values("r_cen_as")
        if len(gf): axes[0].plot(gf.r_cen_as,mu(gf.mean_njy_pix_med.values),"x--",ms=4,lw=.8,color="0.45")
    for ax in axes: ax.set_xscale("log"); ax.grid(alpha=.3,which="both"); ax.legend(fontsize=7,ncol=2)
    axes[0].set_xlabel("radius (arcsec)"); axes[0].set_ylabel("mu_AB (mag/arcsec2)"); axes[0].invert_yaxis()
    axes[0].set_title("Wing mu per filter: mean solid, median dotted,\noffset open, scaled faint x")
    for filt,g in fr.groupby("filt"):
        g=g.sort_values("r_cen_as"); axes[1].plot(g.r_cen_as,g.frac_per_arcsec2,"o-",ms=3,lw=1,label=f"1054 {filt}")
    axes[1].set_xlabel("radius (arcsec)"); axes[1].set_ylabel("SB / star flux (1/arcsec2)"); axes[1].set_yscale("log"); axes[1].set_title("Fractional profile (bright mean)")
    axes[1].legend(fontsize=7,ncol=2)
    fig.tight_layout(); save(fig,"fig_profile_filter.png")
    # fig2 detector
    bins=[6,9,12,15]; labs={6:"4.4-6.6",9:"13.2-17.6",12:"33-44",15:"82.5-110"}
    fig,axes=plt.subplots(1,2,figsize=(10,4.2))
    sub=det[det.filt=="F158"].copy() if len(det) else det
    for b in bins:
        g=sub[sub.bin==b].sort_values("det") if len(sub) else sub
        if len(g): axes[0].plot(g.det,mu(g.mean_njy_pix_med.values),"o-",ms=3,label=f"{labs[b]} as")
    axes[0].invert_yaxis(); axes[0].set_xlabel("detector WFI"); axes[0].set_ylabel("mu_AB"); axes[0].grid(alpha=.3); axes[0].legend(fontsize=7); axes[0].set_title("1054 F158 per-detector wing mu")
    for b in bins:
        g=det[det.bin==b] if len(det) else det
        if len(g):
            mus=mu(g.mean_njy_pix_med.values)
            axes[1].scatter([labs[b]]*len(g),mus,s=8,alpha=.6)
            axes[1].plot([0,1],[np.nanmedian(mus),np.nanmedian(mus)],color="k",lw=2)
    axes[1].invert_yaxis(); axes[1].set_ylabel("mu_AB per (filt,det) stack"); axes[1].set_xlabel("annulus (arcsec)"); axes[1].grid(alpha=.3); axes[1].set_title("Detector scatter (bar = median)")
    fig.tight_layout(); save(fig,"fig_profile_detector.png")
    # fig3 stamps (downsampled/quantized like PR1061 figfix)
    files=sorted(glob.glob(f"{OUT}/example_stamp_*.npz"))
    n=max(1,len(files)); ncol=4; nrow=int(np.ceil(n/ncol))
    fig,axes=plt.subplots(nrow,ncol,figsize=(10,2.4*nrow))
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
        lab=f.split('/')[-1].replace('example_stamp_1054_','').replace('.npz','')
        ax.set_title(f"{lab} det{int(z['det'])} AB{float(z['mag']):.1f}",fontsize=9)
        ax.set_xticks([]); ax.set_yticks([])
    fig.tight_layout(); save(fig,"fig_stamps.png",dpi=85); maybe_quantize(f"{SKY}/fig_stamps.png")
    # fig4 controls
    s2=json.load(open(f"{OUT}/summary2.json"))
    fig,axes=plt.subplots(1,2,figsize=(10,4.2))
    for filt,g in offset.groupby("filt"):
        g=g.sort_values("r_cen_as"); axes[0].plot(g.r_cen_as,g.mean_njy_pix_med,"o-",ms=3,label=f"1054 {filt}")
    axes[0].set_xscale("log"); axes[0].axhline(0,color="k",lw=1); axes[0].grid(alpha=.3,which="both"); axes[0].legend(fontsize=7,ncol=2)
    axes[0].set_xlabel("radius (arcsec)"); axes[0].set_ylabel("offset stack mean (nJy/pix)"); axes[0].set_title("Offset-centre control stack (expect ~0)")
    axes[1].bar(["aligned\nquadrants","rotated\nquadrants"],[s2.get("quadrant_rms_inner_aligned") or np.nan,s2.get("quadrant_rms_inner_rotated") or np.nan])
    axes[1].set_ylabel("median quadrant RMS deviation"); axes[1].set_title("Quadrant anisotropy, annuli 2.2-6.6 arcsec")
    fig.tight_layout(); save(fig,"fig_controls.png")
if __name__=="__main__": main()
