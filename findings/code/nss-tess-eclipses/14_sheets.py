"""Contact sheets: the phase-folded QLP light curve of every final candidate (and, with 'control', of the control
stars that reached the final rules). Reads final_catalog.csv / final_control.csv and folds.npz from 13_final.py.
Usage: 14_sheets.py [control]  -> sheet_01.png ... (or control_sheet_01.png)"""
import csv, sys, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
BG, INK, DOT, LINE, MUTE = "#FAFAFA", "#3D3D3A", "#B8C4CE", "#3F6C8F", "#8A8A85"
plt.rcParams.update({"font.family": ["Helvetica Neue", "Helvetica", "DejaVu Sans"], "font.size": 7, "axes.edgecolor": "#D5D5D0",
                     "axes.linewidth": 0.6, "xtick.color": MUTE, "ytick.color": MUTE, "text.color": INK})
ctrl = len(sys.argv) > 1 and sys.argv[1] == "control"
import os
rows = list(csv.DictReader(open("final_control.csv" if ctrl else ("catalog_inspected.csv" if os.path.exists("catalog_inspected.csv") else "final_catalog.csv"))))
Z = np.load("folds.npz"); NC, NR = 4, 4; rng = np.random.default_rng(1)
for s in range(0, len(rows), NC * NR):
    fig, axs = plt.subplots(NR, NC, figsize=(10.5, 7.8), facecolor=BG)
    for ax in axs.ravel(): ax.set_visible(False)
    for ax, r in zip(axs.ravel(), rows[s:s + NC * NR]):
        ax.set_visible(True); ax.set_facecolor(BG)
        k = ("c" if ctrl else "r") + r["tic"]; ph, y = Z[k + "_ph"], Z[k + "_y"]
        P = float(r["P"] if ctrl else r["tess_period_d"])
        # a second panel-half would hide shallow secondaries: plot the whole orbit, primary at phase 0, shifted so it sits at 0.25
        x = (ph + 0.25) % 1.0
        i = rng.choice(len(x), min(len(x), 900), replace=False)
        ax.plot(x[i], y[i], ".", ms=1.2, color=DOT, rasterized=True, zorder=1)
        nb = 100; b = np.floor(x * nb).astype(int).clip(0, nb - 1)
        bx = [(j + 0.5) / nb for j in range(nb) if (b == j).sum() >= 3]; by = [np.median(y[b == j]) for j in range(nb) if (b == j).sum() >= 3]
        ax.plot(bx, by, "-", lw=0.9, color=LINE, zorder=2)
        lo = min(np.percentile(y, 0.5), min(by)); hi = np.percentile(y, 99.5)
        ax.set_ylim(lo - 0.08 * (hi - lo), hi + 0.25 * (hi - lo)); ax.set_xlim(0, 1)
        ax.set_xticks([0.25, 0.75]); ax.set_xticklabels(["0", "0.5"]); ax.tick_params(length=2, pad=1.5, labelsize=6)
        for sp in ("top", "right"): ax.spines[sp].set_visible(False)
        lab = f"TIC {r['tic']}  P={P:.4f} d" + ("" if ctrl else f"  {r['period_class'].split()[0]}  G={float(r['phot_g_mean_mag']):.1f}")
        ax.set_title(lab, fontsize=6.2, pad=2, loc="left")
    fig.suptitle(("Sign-flipped control, flux inverted" if ctrl else "Candidates") + ": QLP, detrended, folded on the TESS period; ppt against orbital phase; line = median in 100 bins",
                 fontsize=8, x=0.01, ha="left", y=0.995)
    fig.subplots_adjust(left=0.035, right=0.995, top=0.95, bottom=0.03, wspace=0.28, hspace=0.42)
    name = ("control_sheet_%02d.png" if ctrl else "sheet_%02d.png") % (s // (NC * NR) + 1)
    fig.savefig(name, dpi=80, facecolor=BG); plt.close(fig)
    try:                                   # palette PNG keeps each sheet under 150 KB
        from PIL import Image
        Image.open(name).convert("RGB").quantize(48).save(name, optimize=True)
    except ImportError: pass
    print(name)
