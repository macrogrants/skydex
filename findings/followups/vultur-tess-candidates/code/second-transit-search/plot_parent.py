#!/usr/bin/env python
"""plot_parent.py targets.csv datadir outdir : raw flux of every product around the parent's event epoch."""
import sys, csv, glob, os, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from stslib import *
tg = list(csv.DictReader(open(sys.argv[1]))); os.makedirs(sys.argv[3], exist_ok=True)
for T in tg:
    tic = T["tic"]; t0 = float(T["t0"]); dur = float(T["dur_h"]) / 24; dep = float(T["depth_ppm"]) * 1e-6
    files = [f for f in sorted(glob.glob(os.path.join(sys.argv[2], tic, "**", "*.fits"), recursive=True)) if "fast-lc" not in f and "astrocut" not in f and not f.endswith("_tp.fits")]
    lcs = [load_lc(f) for f in files] + [load_lc(f, "DET") for f in files if "hlsp_qlp" in f]
    lcs = [l for l in lcs if l is not None and l["time"][0] - 1 < t0 < l["time"][-1] + 1]
    if not lcs: print(tic, "no product covers t0"); continue
    fig, ax = plt.subplots(len(lcs), 2, figsize=(11, 1.9 * len(lcs)), squeeze=False)
    for i, lc in enumerate(lcs):
        t = lc["time"]; f = lc["flux"]
        for j, w in enumerate((3.0, max(4 * dur, 0.6))):
            m = np.abs(t - t0) < w
            a = ax[i][j]
            if m.sum() > 3:
                a.plot(t[m], (f[m] / np.median(f[m]) - 1) * 1e6, ".", ms=2, color="#456")
                if lc["cad"] < 0.004:  # bin fast cadence to 10 min
                    b = np.floor(t[m] / (1 / 144.)); ub = np.unique(b)
                    a.plot([t[m][b == u].mean() for u in ub], [((f[m] / np.median(f[m]) - 1) * 1e6)[b == u].mean() for u in ub], "-", lw=0.8, color="#c63")
                lo, hi = np.percentile((f[m] / np.median(f[m]) - 1) * 1e6, [0.5, 99.5]); a.set_ylim(min(lo, -1.5 * dep * 1e6) * 1.3, max(hi, dep * 1e6) * 1.3)
            a.axvspan(t0 - dur / 2, t0 + dur / 2, color="#e9b", alpha=0.3); a.set_xlim(t0 - w, t0 + w)
            a.axhline(-dep * 1e6, color="#999", lw=0.5, ls=":")
            a.set_title(f"{lc['author']} s{lc['sector']} {lc['fluxcol']} cad {lc['cad']*1440:.1f} min", fontsize=7); a.tick_params(labelsize=6)
    fig.suptitle(f"TIC {tic}  parent event BTJD {t0}  {T['depth_ppm']} ppm  {T['dur_h']} h (pink = parent window, dotted = parent depth); y in ppm", fontsize=8)
    fig.tight_layout(); fig.savefig(os.path.join(sys.argv[3], f"parent_{tic}.png"), dpi=70); plt.close(fig); print(tic, len(lcs))
