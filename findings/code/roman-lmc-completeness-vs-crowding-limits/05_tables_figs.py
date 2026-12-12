import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import json, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT="work/muse_crowding"
cat=pd.read_csv(OUT+"/catalogue_recovery.csv"); catc=pd.read_csv(OUT+"/catalogue_controls.csv")
pix=pd.read_csv(OUT+"/pixel_recovery_by_mag_qcut.csv")
allm=pd.read_csv(OUT+"/pixel_measurements_all.csv")
allm["rec5"]=(allm.snr.values>=5)&(allm.offset_pix.values<=1.42); allm["rec10"]=(allm.snr.values>=10)&(allm.offset_pix.values<=1.42)
def fmt_table(df,cols):
    return df[cols].to_string(index=False)
with open(OUT+"/tables.txt","w") as f:
    f.write("### catalogue_recovery.csv (SNR>=10+sharpness primary; frac_samp adds mag_obs<=22.5)\n"); f.write(fmt_table(cat,["q","mag_true","n","ndonor","donor_width","frac10","frac10_err","frac5","frac_samp","frac10_nnlt","frac10_nnge"])+"\n\n")
    f.write("### catalogue_controls.csv\n"); f.write(fmt_table(catc,["kind","q","mag_true","n","frac10","frac5","frac_abs10"])+"\n\n")
    f.write("### pixel_recovery_by_mag_qcut.csv\n"); f.write(fmt_table(pix,["mag_true","q","n","frac5","frac5_err","frac10","med_ratio","med_snr"])+"\n\n")
    for kind in ["blank","inv"]:
        g=allm[allm.kind==kind]
        f.write(f"### pixel control {kind}: n={len(g)} signed rec5={g.rec5.mean():.4f} rec10={g.rec10.mean():.4f} absSNR>=5&flux<0={((g.snr.abs()>=5)&(g.flux_counts<0)).mean():.4f}\n")
        f.write(g.groupby("q_cut").agg(n=("rec5","size"),frac5=("rec5","mean")).to_string()+"\n\n")
    f.write("### pixel by mag pooled\n"); f.write(allm[allm.kind=="real"].groupby("mag_true").agg(n=("rec5","size"),frac5=("rec5","mean"),frac10=("rec10","mean"),med_ratio=("ratio","median")).to_string()+"\n\n")
    f.write("### pixel by nn<1.1 at mag 22.5 and 23.5\n")
    for mg in [22.5,23.5]:
        sub=allm[(allm.kind=="real")&(allm.mag_true==mg)]
        f.write(f"mag {mg}\n"); f.write(sub.groupby(sub.nn_arcsec<1.1).agg(n=("rec5","size"),frac5=("rec5","mean"),frac10=("rec10","mean"),med_ratio=("ratio","median")).to_string()+"\n")
print("tables written")
# figures
z=np.load(OUT+"/density_map_grid.npz"); H=z["H"]; xe=z["x_edges"]; ye=z["y_edges"]
fig,axes=plt.subplots(1,3,figsize=(13,4.2))
ax=axes[0]; im=ax.imshow(np.log10(H+1),origin="lower",extent=[xe[0],xe[-1],ye[0],ye[-1]],aspect="auto",cmap="viridis"); ax.set_xlabel("xi (arcsec)"); ax.set_ylabel("eta (arcsec)"); ax.set_title("d0 cut-source counts per 10x10 arcsec\n(1,452,904 sources)"); fig.colorbar(im,ax=ax,label="log10(count+1)")
ax=axes[1]
for q in range(5):
    g=pix[pix.q==q]; ax.errorbar(g.mag_true,g.frac5,yerr=g.frac5_err,marker="o",label="Q%d"%q)
ax.set_xlabel("true F146 mag"); ax.set_ylabel("pixel recovery SNR>=5"); ax.set_title("Pixel injections (L2 subset)"); ax.legend(ncol=2,fontsize=8); ax.set_ylim(-0.03,1.03); ax.grid(alpha=0.3)
ax=axes[2]
for q in range(5):
    g=cat[(cat.q==q)&(cat.mag_true<=23.75)]; ax.errorbar(g.mag_true,g.frac10,yerr=g.frac10_err,marker="o",label="Q%d"%q)
ax.set_xlabel("true F146 mag"); ax.set_ylabel("catalogue recovery SNR>=10+sharp"); ax.set_title("Catalogue-level (mag<=23.75 reliable)"); ax.legend(ncol=2,fontsize=8); ax.set_ylim(0.85,1.0); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig(OUT+"/fig_summary.png",dpi=110); plt.close(fig)
# second fig: flux ratio vs mag/q and nn split
fig,axes=plt.subplots(1,2,figsize=(11,4))
ax=axes[0]
for q in range(5):
    g=pix[pix.q==q]; ax.plot(g.mag_true,g.med_ratio,marker="o",label="Q%d"%q)
ax.axhline(1,color="k",lw=0.8); ax.set_xlabel("true mag"); ax.set_ylabel("median fitted/true flux"); ax.set_title("Pixel flux bias vs crowding quintile"); ax.legend(fontsize=8); ax.grid(alpha=0.3)
ax=axes[1]
for mg in [21.5,22.5,23.5,24.5]:
    sub=allm[(allm.kind=="real")&(allm.mag_true==mg)]
    for lab,mask in [("nn<1.1",sub.nn_arcsec.values<1.1),("nn>=1.1",sub.nn_arcsec.values>=1.1)]:
        pass
    a=sub[sub.nn_arcsec.values<1.1]; b=sub[sub.nn_arcsec.values>=1.1]
    ax.plot([mg-0.08,mg+0.08],[a.rec5.mean(),b.rec5.mean()],marker="o",label="mag %.1f"%mg)
ax.set_xlabel("true mag (nn<1.1 left, nn>=1.1 right per pair)"); ax.set_ylabel("pixel recovery SNR>=5"); ax.set_title("Nearest-neighbour split"); ax.legend(fontsize=8); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig(OUT+"/fig_flux_nn.png",dpi=110); plt.close(fig)
print("figs done")
