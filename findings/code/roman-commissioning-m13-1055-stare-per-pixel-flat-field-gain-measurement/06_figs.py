"""muse_m13flatpix 06_figs: figures from frozen summaries/products only.

fig_census.png: per-detector covRMS_hp vs shift/shuffle floor and r_epoch.
fig_maps.png: target-detector (wfi07 file) epoch-A / epoch-B / full
  high-pass map centre crops.
fig_gates.png: bright and core sensitivity ratios; within-November
  diagnostic r_nov vs primary r_epoch.
All PNGs checked <=150 KB at the end (script fails if larger)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
sys.path.insert(0, "code/muse_m13flatpix")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

W = "work/muse_m13flatpix"
ver = pd.read_csv(f"{W}/verdicts.csv", dtype={"det": str})
dets = [f"wfi{d:02d}" for d in range(1, 19)]
ver = ver.set_index("det").reindex(dets).reset_index()
meas = ver["measurable"].astype(str).str.lower().isin(("true", "1")).to_numpy()
passed = ver["passed"].astype(str).str.lower().isin(("true", "1")).to_numpy()
x = np.arange(18)

# --- fig_census ---
fig, axes = plt.subplots(2, 1, figsize=(10, 6), sharex=True)
ax = axes[0]
cov = ver["covRMS_hp_1e3"].to_numpy(dtype=float)
sh = ver["shmaxRMS_1e3"].to_numpy(dtype=float)
ax.bar(x[meas], cov[meas], color="#2471a3", label="covRMS_hp (epoch split, H128)")
ax.plot(x[meas], 2 * sh[meas], "k_", ms=14, mew=2, label="2 x max shift/shuffle floor")
ax.axhline(1.0, color="#c0392b", ls="--", lw=1, label="1e-3 materiality floor")
for i in np.where(passed)[0]:
    ax.plot(x[i], cov[i], marker="*", ms=16, color="#e67e22", mec="k")
ax.set_ylabel("covRMS_hp x1e3")
ax.set_title("M13 1055 F146 per-pixel flat: reproducible amplitude vs null floor (stars = pass all gates)")
ax.legend(fontsize=8); ax.grid(alpha=0.3)
ax = axes[1]
r = ver["r_epoch"].to_numpy(dtype=float)
ax.bar(x[meas], r[meas], color="#2471a3")
for i in np.where(passed)[0]:
    ax.plot(x[i], r[i], marker="*", ms=16, color="#e67e22", mec="k")
ax.axhline(0.01, color="#c0392b", ls="--", lw=1, label="frozen r_epoch >= 0.01 gate")
ax.axhline(0.0, color="k", lw=0.8)
ax.set_ylabel("r_epoch (H128 A vs B)")
ax.set_xlabel("detector")
ax.set_xticks(x); ax.set_xticklabels(dets, rotation=45, ha="right", fontsize=8)
ax.legend(fontsize=8); ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(f"{W}/fig_census.png", dpi=100)
plt.close(fig)

# --- fig_maps (wfi07 full-res file saved in 02_measure) ---
tf = f"{W}/target_full_wfi07.npz"
fig, axes = plt.subplots(1, 3, figsize=(12, 4))
if os.path.exists(tf):
    z = np.load(tf)
    crops = {}
    for k in ("HA", "HB", "Hfull"):
        mfull = z[k][1532:2556, 1532:2556]
        m = mfull[::4, ::4]  # display subsample (every 4th pixel); stats use full res
        crops[k] = m
        v = np.nanpercentile(np.abs(mfull), 99) if np.isfinite(mfull).any() else 1.0
        ax = axes[["HA", "HB", "Hfull"].index(k)]
        ax.imshow(m, cmap="RdBu_r", vmin=-v, vmax=v, origin="lower", interpolation="nearest")
        ax.set_title(f"wfi07 {k} H128 centre crop" + ("\n(epoch A Oct)" if k == "HA" else "\n(epoch B Nov)" if k == "HB" else "\n(full)"))
        ax.set_xticks([]); ax.set_yticks([])
else:
    for ax in axes:
        ax.text(0.5, 0.5, "target map not saved", ha="center")
        ax.set_title("missing")
fig.suptitle("M13 1055 F146 wfi07 per-pixel high-pass (H128) fractional maps, centre 1024x1024 px (every 4th pixel shown)")
fig.tight_layout()
fig.savefig(f"{W}/fig_maps.png", dpi=80)
plt.close(fig)
# pixel-noise maps barely compress as RGB PNG; quantise to a 256-colour
# palette (colormap visually unchanged) to meet the 150 KB image limit
from PIL import Image as _Im
_im = _Im.open(f"{W}/fig_maps.png").convert("RGB")
_im.quantize(colors=256, method=_Im.Quantize.FASTOCTREE).save(f"{W}/fig_maps.png", optimize=True)

# --- fig_gates ---
fig, axes = plt.subplots(1, 3, figsize=(13, 4.2))
ax = axes[0]
br = (ver["covRMS_hp_b_1e3"].to_numpy(dtype=float) / np.where(cov > 0, cov, np.nan))
ax.bar(x[meas], br[meas], color="#2471a3")
ax.axhline(0.5, color="#c0392b", ls="--", label="gate >= 0.5")
ax.set_ylabel("covRMS_b / covRMS"); ax.set_title("Bright-dilation ratio"); ax.legend(fontsize=8); ax.grid(alpha=0.3)
ax = axes[1]
cr = (ver["covRMS_hp_core_1e3"].to_numpy(dtype=float) / np.where(cov > 0, cov, np.nan))
ax.bar(x[meas], cr[meas], color="#7d3c98")
ax.axhline(0.5, color="#c0392b", ls="--", label="gate >= 0.5")
ax.set_ylabel("covRMS_core / covRMS"); ax.set_title("Core-exclusion ratio"); ax.legend(fontsize=8); ax.grid(alpha=0.3)
ax = axes[2]
rn = ver["r_nov"].to_numpy(dtype=float)
ax.scatter(r[meas], rn[meas], c="#2471a3", s=28)
for i in np.where(passed)[0]:
    ax.plot(r[i], rn[i], marker="*", ms=16, color="#e67e22", mec="k")
lim = np.nanmax(np.abs(np.concatenate([r[meas], rn[meas]]))) * 1.1 if meas.any() else 1
ax.plot([-lim, lim], [-lim, lim], "k--", lw=1)
ax.set_xlabel("r_epoch (cross-epoch, gated)")
ax.set_ylabel("r_nov (Nov04 vs Nov05, diagnostic)")
ax.set_title("Same-roll diagnostic vs gated split"); ax.grid(alpha=0.3)
for ax in axes[:2]:
    ax.set_xticks(x); ax.set_xticklabels(dets, rotation=45, ha="right", fontsize=7)
fig.suptitle("M13 1055 F146 per-pixel flat: bright / core sensitivities and within-November diagnostic")
fig.tight_layout()
fig.savefig(f"{W}/fig_gates.png", dpi=100)
plt.close(fig)

bad = []
for fn in ("fig_census.png", "fig_maps.png", "fig_gates.png"):
    sz = os.path.getsize(f"{W}/{fn}")
    print(fn, sz, "bytes")
    if sz > 150000:
        bad.append(fn)
if bad:
    print("OVER 150 KB:", bad)
    sys.exit(1)
print("figs done")
