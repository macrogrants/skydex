"""Channel A: contact sheets of the survivors for visual inspection. Per star: the Roman stamp (first exposure), zoom
+-7 arcsec, asinh stretch scaled to the sky noise; circle = 6 arcsec; N (blue) and E (green) arrows. Second sheet: the
same with the azimuthal median profile removed. usage: a22_survivor_sheet.py <ids.csv> <out_prefix>"""
import sys, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0, "code/dyson"); from a_lib import *
V = pd.read_csv(sys.argv[1], dtype={"id": str}); X = pd.read_csv(OUT + "/excess_main.csv", dtype={"source_id": str}).set_index("source_id"); V = V.assign(G=X.phot_g_mean_mag.reindex(V.id).values).sort_values("G"); n = len(V); nc = 6; nr = int(np.ceil(n / nc))
for kind in ("raw", "resid"):
    fig, ax = plt.subplots(nr, nc, figsize=(3 * nc, 3.15 * nr)); ax = np.atleast_2d(ax)
    for a in ax.ravel(): a.axis("off")
    for k, v in enumerate(V.itertuples()):
        z = np.load(OUT + "/roman/%s_stamps.npz" % v.id); t = sorted({q[:-5] for q in z.files if q.endswith("_data")})[0]; d = z[t + "_data"].astype(float); x0, y0 = z[t + "_xy"]; no, ea = z[t + "_north"], z[t + "_east"]; sc = float(np.hypot(*no))
        yy, xx = np.mgrid[:d.shape[0], :d.shape[1]]; r = np.hypot(xx - x0, yy - y0)
        if kind == "resid":
            kk = np.round(r).astype(int); med = np.zeros(kk.max() + 1)
            for i in range(kk.max() + 1):
                q = d[kk == i]; q = q[np.isfinite(q)]; med[i] = np.median(q) if len(q) else 0
            d = d - med[kk]
        far = d[(r > 10 * sc) & np.isfinite(d)]; bg = np.median(far); s = 1.4826 * np.median(np.abs(far - bg)); a = ax.ravel()[k]; h = 7 * sc
        a.imshow(np.arcsinh((d - bg) / (3 * s)), origin="lower", cmap="gray_r", vmin=-1, vmax=5 if kind == "raw" else 3.5); a.set_xlim(x0 - h, x0 + h); a.set_ylim(y0 - h, y0 + h)
        th = np.linspace(0, 2 * np.pi, 200); a.plot(x0 + 6 * sc * np.cos(th), y0 + 6 * sc * np.sin(th), color="orange", lw=0.6)
        a.plot([x0 - 0.8 * h, x0 - 0.8 * h + 1.5 * no[0]], [y0 - 0.8 * h, y0 - 0.8 * h + 1.5 * no[1]], color="blue", lw=1.5); a.plot([x0 - 0.8 * h, x0 - 0.8 * h + 1.5 * ea[0]], [y0 - 0.8 * h, y0 - 0.8 * h + 1.5 * ea[1]], color="green", lw=1.5)
        a.set_title("%d  %s\nG=%.1f R3=%.1f %s" % (k + 1, v.id, v.G, X.R3[v.id], t[-9:]), fontsize=7)
    fig.tight_layout(); fig.savefig("%s_%s.png" % (sys.argv[2], kind), dpi=70); plt.close(fig)
print("wrote", sys.argv[2])
