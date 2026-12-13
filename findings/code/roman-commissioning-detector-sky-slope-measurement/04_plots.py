import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
frames = pd.read_csv("work/muse_skyslope/frames.csv", dtype={"exp": str})
ok = frames[(frames.status == "OK") & (frames.badq != "BADQ")].copy()
expdf = pd.read_csv("work/muse_skyslope/per_exposure_coherence.csv", dtype={"exp": str})
detdf = pd.read_csv("work/muse_skyslope/per_detector.csv")
colors = {1049: "#c0392b", 1062: "#2471a3", 1084: "#229954"}
fig, ax = plt.subplots(2, 2, figsize=(10, 8))
pa = ok.grad_pa_deg.to_numpy(float)
ax[0,0].hist(pa, bins=np.arange(-180, 181, 20), color="#5d6d7e", edgecolor="white")
ax[0,0].set_xlabel("gradient PA in pixel coords (deg)"); ax[0,0].set_ylabel("detector-exposures")
ax[0,0].set_title("A: slope direction distribution")
for p in [1049, 1062, 1084]:
    g = ok[ok.prog == p]
    if len(g):
        cm = float(np.degrees(np.arctan2(np.mean(np.sin(np.radians(g.grad_pa_deg))), np.mean(np.cos(np.radians(g.grad_pa_deg))))))
        ax[0,0].axvline(cm, color=colors[p], ls="--", lw=1)
for p, g in ok.groupby("prog"):
    ax[0,1].scatter(g.plane_a_njy_as2, g.grad_mag, s=14, alpha=0.7, color=colors[int(p)], label=str(int(p)))
ax[0,1].set_xlabel("plane level a (nJy/arcsec2)"); ax[0,1].set_ylabel("gradient magnitude (nJy/arcsec2 per unit u/v)")
ax[0,1].set_title("B: slope amplitude vs level"); ax[0,1].legend(title="program")
x = np.arange(len(expdf))
ax[1,0].errorbar(x, expdf.R_null_med, yerr=[expdf.R_null_med*0, expdf.R_null_p95-expdf.R_null_med], fmt="none", ecolor="grey", alpha=0.6)
for p, g in expdf.groupby("prog"):
    ax[1,0].scatter(g.index, g.R_exp, s=45, color=colors[int(p)], label=str(int(p)), zorder=3)
ax[1,0].set_xticks(x); ax[1,0].set_xticklabels([r.filt for r in expdf.itertuples()], fontsize=7)
ax[1,0].set_xlabel("exposure (filter label; colour = program)"); ax[1,0].set_ylabel("R_exp coherence")
ax[1,0].set_title("C: per-exposure coherence vs shuffle null"); ax[1,0].set_ylim(0, 1.05); ax[1,0].legend(fontsize=8)
agg = detdf.groupby("det").mean_mag.mean().reindex([f"wfi{i:02d}" for i in range(1, 19)])
ax[1,1].bar(agg.index, agg.values, color="#5d6d7e")
ax[1,1].set_xlabel("detector"); ax[1,1].set_ylabel("mean |slope| over exposures (nJy/arcsec2)")
ax[1,1].set_title("D: per-detector mean slope amplitude (pooled)"); ax[1,1].tick_params(axis="x", rotation=60, labelsize=7)
fig.tight_layout()
fig.savefig("work/muse_skyslope/skyslope_figure.png", dpi=110)
print("saved", os.path.getsize("work/muse_skyslope/skyslope_figure.png"))
print("points A,B:", len(ok), "C:", len(expdf), "D:", len(agg))
print("B x range", ok.plane_a_njy_as2.min(), ok.plane_a_njy_as2.max(), "y range", ok.grad_mag.min(), ok.grad_mag.max())
