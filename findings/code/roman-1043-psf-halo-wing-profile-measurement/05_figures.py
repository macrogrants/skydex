import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import glob, json
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT="work/muse_1043halo"; ID="roman-1043-psf-halo-wing-profile-measurement"
SKY=f"skydex/muse_1043halo/{ID}"
os.makedirs(SKY,exist_ok=True)
FILTERS=["F062","F087","F106","F129","F146","F158","F184","F213"]
EPOCH_LABEL={0:"E0 2026-09-20",1:"E1 2026-10-23",2:"E2 2026-11-15"}
def save(fig,name):
    p=f"{SKY}/{name}"; fig.savefig(p,dpi=130); plt.close(fig); print(name,os.path.getsize(p))
def muv(v):
    return 31.4-2.5*np.log10(np.maximum(np.asarray(v,float),1e-30)/0.0121)
def main():
    ef=pd.read_csv(f"{OUT}/profile_epoch_filt.csv")
    ff=pd.read_csv(f"{OUT}/profile_filt.csv")
    det=pd.read_csv(f"{OUT}/stack_det_filt.csv")
    off=pd.read_csv(f"{OUT}/stack_offset_filt.csv")
    exc=pd.read_csv(f"{OUT}/stack_excess_filt.csv")
    faint=pd.read_csv(f"{OUT}/stack_faint_scaled_filt.csv")
    # fig1: per-filter panels, epoch lines, mu
    fig,axes=plt.subplots(2,4,figsize=(11,5.2),sharex=True,sharey=True)
    for ax,filt in zip(axes.ravel(),FILTERS):
        for ep in (0,1,2):
            g=ef[(ef.filt==filt)&(ef.epoch==ep)].sort_values("r_cen_as")
            if len(g): ax.plot(g.r_cen_as,g.mu,"o-",ms=2.5,lw=1,label=EPOCH_LABEL[ep])
        g=ff[ff.filt==filt].sort_values("r_cen_as")
        if len(g): ax.plot(g.r_cen_as,g.mu,"k-",lw=1.6,label="pooled epochs")
        ax.set_xscale("log"); ax.grid(alpha=.3,which="both"); ax.set_title(filt,fontsize=9)
        ax.set_ylim(32,20)
    axes[0,0].legend(fontsize=7)
    for ax in axes[-1,:]: ax.set_xlabel("radius (arcsec)",fontsize=8)
    for ax in axes[:,0]: ax.set_ylabel("wing mu (AB mag/arcsec2)",fontsize=8)
    fig.suptitle("Program 1043 bright-star wing, per epoch and filter (L2, pooled detectors)",fontsize=10)
    fig.tight_layout(rect=[0,0,1,0.95]); save(fig,"fig_profile_epoch_filter.png")
    # fig2 detector scatter + F158 per-detector lines
    bins=[6,9,12,15]; labs={6:"4.4-6.6",9:"13.2-17.6",12:"33-44",15:"82.5-110"}
    fig,axes=plt.subplots(1,2,figsize=(11,4.4))
    for b in bins:
        g=det[det.bin==b]
        mus=muv(g.mean_njy_pix_med.values)
        axes[0].scatter([labs[b]]*len(g),mus,s=9,alpha=.65)
        if len(mus): axes[0].plot([0,1],[np.nanmedian(mus),np.nanmedian(mus)],color="k",lw=2)
    axes[0].invert_yaxis(); axes[0].set_xlabel("annulus (arcsec)"); axes[0].set_ylabel("mu per (filter,detector) stack")
    axes[0].grid(alpha=.3); axes[0].set_title("Detector scatter, pooled epochs (bar=median)")
    sub=det[det.filt=="F158"]
    for b in bins:
        g=sub[sub.bin==b].sort_values("det")
        axes[1].plot(g.det,muv(g.mean_njy_pix_med.values),"o-",ms=3,lw=0.9,label=f"{labs[b]} as")
    axes[1].invert_yaxis(); axes[1].set_xlabel("detector WFI"); axes[1].set_ylabel("mu_AB"); axes[1].grid(alpha=.3); axes[1].legend(fontsize=7); axes[1].set_title("1043 F158 per-detector wing mu")
    fig.tight_layout(); save(fig,"fig_profile_detector.png")
    # fig3 stamps (order epoch x filter grid 3x8 -> use 4 cols)
    files=[]
    for ep in (0,1,2):
        for filt in FILTERS:
            f=f"{OUT}/example_stamp_E{ep}_{filt}.npz"
            if os.path.exists(f): files.append(f)
    n=max(1,len(files)); ncol=4; nrow=int(np.ceil(n/ncol))
    fig,axes=plt.subplots(nrow,ncol,figsize=(10,2.2*nrow))
    axes=np.atleast_1d(axes).ravel()
    for ax in axes: ax.axis("off")
    for ax,f in zip(axes,files):
        z=np.load(f,allow_pickle=True); im=z["stamp"].astype(float)
        # downsample 2x2 mean for size/readability, centre stays 250
        h,w=im.shape; im2=im[:h//2*2,:w//2*2].reshape(h//2,2,w//2,2).mean(axis=(1,3))
        v=np.percentile(im2[np.isfinite(im2)],[1,99.9]) if np.isfinite(im2).any() else (0,1)
        ax.imshow(np.log10(np.clip(im2,1e-6,None)),origin="lower",vmin=np.log10(max(v[0],1e-6)),vmax=np.log10(max(v[1],1e-5)),cmap="inferno")
        c=im2.shape[0]//2
        for rr,lab in [(20,"4.4"),(80,"17.6"),(200,"44")]:
            ax.add_patch(plt.Circle((c,c),rr,fill=False,color="cyan",lw=.7)); ax.text(c+rr,c,lab,color="cyan",fontsize=6)
        ax.set_title(f"E{int(z['epoch'])} det{int(z['det'])} AB{float(z['mag']):.1f}",fontsize=7); ax.axis("on"); ax.set_xticks([]); ax.set_yticks([])
    fig.tight_layout(); save(fig,"fig_stamps.png")
    # fig4 controls: offset per filt, excess per filt, quadrant bars, faint vs bright pooled filt (F158 example + all in tables)
    summ=json.load(open(f"{OUT}/summary.json")); qi=summ["quadrant_rms_inner"]
    fig,axes=plt.subplots(2,2,figsize=(11,6))
    for filt,g0 in off.groupby("filt"):
        g=g0.sort_values("r_cen_as"); axes[0,0].plot(g.r_cen_as,g.mean_njy_pix_med,"o-",ms=3,lw=1,label=filt)
    axes[0,0].set_xscale("log"); axes[0,0].axhline(0,color="k",lw=1); axes[0,0].grid(alpha=.3,which="both"); axes[0,0].legend(fontsize=6,ncol=2)
    axes[0,0].set_xlabel("radius (arcsec)"); axes[0,0].set_ylabel("offset stack (nJy/pix)"); axes[0,0].set_title("Offset-centre control, per filter (expect ~0)")
    for filt,g0 in exc.groupby("filt"):
        g=g0.sort_values("r_cen_as"); axes[0,1].plot(g.r_cen_as,g.excess_over_offset,"o-",ms=3,lw=1,label=filt)
    axes[0,1].set_xscale("log"); axes[0,1].axhline(0,color="k",lw=1); axes[0,1].grid(alpha=.3,which="both"); axes[0,1].legend(fontsize=6,ncol=2)
    axes[0,1].set_xlabel("radius (arcsec)"); axes[0,1].set_ylabel("bright - offset (nJy/pix)"); axes[0,1].set_title("Excess over offset, per filter pooled epochs")
    axes[1,0].bar(["aligned\nquadrants","rotated\nquadrants"],[qi["quad"],qi["quadrot"]])
    axes[1,0].set_ylabel("median quadrant RMS deviation"); axes[1,0].set_title("Sector anisotropy bins 4-6: aligned vs rotated")
    for filt in ("F062","F158","F213"):
        g=ff[ff.filt==filt].sort_values("r_cen_as"); axes[1,1].plot(g.r_cen_as,g.mu,"o-",ms=3,lw=1,label=f"bright {filt}")
        gf=faint[faint.filt==filt].sort_values("r_cen_as")
        if len(gf): axes[1,1].plot(gf.r_cen_as,muv(gf.mean_njy_pix_med.values),"x--",ms=4,lw=.8,label=f"faint scaled {filt}")
    axes[1,1].set_xscale("log"); axes[1,1].invert_yaxis(); axes[1,1].grid(alpha=.3,which="both"); axes[1,1].legend(fontsize=6)
    axes[1,1].set_xlabel("radius (arcsec)"); axes[1,1].set_ylabel("mu_AB"); axes[1,1].set_title("Bright vs flux-scaled faint, three filters")
    fig.tight_layout(); save(fig,"fig_controls.png")
if __name__=="__main__": main()
