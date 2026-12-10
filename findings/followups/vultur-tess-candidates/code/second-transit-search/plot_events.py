#!/usr/bin/env python
"""plot_events.py datadir tic dur_h out.png t1,t2,...  : detrended flux of every product around given epochs."""
import sys, glob, os, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from stslib import *
datadir, tic, dur, out = sys.argv[1], sys.argv[2], float(sys.argv[3]) / 24, sys.argv[4]
ts = [float(x) for x in sys.argv[5].split(",")]
files = [f for f in sorted(glob.glob(os.path.join(datadir, tic, "**", "*.fits"), recursive=True)) if "fast-lc" not in f and "astrocut" not in f and not f.endswith("_tp.fits")]
lcs = [l for l in [load_lc(f) for f in files] if l is not None]
col = {"QLP-SAP": "#3b6ea5", "SPOC": "#c0504d", "TESS-SPOC": "#6a9a3b", "TGLC": "#8064a2", "TESSCUT": "#888"}
nc = min(4, len(ts)); nr = int(np.ceil(len(ts) / nc))
fig, ax = plt.subplots(nr, nc, figsize=(3.4 * nc, 2.6 * nr), squeeze=False, facecolor="#FAFAFA")
w = max(5 * dur, 0.6)
for k, te in enumerate(ts):
    a = ax[k // nc][k % nc]; a.set_facecolor("#FAFAFA"); off = 0
    for lc in lcs:
        t = lc["time"]; m = np.abs(t - te) < w
        if m.sum() < 5: continue
        f = lc["flux"][m]; tt = t[m]; oot = np.abs(tt - te) > 0.8 * dur
        if oot.sum() < 5: continue
        p = np.polyfit(tt[oot] - te, f[oot], 1); y = (f / np.polyval(p, tt - te) - 1) * 1e6
        if lc["cad"] < 0.006:
            b = np.floor(tt / (1 / 144.)); ub = np.unique(b); tt = np.array([tt[b == u].mean() for u in ub]); y = np.array([y[b == u].mean() for u in ub])
        a.plot(tt - te, y, ".", ms=2.5, color=col.get(lc["author"], "k"), label=f"{lc['author']} s{lc['sector']}")
    a.axvline(0, color="#bbb", lw=0.6); a.set_title(f"BTJD {te:.3f}", fontsize=8); a.legend(fontsize=5, frameon=False); a.tick_params(labelsize=6)
    for s in ("top", "right"): a.spines[s].set_visible(False)
fig.suptitle(f"TIC {tic}: local-linear-normalised flux (ppm) vs days from predicted/observed epoch; 10-min bins", fontsize=8)
fig.tight_layout(); fig.savefig(out, dpi=75)
