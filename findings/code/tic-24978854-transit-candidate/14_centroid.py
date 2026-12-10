"""D9 step 14: where on the sky is the dip? For each sector: flux-weighted centroid (5x5 pixels on the target pixel) of
the difference image minus the same centroid of the out-of-transit image, converted to arcsec East/North with the
local WCS Jacobian taken from a 5x5-pixel TESSCut cutout (small download, deleted). The per-sector vectors are then
averaged; neighbours' positions are given in the same frame. A control at phase +0.37 is processed identically.
Usage: 14_centroid.py <tic> <ra> <dec> <P> <t0> <dur> <sectors> [nb_dE,nb_dN ...]"""
import sys, os, shutil, json, numpy as np, warnings
warnings.filterwarnings("ignore")
import d9lib
from astroquery.mast import Tesscut
from astropy.coordinates import SkyCoord
from astropy.io import fits
from astropy.wcs import WCS
tic, ra, dec, P, t0, dur = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6]); secs = [int(x) for x in sys.argv[7].split(",")]
c = SkyCoord(ra, dec, unit="deg"); cd = np.cos(np.radians(dec)); out = {}
def cen(img, xi, yi):
    yy, xx = np.mgrid[yi - 2:yi + 3, xi - 2:xi + 3]; s = np.clip(img[yi - 2:yi + 3, xi - 2:xi + 3], 0, None); return np.array([(s * xx).sum() / s.sum(), (s * yy).sum() / s.sum()])
for s in secs:
    d = f"cube/tmpw_{tic}_{s}"; os.makedirs(d, exist_ok=True)
    try:
        man = Tesscut.download_cutouts(coordinates=c, size=5, sector=s, path=d)
        with fits.open(str(man["Local Path"][0])) as h: w = WCS(h[2].header); x0, y0 = [float(v) for v in w.all_world2pix(ra, dec, 0)]
        J = np.zeros((2, 2))                                   # d(East, North arcsec) / d(x, y pixel)
        for k, (dx, dy) in enumerate(((1, 0), (0, 1))):
            a, b = w.all_pix2world(x0 + dx, y0 + dy, 0); J[:, k] = [(float(a) - ra) * cd * 3600, (float(b) - dec) * 3600]
    finally: shutil.rmtree(d, ignore_errors=True)
    z = np.load(f"cube/{tic}_s{s}.npz"); t, F, xy = z["t"], z["F"].astype(float), z["xy"]; xi, yi = int(round(float(xy[0]))), int(round(float(xy[1]))); o = {}
    for nm, sh in (("transit", 0.0), ("control", 0.37)):
        r = d9lib.diffimage(t, F, xy, P, t0 + sh * P, dur)
        if r is None: continue
        m = r["mean"] - np.median(r["mean"]); v = J @ (cen(r["diff"], xi, yi) - cen(m, xi, yi)); o[nm] = [round(float(v[0]), 1), round(float(v[1]), 1)]
    o["J"] = [[round(float(J[0, 0]), 3), round(float(J[0, 1]), 3)], [round(float(J[1, 0]), 3), round(float(J[1, 1]), 3)]]; o["pixel_scale_arcsec"] = round(float(np.sqrt(abs(np.linalg.det(J)))), 2); out[s] = o; print(s, o, flush=True)
for nm in ("transit", "control"):
    V = np.array([out[s][nm] for s in secs if nm in out[s]]); mu = V.mean(axis=0); se = V.std(axis=0, ddof=1) / np.sqrt(len(V)) if len(V) > 1 else np.array([np.nan, np.nan])
    out["mean_" + nm] = dict(dE=round(float(mu[0]), 1), dN=round(float(mu[1]), 1), se_E=round(float(se[0]), 1), se_N=round(float(se[1]), 1), n=len(V)); print(nm, out["mean_" + nm])
json.dump(out, open(f"centroid_{tic}.json", "w"), indent=0)
