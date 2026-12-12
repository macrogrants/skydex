"""Channel A, post-hoc (amendment A13): is the survivor's own Roman image point-like? Growth ratio g = F(1.2")/F(0.6")
(local sky from the 3-4.5 arcsec annulus) for each survivor with an unsaturated core, compared with the same ratio for
field point sources in the Roman stamps of the excess sample (L4 catalogue sources 8-13 arcsec from the stamp centre,
AB 17-20, no other catalogue source within 3 arcsec). The stellar locus is the mode of the field distribution, its
width the robust scatter of the values below the mode. P4 = g above mode + 3 sigma in every available exposure.
Output: survivors_growth.csv, growth_reference.csv"""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, "code/dyson"); from a_lib import *
RO = OUT + "/roman"
def g(d, x, y, sc):
    yy, xx = np.mgrid[:d.shape[0], :d.shape[1]]; r = np.hypot(xx - x, yy - y) / sc; a = d[(r > 3) & (r < 4.5)]; a = a[np.isfinite(a)]
    if len(a) < 100 or not np.isfinite(d[r <= 1.2]).all(): return np.nan, np.nan
    sky = np.median(a); f = lambda R: float(((d - sky)[r <= R]).sum()); return (f(1.2) / f(0.6), f(0.6)) if f(0.6) > 0 else (np.nan, np.nan)
ids = sorted(x[:-11] for x in os.listdir(RO) if x.endswith("_stamps.npz")); rng = np.random.default_rng(3); ref = []
for cid in ids:
    z = np.load(RO + "/%s_stamps.npz" % cid); N = pd.read_csv(RO + "/%s_neighbours.csv" % cid); N = N[np.isfinite(N.sep)]
    for t in sorted({q[:-5] for q in z.files if q.endswith("_data")}):
        n = N[N.exp == t[:25]] if "exp" in N else N; n = n[(n.det.astype(int) == int(t[29:31]))] if "det" in n else n
        if not len(n): continue
        d = z[t + "_data"].astype(float); d[(z[t + "_dq"] & 1) > 0] = np.nan; x0, y0 = z[t + "_xy"]; no, ea = z[t + "_north"], z[t + "_east"]; sc = float(np.hypot(*no)); dE = (n.sep * np.sin(np.radians(n.pa))).values; dN = (n.sep * np.cos(np.radians(n.pa))).values
        for i in np.where((n.sep.values > 8) & (n.sep.values < 13) & (n.ab.values > 17) & (n.ab.values < 20))[0]:
            if np.sort(np.hypot(dE - dE[i], dN - dN[i]))[1:2].min(initial=99) < 3: continue
            gg, f = g(d, x0 + dE[i] * ea[0] + dN[i] * no[0], y0 + dE[i] * ea[1] + dN[i] * no[1], sc)
            if np.isfinite(gg): ref.append(dict(id=cid, exp=t, ab=float(n.ab.values[i]), g=gg, filt=t[-4:]))
R = pd.DataFrame(ref); R.to_csv(OUT + "/growth_reference.csv", index=False); q = R[(R.filt == "f146") & (R.g > 0.9) & (R.g < 1.6)]; h, e = np.histogram(q.g, bins=np.arange(0.9, 1.6001, 0.01)); hs = np.convolve(h, [1, 2, 3, 2, 1], mode="same"); mode = float(e[np.argmax(hs)] + 0.005); lo = q.g[q.g < mode]; sg = float(1.4826 * np.median(mode - lo))
print("reference point sources (F146): n=%d, mode %.3f, sigma(lower side) %.3f, P4 threshold %.3f; fraction of field sources above it %.2f" % (len(q), mode, sg, mode + 3 * sg, (q.g > mode + 3 * sg).mean()))
V = pd.read_csv(OUT + "/survivor_ids.csv", dtype={"id": str}); X = pd.read_csv(OUT + "/excess_main.csv", dtype={"source_id": str}).set_index("source_id"); rows = []
for v in V.itertuples():
    z = np.load(RO + "/%s_stamps.npz" % v.id); gs = []; sat = False
    for t in sorted({q[:-5] for q in z.files if q.endswith("_data")}):
        d = z[t + "_data"].astype(float); bad = (z[t + "_dq"] & 1) > 0; x0, y0 = z[t + "_xy"]; sc = float(np.hypot(*z[t + "_north"])); yy, xx = np.mgrid[:d.shape[0], :d.shape[1]]
        if bad[np.hypot(xx - x0, yy - y0) / sc < 0.6].any() or not t.endswith("f146"): sat = sat or t.endswith("f146"); continue
        gs.append(g(d, x0, y0, sc)[0])
    rows.append(dict(id=v.id, G=X.phot_g_mean_mag[v.id], n_exp_used=len(gs), g_min=min(gs) if gs else np.nan, g_max=max(gs) if gs else np.nan, saturated=sat and not gs, P4=bool(gs and min(gs) > mode + 3 * sg), P4_sigma=(min(gs) - mode) / sg if gs else np.nan))
S = pd.DataFrame(rows).sort_values("G"); S.to_csv(OUT + "/survivors_growth.csv", index=False); print(S.round(3).to_string(index=False))
