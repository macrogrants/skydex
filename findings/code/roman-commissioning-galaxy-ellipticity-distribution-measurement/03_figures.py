import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT="work/muse_galellip"
pool=pd.read_csv(f"{OUT}/bins_pooled.csv")
mag=pool[pool.dim=="mag"].copy()
x=np.arange(len(mag)); labels=mag["bin"].tolist()
fig,axes=plt.subplots(1,2,figsize=(11,4.2))
ax=axes[0]
ax.errorbar(x,mag.e_rms_int.values,yerr=[mag.e_rms_int.values-mag.e_rms_int_lo.values,mag.e_rms_int_hi.values-mag.e_rms_int.values],marker="o",capsize=3,label="intrinsic rms (quadrature-lite)")
ax.plot(x,mag.rms_e.values,marker="s",label="observed gal rms")
ax.plot(x,np.sqrt(np.clip(mag.mean_e2_star.values,0,None)),marker="^",label="star locus rms (mag-matched)")
ax.set_xticks(x,labels); ax.set_xlabel("F158 AB mag bin"); ax.set_ylabel("ellipticity rms"); ax.set_title("Pooled deep fields, F158 galaxies"); ax.legend(fontsize=8); ax.grid(alpha=0.3)
ax=axes[1]
size=pool[pool.dim=="size"]
ax.errorbar(size.e_rms_int.values,size["bin"].values,marker="o",capsize=3)
ax.set_xlabel("intrinsic rms e (quadrature-lite)"); ax.set_ylabel("semimajor bin (arcsec)"); ax.set_title("By size bin (pooled, F158)"); ax.grid(alpha=0.3)
for i,v in enumerate(size.e_rms_int.values): ax.text(v,i+0.12,f"{v:.3f}",ha="center",fontsize=8)
fig.tight_layout(); fig.savefig(f"{OUT}/fig_mag_size.png",dpi=150); plt.close(fig)
pf=pd.read_csv(f"{OUT}/bins_perfield.csv")
fig,axes=plt.subplots(1,2,figsize=(11,4.2))
ax=axes[0]
for prog,g in pf[pf.dim=="mag"].groupby("prog"):
    ax.errorbar(g.e_rms_int.values,g["bin"].values,marker="o",capsize=3,label=str(prog))
ax.set_xlabel("intrinsic rms e"); ax.set_ylabel("F158 mag bin"); ax.set_title("Per field, F158"); ax.legend(fontsize=8); ax.grid(alpha=0.3)
ax=axes[1]
col=pf[pf.dim=="colour"]
OFF={"1049":-0.09,"1062":0.0,"1084":0.09}
for prog,g in col.groupby("prog"):
    g=g.sort_values("bin")
    xx=np.arange(len(g))+OFF[str(prog)]
    ax.errorbar(xx,g.e_rms_int.values,yerr=[g.e_rms_int.values-g.e_rms_int_lo.values,g.e_rms_int_hi.values-g.e_rms_int.values],marker="o",capsize=3,label=str(prog))
ax.set_xticks([0,1,2],["colour T1 (blue)","T2","T3 (red)"]); ax.set_xlabel("colour tercile (per-field baseline)"); ax.set_ylabel("intrinsic rms e"); ax.set_title("By colour tercile, per field"); ax.set_ylim(0.32,0.41); ax.set_xlim(-0.5,2.5); ax.grid(alpha=0.3); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig(f"{OUT}/fig_field_colour.png",dpi=150); plt.close(fig)
print("figs written")
