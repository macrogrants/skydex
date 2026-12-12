"""Empirical accuracy of the pipeline WCS (gwcs) of single calibrated Roman L2 exposures: centroids of isolated,
unsaturated Gaia DR3 stars compared with the gwcs prediction at the Gaia position moved to the exposure epoch.

Run for (a) one Carina exposure of program 1059 as a control of the method and (b) the Orion reference exposure of
program 1083 whose detector pixel coordinates are quoted in the Orion tables.

Inputs : gaia_all.parquet / gaia_orion.parquet, l2 index files, images/l2wcs/
Outputs: work/trapezium/l2_wcs_check.json (per exposure: n, median dx, dy, robust sd per axis, rms about the median)
Run    : nice -n 19 ionice -c3 .venv/bin/python code/trapezium/21_l2_wcs_check.py
"""
import os, sys, json, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from quartets import *
import l2cut
from astropy.time import Time

EXPOSURES = [("carina", 1059, "r0105901001001007001_0001_wfi05_f213"), ("carina", 1059, "r0105901001001001001_0001_wfi05_f062"),
             ("orion", 1083, "r0108303005001001002_0002_wfi16_f213"), ("orion", 1083, "r0108303005001002007_0002_wfi16_f062")]


def check(g, prog, file, nmax=40, seed=1):
    d = l2cut.index(prog); e = d[d.file == file].iloc[0]
    w = l2cut.detector_wcs(file)
    P = e.poly; ra0, dec0 = P[:, 0].mean(), P[:, 1].mean()
    X, Y = local_xy(g.ra.values, g.dec.values, ra0, dec0)
    m = (np.hypot(X, Y) < 150) & (g.phot_g_mean_mag.values > 17.5) & (g.phot_g_mean_mag.values < 19.5) & g.pmra.notna().values
    from scipy.spatial import cKDTree
    tr = cKDTree(np.c_[X, Y]); idx = np.flatnonzero(m)
    nn = tr.query(np.c_[X[idx], Y[idx]], k=2)[0][:, 1]
    idx = idx[nn > 3.0]
    rng = np.random.default_rng(seed); rng.shuffle(idx)
    ep = Time(e.start).jyear
    rae, dece = propagate(g.ra.values[idx], g.dec.values[idx], g.pmra.values[idx], g.pmdec.values[idx], ep - EPOCH_GAIA)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        x, y = w.invert(rae, dece)
    res = []
    for k in range(len(idx)):
        if not (60 < x[k] < 4028 and 60 < y[k] < 4028): continue
        c = l2cut.fetch_cutout(e.key_cal, x[k], y[k], 7, want_dq=False)
        dd = c["data"]
        if not np.isfinite(dd).all(): continue
        edge = np.r_[dd[0], dd[-1], dd[:, 0], dd[:, -1]]
        s_ = np.clip(dd - np.median(edge), 0, None)
        if s_[5:10, 5:10].max() < 8 * np.std(edge): continue
        yy, xx = np.mgrid[-7:8, -7:8]; mx_, my_ = 0.0, 0.0
        for it in range(12):
            wt = np.exp(-((xx - mx_) ** 2 + (yy - my_) ** 2) / (2 * 1.5 ** 2)) * s_
            mx_, my_ = (wt * xx).sum() / wt.sum(), (wt * yy).sum() / wt.sum()
        res.append((mx_ - (x[k] - round(x[k])), my_ - (y[k] - round(y[k]))))
        if len(res) >= nmax: break
    res = np.array(res); dx, dy = res[:, 0], res[:, 1]
    ok = np.hypot(dx - np.median(dx), dy - np.median(dy)) < 1.5
    sd = lambda v: float(1.4826 * np.median(np.abs(v - np.median(v))))
    return dict(file=file, n=int(ok.sum()), n_measured=int(len(res)), median_dx_px=float(np.median(dx[ok])), median_dy_px=float(np.median(dy[ok])),
                robust_sd_x_px=sd(dx[ok]), robust_sd_y_px=sd(dy[ok]), rms_about_median_px=float(np.sqrt(np.mean((dx[ok] - np.median(dx[ok])) ** 2 + (dy[ok] - np.median(dy[ok])) ** 2))))


out = []
G = {"carina": pd.read_parquet(os.path.join(W, "gaia_all.parquet")), "orion": pd.read_parquet(os.path.join(W, "gaia_orion.parquet"))}
for field, prog, file in EXPOSURES:
    r = check(G[field], prog, file); r["field"] = field; out.append(r)
    print(r, flush=True)
json.dump(out, open(os.path.join(W, "l2_wcs_check.json"), "w"), indent=1)
