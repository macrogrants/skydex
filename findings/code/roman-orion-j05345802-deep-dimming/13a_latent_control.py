"""Positive control of the latent-image test, and a measurement of how often latents are catalogued in this field.
For ns random detector-exposures k and every bright 2MASS star on them, take the detector pixel (x, y) of the star in k
and look at the SAME pixel in the next exposure on that detector (k+1, within 120 min, any filter): is a source
catalogued within 3 px there?  The same question at pixels displaced by (+60, -45) and (-45, +60) px gives the chance rate.
usage: 13a_latent_control.py <field> [hmax=11] [nstars=400]"""
import sys, os, re, functools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import pandas as pd, arch
field = sys.argv[1]; hmax = float(sys.argv[2]) if len(sys.argv) > 2 else 11.0; ns = int(sys.argv[3]) if len(sys.argv) > 3 else 400
z = dict(np.load(os.path.join(W, "master", field + "_wcsfit.npz"), allow_pickle=True))
det = np.array([int(re.search(r"wfi(\d+)", f).group(1)) for f in z["fname"]])
T = arch.load(field, "tmass"); T = T[np.isfinite(T.m_H)]
def pix(k, ra, dec):
    u = (np.atleast_1d(ra) - z["rc"][k]) * np.cos(np.radians(z["dc"][k])) * 20.0; v = (np.atleast_1d(dec) - z["dc"][k]) * 20.0
    A = np.array([u ** a * v ** b for a in range(4) for b in range(4 - a)]).T
    return A @ z["cx"][k], A @ z["cy"][k]
@functools.lru_cache(maxsize=48)
def cat(fname):
    c = pd.read_parquet(os.path.join(W, "l4", field, fname + ".parquet"), columns=["x_psf", "y_psf", "x_centroid", "y_centroid", "psf_flux", "aper04_flux", "fwhm"])
    return (np.where(np.isfinite(c.x_psf.values), c.x_psf.values, c.x_centroid.values), np.where(np.isfinite(c.y_psf.values), c.y_psf.values, c.y_centroid.values),
            np.fmax(c.psf_flux.values.astype(float), c.aper04_flux.values.astype(float)), c.fwhm.values.astype(float))
rng = np.random.default_rng(3); rows = []
from scipy.spatial import cKDTree
BINS = ((0, 8), (8, 10), (10, hmax), (hmax, hmax + 1.5), (hmax + 1.5, hmax + 3.0))
T = T[T.m_H < hmax + 3.0]
for k in rng.choice(len(z["fname"]), min(ns, len(z["fname"])), replace=False):      # ns random detector-exposures
    nxt = np.flatnonzero((det == det[k]) & (z["mjd"] > z["mjd"][k] + 1e-6) & (z["mjd"] < z["mjd"][k] + 120 / 1440.0))
    if not len(nxt): continue
    p = nxt[np.argmin(z["mjd"][nxt])]
    near = (np.abs(T.dec.values - z["dc"][k]) < 0.09) & (np.abs((T.ra.values - z["rc"][k]) * np.cos(np.radians(z["dc"][k]))) < 0.09)
    S = T[near]
    if not len(S): continue
    x, y = pix(k, S.ra.values, S.dec.values); sx, sy = pix(p, S.ra.values, S.dec.values)
    cx, cy, cf, cw = cat(z["fname"][p]); g = np.isfinite(cx) & np.isfinite(cy); tr = cKDTree(np.c_[cx, cy][g]); cfv = cf[g]
    for n in range(len(S)):
        if not (100 < x[n] < 3990 and 100 < y[n] < 3990) or np.hypot(sx[n] - x[n], sy[n] - y[n]) < 20: continue
        H = S.m_H.values[n]; o = dict(bin=next("%g-%g" % b for b in BINS if b[0] <= H < b[1]), H=H, filt=z["filt"][k], nfilt=z["filt"][p], dt=(z["mjd"][p] - z["mjd"][k]) * 1440)
        for nm, (dx, dy) in (("lat", (0, 0)), ("c1", (60, -45)), ("c2", (-45, 60))):
            d, j = tr.query([x[n] + dx, y[n] + dy]); o[nm] = bool(d < 3.0); o[nm + "_ab"] = float(ab(cfv[j])) if o[nm] and cfv[j] > 0 else np.nan
        rows.append(o)
O = pd.DataFrame(rows); O.to_csv(os.path.join(W, "cand", field + "_latent_control.csv"), index=False)
for b, g in sorted(O.groupby("bin", sort=False), key=lambda t: float(t[0].split("-")[0])):
    print("2MASS H %-8s star-exposure pairs %5d : source at the latent pixel in the next exposure %.3f ; at displaced pixels %.3f, %.3f ; median AB of latent-pixel sources %.2f ; median (AB - H) %.2f"
          % (b, len(g), g.lat.mean(), g.c1.mean(), g.c2.mean(), g.lat_ab.median(), (g.lat_ab - g.H).median()))
