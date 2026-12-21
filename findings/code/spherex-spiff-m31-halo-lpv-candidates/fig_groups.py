"""Figure: W1 variability amplitude of the three near-M31 objects against the two control groups,
and their unTimely W1/W2 light curves. Output: results/fig_m31_lpv_candidates.png (+ small webp)."""
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]; RES = ROOT / "results"
S = pd.read_csv(RES / "untimely_summary.csv"); w = S[(S.band == "w1") & S.rms_frac.notna()]
style = {"lowpm_nearM31": ("#dc2626", "o", "low proper motion, <6° from M31"),
         "lowpm_far": ("#2563eb", "s", "low proper motion, far from M31"),
         "moving_ctrl": ("0.45", "^", "moving L dwarfs (PS1-selected)")}
fig = plt.figure(figsize=(11, 6.2))
ax = fig.add_axes([0.07, 0.12, 0.30, 0.80])
for g, (c, m, lab) in style.items():
    d = w[w.group == g]
    ax.scatter(d.mag, d.p90_p10_ratio, c=c, marker=m, s=46, label=f"{lab} (n={len(d)})", zorder=3)
for _, r in w[w.group == "lowpm_nearM31"].iterrows():
    ax.annotate(r.object, (r.mag, r.p90_p10_ratio), xytext=(5, 3), textcoords="offset points", fontsize=8)
ax.set_xlabel("median W1 (Vega mag)"); ax.set_ylabel("W1 flux ratio, 90th / 10th percentile epoch")
ax.set_title("unTimely 2010–2020, 15–17 epochs each", fontsize=9); ax.legend(fontsize=7, loc="upper right"); ax.set_ylim(0.95, 3.6); ax.set_xlim(13.5, 17.6)
ax.grid(alpha=0.3)
names = ["J0059+41", "J0041+37", "J0055+35"]
for i, n in enumerate(names):
    a = fig.add_axes([0.45, 0.12 + (2 - i) * 0.275, 0.53, 0.24])
    for b, c in (("w1", "#2563eb"), ("w2", "#dc2626")):
        lc = pd.read_csv(RES / f"untimely_lc_{n}_{b}.csv"); lc = lc[lc.flux > 0]
        a.errorbar(lc.mjd, lc.mag, lc.magerr, fmt="o", ms=3.5, color=c, label=b.upper())
    a.invert_yaxis(); a.set_ylabel("mag", fontsize=8); a.tick_params(labelsize=7)
    a.text(0.01, 0.06, n, transform=a.transAxes, fontsize=9, weight="bold")
    if i == 0: a.legend(fontsize=7, ncol=2, loc="upper right")
    if i < 2: a.set_xticklabels([])
    else: a.set_xlabel("MJD")
fig.savefig(RES / "fig_m31_lpv_candidates.png", dpi=130)
from PIL import Image
im = Image.open(RES / "fig_m31_lpv_candidates.png").convert("RGB")
im.thumbnail((1400, 1400)); im.save(RES / "fig_m31_lpv_candidates.webp", "WEBP", quality=80, method=6)
print((RES / "fig_m31_lpv_candidates.webp").stat().st_size / 1024, "KB")
