"""Moving-object measurement for a candidate: weighted linear fit of the catalogue psf positions versus time (all filters,
and each filter separately), then comparison of the measured rate with every known object returned by JPL sb_ident / SkyBoT
(07_crossmatch.py output; geocentric ephemerides, Roman is at L2 so positions can differ by up to ~2063"/Delta[au]).
usage: 20_moving_object.py <field> <id> <epoch>  -> work/transients/<field>/motion_<id>.txt"""
import sys, json, numpy as np, pandas as pd
field, cid, ep = sys.argv[1:4]; out = "work/transients/%s" % field; L = []
P = lambda *a: (print(*a), L.append(" ".join(str(x) for x in a)))
d = pd.read_csv("%s/dossier_%s_rows.csv" % (out, cid)); s = d[(d.sep < 0.6) & (d.epoch == ep)].sort_values("mjd")
def fit(g):
    t = (g.mjd.values - g.mjd.values.mean()) * 24; r = []
    for v, e in ((g.dxi.values, np.hypot(g.ra_psf_err.values, 0.008)), (g.deta.values, np.hypot(g.dec_psf_err.values, 0.008))):
        w = 1 / e ** 2; A = np.c_[np.ones_like(t), t]; C = np.linalg.inv((A.T * w) @ A); p = C @ (A.T * w) @ v
        r += [p[1], C[1, 1] ** 0.5, (((v - A @ p) / e) ** 2).sum()]
    return r
for name, g in [("all filters", s)] + [(f, h) for f, h in s.groupby("filt")]:
    if len(g) < 3: continue
    a = fit(g); tot = np.hypot(a[0], a[3]); etot = np.hypot(a[0] * a[1], a[3] * a[4]) / tot
    P("%s: n=%d over %.1f min: rate E %.3f+-%.3f, N %.3f+-%.3f arcsec/h; total %.3f+-%.3f arcsec/h, PA %.0f deg; chi2 = %.1f + %.1f for %d dof each" % (
        name, len(g), (g.mjd.max() - g.mjd.min()) * 1440, a[0], a[1], a[3], a[4], tot, etot, np.degrees(np.arctan2(a[0], a[3])) % 360, a[2], a[5], len(g) - 2))
    if name == "all filters": rE, rN = a[0], a[3]
try:
    x = json.load(open("%s/xmatch_%s.json" % (out, cid))); q = {k["service"]: k for k in x["candidates"][cid]["queries"]}
    k = q["jpl_sbident"]; P("JPL sb_ident: status %s, %d objects returned, %d stored, query time %s" % (k["status"], k.get("n", 0), len(k.get("result", [])), k["time"])); best = []
    for o in k.get("result", []):
        try: best.append((np.hypot(float(o['RA rate ("/h)']) - rE, float(o['Dec rate ("/h)']) - rN), float(o['Dist. from center Norm (")']), o["Object name"], o['RA rate ("/h)'], o['Dec rate ("/h)'], o["Visual magnitude (V)"]))
        except Exception: pass
    best.sort()
    P("  known objects ordered by rate difference from the measured rate (first 5): [rate diff arcsec/h, distance arcsec, name, RA rate, Dec rate, V]")
    for b in best[:5]: P("   ", "%.2f" % b[0], "%.0f" % b[1], *b[2:])
    P("  objects with rate difference < 3 arcsec/h: %d;  nearest object of any rate: %.0f arcsec" % (sum(b[0] < 3 for b in best), min(b[1] for b in best)))
    k = q["skybot"]; P("SkyBoT: status %s, %d objects returned, query time %s" % (k["status"], k.get("n", 0), k["time"])); nb = 0; dmin = 1e9
    for l in k.get("result", []):
        p = [z.strip() for z in l.split("|")]
        try: nb += np.hypot(float(p[8]) - rE, float(p[9]) - rN) < 3; dmin = min(dmin, float(p[7]))
        except Exception: pass
    P("  SkyBoT objects with rate difference < 3 arcsec/h: %d; nearest object of any rate: %.0f arcsec" % (nb, dmin))
except FileNotFoundError: P("no cross-match file yet")
open("%s/motion_%s.txt" % (out, cid), "w").write("\n".join(L) + "\n")
