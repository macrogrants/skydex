"""muse_1026flatpix 05_figs: figures from summary tables, stride-4
maps and crops only (no new pixel reads). fig_rms_split (viewer
figure): per-detector A_pix vs A_err and the excess bracket.
fig_maps: 18 stride-4 H8 maps (descriptive single frame).
fig_crops: centre crops (f, H for wfi07) + planted D and P crops.
All PNGs <=150 KB enforced by the stage script; viewed by the agent."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
sys.path.insert(0, "code/muse_1026flatpix")
os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = "work/muse_1026flatpix"
FILT = "F146"
D = pd.read_csv(f"{OUT}/analyzed_detectors.csv", dtype={"exp": str})
D = D.sort_values("det").reset_index(drop=True)
dets = D.det.astype(str).tolist()
x = np.arange(len(D))

# --- fig_rms_split ---
fig, axes = plt.subplots(1, 3, figsize=(13, 4.2))
ax = axes[0]
wdt = 0.38
ax.bar(x - wdt / 2, D.A_pix * 1e3, wdt, label="A_pix (winsorised H8 RMS)")
ax.bar(x + wdt / 2, D.A_err * 1e3, wdt, label="A_err (pipeline-err floor)")
ax.set_xticks(x); ax.set_xticklabels(dets, rotation=90, fontsize=7)
ax.set_ylabel("fractional RMS x1e-3"); ax.set_title("A: total scatter vs err floor")
ax.legend(fontsize=7); ax.grid(axis="y", alpha=0.3)
ax = axes[1]
ax.errorbar(x, D.A_ex * 1e3, yerr=[(D.A_ex - D.A_ex_lo) * 1e3, (D.A_ex_hi - D.A_ex) * 1e3],
            fmt="o", ms=3, capsize=2, label="A_ex [lo,hi]")
ax.axhline(0, color="k", lw=0.8)
ax.set_xticks(x); ax.set_xticklabels(dets, rotation=90, fontsize=7)
ax.set_ylabel("excess RMS x1e-3"); ax.set_title("B: excess bracket (+/-10% err sigma)")
ax.legend(fontsize=7); ax.grid(axis="y", alpha=0.3)
ax = axes[2]
ax.bar(x, D.tiles_excess_pos, color="#7d3c98")
ax.set_xticks(x); ax.set_xticklabels(dets, rotation=90, fontsize=7)
ax.set_ylabel("tiles of 16"); ax.set_ylim(0, 16.5)
ax.set_title("C: tiles with var > err floor"); ax.grid(axis="y", alpha=0.3)
fig.suptitle("Program 1026 single F146 frame: per-pixel H8 scatter per detector (descriptive; reproducibility untestable, n=1)", fontsize=10)
fig.tight_layout(rect=[0, 0, 1, 0.93])
fig.savefig(f"{OUT}/fig_rms_split.png", dpi=110)
plt.close(fig)

def bin2(m, k=4):
    """kxk nan-mean display binning (figure rendering only; the frozen
    stride-4 maps and all statistics are unchanged)."""
    h, w = m.shape
    hh, ww = (h // k) * k, (w // k) * k
    x = m[:hh, :ww].astype(np.float64).reshape(hh // k, k, ww // k, k)
    with np.errstate(invalid="ignore"):
        return np.nanmean(x, axis=(1, 3))


def quantize_png(path, colors=192):
    """Palette-quantise in place if that shrinks the file (rendering only)."""
    from PIL import Image
    im = Image.open(path)
    q = im.convert("RGB").quantize(colors=colors, method=Image.MEDIANCUT)
    q.save(path, optimize=True)
    return os.path.getsize(path)


# --- fig_maps ---
fig, axes = plt.subplots(3, 6, figsize=(13, 6.5))
for ax, det in zip(axes.ravel(), dets):
    z = np.load(f"{OUT}/stride4/{FILT}_{det}.npz")
    m = bin2(z["H_s4"].astype(np.float64))
    ax.imshow(np.ma.masked_invalid(m), vmin=-0.25, vmax=0.25, cmap="RdBu_r", interpolation="nearest")
    ax.set_title(det, fontsize=10); ax.set_xticks([]); ax.set_yticks([])
fig.suptitle("Single-frame H8 fractional-residual maps, stride-4 shown 4x4-binned (descriptive; fixed +-0.25 clip)", fontsize=11)
fig.tight_layout(rect=[0, 0, 1, 0.95])
fig.savefig(f"{OUT}/fig_maps.png", dpi=60)
plt.close(fig)
quantize_png(f"{OUT}/fig_maps.png", colors=96)

# --- fig_crops ---
P = pd.read_csv(f"{OUT}/planted.csv")
prow = P[P.case == "planted"].iloc[0] if len(P) else None
z = np.load(f"{OUT}/crops/exemplar_wfi07.npz")
fig, axes = plt.subplots(1, 4, figsize=(13, 3.6))
panels = [(z["f"], "wfi07 centre: fractional residual f"),
          (z["H"], "wfi07 centre: H8(f)"),
          (z["H"], "")]
try:
    zp = np.load(f"{OUT}/crops/planted_wfi07.npz")
    axes[0].imshow(np.ma.masked_invalid(bin2(z["f"].astype(np.float64))), vmin=-0.4, vmax=0.4, cmap="RdBu_r", interpolation="nearest")
    axes[0].set_title("wfi07 crop: f")
    axes[1].imshow(np.ma.masked_invalid(bin2(z["H"].astype(np.float64))), vmin=-0.4, vmax=0.4, cmap="RdBu_r", interpolation="nearest")
    axes[1].set_title("wfi07 crop: H8(f)")
    axes[2].imshow(bin2(zp["P"].astype(np.float64)), vmin=-0.03, vmax=0.03, cmap="RdBu_r", interpolation="nearest")
    axes[2].set_title("planted pattern P (RMS 0.01, crop)")
    axes[3].imshow(bin2(zp["D"].astype(np.float64)), vmin=-0.03, vmax=0.03, cmap="RdBu_r", interpolation="nearest")
    axes[3].set_title("differential D = planted - real (crop)")
except Exception as e:
    axes[0].text(0.5, 0.5, f"crop unavailable: {e}", ha="center")
for ax in axes:
    ax.set_xticks([]); ax.set_yticks([])
st = "n/a" if prow is None else f"{prow.status} corr {float(prow.corr_vs_P):.3f} ratio {float(prow.amplitude_ratio):.2f} ({prow.det})"
fig.suptitle(f"Planted per-pixel recovery (0.01 RMS white pattern): {st}", fontsize=11)
fig.tight_layout(rect=[0, 0, 1, 0.9])
fig.savefig(f"{OUT}/fig_crops.png", dpi=70)
plt.close(fig)
quantize_png(f"{OUT}/fig_crops.png", colors=96)
for fn in ("fig_rms_split.png", "fig_maps.png", "fig_crops.png"):
    print(fn, os.path.getsize(f"{OUT}/{fn}"))
