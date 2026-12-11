"""Derived measurements for a stationary candidate from its catalogue dossier (09) : intra-epoch motion between the two
visits, offset from the nearest galaxy centroid with uncertainty, and bright stars nearby (spike/ghost context).
usage: 16_t03_measurements.py <field> <id> <ra> <dec>  -> work/transients/<field>/measure_<id>.txt"""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tlib
field, cid, ra, dec = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]); out = "work/transients/%s" % field
d = pd.read_csv("%s/dossier_%s_rows.csv" % (out, cid)); L = []
P = lambda *a: (print(*a), L.append(" ".join(str(x) for x in a)))
s = d[d.sep < 0.3].copy(); s["ex"] = np.hypot(s.ra_psf_err, 0.008); s["ey"] = np.hypot(s.dec_psf_err, 0.008)   # 8 mas WCS-fit rms added in quadrature
def wm(v, e): w = 1 / e ** 2; return (v * w).sum() / w.sum(), w.sum() ** -0.5
P("== intra-epoch motion (catalogue psf positions, per visit, all filters)")
res = {}
for (ep, half), g in s.groupby(["epoch", "half"]):
    x, sx = wm(g.dxi, g.ex); y, sy = wm(g.deta, g.ey); res[(ep, half)] = (x, sx, y, sy, g.mjd.mean())
    P("  %s%s: n=%d  dxi=%.4f+-%.4f  deta=%.4f+-%.4f arcsec  <mjd>=%.4f  scatter(dxi,deta)=%.4f,%.4f" % (ep, half, len(g), x, sx, y, sy, g.mjd.mean(), g.dxi.std(), g.deta.std()))
ks = sorted(res)
if len(ks) >= 2:
    a, b = res[ks[0]], res[ks[-1]]; dt = (b[4] - a[4]) * 24
    dx, dy = b[0] - a[0], b[2] - a[2]; ex, ey = np.hypot(a[1], b[1]), np.hypot(a[3], b[3])
    P("  shift %s%s -> %s%s over %.2f h: (%.4f+-%.4f, %.4f+-%.4f) arcsec  => rate (%.2e+-%.1e, %.2e+-%.1e) arcsec/h; |rate| < %.1e arcsec/h (2-sigma)" % (
        *ks[0], *ks[-1], dt, dx, ex, dy, ey, dx / dt, ex / dt, dy / dt, ey / dt, (np.hypot(dx, dy) + 2 * np.hypot(ex, ey)) / dt))
P("== nearest catalogued neighbours (median centroid over exposures; offset = neighbour - candidate)")
nb = d[(d.sep_c >= 0.3) & (d.sep_c < 4)].copy(); nb["kx"] = (nb.dxi_c / 0.3).round(); nb["ky"] = (nb.deta_c / 0.3).round()
# candidate mean position offset (all detections)
cx, scx = wm(s.dxi, s.ex); cy, scy = wm(s.deta, s.ey)
for (kx, ky), g in nb.groupby(["kx", "ky"]):
    if len(g) < 3: continue        # (first version required 8 rows; lowered so that faint neighbours seen in few exposures are listed)
    ox, oy = g.dxi_c.median() - cx, g.deta_c.median() - cy
    eox = np.hypot(1.2533 * g.dxi_c.std() / np.sqrt(len(g)), scx); eoy = np.hypot(1.2533 * g.deta_c.std() / np.sqrt(len(g)), scy)
    off = np.hypot(ox, oy); eoff = np.hypot(ox * eox, oy * eoy) / off
    P("  neighbour at RA %.6f Dec %.6f: n_rows=%d  offset = %.3f +- %.3f arcsec (dE=%.3f, dN=%.3f); PA(cand->nbr)=%.0f deg" % (g.ra.median(), g.dec.median(), len(g), off, eoff, ox, oy, np.degrees(np.arctan2(ox, oy)) % 360))
    for f, h in g.groupby("filt"):
        k = h.kron_flux.median(); P("      %s: kron %.0f nJy (AB %.2f), fwhm %.2f arcsec, semimajor %.2f arcsec, is_extended in %d/%d rows" % (f, k, tlib.abmag(k), h.fwhm.median(), h.semimajor.median(), h.is_extended.sum(), len(h)))
P("== Gaia DR3 stars within 120 arcsec (spike / ghost context)")
g = pd.read_csv(out + "/gaia.csv"); g["sep"] = 3600 * np.hypot((g.RA_ICRS - ra) * np.cos(np.radians(dec)), g.DE_ICRS - dec)
for r in g[g.sep < 120].sort_values("sep").itertuples(): P("  G=%.2f at %.1f arcsec" % (r.Gmag, r.sep))
b = g[g.Gmag < 12].sort_values("sep").head(3)
for r in b.itertuples(): P("  nearest G<12 star: G=%.2f at %.0f arcsec" % (r.Gmag, r.sep))
open("%s/measure_%s.txt" % (out, cid), "w").write("\n".join(L) + "\n")
