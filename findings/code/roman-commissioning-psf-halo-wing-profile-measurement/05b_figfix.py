import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Regenerates fig_profile_filter.png (bright mean/median + offset + scaled faint)
# and fig_controls.png quadrant bars from summary2 (inner annuli). See RULES amendment.
import json
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT="work/muse_psfhalo"; SKY="skydex/muse_psfhalo/roman-commissioning-psf-halo-wing-profile-measurement"
def mu(v):
    v=np.asarray(v,float)/0.0121
    return np.where(v>0,31.4-2.5*np.log10(np.where(v>0,v,np.nan)),np.nan)
def main():
    pooled=pd.read_csv(f"{OUT}/stack_pooled.csv"); faint=pd.read_csv(f"{OUT}/stack_faint_scaled.csv"); off=pd.read_csv(f"{OUT}/stack_offset.csv")
    fig,axes=plt.subplots(1,2,figsize=(10,4.2))
    for (prog,filt),g in pooled.groupby(["prog","filt"]):
        g=g.sort_values("r_cen_as"); lab=f"{prog} {filt}"
        axes[0].plot(g.r_cen_as,mu(g.mean_njy_pix_med.values),"o-",ms=3,lw=1,label=lab)
        axes[0].plot(g.r_cen_as,mu(g.median_njy_pix_med.values),":",ms=2,lw=.9,color="0.35")
        go=off[(off.prog==prog)&(off.filt==filt)].sort_values("r_cen_as")
        if len(go): axes[0].plot(go.r_cen_as,mu(go.mean_njy_pix_med.values),"o",ms=3,mfc="none",color="0.55")
        gf=faint[(faint.prog==prog)&(faint.filt==filt)].sort_values("r_cen_as")
        if len(gf): axes[0].plot(gf.r_cen_as,mu(gf.mean_njy_pix_med.values),"x--",ms=4,lw=.8,color="0.45")
    for ax in axes: ax.set_xscale("log"); ax.grid(alpha=.3,which="both"); ax.legend(fontsize=7,ncol=2)
    axes[0].set_xlabel("radius (arcsec)"); axes[0].set_ylabel("mu_AB (mag/arcsec2)"); axes[0].invert_yaxis()
    axes[0].set_title("Wing mu: mean solid, median dotted, offset open, scaled faint x")
    fr=pd.read_csv(f"{OUT}/profile_pooled.csv")
    for (prog,filt),g in fr.groupby(["prog","filt"]):
        g=g.sort_values("r_cen_as"); axes[1].plot(g.r_cen_as,g.frac_per_arcsec2,"o-",ms=3,lw=1,label=f"{prog} {filt}")
    axes[1].set_xlabel("radius (arcsec)"); axes[1].set_ylabel("SB / star flux (1/arcsec2)"); axes[1].set_yscale("log"); axes[1].set_title("Fractional profile (bright mean)")
    fig.tight_layout(); p=f"{SKY}/fig_profile_filter.png"; fig.savefig(p,dpi=105); plt.close(fig); print(p,os.path.getsize(p))
    s2=json.load(open(f"{OUT}/summary2.json"))
    fig,axes=plt.subplots(1,2,figsize=(10,4.2))
    for (prog,filt),g in off.groupby(["prog","filt"]):
        g=g.sort_values("r_cen_as"); axes[0].plot(g.r_cen_as,g.mean_njy_pix_med,"o-",ms=3,label=f"{prog} {filt}")
    axes[0].set_xscale("log"); axes[0].axhline(0,color="k",lw=1); axes[0].grid(alpha=.3,which="both"); axes[0].legend(fontsize=7,ncol=2)
    axes[0].set_xlabel("radius (arcsec)"); axes[0].set_ylabel("offset stack mean (nJy/pix)"); axes[0].set_title("Offset-centre control stack")
    axes[1].bar(["aligned\nquadrants","rotated\nquadrants"],[s2.get("quadrant_rms_inner_aligned") or np.nan,s2.get("quadrant_rms_inner_rotated") or np.nan])
    axes[1].set_ylabel("median quadrant RMS deviation"); axes[1].set_title("Quadrant anisotropy, annuli 2.2-6.6 arcsec")
    fig.tight_layout(); p=f"{SKY}/fig_controls.png"; fig.savefig(p,dpi=105); plt.close(fig); print(p,os.path.getsize(p))
if __name__=="__main__": main()
