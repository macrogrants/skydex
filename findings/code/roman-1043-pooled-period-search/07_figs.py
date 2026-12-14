import os
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1"); os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
"""Figures: funnel, LS power vs period (+window), folded LCs, pixel contact sheet.
All PNG, target <=150KB each (check sizes printed)."""
import sys, json, warnings, glob
sys.path.insert(0, "code")
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

W = "work/muse_1043deepvar"; FIG = f"{W}/figs"; os.makedirs(FIG, exist_ok=True)
cb = json.load(open(f"{W}/counts_build.json")); cl = json.load(open(f"{W}/counts_ls.json")); cf = json.load(open(f"{W}/counts_finalists.json"))
try: ci = json.load(open(f"{W}/counts_inj.json"))
except Exception: ci = {}

# 1 funnel
stages = [("L4 det-exposures\n(F062+F158 files)", 3438),
          ("rows in compact cats", cb["counts"]["rows_in"]),
          ("detections after cuts", cb["counts"]["after_cuts"]),
          ("clustered detections\n(sid,col deduped)", cb["n_det"]),
          ("1-arcsec clusters", cb["n_clusters"]),
          ("parent (P1-P3)", cl["n_parent"]),
          ("LS-searched (V1|V2)", cl["n_searched"]),
          ("L1 (pow>=18)", cl["L1_real"]),
          ("L1-L4 passers", cf["L1L4"]),
          ("pixel cap", min(16, cf["L1L4"]))]
fig, ax = plt.subplots(figsize=(9, 4.2))
vals = [s[1] for s in stages]
ax.barh(range(len(vals))[::-1], np.log10(np.maximum(vals, 1)))
for i, (lab, v) in enumerate(stages):
    ax.text(np.log10(max(v, 1)) + 0.05, len(vals) - 1 - i, f"{v:,}", va="center", fontsize=8)
ax.set_yticks(range(len(vals))[::-1]); ax.set_yticklabels([s[0] for s in stages], fontsize=7.5)
ax.set_xlabel("log10 count"); ax.set_title("Program 1043 F062+F158 pooled period search: funnel counts")
fig.tight_layout(); fig.savefig(f"{FIG}/fig1_funnel.png", dpi=130); plt.close(fig)

# 2 LS power vs period for searched + window function
ls = pd.read_csv(f"{W}/ls_top.csv")
d = np.load(f"{W}/matrices.npz", allow_pickle=True); t = d["t"]
fig, axes = plt.subplots(2, 1, figsize=(9, 5), gridspec_kw=dict(height_ratios=[2, 1]))
ax = axes[0]
ax.scatter(ls.per0, ls.pow0, s=3, alpha=0.5)
ax.axhline(18, color="r", lw=1, label="L1 gate pow=18")
for x in (1.0, 0.5, 2.0): ax.axvline(x, color="gray", lw=0.6, ls="--")
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel("best LS period (d)"); ax.set_ylabel("LS power (normalised)")
ax.set_title(f"Best-period LS power for {len(ls):,} searched sources; {int(cl['L1_real'])} above L1 gate")
ax.legend(fontsize=8)
# window function: LS of a constant-mean? use spectral window via sums
ax = axes[1]
fgrid = np.arange(0.02, 20, 1/(5*(t.max()-t.min())))
tt = (t - t.mean())
# window power in chunks to save memory
win = np.zeros(len(fgrid))
for s0 in range(0, len(fgrid), 1000):
    a = 2*np.pi*np.outer(tt, fgrid[s0:s0+1000]); win[s0:s0+1000] = (np.cos(a).sum(0)**2 + np.sin(a).sum(0)**2) / len(tt)**2
ax.plot(1/fgrid, win, lw=0.7); ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlabel("period (d)"); ax.set_ylabel("window power"); ax.set_title("Spectral window of the pooled cadence (191 exposure-filters)")
fig.tight_layout(); fig.savefig(f"{FIG}/fig2_power_window.png", dpi=130); plt.close(fig)

fin = pd.read_csv(f"{W}/finalists_L1L4.csv"); cap = fin[fin.pixel_cap].copy()
rc, sig = d["rc"].astype(float), np.maximum(d["sig"].astype(float), 0.005)
filt = d["filt"].astype(str); sids = d["sids"]
# 3 folded LCs (cap; if >12 show top 12)
show = cap.head(12)
n = len(show); ncol = 3; nrow = int(np.ceil(n/ncol))
fig, axes = plt.subplots(nrow, ncol, figsize=(10, 3.0*nrow), squeeze=False)
for ax, r in zip(axes.flat, show.itertuples()):
    i = int(r.row); ph = ((t / float(r.per0)) % 1.0)
    for m, lab, c in ((filt == "f062", "F062", "tab:purple"), (filt == "f158", "F158", "tab:orange")):
        ok = np.isfinite(rc[i]) & m
        ax.errorbar(ph[ok], rc[i][ok], yerr=sig[i][ok], fmt=".", ms=3, color=c, label=lab, alpha=0.8, capsize=0)
    ax.set_title(f"sid {int(r.sid)} P={float(r.per0):.5g}d pow={float(r.pow0):.0f} amp={float(r.amp):.3f}", fontsize=8)
    ax.set_xlabel("phase"); ax.set_ylabel("frac. resid.")
    if (_ := ax.get_legend_handles_labels()[1]): ax.legend(fontsize=7, markerscale=2)
for ax in axes.flat[n:]: ax.axis("off")
fig.suptitle("Folded pooled light curves at the best LS period (cap finalists, top 12)")
fig.tight_layout(); fig.savefig(f"{FIG}/fig3_folded.png", dpi=120); plt.close(fig)

# 4 pixel contact sheet
sm = pd.read_csv(f"{W}/stamp_meta.csv") if os.path.exists(f"{W}/stamp_meta.csv") else pd.DataFrame()
if len(sm):
    n = len(sm); ncol = 4; nrow = int(np.ceil(n/ncol))
    fig, axes = plt.subplots(nrow, ncol, figsize=(11, 2.6*nrow), squeeze=False)
    for ax, r in zip(axes.flat, sm.itertuples()):
        z = np.load(r.stamp); img = z["img"]
        med = np.nanmedian(img); sd = 1.4826*np.nanmedian(np.abs(img-med))
        ax.imshow(np.clip((img-med)/max(sd, 1e-9), -2, 12), cmap="inferno", origin="lower")
        ax.plot(30, 30, "+", color="cyan", ms=8)
        ax.set_title(f"sid {int(r.sid)} {r.tag} {str(r.filt)} {r.date}", fontsize=7); ax.set_xticks([]); ax.set_yticks([])
    for ax in axes.flat[len(sm):]: ax.axis("off")
    fig.suptitle("Pixel stamps (61x61 px, 0.11 arcsec/px; + = catalogue centre)")
    fig.tight_layout(); fig.savefig(f"{FIG}/fig4_pixels.png", dpi=120); plt.close(fig)
for f in sorted(glob.glob(f"{FIG}/*.png")):
    print(f, os.path.getsize(f)//1024, "KB")
print("counts", cl, cf, ci)
