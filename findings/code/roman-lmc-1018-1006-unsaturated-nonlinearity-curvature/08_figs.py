import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
"""Frozen figure list F1-F6. Each <=150 KB (checked in code)."""
import json
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

W = "work/muse_lmcnonlin"; SKY = "skydex/muse_lmcnonlin/roman-lmc-1018-1006-unsaturated-nonlinearity-curvature"
os.makedirs(SKY, exist_ok=True)
def save(fig, name):
    p = f"{SKY}/{name}"; fig.savefig(p, dpi=110); plt.close(fig)
    sz = os.path.getsize(p)
    print(name, sz, "OK" if sz <= 150000 else "OVER150K", flush=True)

bpf = pd.read_csv(f"{W}/bins_progfilt.csv"); bgr = pd.read_csv(f"{W}/bins_group.csv")
kgd = pd.read_csv(f"{W}/k_groupdet.csv"); kpf = pd.read_csv(f"{W}/k_progfilt.csv")
c3 = pd.read_csv(f"{W}/c3_colour_split.csv")
U = pd.read_parquet(f"{W}/units_fit.parquet"); H = U[U["meas"]]

# F1 pooled dlogR per (prog,filt)
fig, axes = plt.subplots(3, 3, figsize=(9, 7), sharex=True, sharey=True)
combos = sorted(bpf.groupby(["prog", "filt"]).groups.keys())
for ax, (prog, filt) in zip(axes.ravel(), combos):
    g = bpf[(bpf.prog == prog) & (bpf.filt == filt)].sort_values("bin_ctr")
    ax.errorbar(g["bin_ctr"], g["dlogR"], yerr=g["sigma_median"], marker="o", ms=3, lw=1)
    ax.axhline(0, color="gray", lw=0.6); ax.set_title(f"{prog} {filt}", fontsize=9)
    ax.set_xlim(15, 22); ax.set_ylim(-0.45, 0.45)
for ax in axes.ravel()[len(combos):]: ax.axis("off")
fig.suptitle("Differential logR by predicted-mag bin (ref 19-20), pooled per program/filter; y clipped +-0.45 dex, see tables")
fig.tight_layout(); save(fig, "fig1_pooled_bins.png")

# F2 k per (group,detector) heatmap
piv = kgd.pivot_table(index=["prog", "filt", "epoch"], columns="det", values="k")
fig, ax = plt.subplots(figsize=(10, 6))
im = ax.imshow(piv.to_numpy(float), aspect="auto", cmap="RdBu_r", vmin=-0.01, vmax=0.01)
ax.set_xticks(range(len(piv.columns))); ax.set_xticklabels([f"w{int(c):02d}" for c in piv.columns], fontsize=7, rotation=90)
ax.set_yticks(range(len(piv.index))); ax.set_yticklabels(["_".join(map(str, i)) for i in piv.index], fontsize=7)
for i in range(piv.shape[0]):
    for j in range(piv.shape[1]):
        v = piv.to_numpy(float)[i, j]
        if np.isfinite(v): ax.text(j, i, f"{v:+.4f}", ha="center", va="center", fontsize=5)
fig.colorbar(im, ax=ax, label="k (dex per unit x)")
ax.set_title("Flux-slope k per group x detector")
fig.tight_layout()
p2 = f"{SKY}/fig2_k_groupdet.png"; fig.savefig(p2, dpi=82); plt.close(fig)
print("fig2_k_groupdet.png", os.path.getsize(p2), "OK" if os.path.getsize(p2) <= 150000 else "OVER150K", flush=True)

# F3 colour split
fig, ax = plt.subplots(figsize=(8, 5))
y = np.arange(len(c3))
ax.errorbar(c3["blue_k"], y + 0.18, xerr=c3["blue_se"], fmt="o", ms=4, label="blue")
ax.errorbar(c3["red_k"], y - 0.18, xerr=c3["red_se"], fmt="s", ms=4, label="red")
ax.axvline(0, color="gray", lw=0.6)
ax.set_yticks(y); ax.set_yticklabels([f"{r.prog} {r.filt}" for r in c3.itertuples()], fontsize=8)
ax.set_xlabel("k by colour half (C3)"); ax.legend(); ax.set_title("Colour-split slopes (caveat control C3)")
fig.tight_layout(); save(fig, "fig3_colour_split.png")

