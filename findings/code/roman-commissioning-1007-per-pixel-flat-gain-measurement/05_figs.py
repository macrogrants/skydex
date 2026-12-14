"""muse_1007flatpix 05_figs: figures from frozen summaries/products.
144 group thumbs (12x12), amplitude/reproducibility scatter, focal crop."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
W="work/muse_1007flatpix"; PROD=f"{W}/detprod"

def shrink(path, max_bytes=140000):
    """Display mechanics only: downscale/quantize PNG until <= max_bytes."""
    from PIL import Image
    import math
    for _ in range(6):
        if os.path.getsize(path) <= max_bytes:
            return
        im = Image.open(path)
        f = math.sqrt(max_bytes / os.path.getsize(path)) * 0.92
        nw = max(50, int(im.width * f)); nh = max(50, int(im.height * f))
        im2 = im.resize((nw, nh))
        if os.path.getsize(path) > max_bytes:
            try:
                im2 = im2.convert("RGB").quantize(colors=256)
            except Exception:
                im2 = im2.convert("RGB")
        im2.save(path, optimize=True)

def main():
    M=pd.read_csv(f"{W}/maps_summary.csv").sort_values("grp").reset_index(drop=True)
    rep=set(M.loc[M["verdict"]=="REPRODUCIBLE-PER-PIXEL-FLAT","grp"]) if "verdict" in M else set()
    meas=M[M["measurable"]==True] if "measurable" in M else M
    if len(meas)==0:
        meas=M  # plotting mechanics only: no group meets frozen validity; show all groups, none starred
    thumbs=[]; allv=[]
    for grp in M["grp"]:
        z=np.load(f"{PROD}/{grp}.npz"); t=np.asarray(z["thumb_Hall"],dtype=float)
        thumbs.append(t); allv.append(t.ravel())
    allv=np.concatenate(allv)
    vmax=float(np.nanpercentile(np.abs(allv[np.isfinite(allv)]),98))*1e3
    if not np.isfinite(vmax) or vmax<=0: vmax=1.0
    # Display subset (mechanics only): 8 filters x 4 detectors = 32 panels;
    # the full 144-group values are in maps_summary.csv/tables.txt.
    show_dets = ["wfi01", "wfi07", "wfi13", "wfi18"]
    show = [f"{f}_{d}" for f in ["F062","F087","F106","F129","F146","F158","F184","F213"] for d in show_dets]
    fig,axes=plt.subplots(8,4,figsize=(11,11))
    im=None
    vmap = {g: t for g, t in zip(M["grp"], thumbs)}
    for ax,grp in zip(axes.ravel(), show):
        im=ax.imshow(vmap[grp]*1e3,cmap="RdBu_r",vmin=-vmax,vmax=vmax,origin="lower")
        ax.set_title(grp.replace("_"," "),fontsize=8)
        ax.set_xticks([]); ax.set_yticks([])
        if grp in rep:
            for sp in ax.spines.values(): sp.set_edgecolor("red"); sp.set_linewidth(2)
    fig.suptitle("Program 1007 per-pixel high-pass maps x1e3 (subset; red frame = passes gates, none)")
    if im is not None:
        cax=fig.add_axes([0.935,0.18,0.015,0.64]); fig.colorbar(im,cax=cax,label="fractional x1e3")
    fig.tight_layout(rect=[0,0,0.925,0.96])
    fig.savefig(f"{W}/fig_maps.png",dpi=100); plt.close(fig)

    fig,axes=plt.subplots(1,3,figsize=(12,4))
    ax=axes[0]
    ax.scatter(meas["noise_rms_1e3"],meas["A_pix_1e3"],s=28)
    lim=[0,max(float(meas["noise_rms_1e3"].max()),float(meas["A_pix_1e3"].max()))*1.15]
    ax.plot(lim,lim,color="grey",ls="--",label="A = noise floor")
    ax.plot(lim,[2*x for x in lim],color="red",ls=":",label="frozen gate 2x floor")
    rr=meas[meas["grp"].isin(rep)]
    if len(rr): ax.scatter(rr["noise_rms_1e3"],rr["A_pix_1e3"],marker="*",s=220,color="red",label="passes all gates")
    ax.set_xlabel("pointing-difference noise RMS x1e3"); ax.set_ylabel("A_pix x1e3")
    ax.set_title("A per-pixel amplitude vs noise floor"); ax.legend(fontsize=8)
    ax=axes[1]
    ax.scatter(meas["r_shuffle_p95"],meas["r_point"],s=28)
    ax.plot([-0.2,1],[-0.2,1],color="grey",ls="--"); ax.axhline(0.5,color="red",ls=":",label="frozen r>=0.5")
    if len(rr): ax.scatter(rr["r_shuffle_p95"],rr["r_point"],marker="*",s=220,color="red")
    ax.set_xlabel("spatial-shuffle r_point p95"); ax.set_ylabel("real r_point (H)")
    ax.set_title("B pointing split-half vs shuffle"); ax.legend(fontsize=8)
    ax=axes[2]
    ax.scatter(meas["r_rand"],meas["r_point"],s=28)
    ax.plot([-0.2,1],[-0.2,1],color="grey",ls="--"); ax.axhline(0.5,color="red",ls=":",label="frozen r>=0.5"); ax.axvline(0.5,color="red",ls=":")
    if len(rr): ax.scatter(rr["r_rand"],rr["r_point"],marker="*",s=220,color="red")
    ax.set_xlabel("r_rand (stratified random halves)"); ax.set_ylabel("r_point")
    ax.set_title("C random split vs pointing split"); ax.legend(fontsize=8)
    fig.suptitle("Program 1007 (single night) per-pixel flat amplitude and reproducibility vs frozen controls")
    fig.tight_layout(rect=[0,0,1,0.92])
    fig.savefig(f"{W}/fig_rms_split.png",dpi=110); plt.close(fig)

    focal=sorted(rep)[0] if rep else "F146_wfi07"
    if focal not in set(M["grp"]): focal=sorted(M["grp"])[0]
    z=np.load(f"{PROD}/{focal}.npz")
    Hall=np.asarray(z["crop_Hall"],dtype=float); HE=np.asarray(z["crop_HE"],dtype=float); HL=np.asarray(z["crop_HL"],dtype=float)
    v=float(np.nanpercentile(np.abs(Hall[np.isfinite(Hall)]),98))*1e3 if np.isfinite(Hall).any() else 1.0
    if not np.isfinite(v) or v<=0: v=1.0
    fig,axes=plt.subplots(1,4,figsize=(12,3.4))
    for ax,arr,ttl in zip(axes,[Hall,HE,HL,HE-HL],[f"{focal} combined H","early H","late H","early - late"]):
        im=ax.imshow(arr*1e3,cmap="RdBu_r",vmin=-v,vmax=v,origin="lower")
        ax.set_title(ttl,fontsize=9); ax.set_xticks([]); ax.set_yticks([])
    fig.suptitle(f"Program 1007 per-pixel high-pass crop 1024x1024 px ({focal}), x1e3, common scale; single night: early vs late pointings")
    cax=fig.add_axes([0.92,0.2,0.015,0.6]); fig.colorbar(im,cax=cax,label="fractional x1e3")
    fig.tight_layout(rect=[0,0,0.92,0.9])
    fig.savefig(f"{W}/fig_example.png",dpi=110); plt.close(fig)
    for fn in ("fig_maps.png","fig_rms_split.png","fig_example.png"):
        shrink(f"{W}/{fn}")
        print(fn,os.path.getsize(f"{W}/{fn}"))
if __name__=="__main__":
    main()
