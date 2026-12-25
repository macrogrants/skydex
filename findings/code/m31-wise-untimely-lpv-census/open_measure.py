"""Measure census stars in every downloaded WFCAM open-time catalogue. Aperture 3 (1" radius), each detector tied to 2MASS.
Out: samenight/measurements.csv (one row per star, frame) and samenight/detectors.csv (zero-point quality)."""
import sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from pathlib import Path
from astropy.io import fits
from scipy.spatial import cKDTree
from concurrent.futures import ProcessPoolExecutor
xyz = lambda r, d: np.c_[np.cos(np.radians(d)) * np.cos(np.radians(r)), np.cos(np.radians(d)) * np.sin(np.radians(r)), np.sin(np.radians(d))]
AS = np.radians(1/3600)
def load():
    c = pd.read_csv("samenight/targets.csv"); t = pd.read_csv("cache/jhk/twomass_cal.csv"); t = t[t.k_m > 12.2]
    t["J"] = t.j_m - .065 * (t.j_m - t.h_m); t["H"] = t.h_m + .070 * (t.j_m - t.h_m) - .030; t["K"] = t.k_m + .010 * (t.j_m - t.k_m); return c, t
def one(p):
    global G
    try: G
    except NameError: c, t = load(); G = (c, xyz(c.ra, c.dec), t, xyz(t.ra, t.dec))
    c, cx, t, tx = G; M, D = [], []
    try: h = fits.open(p, memmap=False)
    except Exception as e: return M, [(p.stem, -1, str(e)[:40])]
    for n in range(1, len(h)):
        x, d = h[n].header, h[n].data; band = str(x.get("FILTER", "")).strip()
        if band not in "JHK" or d is None or len(d) < 20: continue
        f = np.asarray(d["Aper_flux_3"], float); ok = f > 0
        ra, de = np.degrees(np.asarray(d["RA"], float))[ok], np.degrees(np.asarray(d["DEC"], float))[ok]; f = f[ok]; e = np.asarray(d["Aper_flux_3_err"], float)[ok]; cl = np.asarray(d["Classification"], float)[ok]
        m = x["MAGZPT"] - 2.5 * np.log10(f / x["EXP_TIME"]) - x["APCOR3"]; T = cKDTree(xyz(ra, de)); cen = xyz(ra.mean(), de.mean())[0]
        k = np.where(np.linalg.norm(tx - cen, axis=1) < np.radians(.2))[0]; s, i = T.query(tx[k]); g = s < 1 * AS; z = t[band].to_numpy()[k][g] - m[i[g]]
        w = np.ones(len(z), bool)
        for _ in range(5):
            if w.sum() < 5: break
            w = abs(z - np.median(z[w])) < max(3 * 1.4826 * np.median(abs(z[w] - np.median(z[w]))), .03)
        nz = int(w.sum()); zp = np.median(z[w]) if nz else np.nan; sc = np.std(z[w]) if nz else np.nan
        D.append((p.stem, n, band, x["MJD-OBS"], nz, zp, sc, x.get("SEEING"), len(f)))
        if nz < 8: continue
        for q in np.where(np.linalg.norm(cx - cen, axis=1) < np.radians(.2))[0]:
            j = T.query_ball_point(cx[q], 2.5 * AS)
            if not j: continue
            r = np.linalg.norm(T.data[j] - cx[q], axis=1) / AS; o = np.argsort(r); b = j[o[0]]
            if r[o[0]] > .6: continue
            r2 = min([np.linalg.norm(T.data[b] - T.data[jj]) / AS for jj in j if jj != b], default=9)
            M.append((int(c.cid.iloc[q]), p.stem, n, band, x["MJD-OBS"], m[b] + zp, 1.0857 * e[b] / f[b], sc / nz ** .5, r[o[0]], r2, cl[b]))
    return M, D
if __name__ == "__main__":
    F = sorted(Path("cache/jhk/cats").glob("*.fits")); F = F[::int(sys.argv[1])] if len(sys.argv) > 1 else F
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(one, F, chunksize=8))
    M = pd.DataFrame([a for r in R for a in r[0]], columns=["cid", "mfid", "ext", "band", "mjd", "mag", "err", "zperr", "sep", "sep2", "cls"])
    D = pd.DataFrame([a for r in R for a in r[1]], columns=["mfid", "ext", "band", "mjd", "n2m", "zp", "sc", "seeing", "nsrc"][:len(R[0][1][0])])
    M.to_csv("samenight/measurements.csv", index=False); D.to_csv("samenight/detectors.csv", index=False)
    print(len(F), "files", len(D), "detectors | zero point vs header:", D.groupby("band").zp.describe()[["count", "50%", "std"]].round(3).to_string(), "\nscatter", D.sc.median().round(3), "calibrators per detector", D.n2m.median(), "min", D.n2m.min()); print("stars measured", M.cid.nunique(), "rows", len(M), "median err", M.groupby("band").err.median().round(3).to_dict())
