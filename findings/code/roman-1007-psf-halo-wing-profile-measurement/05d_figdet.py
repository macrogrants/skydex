import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT="work/muse_1007halo"; SKY="skydex/muse_1007halo/roman-1007-psf-halo-wing-profile-measurement"
def mu(v):
    v=np.asarray(v,float)/0.0121
    return np.where(v>0,31.4-2.5*np.log10(np.where(v>0,v,np.nan)),np.nan)
def main():
    det=pd.read_csv(f"{OUT}/stack_det.csv",dtype={"prog":str})
    bins=[6,9,12,15]; labs={6:"4.4-6.6",9:"13.2-17.6",12:"33-44",15:"82.5-110"}
    fig,axes=plt.subplots(1,2,figsize=(10,4.2))
    sub=det[(det.prog.astype(str)=="1007")&(det.filt=="F158")]
    for b in bins:
        g=sub[sub.bin==b].sort_values("det"); y=mu(g.mean_njy_pix_med.values)
        m=np.isfinite(y); axes[0].plot(g.det.values[m],y[m],"o-",ms=3,label=f"{labs[b]} as")
    axes[0].invert_yaxis(); axes[0].set_xlabel("detector WFI"); axes[0].set_ylabel("mu_AB"); axes[0].grid(alpha=.3); axes[0].legend(fontsize=7); axes[0].set_title("1007 F158 per-detector wing mu (positive stacks only)")
    axes[0].set_xlim(0.5,18.5); axes[0].set_xticks(range(1,19))
    # right: per prog-filt detector scatter at bin 6 (4.4-6.6 as), positive stacks only
    groups=sorted(det.groupby(["prog","filt"]).groups.keys())
    for i,(prog,filt) in enumerate(groups):
        g=det[(det.prog==prog)&(det.filt==filt)&(det.bin==6)]; y=mu(g.mean_njy_pix_med.values); y=y[np.isfinite(y)]
        if len(y): axes[1].scatter(np.full(len(y),i)+np.linspace(-.15,.15,len(y)),y,s=14,label=f"{prog} {filt} (n={len(y)})")
    axes[1].invert_yaxis(); axes[1].set_ylabel("mu_AB per (prog,filt,det) stack"); axes[1].set_xlabel("program-filter (bin 4.4-6.6 arcsec)"); axes[1].grid(alpha=.3); axes[1].set_title("Detector scatter at 4.4-6.6 arcsec")
    axes[1].set_xticks(range(len(groups))); axes[1].set_xticklabels([f"{p}\n{f}" for p,f in groups],fontsize=7)
    fig.tight_layout(); p=f"{SKY}/fig_profile_detector.png"; fig.savefig(p,dpi=110); plt.close(fig); print(p,os.path.getsize(p))
if __name__=="__main__": main()
