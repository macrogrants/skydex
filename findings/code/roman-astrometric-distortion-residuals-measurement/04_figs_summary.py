import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT="the project root"; OUT=ROOT+"/work/muse_astromdistort"
per=pd.read_csv(OUT+"/per_detector.csv"); b4=pd.read_csv(OUT+"/bins4.csv"); sp=pd.read_csv(OUT+"/split_half.csv")
va=pd.read_csv(OUT+"/variogram.csv"); sh=pd.read_csv(OUT+"/shifted.csv"); pl=pd.read_csv(OUT+"/planted.csv"); co=pd.read_csv(OUT+"/cell_coefs.csv")
lines=[]
for field,sub in per.groupby("field"):
    lines.append(f"{field} detectors={len(sub)} Ndet_total={int(sub.Ndet.sum())} A_mas median={sub.A_mas.median():.2f} range={sub.A_mas.min():.2f}-{sub.A_mas.max():.2f} A_noise median={sub.A_noise_mas.median():.2f} range={sub.A_noise_mas.min():.2f}-{sub.A_noise_mas.max():.2f} deltaA(A-Anoise) median={(sub.A_mas-sub.A_noise_mas).median():.2f} max={(sub.A_mas-sub.A_noise_mas).max():.2f} dets_A_gt_noise={int((sub.A_mas>sub.A_noise_mas).sum())}")
    lines.append(f" {field} MAD per-detector median mas: madx_med={sub.madx.median():.2f} mady_med={sub.mady.median():.2f}; median_vector_mag median={sub.med_vector_mag.median():.2f}")
for field,sub in sp.groupby("field"):
    lines.append(f"{field} split-half r median={sub.r_split.median():.3f} range={sub.r_split.min():.3f}-{sub.r_split.max():.3f} mean_abs_diff_mas median={sub.mean_abs_diff_mas.median():.2f}")
for field,sub in va.groupby("field"):
    ok=sub[sub.structure_note.notna()]
    lines.append(f"{field} structure_scale_px values={sub.structure_scale_px.tolist()} notes={sub.structure_note.tolist()}")
    lines.append(f" {field} gamma512 median={sub.gamma_512.median():.1f} gamma4096 median={sub.gamma_4096.median():.1f} rho512 median={sub.rho_512.median():.3f} rho4096 median={sub.rho_4096.median():.3f}")
lines.append("shifted: "+"; ".join([f"{r.field} {r.shift} N={int(r.n_matched)} A={r.A_pooled_mas:.2f}" for r in sh.itertuples()]))
lines.append("planted: "+"; ".join([f"{r.field} slope={r.slope_withintercept:.3f} rms={r.rms_diff_mas:.2f} Arec={r.A_recovered_mas:.2f} Ainj={r.A_injected_mas:.2f}" for r in pl.itertuples()]))
for field,sub in co.groupby("field"):
    aff=sub[np.isfinite(sub.ax1)]
    lin=np.hypot(aff.ax1.values,aff.ax2.values); liny=np.hypot(aff.ay1.values,aff.ay2.values)
    lines.append(f"{field} affine_cells={len(aff)} linear_amp_mas_per_norm_x median={np.median(lin):.2f} y median={np.median(liny):.2f}; translation_med_abs_ax0={np.median(np.abs(sub.ax0.values)):.2f} ay0={np.median(np.abs(sub.ay0.values)):.2f} (mas, per-cell frame terms removed before headline)")
open(OUT+"/summary_numbers.txt","w").write("\n".join(lines)+"\n")
print("\n".join(lines))
# Fig1 amplitude vs noise
fig,axes=plt.subplots(1,2,figsize=(11,4.2),sharey=True)
for ax,(field,sub) in zip(axes,per.groupby("field")):
    sub=sub.sort_values("det"); x=np.arange(len(sub))
    ax.bar(x-0.2,sub.A_mas.values,width=0.4,label="A_det (4x4)")
    ax.bar(x+0.2,sub.A_noise_mas.values,width=0.4,label="A_noise (MC)")
    ax.set_xticks(x); ax.set_xticklabels([str(int(d)) for d in sub.det.values]); ax.set_xlabel("detector"); ax.set_title(field); ax.legend(fontsize=8); ax.grid(axis="y",alpha=0.3)
axes[0].set_ylabel("amplitude (mas)")
fig.tight_layout(); fig.savefig(OUT+"/fig_amplitude.png",dpi=150); plt.close(fig)
# Fig2 vector fields: top-2 excess detectors per field (A-Anoise)
per["excess"]=per.A_mas-per.A_noise_mas
fig,axes=plt.subplots(2,2,figsize=(10,8))
axes=axes.ravel(); k=0
for field,sub in per.groupby("field"):
    for _,row in sub.nlargest(2,"excess").iterrows():
        ax=axes[k]; k+=1
        bb=b4[(b4.field==field)&(b4.det==row.det)]
        if len(bb):
            q=ax.quiver((bb.bx.values+0.5)*1024,(bb.by.values+0.5)*1024,bb.meddx.values,bb.meddy.values,scale=200,width=0.006)
            ax.scatter((bb.bx.values+0.5)*1024,(bb.by.values+0.5)*1024,s=bb.N.values*0.2,c="gray",alpha=0.4)
        ax.set_xlim(0,4096); ax.set_ylim(0,4096); ax.set_aspect("equal"); ax.set_title(f"{field} det {int(row.det)} A={row.A_mas:.1f} mas noise={row.A_noise_mas:.1f}")
        ax.set_xlabel("x_psf px"); ax.set_ylabel("y_psf px"); ax.grid(alpha=0.3)
fig.suptitle("Largest-excess detectors: 4x4 bin median residual vectors (mas, scale=200)")
fig.tight_layout(); fig.savefig(OUT+"/fig_vectors.png",dpi=150); plt.close(fig)
print("figs done")
