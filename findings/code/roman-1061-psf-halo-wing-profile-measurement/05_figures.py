import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import glob, json
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT="work/muse_1061halo"; SKY="skydex/muse_1061halo/roman-1061-psf-halo-wing-profile-measurement"
os.makedirs(SKY,exist_ok=True)
def save(fig,name):
    p=f"{SKY}/{name}"; fig.savefig(p,dpi=130); plt.close(fig); print(name,os.path.getsize(p))
def main():
    pooled=pd.read_csv(f"{OUT}/profile_pooled.csv")
    faint=pd.read_csv(f"{OUT}/stack_faint_scaled.csv")
    offset=pd.read_csv(f"{OUT}/stack_offset.csv")
    det=pd.read_csv(f"{OUT}/stack_det.csv")
    # fig1 profile per filter: mu + frac
    fig,axes=plt.subplots(1,2,figsize=(10,4.2))
    for (prog,filt),g in pooled.groupby(["prog","filt"]):
        g=g.sort_values("r_cen_as")
        axes[0].plot(g.r_cen_as,g.mu,"o-",ms=3,lw=1,label=f"{prog} {filt}")
        axes[1].plot(g.r_cen_as,g.frac_per_arcsec2,"o-",ms=3,lw=1,label=f"{prog} {filt}")
        gf=faint[(faint.prog==prog)&(faint.filt==filt)].sort_values("r_cen_as")
        if len(gf): axes[0].plot(gf.r_cen_as,31.4-2.5*np.log10(np.maximum(gf.mean_njy_pix_med.values,1e-30)/0.0121),"x--",ms=4,lw=0.8,color="0.45")
    for ax in axes: ax.set_xscale("log"); ax.grid(alpha=.3,which="both"); ax.legend(fontsize=7,ncol=2)
    axes[0].set_xlabel("radius (arcsec)"); axes[0].set_ylabel("mu_AB (mag/arcsec2)"); axes[0].invert_yaxis(); axes[0].set_title("Bright-star wing SB (x: scaled faint)")
    axes[1].set_xlabel("radius (arcsec)"); axes[1].set_ylabel("SB / star flux (1/arcsec2)"); axes[1].set_yscale("log"); axes[1].set_title("Fractional wing profile")
    fig.tight_layout(); save(fig,"fig_profile_filter.png")
    # fig2 per detector at key bins + detector panels for 1061 F158
    bins=[6,9,12,15]; labs={6:"4.4-6.6",9:"13.2-17.6",12:"33-44",15:"82.5-110"}
    fig,axes=plt.subplots(1,2,figsize=(10,4.2))
    sub=det[(det.prog.astype(str)=="1061")&(det.filt=="F158")].copy()
    for b in bins:
        g=sub[sub.bin==b].sort_values("det")
        axes[0].plot(g.det,31.4-2.5*np.log10(np.maximum(g.mean_njy_pix_med.values,1e-30)/0.0121),"o-",ms=3,label=f"{labs[b]} as")
    axes[0].invert_yaxis(); axes[0].set_xlabel("detector WFI"); axes[0].set_ylabel("mu_AB"); axes[0].grid(alpha=.3); axes[0].legend(fontsize=7); axes[0].set_title("1061 F158 per-detector wing mu")
    pooled2=pooled.copy(); pooled2["key"]=pooled2.prog.astype(str)+pooled2.filt
    for b in bins:
        g=det[det.bin==b]
        mus=31.4-2.5*np.log10(np.maximum(g.mean_njy_pix_med.values,1e-30)/0.0121)
        axes[1].scatter([labs[b]]*len(g),mus,s=8,alpha=.6)
        axes[1].plot([0,1],[np.nanmedian(mus),np.nanmedian(mus)],color="k",lw=2)
    axes[1].invert_yaxis(); axes[1].set_ylabel("mu_AB per (prog,filt,det) stack"); axes[1].set_xlabel("annulus (arcsec)"); axes[1].grid(alpha=.3); axes[1].set_title("Detector scatter (bar = pooled median)")
    fig.tight_layout(); save(fig,"fig_profile_detector.png")
    # fig3 stamps
    files=sorted(glob.glob(f"{OUT}/example_stamp_*.npz"))
    n=max(1,len(files)); ncol=4; nrow=int(np.ceil(n/ncol))
    fig,axes=plt.subplots(nrow,ncol,figsize=(10,2.6*nrow))
    axes=np.atleast_1d(axes).ravel()
    for ax in axes: ax.axis("off")
    for ax,f in zip(axes,files):
        z=np.load(f,allow_pickle=True); im=z["stamp"].astype(float)
        v=np.percentile(im[np.isfinite(im)],[1,99.9]) if np.isfinite(im).any() else (0,1)
        ax.imshow(np.log10(np.clip(im-v[0]*0.0,1e-6,None)),origin="lower",vmin=np.log10(max(v[0],1e-6)),vmax=np.log10(max(v[1],1e-5)),cmap="inferno")
        for rr,lab in [(40,"4.4"),(160,"17.6"),(400,"44")]:
            ax.add_patch(plt.Circle((500,500),rr,fill=False,color="cyan",lw=.7)); ax.text(500+rr,500,lab,color="cyan",fontsize=6)
        ax.set_title(f"{str(z["exp"])[-18:]} det{int(z["det"])} AB{float(z["mag"]):.1f}",fontsize=8); ax.axis("on"); ax.set_xticks([]); ax.set_yticks([])
    fig.tight_layout(); save(fig,"fig_stamps.png")
    # fig4 controls: offset stack and faint scaled vs bright (1061 F158 example) + quadrant text handled in caption via summary
    fig,axes=plt.subplots(1,2,figsize=(10,4.2))
    for (prog,filt),g in offset.groupby(["prog","filt"]):
        g=g.sort_values("r_cen_as"); axes[0].plot(g.r_cen_as,g.mean_njy_pix_med,"o-",ms=3,label=f"{prog} {filt}")
    axes[0].set_xscale("log"); axes[0].axhline(0,color="k",lw=1); axes[0].grid(alpha=.3,which="both"); axes[0].legend(fontsize=7,ncol=2)
    axes[0].set_xlabel("radius (arcsec)"); axes[0].set_ylabel("offset stack mean (nJy/pix)"); axes[0].set_title("Offset-centre control (expect ~0)")
    summ=json.load(open(f"{OUT}/summary.json"))
    axes[1].bar(["aligned\nquadrants","rotated\nquadrants"],[summ.get("quadrant_rms_aligned",np.nan),summ.get("quadrant_rms_rotated",np.nan)])
    axes[1].set_ylabel("median quadrant RMS deviation"); axes[1].set_title("Sector anisotropy: aligned vs rotated")
    fig.tight_layout(); save(fig,"fig_controls.png")
if __name__=="__main__": main()
