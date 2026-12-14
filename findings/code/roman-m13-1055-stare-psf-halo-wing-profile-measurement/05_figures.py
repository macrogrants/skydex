import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import glob, json
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT="work/muse_m13halo"; ID="roman-m13-1055-stare-psf-halo-wing-profile-measurement"
SKY=f"skydex/muse_m13halo/{ID}"
os.makedirs(SKY,exist_ok=True)
def save(fig,name):
    p=f"{SKY}/{name}"; fig.savefig(p,dpi=110); plt.close(fig)
    sz=os.path.getsize(p); print(name,sz)
    return sz
def mu_of(v): return 31.4-2.5*np.log10(np.maximum(np.asarray(v,float),1e-30)/0.0121)
def main():
    pooled=pd.read_csv(f"{OUT}/profile_pooled.csv")
    faint=pd.read_csv(f"{OUT}/stack_faint_scaled.csv")
    offset=pd.read_csv(f"{OUT}/stack_offset.csv")
    det=pd.read_csv(f"{OUT}/stack_det.csv")
    rex=pd.read_csv(f"{OUT}/stack_f146_radial_excess.csv") if os.path.exists(f"{OUT}/stack_f146_radial_excess.csv") else pd.DataFrame()
    # fig1 profile per filt/visit: mu + frac, faint crosses
    fig,axes=plt.subplots(1,2,figsize=(10,4.2))
    for (filt,visit),g in pooled.groupby(["filt","visit"]):
        g=g.sort_values("r_cen_as"); lab=f"{filt} {visit}"
        axes[0].plot(g.r_cen_as,g.mu,"o-",ms=3,lw=1,label=lab)
        axes[1].plot(g.r_cen_as,g.frac_per_arcsec2,"o-",ms=3,lw=1,label=lab)
        gf=faint[(faint.filt==filt)&(faint.visit==visit)].sort_values("r_cen_as")
        if len(gf): axes[0].plot(gf.r_cen_as,mu_of(gf.mean_njy_pix_med.values),"x--",ms=4,lw=0.8,color="0.45")
    for ax in axes: ax.set_xscale("log"); ax.grid(alpha=.3,which="both"); ax.legend(fontsize=6,ncol=3)
    axes[0].set_xlabel("radius (arcsec)"); axes[0].set_ylabel("mu_AB (mag/arcsec2)"); axes[0].invert_yaxis(); axes[0].set_title("Bright-star wing SB (x: scaled faint)")
    axes[1].set_xlabel("radius (arcsec)"); axes[1].set_ylabel("SB / star flux (1/arcsec2)"); axes[1].set_yscale("log"); axes[1].set_title("Fractional wing profile")
    fig.tight_layout(); save(fig,"fig_profile_filter.png")
    # fig2 radial strata (mandatory): F146 mu + excess per cluster-radial stratum
    fig,axes=plt.subplots(1,2,figsize=(10,4.2))
    if len(rex):
        for s,g in rex.groupby("radial_stratum"):
            g=g.sort_values("r_cen_as")
            axes[0].plot(g.r_cen_as,g.mu_bright,"o-",ms=3,lw=1,label=f"{s} (n={int(g.n_bright.iloc[0])})")
            axes[1].plot(g.r_cen_as,g.excess_over_offset,"o-",ms=3,lw=1,label=str(s))
        axes[1].axhline(0,color="k",lw=1)
    for ax in axes: ax.set_xscale("log"); ax.grid(alpha=.3,which="both"); ax.legend(fontsize=7)
    axes[0].set_xlabel("radius from star (arcsec)"); axes[0].set_ylabel("mu_AB"); axes[0].invert_yaxis(); axes[0].set_title("F146 wing by cluster-radial stratum")
    axes[1].set_xlabel("radius from star (arcsec)"); axes[1].set_ylabel("bright - offset (nJy/pix)"); axes[1].set_title("Excess over offset, same strata")
    fig.tight_layout(); save(fig,"fig_radial.png")
    # fig3 per detector: F146 visit01 + visit02 at key bins
    bins=[6,9,12,15]; labs={6:"4.4-6.6",9:"13.2-17.6",12:"33-44",15:"82.5-110"}
    fig,axes=plt.subplots(1,2,figsize=(10,4.2))
    for ax,visit in zip(axes,("visit01","visit02")):
        sub=det[(det.filt=="F146")&(det.visit==visit)]
        for b in bins:
            g=sub[sub.bin==b].sort_values("det")
            if len(g): ax.plot(g.det,mu_of(g.mean_njy_pix_med.values),"o-",ms=3,label=f"{labs[b]} as")
        ax.invert_yaxis(); ax.set_xlabel("detector WFI"); ax.set_ylabel("mu_AB"); ax.grid(alpha=.3); ax.legend(fontsize=7); ax.set_title(f"F146 {visit} per-detector wing mu")
    fig.tight_layout(); save(fig,"fig_profile_detector.png")
    # fig4 stamps (first kept per filt/visit)
    files=sorted(glob.glob(f"{OUT}/example_stamp_*.npz")); n=max(1,len(files)); ncol=4; nrow=int(np.ceil(n/ncol))
    fig,axes=plt.subplots(nrow,ncol,figsize=(10,2.4*nrow)); axes=np.atleast_1d(axes).ravel()
    for ax in axes: ax.axis("off")
    for ax,f in zip(axes,files):
        z=np.load(f,allow_pickle=True); im=z["stamp"].astype(float)
        # downsample 2x for size legibility
        im2=im[::2,::2]; c=im2.shape[0]//2
        v=np.percentile(im2[np.isfinite(im2)],[1,99.9]) if np.isfinite(im2).any() else (0,1)
        ax.imshow(np.log10(np.clip(im2,1e-6,None)),origin="lower",vmin=np.log10(max(v[1],1e-5))-4,vmax=np.log10(max(v[1],1e-5)),cmap="inferno")
        for rr,lab in [(20,"4.4"),(80,"17.6"),(200,"44")]:
            ax.add_patch(plt.Circle((c,c),rr,fill=False,color="cyan",lw=.7)); ax.text(c+rr,c,lab,color="cyan",fontsize=6)
        fn=os.path.basename(f).replace("example_stamp_1055_","").replace(".npz","")
        ax.set_title(f"{fn} det{int(z['det'])} AB{float(z['mag']):.1f}",fontsize=8); ax.axis("on"); ax.set_xticks([]); ax.set_yticks([])
    fig.tight_layout(); save(fig,"fig_stamps.png")
    # fig5 controls: offset stack + quadrant bars
    fig,axes=plt.subplots(1,2,figsize=(10,4.2))
    for (filt,visit),g in offset.groupby(["filt","visit"]):
        g=g.sort_values("r_cen_as"); axes[0].plot(g.r_cen_as,g.mean_njy_pix_med,"o-",ms=3,label=f"{filt} {visit}")
    axes[0].set_xscale("log"); axes[0].axhline(0,color="k",lw=1); axes[0].grid(alpha=.3,which="both"); axes[0].legend(fontsize=6,ncol=2)
    axes[0].set_xlabel("radius (arcsec)"); axes[0].set_ylabel("offset stack mean (nJy/pix)"); axes[0].set_title("Offset-centre control (expect ~0)")
    summ=json.load(open(f"{OUT}/summary.json")) if os.path.exists(f"{OUT}/summary.json") else {}
    axes[1].bar(["aligned\nquadrants","rotated\nquadrants"],[summ.get("quadrant_rms_inner_aligned") or np.nan,summ.get("quadrant_rms_inner_rotated") or np.nan])
    axes[1].set_ylabel("median quadrant RMS deviation (bins 4-6)"); axes[1].set_title("Sector anisotropy: aligned vs rotated")
    fig.tight_layout(); save(fig,"fig_controls.png")
if __name__=="__main__": main()
