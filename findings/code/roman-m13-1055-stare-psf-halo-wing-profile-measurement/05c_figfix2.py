import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Figure fix 2 (after viewing all figs): mask non-positive stacks instead of
# plotting log10(max(v,1e-30)) spikes to mu~102, and symlog y for radial excess
# (core bins ~2400 nJy/pix otherwise hide the outer annuli). Same inputs.
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT="work/muse_m13halo"; ID="roman-m13-1055-stare-psf-halo-wing-profile-measurement"
SKY=f"skydex/muse_m13halo/{ID}"
def mu_of(v):
    v=np.asarray(v,float); out=np.full(v.shape,np.nan); m=v>0
    out[m]=31.4-2.5*np.log10(v[m]/0.0121); return out
def save(fig,name):
    p=f"{SKY}/{name}"; fig.savefig(p,dpi=110); plt.close(fig); print(name,os.path.getsize(p))
def main():
    pooled=pd.read_csv(f"{OUT}/profile_pooled.csv"); faint=pd.read_csv(f"{OUT}/stack_faint_scaled.csv")
    rex=pd.read_csv(f"{OUT}/stack_f146_radial_excess.csv"); det=pd.read_csv(f"{OUT}/stack_det.csv")
    P=pd.read_csv(f"{OUT}/profiles_long.csv")
    fig,axes=plt.subplots(1,2,figsize=(10,4.2))
    for (filt,visit),g in pooled.groupby(["filt","visit"]):
        g=g.sort_values("r_cen_as"); lab=f"{filt} {visit}"
        axes[0].plot(g.r_cen_as,g.mu,"o-",ms=3,lw=1,label=lab)
        fr=np.where(g.frac_per_arcsec2.values>0,g.frac_per_arcsec2.values,np.nan)
        axes[1].plot(g.r_cen_as,fr,"o-",ms=3,lw=1,label=lab)
        gf=faint[(faint.filt==filt)&(faint.visit==visit)].sort_values("r_cen_as")
        if len(gf): axes[0].plot(gf.r_cen_as,mu_of(gf.mean_njy_pix_med.values),"x--",ms=4,lw=0.8,color="0.45")
    for ax in axes: ax.set_xscale("log"); ax.grid(alpha=.3,which="both"); ax.legend(fontsize=6,ncol=3)
    axes[0].set_xlabel("radius (arcsec)"); axes[0].set_ylabel("mu_AB (mag/arcsec2)"); axes[0].invert_yaxis(); axes[0].set_title("Bright-star wing SB (x: scaled faint; gaps = non-positive)")
    axes[0].set_ylim(38,16)
    axes[1].set_xlabel("radius (arcsec)"); axes[1].set_ylabel("SB / star flux (1/arcsec2)"); axes[1].set_yscale("log"); axes[1].set_title("Fractional wing profile")
    fig.tight_layout(); save(fig,"fig_profile_filter.png")
    fig,axes=plt.subplots(1,2,figsize=(10,4.2))
    for s,g in rex.groupby("radial_stratum"):
        g=g.sort_values("r_cen_as")
        axes[0].plot(g.r_cen_as,g.mu_bright,"o-",ms=3,lw=1,label=f"{s} (n={int(g.n_bright.iloc[0])})")
        axes[1].plot(g.r_cen_as,g.excess_over_offset,"o-",ms=3,lw=1,label=str(s))
    axes[1].axhline(0,color="k",lw=1); axes[1].set_yscale("symlog",linthresh=1.0)
    for ax in axes: ax.set_xscale("log"); ax.grid(alpha=.3,which="both"); ax.legend(fontsize=7)
    axes[0].set_xlabel("radius from star (arcsec)"); axes[0].set_ylabel("mu_AB"); axes[0].invert_yaxis(); axes[0].set_title("F146 wing by cluster-radial stratum")
    axes[0].set_ylim(38,16)
    axes[1].set_xlabel("radius from star (arcsec)"); axes[1].set_ylabel("bright - offset (nJy/pix, symlog)"); axes[1].set_title("Excess over offset, same strata")
    fig.tight_layout(); save(fig,"fig_radial.png")
    bins=[6,9,12,15]; labs={6:"4.4-6.6",9:"13.2-17.6",12:"33-44",15:"82.5-110"}
    fig,axes=plt.subplots(1,2,figsize=(10,4.2))
    sub=det[(det.filt=="F146")&(det.visit=="visit01")]
    for b in bins:
        g=sub[sub.bin==b].sort_values("det")
        if len(g): axes[0].plot(g.det,mu_of(g.mean_njy_pix_med.values),"o-",ms=3,label=f"{labs[b]} as")
    axes[0].invert_yaxis(); axes[0].set_xlabel("detector WFI"); axes[0].set_ylabel("mu_AB"); axes[0].grid(alpha=.3); axes[0].legend(fontsize=7); axes[0].set_title("F146 visit01 per-detector wing mu (primary)")
    axes[0].set_ylim(38,16)
    B=P[(P.kind=="brightB")&(P.filt=="F146")&(P.visit=="visit02")]
    for b in bins:
        g=B[B.bin==b].groupby("det").mean_njy_pix.median().sort_index()
        if len(g): axes[1].plot(g.index.values,mu_of(g.values),"o-",ms=3,label=f"{labs[b]} as")
    axes[1].invert_yaxis(); axes[1].set_xlabel("detector WFI"); axes[1].set_ylabel("mu_AB"); axes[1].grid(alpha=.3); axes[1].legend(fontsize=7); axes[1].set_title("F146 visit02 per-detector wing mu (Tier B; primary=0)")
    axes[1].set_ylim(38,16)
    fig.tight_layout(); save(fig,"fig_profile_detector.png")
if __name__=="__main__": main()
