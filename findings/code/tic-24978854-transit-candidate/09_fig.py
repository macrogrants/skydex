"""D9 step 9: figure for one candidate: fold over all sectors, zoom on the transit (per sector), difference image per sector.
Usage: 09_fig.py <resdir> <out.png>"""
import sys, json, csv, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
res, outp = sys.argv[1], sys.argv[2]
C = json.load(open(res + "/candidate.json")); z = np.load(res + "/vet.npz"); secs = C["sectors"]
plt.rcParams.update({"font.family": ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"], "font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": "#FAFAFA", "axes.facecolor": "#FAFAFA", "axes.edgecolor": "#888", "axes.labelcolor": "#333", "xtick.color": "#555", "ytick.color": "#555"})
col = dict(zip(secs, ["#6B8FB5", "#C98B5E", "#7FA37A", "#9A7FB0", "#B5A25E", "#5EA7A3", "#B57F8F", "#808080"]))
n = len(secs); fig = plt.figure(figsize=(4.2 + 4.2 + 2.3 * n, 3.6)); gs = fig.add_gridspec(1, 2 + n, width_ratios=[4.2, 4.2] + [2.3] * n, wspace=0.32)
P, t0 = C["period_d"], C["t0_btjd"]; t, y, sc = z["t"], z["y"].astype(float), z["sc"]
ph = ((t - t0) / P + 0.5) % 1.0 - 0.5
a = fig.add_subplot(gs[0]); a.plot(ph, 1e3 * y, ".", ms=1.2, color="#C9C9C9", rasterized=True)
pp = np.array(C["phase_points"]); a.plot(pp[:, 0], pp[:, 1], "o", ms=2.6, color="#3F5E7D")
D = C["depth_ppt"]; SG = C["sigma_10min_ppt"]; a.set_ylim(-max(2.2 * D, 4 * SG), max(1.4 * D, 4 * SG)); a.set_xlim(-0.5, 0.5); a.set_xlabel(f"Orbital phase (P = {P:.5f} d)"); a.set_ylabel("Relative flux (ppt)"); a.set_title(f"TIC {C['tic']}: {len(secs)} sectors, 10-min bins", fontsize=9, loc="left")
a.axvline(0.5, color="#bbb", lw=0.5); a.axvline(-0.5, color="#bbb", lw=0.5)
b = fig.add_subplot(gs[1]); F = list(csv.DictReader(open(res + "/fold.csv"))); h = np.array([float(r["hours_from_mid_transit"]) for r in F]); f = np.array([float(r["flux_ppt"]) for r in F]); s = np.array([int(r["sector"]) for r in F])
b.plot(h, f, ".", ms=1.2, color="#D5D5D5", rasterized=True)
if len(secs) <= 3:
    for k, sec in enumerate(secs):
        m = s == sec; e = np.arange(-6.0, 6.01, 0.25); i = np.digitize(h[m], e); xs = [np.mean(h[m][i == j]) for j in range(1, len(e)) if (i == j).sum() >= 3]; ys = [np.median(f[m][i == j]) for j in range(1, len(e)) if (i == j).sum() >= 3]
        b.plot(xs, ys, "-o", ms=2.5, lw=0.8, color=col[sec], label=f"sector {sec} (15-min bins)")
else:
    e = np.arange(-6.0, 6.01, 1 / 3); i = np.digitize(h, e); jj = [j for j in range(1, len(e)) if (i == j).sum() >= 5]
    b.errorbar([np.mean(h[i == j]) for j in jj], [np.mean(f[i == j]) for j in jj], yerr=[np.std(f[i == j]) / np.sqrt((i == j).sum()) for j in jj], fmt="o", ms=3, lw=0.8, color="#3F5E7D", label=f"all {len(secs)} sectors, 20-min bins (mean, s.e.)")
b.set_xlim(-6, 6); b.set_ylim(-max(1.9 * D, 2.5 * SG if len(secs) <= 3 else 0), max(1.0 * D, 1.5 * SG if len(secs) <= 3 else 0)); b.axhline(0, color="#bbb", lw=0.5); b.set_xlabel("Hours from mid-transit"); b.legend(frameon=False, fontsize=6.5, loc="lower left", ncol=1); b.set_title(f"depth {C['depth_ppt']:.1f} ppt, {C['n_epochs_measured']} epochs", fontsize=9, loc="left")
for k, sec in enumerate(secs):
    c = fig.add_subplot(gs[2 + k]); d = z[f"diff_{sec}"]; xy = z[f"xy_{sec}"]; c.imshow(d, origin="lower", cmap="Greys", interpolation="nearest")
    c.plot(xy[0], xy[1], "+", color="#C0504D", ms=9, mew=1.3); c.plot(xy[2], xy[3], "x", color="#3F5E7D", ms=6, mew=1.2); c.set_xticks([]); c.set_yticks([])
    for sp in c.spines.values(): sp.set_visible(False)
    c.set_title(f"difference image, s{sec}\noffset {C['difference_image'][str(sec)]['offset_arcsec']}\"", fontsize=8)
fig.savefig(outp, dpi=110, bbox_inches="tight"); print("wrote", outp)
