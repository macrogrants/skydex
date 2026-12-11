"""Stand-alone reproduction of the orbit detection for one Gaia DR4 source (numpy/scipy/astropy/requests only).
1. Downloads the source's DR4 epoch astrometry from the Gaia archive DataLink service (public, ~1 min), or,
   with --cached, uses per_transit_abscissae.csv next to this script.
2. Rebuilds per-transit along-scan abscissae (AF CCDs, ccd_proc_flags in {0, 8192}, 3-sigma MAD clip,
   inverse-variance mean) exactly as in the search pipeline.
3. Fits the 5-parameter single-star model and the 12-parameter (5 + P, e, tp + Thiele-Innes A,B,F,G) orbit
   model, each with a free jitter term, and prints D = 2 dlnL, P, e, a0 and the scan-angle-harmonic test.
Usage: python3 reproduce.py [--cached]"""
import sys, os, io, zipfile, numpy as np
from scipy.optimize import minimize, minimize_scalar
HERE = os.path.dirname(os.path.abspath(__file__))
import json
A = json.load(open(os.path.join(HERE, "audit.json")))
SOURCE_ID = A["source_id"]; B = A["best"]
J2017_5_FROM_J2010 = (2457936.875 - 2455197.5)

def fetch_epoch(sid):
    import requests
    from astropy.io.votable import parse
    r = requests.post("https://gea.esac.esa.int/data-server/data", timeout=1800,
                      data=dict(RETRIEVAL_TYPE="EPOCH_ASTROMETRY", ID=str(sid), FORMAT="votable",
                                DATA_STRUCTURE="DATAMODEL_GAIA", RELEASE="Gaia DR4", USE_ZIP_ALWAYS="true"))
    z = zipfile.ZipFile(io.BytesIO(r.content))
    return parse(io.BytesIO(z.read(z.namelist()[0]))).get_first_table().to_table()

def per_transit(t):
    rows = []
    for k in range(len(t)):
        w = np.ma.filled(np.ma.asarray(t["centroid_pos_al"][k], float), np.nan)[1:10]
        ew = np.ma.filled(np.ma.asarray(t["centroid_pos_error_al"][k], float), np.nan)[1:10]
        fl = np.ma.filled(np.ma.asarray(t["ccd_proc_flags"][k], int), -1)[1:10]
        th = np.ma.filled(np.ma.asarray(t["scan_pos_angle"][k], float), np.nan)[1:10]
        tt = np.ma.filled(np.ma.asarray(t["obs_time_tcb"][k], float), np.nan)[1:10]
        m = np.isfinite(w) & np.isfinite(ew) & (ew > 0) & np.isin(fl, [0, 8192])
        if m.sum() < 5: continue
        med = np.median(w[m]); mad = 1.4826 * np.median(np.abs(w[m] - med))
        m &= np.abs(w - med) <= 3 * max(mad, 1e-6)
        if m.sum() < 5: continue
        wt = 1 / ew[m] ** 2; wm = np.sum(w[m] * wt) / wt.sum()
        sig = max(np.sqrt(1 / wt.sum()), np.std(w[m]) / np.sqrt(m.sum()))
        tb = (np.nanmean(tt[m]) + float(t["obs_time_bary_corr"][k])) / 86400e9 - J2017_5_FROM_J2010
        ang = np.radians(th[m]); thm = np.arctan2(np.mean(np.sin(ang)), np.mean(np.cos(ang)))
        rows.append((tb, wm, sig, thm, float(t["parallax_factor_al"][k])))
    return np.array(rows).T

def design(t, th, pf, orbit=None):
    s, c = np.sin(th), np.cos(th); cols = [s, c, t / 365.25 * s, t / 365.25 * c, pf]
    if orbit is not None:
        P, e, tp = orbit; M = 2 * np.pi * (t - tp) / P; E = M.copy()
        for _ in range(50): E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
        X, Y = np.cos(E) - e, np.sqrt(1 - e * e) * np.sin(E)
        cols += [X * c, X * s, Y * c, Y * s]
    return np.column_stack(cols)

def lnL(M, y, sig):
    def nl(ls):
        v = sig ** 2 + np.exp(2 * ls); wt = 1 / v
        x = np.linalg.solve((M * wt[:, None]).T @ M, (M * wt[:, None]).T @ y); r = y - M @ x
        return 0.5 * np.sum(r ** 2 * wt + np.log(2 * np.pi * v))
    r = minimize_scalar(nl, bounds=(-12, 2), method="bounded")
    return -r.fun, np.exp(r.x)

if __name__ == "__main__":
    if "--cached" in sys.argv:
        import pandas as pd
        d = pd.read_csv(os.path.join(HERE, "per_transit_abscissae.csv")).values.T; t, w, s, th, pf = d
    else:
        t, w, s, th, pf = per_transit(fetch_epoch(SOURCE_ID))
    l0, s0 = lnL(design(t, th, pf), w, s)
    best = None
    for st in [(B["P"], B["e"], B["tp"]), (B["P"], 0.05, B["tp"])]:
        f = lambda q: -lnL(design(t, th, pf, q), w, s)[0] if (q[0] > 0.5 and 0 <= q[1] < 0.95) else 1e30
        r = minimize(f, st, method="Nelder-Mead", options=dict(xatol=1e-6, fatol=1e-6, maxiter=4000))
        if best is None or r.fun < best.fun: best = r
    P, e, tp = best.x; l1, s1 = lnL(design(t, th, pf, (P, e, tp)), w, s)
    M = design(t, th, pf, (P, e, tp)); wt = 1 / (s ** 2 + s1 ** 2)
    x = np.linalg.solve((M * wt[:, None]).T @ M, (M * wt[:, None]).T @ w); Ac, Bc, Fc, Gc = x[5:]
    u = (Ac ** 2 + Bc ** 2 + Fc ** 2 + Gc ** 2) / 2; v = Ac * Gc - Bc * Fc; a0 = np.sqrt(u + np.sqrt(u ** 2 - v ** 2))
    H = np.column_stack([np.cos(3 * th), np.sin(3 * th), np.cos(5 * th), np.sin(5 * th)])
    lH = lnL(np.hstack([design(t, th, pf), H]), w, s)[0]; lKH = lnL(np.hstack([M, H]), w, s)[0]
    print(f"source {SOURCE_ID}: n={len(t)} transits")
    print(f"D = 2 dlnL = {2*(l1-l0):.2f}   (pipeline: {A['D']:.2f})")
    print(f"P = {P:.2f} d, e = {e:.3f}, a0 = {a0:.4f} mas, parallax = {x[4]:.3f} mas, jitter {s0:.3f} -> {s1:.3f} mas")
    print(f"scan-angle harmonics alone: D = {2*(lH-l0):.2f}; orbit on top of harmonics: D = {2*(lKH-lH):.2f}")
