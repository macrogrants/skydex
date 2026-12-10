"""Step 7: one figure per candidate: folded light curve (whole phase, and a zoom on the transit) and the
difference image with the target and the measured centroid marked. Usage: 07_figs.py cands.csv outdir"""
import csv, sys, os, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
BG, INK, DOT, LINE, MUTE, ACC = "#FAFAFA", "#3D3D3A", "#B8C4CE", "#3F6C8F", "#8A8A85", "#B5654A"
plt.rcParams.update({"font.family": ["Helvetica Neue", "Helvetica", "DejaVu Sans"], "font.size": 8, "axes.edgecolor": "#D5D5D0", "axes.linewidth": 0.6,
                     "xtick.color": MUTE, "ytick.color": MUTE, "text.color": INK, "axes.labelcolor": INK})
out = sys.argv[2]; os.makedirs(out, exist_ok=True)
for r in csv.DictReader(open(sys.argv[1])):
    tic = r["tic"]; z = np.load(f"vet/{tic}.npz"); t, y = z["t"], 1e3 * z["y"].astype(float)
    P, t0, dur = float(r["P"]), float(r["t0"]), float(r["dur"]); ph = ((t - t0) / P + 0.5) % 1.0 - 0.5
    fig, ax = plt.subplots(1, 3, figsize=(9.6, 2.9), facecolor=BG, gridspec_kw=dict(width_ratios=[1.25, 1.0, 0.8]))
    for a in ax: a.set_facecolor(BG)
    for a in ax[:2]:
        for sp in ("top", "right"): a.spines[sp].set_visible(False)
    a = ax[0]; a.plot(ph, y, ".", ms=1.5, color=DOT, rasterized=True)
    nb = 100; b = np.floor((ph + 0.5) * nb).astype(int).clip(0, nb - 1)
    a.plot([(j + 0.5) / nb - 0.5 for j in range(nb) if (b == j).sum() >= 3], [np.median(y[b == j]) for j in range(nb) if (b == j).sum() >= 3], "-", lw=0.9, color=LINE)
    lo, hi = np.percentile(y, 0.5), np.percentile(y, 99.5); a.set_ylim(lo - 0.3 * (hi - lo), hi + 0.2 * (hi - lo)); a.set_xlim(-0.5, 0.5)
    a.set_xlabel("orbital phase"); a.set_ylabel("relative flux (ppt)"); a.set_title(f"TIC {tic}   P = {P:.4f} d", loc="left", fontsize=8.5)
    a = ax[1]; h = 24 * ph * P; k = np.abs(h) < 4 * 24 * dur; a.plot(h[k], y[k], ".", ms=2.5, color=DOT, rasterized=True)
    e = np.linspace(-4 * 24 * dur, 4 * 24 * dur, 25); c = 0.5 * (e[1:] + e[:-1]); m = [np.median(y[k][(h[k] >= e[i]) & (h[k] < e[i + 1])]) if ((h[k] >= e[i]) & (h[k] < e[i + 1])).sum() >= 2 else np.nan for i in range(len(c))]
    a.plot(c, m, "o-", ms=2.8, lw=0.9, color=LINE); a.axvspan(-12 * dur, 12 * dur, color="#E9E4DA", lw=0, zorder=0)
    a.set_xlabel("hours from mid-transit"); a.set_title(f"depth {1e3*float(r['depth']):.2f} ppt, box {24*dur:.1f} h, {r['nep_meas']} epochs", loc="left", fontsize=8.5)
    a = ax[2]
    if "diff" in z.files:
        d = z["diff"]; x0, y0, cx, cy = z["xy"]; a.imshow(d, origin="lower", cmap="Greys", interpolation="nearest")
        a.plot([x0], [y0], "+", ms=11, mew=1.2, color=ACC); a.plot([cx], [cy], "x", ms=7, mew=1.2, color=LINE)
        a.set_title(f"difference image: offset {r.get('di_off_arcsec', '?')}\"", loc="left", fontsize=8.5)
        a.text(0.02, 0.02, "+ target   x centroid   21\"/pixel", transform=a.transAxes, fontsize=6.5, color=INK)
    else: a.text(0.5, 0.5, "no difference image", ha="center", transform=a.transAxes)
    a.set_xticks([]); a.set_yticks([])
    fig.tight_layout(pad=0.6); name = os.path.join(out, f"tic-{tic}.png"); fig.savefig(name, dpi=90, facecolor=BG); plt.close(fig)
    try:
        from PIL import Image
        Image.open(name).convert("RGB").quantize(64).save(name, optimize=True)
    except ImportError: pass
    print(name, os.path.getsize(name))
