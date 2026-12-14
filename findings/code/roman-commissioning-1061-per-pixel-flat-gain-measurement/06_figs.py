"""muse_1061flatpix 06_figs: three <=150KB PNGs from summary tables +
exemplar crops (RULES.md deliverables). fig_census: A_repro vs floor
and r_split vs group; fig_maps: exemplar H8 crops; fig_amp: A_pix vs
A_repro. Numbers drawn only from groups_final.csv / crops."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
sys.path.insert(0, "code/muse_1061flatpix")
os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = "work/muse_1061flatpix"
g = pd.read_csv(f"{OUT}/groups_final.csv")
g["measurable"] = g["measurable"].astype(str).isin(["True", "true", "1"])
meas = g[g.measurable == True].copy()  # noqa: E712
colors = {"F062": "#2471a3", "F106": "#229954", "F146": "#b03a2e",
          "F158": "#7d3c98", "F213": "#ca6f1e"}

fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
ax = axes[0]
for f_, sub in meas.groupby("filt"):
    ax.scatter(sub.floor_amp * 1e3, sub.A_repro * 1e3, s=28, color=colors[f_], label=f_, edgecolor="none")
lo = 10 ** np.floor(np.log10(max(meas.floor_amp.min() * 1e3, 1e-6)))
hi = 10 ** np.ceil(np.log10(max(meas.A_repro.max() * 1e3, 1e-3)))
ax.plot([lo, hi], [lo, hi], "k--", lw=1, label="A_repro = floor")
ax.plot([lo, hi], [2 * lo, 2 * hi], "k:", lw=1, label="2x floor (gate 1 component)")
ax.axhline(1.0, color="gray", lw=0.8, ls="-.")
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlabel("noise floor sqrt(max(cov_shift_med, sigma_cov)) (1e-3)")
ax.set_ylabel("A_repro = sqrt(cov_split), H8 (1e-3)")
ax.set_title("A: reproducible per-pixel amplitude vs floor (90 groups)")
ax.legend(fontsize=8, ncol=2)
ax.grid(alpha=0.3, which="both")
ax = axes[1]
thr = 5 / np.sqrt(meas.n_split_hp)
ax.scatter(meas.index, meas.r_split, s=22, c=[colors[f] for f in meas.filt], edgecolor="none")
ax.scatter(meas.index, thr, s=22, marker="x", color="black", linewidths=0.7)
ax.axhline(0, color="gray", lw=0.8)
ax.set_xlabel("measurable group index (all 90 groups; unmeasurable omitted)")
ax.set_ylabel("r_split (H8, P01-P05 vs P06-P09)")
ax.set_title("B: pointing-split correlation vs 5/sqrt(N) (x)")
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(f"{OUT}/fig_census.png", dpi=130)
plt.close(fig)

fig, ax = plt.subplots(figsize=(7.5, 4.2))
for f_, sub in meas.groupby("filt"):
    ax.scatter(sub.A_pix * 1e3, sub.A_repro * 1e3, s=28, color=colors[f_], label=f_, edgecolor="none")
ax.axhline(1.0, color="gray", lw=0.8, ls="-.")
ax.set_xlabel("A_pix: RMS of H8 full mean map (1e-3)")
ax.set_ylabel("A_repro: sqrt(split-half covariance), H8 (1e-3)")
ax.set_title("Per-pixel amplitude vs reproducible amplitude, 1061 (measurable groups)")
ax.legend(fontsize=8)
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(f"{OUT}/fig_amp.png", dpi=130)
plt.close(fig)

# exemplar maps
z = np.load(f"{OUT}/crops/exemplar_F146_wfi07.npz")
fig, axes = plt.subplots(1, 3, figsize=(10, 3.4))
for ax, key, ttl in zip(axes, ["Ehp", "Lhp", "Fhp"],
                        ["early P01-P05", "late P06-P09", "full"]):
    im = z[key].astype(float)[::2, ::2]
    v = np.nanpercentile(np.abs(im[np.isfinite(im)]), 99) if np.isfinite(im).any() else 1
    ax.imshow(np.ma.masked_invalid(im), vmin=-v, vmax=v, cmap="RdBu_r", interpolation="nearest")
    ax.set_title(ttl, fontsize=10)
    ax.set_xticks([]); ax.set_yticks([])
fig.subplots_adjust(left=0.02, right=0.99, top=0.86, bottom=0.02, wspace=0.08)
fig.savefig(f"{OUT}/fig_maps.png", dpi=68)
plt.close(fig)
# palette-quantize (noisy maps compress poorly as RGB; colours unchanged perceptually)
from PIL import Image
p = f"{OUT}/fig_maps.png"
Image.open(p).convert("RGB").quantize(colors=256, method=Image.MEDIANCUT).save(p, optimize=True)
for fn in ["fig_census.png", "fig_amp.png", "fig_maps.png"]:
    print(fn, os.path.getsize(f"{OUT}/{fn}"))
print("FIGS_DONE")
