import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import gain1026_lib as gl

W = "work/muse_1026gain"
M = pd.read_csv(f"{W}/census.csv").sort_values("det")
store = np.load(f"{W}/step_store.npz")
x = np.arange(1, 19)
fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
ax[0].plot(x, M.stepRMS_seg * 1e3, "o-", ms=4, label="stepRMS_seg")
ax[0].plot(x, M.shuffle_med * 1e3, "s--", ms=4, label="shuffle median")
ax[0].plot(x, M.detection_floor_2x * 1e3, "x:", ms=5, label="2x floor (gate 1)")
ax[0].set_xlabel("detector index"); ax[0].set_ylabel("stepRMS (x1e-3, fractional)")
ax[0].set_title("A: segment-step amplitude vs shuffle floor"); ax[0].legend(fontsize=7); ax[0].grid(alpha=0.3)
ax[1].plot(x, M.r_rowhalf, "o-", ms=4, label="r_rowhalf (top/bottom)")
ax[1].plot(x, M.r_rowpar, "s--", ms=4, label="r_rowpar (even/odd, diagnostic)")
ax[1].plot(x, M.r_rowhalf_sh_p95, "x:", ms=5, label="shuffle p95 r_rowhalf")
ax[1].axhline(0.5, color="k", lw=0.8, ls="--"); ax[1].text(18, 0.53, "gate 2: 0.5", ha="right", fontsize=7)
ax[1].set_xlabel("detector index"); ax[1].set_ylabel("correlation of step vectors")
ax[1].set_title("B: within-frame split reproducibility (no epoch split exists)"); ax[1].legend(fontsize=7); ax[1].grid(alpha=0.3)
fig.tight_layout(); fig.savefig(f"{W}/fig_census.png", dpi=110); plt.close(fig)

# z distribution pooled
allz = []; 
for det in gl.DET_ORDER:
    z = store[f"{det}__SL"] / store[f"{det}__sigma_sh"]
    allz.extend(z[np.isfinite(z)].tolist())
allz = np.array(allz)
fig, ax = plt.subplots(figsize=(6, 3.4))
bins = np.linspace(-6, 6, 25)
ax.hist(allz, bins=bins, color="#2471a3", alpha=0.8, label=f"real SL/sigma_sh (n={len(allz)})")
xs = np.linspace(-6, 6, 200)
# gaussian expected counts scaled to same N
from math import erf, sqrt
def phi(v):
    return 0.5 * (1 + np.vectorize(erf)(v / sqrt(2)))
width = bins[1] - bins[0]
ax.plot(xs, len(allz) * width * np.exp(-xs**2 / 2) / np.sqrt(2 * np.pi), "k--", lw=1, label="Gaussian (reference)")
ax.set_xlabel("SL / sigma_shuffle"); ax.set_ylabel("boundaries")
ax.set_title("Pooled per-boundary step significance (all 18 detectors)")
ax.set_xlim(-6, 6); ax.legend(fontsize=8); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig(f"{W}/fig_zdist.png", dpi=110); plt.close(fig)

# pixel/fallback figure
try:
    P = pd.read_csv(f"{W}/pixel_stage.csv"); pstore = np.load(f"{W}/pixel_store.npz")
except Exception:
    P = pd.DataFrame(); pstore = None
if len(P) and pstore is not None:
    r = P.iloc[0]; det = str(r.det); key = f"1026_F146_{det}"
    SLpix = pstore[f"{key}__SL_pix"]; SLgrid = pstore[f"{key}__SL_grid"]
    g = pstore[f"{key}__g"]; gs = pstore[f"{key}__gshift"]
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
    b = np.arange(31)
    ax[0].plot(b, SLgrid * 1e3, "o-", ms=3, label="grid SL")
    ax[0].plot(b, SLpix * 1e3, "s-", ms=3, label="pixel SL (exact channels)")
    ax[0].set_xlabel("boundary c"); ax[0].set_ylabel("step (x1e-3 fractional)")
    ax[0].set_title(f"A: {det} pixel vs grid per-boundary steps"); ax[0].legend(fontsize=7); ax[0].grid(alpha=0.3)
    ax[1].plot(b, g * 1e3, "o-", ms=3, label="g (true boundary +-32 px)")
    ax[1].plot(b, gs * 1e3, "s--", ms=3, label="gshift (+64 px fake)")
    ax[1].set_xlabel("boundary c"); ax[1].set_ylabel("fine-profile step (x1e-3)")
    ax[1].set_title(f"B: {det} sharpness at true boundaries"); ax[1].legend(fontsize=7); ax[1].grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(f"{W}/fig_fallback.png", dpi=110); plt.close(fig)

# numeric verification table of figure values
nums = ["fig values (x1e-3 unless correlation):", "det stepRMS sh_med floor2x r_rowhalf r_rowpar r_rowhalf_sh_p95"]
for r in M.itertuples():
    nums.append(f"{r.det} {r.stepRMS_seg*1e3:.3f} {r.shuffle_med*1e3:.3f} {r.detection_floor_2x*1e3:.3f} {r.r_rowhalf:.3f} {r.r_rowpar:.3f} {r.r_rowhalf_sh_p95:.3f}")
nums.append(f"pooled |z|>3 {int(np.sum(np.abs(allz)>3))}/{len(allz)}; |z| p50/p95/p99 "
            f"{np.percentile(np.abs(allz),50):.2f}/{np.percentile(np.abs(allz),95):.2f}/{np.percentile(np.abs(allz),99):.2f}")
open(f"{W}/figs_numbers.txt", "w").write("\n".join(nums) + "\n")
for fn in ("fig_census.png", "fig_zdist.png", "fig_fallback.png"):
    p = f"{W}/{fn}"
    if os.path.exists(p):
        print(fn, os.path.getsize(p), flush=True)
print("\n".join(nums), flush=True)