# F4 epoch split: 1018 E1 vs E2 bins (all filters seg diff in text table)
fig, axes = plt.subplots(1, 2, figsize=(9, 4), sharey=True)
g = bgr[bgr.prog.astype(str) == "1018"].sort_values(["epoch", "bin_ctr"])
for ep, gg in g.groupby("epoch"):
    axes[0].errorbar(gg["bin_ctr"], gg["dlogR"], yerr=gg["sigma_median"], marker="o", ms=3, label=ep)
axes[0].axhline(0, color="gray", lw=0.6); axes[0].legend(); axes[0].set_title("1018 F146 E1 vs E2")
axes[0].set_xlabel("predicted mag bin centre"); axes[0].set_ylabel("dlogR (dex)")
kg = pd.read_csv(f"{W}/k_group.csv")
for (prog, filt), gg in kg.groupby(["prog", "filt"]):
    axes[1].plot([r.epoch for r in gg.itertuples()], [r.k for r in gg.itertuples()], marker="o", label=f"{prog} {filt}")
axes[1].axhline(0, color="gray", lw=0.6); axes[1].set_title("k per epoch/group"); axes[1].tick_params(labelsize=7)
fig.tight_layout(); save(fig, "fig4_epoch_split.png")

# F5 calibration residuals, two example filters (largest n prog/filt)
cal = json.load(open(f"{W}/calib.json"))
top = kpf.sort_values("n", ascending=False).head(2)
fig, axes = plt.subplots(2, 2, figsize=(9, 6))
for row, (_, r) in enumerate(top.iterrows()):
    key = f"{r['prog']}_{r['filt']}"
    g = H[(H.prog.astype(str) == str(r["prog"])) & (H.filt == r["filt"])]
    samp = g.sample(min(6000, len(g)), random_state=20261214)
    resid = samp["mag_unit"] - samp["mag_pred"]
    axes[row][0].scatter(samp["G"], resid, s=1, alpha=0.3); axes[row][0].set_title(f"{key} resid vs G")
    axes[row][1].scatter(samp["bp_rp"], resid, s=1, alpha=0.3); axes[row][1].set_title(f"{key} resid vs bp_rp")
fig.suptitle("Transform residuals (measurement units, subsample)")
fig.tight_layout()
p5 = f"{SKY}/fig5_calibration.png"; fig.savefig(p5, dpi=85); plt.close(fig)
print("fig5_calibration.png", os.path.getsize(p5), "OK" if os.path.getsize(p5) <= 150000 else "OVER150K", flush=True)

# F6 pixel
try:
    P = pd.read_csv(f"{W}/pixel_subset.csv")
    fig, ax = plt.subplots(figsize=(7, 5))
    for sat, gg in P.groupby("sat_dq_5x5"):
        ax.scatter(gg["mag_unit"], gg["peak_njy_pix"], label=f"satDQ={sat}", s=25)
    ax.set_yscale("log"); ax.set_xlabel("catalogue mag_unit"); ax.set_ylabel("peak nJy/pix (sky-subtracted)")
    ax.legend(); ax.set_title("Pixel second way: L2 peak vs catalogue mag (1018 F146 E2 subset)")
    fig.tight_layout(); save(fig, "fig6_pixel_peak.png")
except Exception as e:
    print("F6 skipped:", e, flush=True)
    fig, ax = plt.subplots(figsize=(7, 3)); ax.text(0.1, 0.5, f"Pixel subset not available: {e}"); ax.axis("off")
    fig.tight_layout(); save(fig, "fig6_pixel_peak.png")
print("DONE 08_figs")
