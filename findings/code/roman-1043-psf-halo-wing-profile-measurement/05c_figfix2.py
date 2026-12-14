import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Figure fix 2 (RULES amendment): mask non-positive stacks in mu plots (no mu~102
# clipping artefacts), sane axis ranges for detector and controls figures.
import json
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
OUT="work/muse_1043halo"; ID="roman-1043-psf-halo-wing-profile-measurement"
SKY=f"skydex/muse_1043halo/{ID}"
def save(fig,name):
    p=f"{SKY}/{name}"; fig.savefig(p,dpi=130); plt.close(fig)
    im=Image.open(p).convert("RGB").quantize(colors=192,method=Image.MEDIANCUT)
    im.save(p,optimize=True); print(name,os.path.getsize(p))
def muv(v):
    v=np.asarray(v,float); out=np.full(v.shape,np.nan)
    m=v>0; out[m]=31.4-2.5*np.log10(v[m]/0.0121); return out
def main():
    det=pd.read_csv(f"{OUT}/stack_det_filt.csv")
    bins=[6,9,12,15]; labs={6:"4.4-6.6",9:"13.2-17.6",12:"33-44",15:"82.5-110"}
    fig,axes=plt.subplots(1,2,figsize=(11,4.4))
    for i,b in enumerate(bins):
        g=det[det.bin==b]; mus=muv(g.mean_njy_pix_med.values); mus=mus[np.isfinite(mus)]
        axes[0].scatter([i]*len(mus),mus,s=9,alpha=.65)
        if len(mus): axes[0].plot([i-0.4,i+0.4],[np.median(mus),np.median(mus)],color="k",lw=2)
    axes[0].set_xticks(range(len(bins))); axes[0].set_xticklabels([labs[b] for b in bins])
    axes[0].set_ylim(32,20); axes[0].set_xlabel("annulus (arcsec)"); axes[0].set_ylabel("mu per (filter,detector) stack")
    axes[0].grid(alpha=.3); axes[0].set_title("Detector scatter, pooled epochs (bar=median)")
    sub=det[det.filt=="F158"]
    for b in bins:
        g=sub[sub.bin==b].sort_values("det"); mus=muv(g.mean_njy_pix_med.values)
        axes[1].plot(g.det,mus,"o-",ms=3,lw=0.9,label=f"{labs[b]} as")
    axes[1].set_ylim(32,20); axes[1].set_xlabel("detector WFI"); axes[1].set_ylabel("mu_AB"); axes[1].grid(alpha=.3); axes[1].legend(fontsize=7); axes[1].set_title("1043 F158 per-detector wing mu")
    fig.tight_layout(); save(fig,"fig_profile_detector.png")
    # controls
    off=pd.read_csv(f"{OUT}/stack_offset_filt.csv"); exc=pd.read_csv(f"{OUT}/stack_excess_filt.csv")
    ff=pd.read_csv(f"{OUT}/profile_filt.csv"); faint=pd.read_csv(f"{OUT}/stack_faint_scaled_filt.csv")
    summ=json.load(open(f"{OUT}/summary.json")); qi=summ["quadrant_rms_inner"]
    fig,axes=plt.subplots(2,2,figsize=(11,6))
    for filt,g0 in off.groupby("filt"):
        g=g0.sort_values("r_cen_as"); axes[0,0].plot(g.r_cen_as,g.mean_njy_pix_med,"o-",ms=3,lw=1,label=filt)
    axes[0,0].set_xscale("log"); axes[0,0].axhline(0,color="k",lw=1); axes[0,0].grid(alpha=.3,which="both"); axes[0,0].legend(fontsize=6,ncol=2)
    axes[0,0].set_xlabel("radius (arcsec)"); axes[0,0].set_ylabel("offset stack (nJy/pix)"); axes[0,0].set_title("Offset-centre control, per filter (expect ~0)")
    for filt,g0 in exc.groupby("filt"):
        g=g0.sort_values("r_cen_as"); g=g[g.bin>=3]
        axes[0,1].plot(g.r_cen_as,g.excess_over_offset,"o-",ms=3,lw=1,label=filt)
    axes[0,1].set_xscale("log"); axes[0,1].axhline(0,color="k",lw=1); axes[0,1].set_ylim(-3,4); axes[0,1].grid(alpha=.3,which="both"); axes[0,1].legend(fontsize=6,ncol=2)
    axes[0,1].set_xlabel("radius (arcsec, bins >=3 only)"); axes[0,1].set_ylabel("bright - offset (nJy/pix)"); axes[0,1].set_title("Excess over offset, per filter pooled epochs")
    axes[1,0].bar(["aligned\nquadrants","rotated\nquadrants"],[qi["quad"],qi["quadrot"]])
    axes[1,0].set_ylabel("median quadrant RMS deviation"); axes[1,0].set_title("Sector anisotropy bins 4-6: aligned vs rotated")
    for filt in ("F062","F158","F213"):
        g=ff[ff.filt==filt].sort_values("r_cen_as"); axes[1,1].plot(g.r_cen_as,g.mu,"o-",ms=3,lw=1,label=f"bright {filt}")
        gf=faint[faint.filt==filt].sort_values("r_cen_as")
        if len(gf): axes[1,1].plot(gf.r_cen_as,muv(gf.mean_njy_pix_med.values),"x--",ms=4,lw=.8,label=f"faint scaled {filt}")
    axes[1,1].set_xscale("log"); axes[1,1].set_ylim(32,20); axes[1,1].grid(alpha=.3,which="both"); axes[1,1].legend(fontsize=6)
    axes[1,1].set_xlabel("radius (arcsec)"); axes[1,1].set_ylabel("mu_AB"); axes[1,1].set_title("Bright vs flux-scaled faint, three filters")
    fig.tight_layout(); save(fig,"fig_controls.png")
if __name__=="__main__": main()
