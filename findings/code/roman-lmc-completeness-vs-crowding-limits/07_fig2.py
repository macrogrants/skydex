import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT="work/muse_crowding"; d=pd.read_csv(OUT+"/pixel_measurements_all.csv")
d["rec5"]=(d.snr.values>=5)&(d.offset_pix.values<=1.42); d["rec_fc"]=d.rec5.values&(d.ratio.values>=0.5)&(d.ratio.values<=2.0)
real=d[d.kind=="real"]
fig,axes=plt.subplots(1,2,figsize=(11,4))
ax=axes[0]
for q in range(3):
    g=real[real.q_cut.values==q].groupby("mag_true").agg(n=("rec_fc","size"),f=("rec_fc","mean")).reset_index()
    g=g[g.n>=15]; ax.plot(g.mag_true,g.f,marker="o",label="Q%d"%q)
ax.set_xlabel("true mag"); ax.set_ylabel("flux-consistent recovery (secondary)"); ax.set_title("SNR>=5 + 0.5<=flux ratio<=2"); ax.set_ylim(-0.03,1.03); ax.legend(fontsize=8); ax.grid(alpha=0.3)
ax=axes[1]
for mg in [22.5,23.5,24.5,25.5]:
    g=real[real.mag_true.values==mg]; r=g.ratio.values
    ax.plot(mg,np.nanpercentile(r,50),marker="o")
    ax.errorbar(mg,np.nanpercentile(r,50),yerr=[[np.nanpercentile(r,50)-np.nanpercentile(r,16)],[np.nanpercentile(r,84)-np.nanpercentile(r,50)]],fmt="none")
ax.set_xlabel("true mag"); ax.set_ylabel("fitted/true flux (median, 16-84%)"); ax.set_title("Pixel flux scatter grows faintward"); ax.set_yscale("symlog",linthresh=0.5); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig(OUT+"/fig_flux_nn.png",dpi=110); plt.close(fig)
with open(OUT+"/tables.txt","a") as f:
    f.write("### secondary_diag.txt (flux-consistent diagnostic, Amendment A4)\n")
    f.write(open(OUT+"/secondary_diag.txt").read()+"\n")
    f.write("### pixel positions q_cut counts (area-weighted sampling shortfall)\n")
    f.write(str(real.groupby("q_cut").size().to_dict())+"\n")
print("fig2 done")
