import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Figures (frozen list). Saves to skydex/muse_kephalo/<id>/ ; prints sizes (<=150KB target).
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
W="work/muse_kephalo"; ID="roman-commissioning-kepler-tile-1087-psf-halo-wing-profile-measurement"
SD=f"skydex/muse_kephalo/{ID}"; os.makedirs(SD,exist_ok=True)
def mu_of(v):
    v=np.asarray(v,float)/0.0121
    return np.where(v>0,31.4-2.5*np.log10(np.where(v>0,v,np.nan)),np.nan)
def save(fig,name):
    p=f"{SD}/{name}"; fig.savefig(p,dpi=110); plt.close(fig)
    print(name, os.path.getsize(p))
def main():
    pooled=pd.read_csv(f"{W}/stack_pooled.csv"); pmed=pd.read_csv(f"{W}/stack_pooled_median.csv")
    off=pd.read_csv(f"{W}/stack_offset.csv"); faint=pd.read_csv(f"{W}/stack_faint_scaled.csv")
    ex=pd.read_csv(f"{W}/stack_excess_over_offset.csv"); frac=pd.read_csv(f"{W}/profile_pooled.csv")
    det=pd.read_csv(f"{W}/stack_det.csv"); ep=pd.read_csv(f"{W}/stack_epoch_pooled.csv")
    esplit=pd.read_csv(f"{W}/epoch_split.csv")
    import json; summ=json.load(open(f"{W}/summary.json"))
    r=pooled.r_cen_as.values
    # fig 1 pooled
    fig,ax=plt.subplots(1,2,figsize=(11,4.2))
    ax[0].plot(r,mu_of(pooled.mean_njy_pix_med.values),"o-",color="#257de0",label="bright mean stack")
    ax[0].plot(r,mu_of(pmed.mean_njy_pix_med.values),"s--",color="#257de0",alpha=.6,label="bright median stack")
    ax[0].plot(r,mu_of(off.mean_njy_pix_med.values),"x-",color="#888888",label="offset control")
    ax[0].plot(r,mu_of(ex.excess_over_offset.values),"^-",color="#d1495b",label="bright - offset excess")
    ff=faint[faint.bin<=7]
    ax[0].plot(ff.r_cen_as.values,mu_of(ff.mean_njy_pix_med.values),"+",color="#2a9d8f",ms=9,label="faint scaled (bins<=7)")
    ax[0].set_xscale("log"); ax[0].set_xlabel("radius (arcsec)"); ax[0].set_ylabel("mu (AB mag/arcsec2)")
    ax[0].legend(fontsize=7,loc="best"); ax[0].grid(alpha=.3,which="both"); ax[0].set_title("Kepler tile 1087 F146 wing mu(r) (median kept star)")
    ax[0].set_ylim(34,20)
    m=np.isfinite(frac.frac_per_arcsec2.values)&(frac.frac_per_arcsec2.values>0)
    ax[1].plot(frac.r_cen_as.values[m],frac.frac_per_arcsec2.values[m],"o-",color="#257de0",label="bright f(r)")
    me=np.isfinite(frac.frac_excess_per_arcsec2.values)&(frac.frac_excess_per_arcsec2.values>0)
    ax[1].plot(frac.r_cen_as.values[me],frac.frac_excess_per_arcsec2.values[me],"^-",color="#d1495b",label="excess f(r)")
    ax[1].set_xscale("log"); ax[1].set_yscale("log"); ax[1].set_xlabel("radius (arcsec)"); ax[1].set_ylabel("SB/F_star (1/arcsec2)")
    ax[1].legend(fontsize=7); ax[1].grid(alpha=.3,which="both"); ax[1].set_title("Fractional profile f(r)")
    fig.tight_layout(); save(fig,"fig_profile_pooled.png")
    # fig 2 detector
    fig,ax=plt.subplots(1,2,figsize=(11,4.2),gridspec_kw={"width_ratios":[1.4,1]})
    for detn,sub in det.groupby("det"):
        sub=sub.sort_values("r_cen_as"); ax[0].plot(sub.r_cen_as.values,mu_of(sub.mean_njy_pix_med.values),color="#257de0",alpha=.35,lw=.8)
    ax[0].plot(r,mu_of(pooled.mean_njy_pix_med.values),color="black",lw=2,label="pooled median-of-stars")
    ax[0].set_xscale("log"); ax[0].set_xlabel("radius (arcsec)"); ax[0].set_ylabel("mu (AB mag/arcsec2)")
    ax[0].set_ylim(34,20); ax[0].grid(alpha=.3,which="both"); ax[0].legend(fontsize=7)
    ax[0].set_title("Per-detector F146 wing mu(r) (18 detectors)")
    binsel=[6,9,12,15]; labs=["4.4-6.6","13.2-17.6","33-44","82.5-110"]
    for j,b in enumerate(binsel):
        sub=det[det.bin==b]; mus=mu_of(sub.mean_njy_pix_med.values); mus=mus[np.isfinite(mus)]
        if len(mus): ax[1].plot([j,j],[np.min(mus),np.max(mus)],color="#257de0",lw=3,alpha=.6); ax[1].plot(j,np.median(mus),"o",color="black")
    ax[1].set_xticks(range(4)); ax[1].set_xticklabels(labs,rotation=20); ax[1].set_ylabel("detector mu range (dot=median)")
    ax[1].invert_yaxis(); ax[1].grid(alpha=.3); ax[1].set_title("Detector range at headline annuli")
    fig.tight_layout(); save(fig,"fig_profile_detector.png")
    # fig 3 stamps
    fig,axes=plt.subplots(1,2,figsize=(9,4.0))
    for axd,epoch in zip(axes,("A","B")):
        p=f"{W}/example_stamp_1087_F146_{epoch}.npz"
        if not os.path.exists(p):
            axd.set_title(f"epoch {epoch}: no kept stamp"); axd.axis("off"); continue
        z=np.load(p); st=z["stamp"].astype(float)
        # block-mean 10x10 -> ~100x100 for display size (<=150KB; psfhalo 05c lesson)
        h,w=st.shape; bh,bw=h//10,w//10
        small=st[:bh*10,:bw*10].reshape(bh,10,bw,10).mean(axis=(1,3))
        lo,hi=np.nanpercentile(small,[1,99.5])
        axd.imshow(np.log10(np.clip(small,0.1,None)),origin="lower",cmap="viridis",vmin=np.log10(0.1),vmax=np.log10(max(hi,1)))
        for rr_as in (4.4,17.6,44.0):
            th=np.linspace(0,2*np.pi,200); rp=rr_as/0.11/10
            axd.plot(bw/2+rp*np.cos(th),bh/2+rp*np.sin(th),color="white",lw=.7,alpha=.8)
        axd.set_title(f"epoch {epoch} wfi{int(z['det']):02d} AB{float(z['mag']):.2f}")
        axd.set_xlabel("pix/10 (1001 pix crop)"); axd.set_ylabel("pix/10")
    fig.suptitle("Example bright-star stamps F146 (log, annuli 4.4/17.6/44 arcsec)")
    fig.tight_layout(); save(fig,"fig_stamps.png")
    # fig 4 controls
    fig,ax=plt.subplots(1,2,figsize=(11,4.2))
    m3=pooled.bin.values>=3
    ax[0].plot(r[m3],off.mean_njy_pix_med.values[m3],"x-",color="#888888",label="offset stack")
    ax[0].plot(r[m3],ex.excess_over_offset.values[m3],"^-",color="#d1495b",label="bright-offset excess")
    ax[0].plot(r[m3],pooled.mean_njy_pix_med.values[m3],"o-",color="#257de0",label="bright stack")
    for epoch,col in (("A","#257de0"),("B","#e07a2f")):
        sub=ep[(ep.epoch==epoch)&(ep.bin>=3)].sort_values("r_cen_as"); ax[0].plot(sub.r_cen_as.values,sub.mean_njy_pix_med.values,"--",color=col,label=f"epoch {epoch} bright")
    ax[0].axhline(0,color="black",lw=.8); ax[0].set_xscale("log"); ax[0].set_xlabel("radius (arcsec, bins>=3 only)")
    ax[0].set_xlim(1.7,120); ax[0].set_ylim(-4,9)
    ax[0].set_ylabel("nJy/pix (median of stars)"); ax[0].grid(alpha=.3,which="both"); ax[0].legend(fontsize=7)
    ax[0].set_title("Controls: offset, excess, epoch A/B")
    qa=summ.get("quadrant_inner_aligned"); qr=summ.get("quadrant_inner_rotated")
    if qa is not None and qr is not None:
        ax[1].bar(["aligned","rotated"],[qa,qr],color=["#257de0","#888888"])
    ax[1].set_ylabel("median quadrant RMS dev (bins 4-6)"); ax[1].set_title("Quadrant anisotropy: aligned vs rotated"); ax[1].grid(alpha=.3,axis="y")
    fig.tight_layout(); save(fig,"fig_controls.png")
if __name__=="__main__": main()
