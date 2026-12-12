"""Measure a star's position in Roman L2 calibrated frames (_cal.asdf pixels) against Gaia DR4 stars on the same detector.

For each frame:
  1. Take every Gaia DR4 star on the detector (bulk-store gaia_source files), move it to the frame's epoch with its
     Gaia proper motion and parallax (observer position from the frame's own ephemeris block), and predict its pixel
     with the frame's WCS.
  2. Measure each star's centre in the pixels three ways, independently of the pipeline's catalogue: (g) a
     least-squares fit of a pixel-integrated Gaussian, (w) an iterative Gaussian-windowed first moment, (e) a fit
     of the frame's own empirical point-spread function, built from its bright isolated stars on a grid four
     times finer than the pixels. Method (e) is the one that copes with a smeared frame, because every star in
     a frame shares the smear. The method reported first for a frame is the one with the smallest scatter among
     comparison stars; the target has no say in that choice.
  3. Fit the difference "Gaia position minus WCS position of the measured centre" as a smooth cubic function of
     pixel position, using comparison stars only (never the target), and take each star's residual with itself
     left out of the fit. A second, local version uses a linear fit to the 30 nearest comparison stars.
  4. The target's residual is the offset. Comparison stars of similar brightness give the ordinary scatter.

Usage: python roman_measure.py <gaia parquet dir> <out.json> <target source_id> <cal.asdf> [<cal.asdf> ...]
"""
import glob, json, math, os, sys, warnings
import numpy as np
import asdf
import pyarrow.dataset as ds
from astropy.time import Time
from scipy.interpolate import RectBivariateSpline
from scipy.optimize import least_squares
from scipy.special import erf
from scipy.stats import binned_statistic_2d

warnings.filterwarnings("ignore")
AU_KM = 149597870.7
J2017P5_JD = 2451545.0 + 17.5 * 365.25  # Gaia DR4 reference epoch, TCB
MAS = 3.6e6
COLS = ["source_id", "ra", "dec", "parallax", "pmra", "pmdec", "pmra_error", "pmdec_error", "parallax_error",
        "ruwe", "phot_g_mean_mag", "bp_rp", "ipd_frac_multi_peak"]
BAD = 1 | 2  # Roman DQ bits: do-not-use, saturated
JUMP = 4     # jump detected during the ramp fit
EDGE, HALF = 12, 5


def load_gaia(gdir, ra0, dec0, radius):
    d = ds.dataset(sorted(glob.glob(os.path.join(gdir, "*.parquet"))), format="parquet")
    f = (ds.field("dec") > dec0 - radius) & (ds.field("dec") < dec0 + radius) & \
        (ds.field("ra") > ra0 - radius / math.cos(math.radians(dec0))) & (ds.field("ra") < ra0 + radius / math.cos(math.radians(dec0)))
    t = d.to_table(columns=COLS, filter=f)
    return {c: t[c].to_numpy(zero_copy_only=False) for c in COLS}


def at_epoch(g, dt_yr, obs_au):
    """Gaia positions (deg) at the frame epoch: proper motion plus parallax seen from the observer."""
    a, d = np.radians(g["ra"]), np.radians(g["dec"])
    X, Y, Z = obs_au
    pa = X * np.sin(a) - Y * np.cos(a)                               # parallax factor in RA*
    pd_ = X * np.cos(a) * np.sin(d) + Y * np.sin(a) * np.sin(d) - Z * np.cos(d)  # parallax factor in Dec
    plx = np.nan_to_num(g["parallax"])
    dra = g["pmra"] * dt_yr + plx * pa
    ddec = g["pmdec"] * dt_yr + plx * pd_
    return g["ra"] + dra / MAS / np.cos(d), g["dec"] + ddec / MAS, pa, pd_


def gauss_model(p, xx, yy):
    x0, y0, flux, sx, sy, bg = p
    s2 = math.sqrt(2)
    gx = 0.5 * (erf((xx + 0.5 - x0) / (s2 * sx)) - erf((xx - 0.5 - x0) / (s2 * sx)))
    gy = 0.5 * (erf((yy + 0.5 - y0) / (s2 * sy)) - erf((yy - 0.5 - y0) / (s2 * sy)))
    return bg + flux * gx * gy


def measure(img, err, dq, xp, yp, extra_bad=None, need_core=True):
    """Return a dict of centroid measurements for the star predicted at pixel (xp, yp), or None.
    extra_bad: optional 11x11 boolean stamp of pixels to ignore as well (used to copy one star's bad-pixel
    pattern onto another); need_core=False allows a fit when some of the central 3x3 pixels are unusable."""
    ix, iy = int(round(xp)), int(round(yp))
    ny, nx = img.shape
    if not (EDGE + HALF <= ix < nx - EDGE - HALF and EDGE + HALF <= iy < ny - EDGE - HALF):
        return None
    big = img[iy - 12:iy + 13, ix - 12:ix + 13].astype(float)
    yb, xb = np.mgrid[-12:13, -12:13]
    ring = big[(np.hypot(xb, yb) > 8) & np.isfinite(big)]
    bg0 = float(np.median(ring)); noise = float(1.4826 * np.median(np.abs(ring - bg0)))
    sl = (slice(iy - HALF, iy + HALF + 1), slice(ix - HALF, ix + HALF + 1))
    st, er, q = img[sl].astype(float), err[sl].astype(float), dq[sl]
    yy, xx = np.mgrid[iy - HALF:iy + HALF + 1, ix - HALF:ix + HALF + 1]
    good = np.isfinite(st) & np.isfinite(er) & (er > 0) & ((q & BAD) == 0)
    if extra_bad is not None:
        good &= ~extra_bad
    core = (np.abs(xx - ix) <= 1) & (np.abs(yy - iy) <= 1)
    if good.sum() < 0.8 * good.size or (need_core and not good[core].all()):
        return None
    # re-centre on the brightest pixel within 2 px of the prediction
    sub = np.where(good & (np.abs(xx - ix) <= 2) & (np.abs(yy - iy) <= 2), st, -np.inf)
    j = np.unravel_index(np.argmax(sub), sub.shape)
    px, py, peak = float(xx[j]), float(yy[j]), float(st[j] - bg0)
    if peak < 8 * noise:
        return None
    p0 = [px, py, max(peak * 4, 1e-6), 0.8, 0.8, bg0]
    f = lambda p: ((gauss_model(p, xx, yy) - st) / er)[good]
    try:
        r = least_squares(f, p0, bounds=([px - 2, py - 2, 0, 0.3, 0.3, -np.inf], [px + 2, py + 2, np.inf, 3, 3, np.inf]))
    except Exception:
        return None
    xg, yg, flux, sx, sy, bg = r.x
    # Gaussian-windowed first moment (window sigma 0.9 px), iterated
    xw, yw = xg, yg
    for _ in range(30):
        wgt = np.exp(-((xx - xw) ** 2 + (yy - yw) ** 2) / (2 * 0.9 ** 2))
        v = np.where(good, wgt * (st - bg), 0.0)
        s = v.sum()
        if s <= 0:
            return None
        nxw, nyw = xw + 2 * ((xx - xw) * v).sum() / s, yw + 2 * ((yy - yw) * v).sum() / s
        done = abs(nxw - xw) < 1e-4 and abs(nyw - yw) < 1e-4
        xw, yw = nxw, nyw
        if done:
            break
    if not (np.isfinite(xw) and np.isfinite(yw)):
        return None
    res = (gauss_model(r.x, xx, yy) - st)
    # unweighted moments of the background-subtracted stamp within 4 px: shape and asymmetry
    m = good & (np.hypot(xx - xg, yy - yg) <= 4)
    v = np.where(m, np.clip(st - bg, 0, None), 0.0)
    tot = v.sum()
    mxx = (v * (xx - xg) ** 2).sum() / tot; myy = (v * (yy - yg) ** 2).sum() / tot; mxy = (v * (xx - xg) * (yy - yg)).sum() / tot
    ell = math.hypot(mxx - myy, 2 * mxy) / (mxx + myy)
    return {"n_core_bad": int((~good[core]).sum()), "xg": xg, "yg": yg, "xw": xw, "yw": yw, "flux": flux, "sx": sx, "sy": sy, "bg": bg, "noise": noise,
            "peak": peak, "chi2r": float((f(r.x) ** 2).sum() / max(good.sum() - 6, 1)),
            "resid_frac": float(np.abs(res[good]).sum() / max(flux, 1e-9)),
            "ell": ell, "mom_x": float((v * (xx - xg)).sum() / tot), "mom_y": float((v * (yy - yg)).sum() / tot),
            "jump_core": bool(((q & JUMP) != 0)[core].any()), "jump_frac": float(((q & JUMP) != 0).mean()),
            "any_dq_core": int(np.bitwise_or.reduce(q[core].ravel()))}


def stamp(img, err, dq, x0, y0):
    ix, iy = int(round(x0)), int(round(y0))
    sl = (slice(iy - HALF, iy + HALF + 1), slice(ix - HALF, ix + HALF + 1))
    yy, xx = np.mgrid[iy - HALF:iy + HALF + 1, ix - HALF:ix + HALF + 1]
    st, er = img[sl].astype(float), err[sl].astype(float)
    good = np.isfinite(st) & np.isfinite(er) & (er > 0) & ((dq[sl] & BAD) == 0)
    return xx, yy, st, er, good


def build_epsf(img, err, dq, rows, key):
    """Empirical PSF: median of flux-normalised pixel samples from bright isolated stars, binned at 1/4 pixel."""
    dx, dy, val = [], [], []
    for c in rows:
        if not c["epsf_star"]:
            continue
        xx, yy, st, er, good = stamp(img, err, dq, c["x" + key], c["y" + key])
        dx.append((xx - c["x" + key])[good]); dy.append((yy - c["y" + key])[good]); val.append(((st - c["bg"]) / c["flux"])[good])
    dx, dy, val = np.concatenate(dx), np.concatenate(dy), np.concatenate(val)
    edges = np.arange(-HALF - 0.625, HALF + 0.626, 0.25)
    grid = 0.5 * (edges[:-1] + edges[1:])
    med = binned_statistic_2d(dx, dy, val, "median", bins=[edges, edges]).statistic
    med = np.nan_to_num(med)
    return RectBivariateSpline(grid, grid, med, kx=3, ky=3, s=0)


def fit_epsf(img, err, dq, c, key, psf):
    xx, yy, st, er, good = stamp(img, err, dq, c["x" + key], c["y" + key])
    f = lambda p: ((p[3] + p[2] * psf.ev(xx - p[0], yy - p[1]) - st) / er)[good]
    x0, y0 = c["x" + key], c["y" + key]
    try:
        r = least_squares(f, [x0, y0, c["flux"], c["bg"]], bounds=([x0 - 1.5, y0 - 1.5, 0, -np.inf], [x0 + 1.5, y0 + 1.5, np.inf, np.inf]))
    except Exception:
        return None
    return float(r.x[0]), float(r.x[1]), float((r.fun ** 2).sum() / max(good.sum() - 4, 1))


def cubic(x, y):
    u, v = (x - 2044) / 2044, (y - 2044) / 2044
    return np.column_stack([np.ones_like(u), u, v, u * u, u * v, v * v, u ** 3, u * u * v, u * v * v, v ** 3])


def loo_residuals(A, y, use):
    """Least-squares fit on rows flagged use; residuals for all rows, leave-one-out for rows in the fit."""
    Au = A[use]
    N = np.linalg.inv(Au.T @ Au)
    p = N @ (Au.T @ y[use])
    r = y - A @ p
    h = np.einsum("ij,jk,ik->i", A, N, A)
    r[use] = r[use] / (1 - h[use])
    return r


def setup(path, gdir):
    """Open a frame and predict where every Gaia star on it should be."""
    f = asdf.open(path)
    r = f["roman"]; m = r["meta"]
    img, err, dq = np.asarray(r["data"]), np.asarray(r["err"]).astype(np.float32), np.asarray(r["dq"])
    w = m["wcs"]
    t_mid = Time(m["exposure"]["start_time"]) + (Time(m["exposure"]["end_time"]) - Time(m["exposure"]["start_time"])) / 2
    dt = (t_mid.tcb.jd - J2017P5_JD) / 365.25
    e = m["ephemeris"]
    obs = np.array([e["spatial_x"], e["spatial_y"], e["spatial_z"]]) / AU_KM
    ra0, dec0 = m["wcsinfo"]["ra_ref"], m["wcsinfo"]["dec_ref"]
    g = load_gaia(gdir, ra0, dec0, 0.12)
    has_pm = np.isfinite(g["pmra"]) & np.isfinite(g["pmdec"])
    g = {k: v[has_pm] for k, v in g.items()}
    ra_e, dec_e, pfa, pfd = at_epoch(g, dt, obs)
    xp, yp = w.invert(ra_e, dec_e)
    return {"img": img, "err": err, "dq": dq, "w": w, "m": m, "t_mid": t_mid, "dt": dt, "obs": obs, "ra0": ra0,
            "dec0": dec0, "g": g, "ra_e": ra_e, "dec_e": dec_e, "pfa": pfa, "pfd": pfd, "xp": xp, "yp": yp}


def process(path, gdir, target):
    F = setup(path, gdir)
    img, err, dq, w, m, t_mid, dt, obs = (F[k] for k in ("img", "err", "dq", "w", "m", "t_mid", "dt", "obs"))
    ra0, dec0, g, ra_e, dec_e, pfa, pfd, xp, yp = (F[k] for k in ("ra0", "dec0", "g", "ra_e", "dec_e", "pfa", "pfd", "xp", "yp"))
    rows = []
    for i in range(len(xp)):
        if not (np.isfinite(xp[i]) and np.isfinite(yp[i])):
            continue
        c = measure(img, err, dq, xp[i], yp[i])
        if c is None:
            continue
        c.update(i=i, xp=float(xp[i]), yp=float(yp[i]))
        rows.append(c)
    # empirical-PSF centres: build from bright isolated stars, fit all, rebuild with the new centres, fit again
    cosd0 = math.cos(math.radians(dec0))
    Xa, Ya = (ra_e - ra0) * cosd0 * 3600, (dec_e - dec0) * 3600
    wid = np.median([max(c["sx"], c["sy"]) for c in rows])
    for c in rows:
        alone = np.sum(np.hypot(Xa - Xa[c["i"]], Ya - Ya[c["i"]]) < 2.5) == 1
        c["epsf_star"] = bool(alone and c["peak"] > 40 * c["noise"] and max(c["sx"], c["sy"]) < 1.5 * wid
                              and g["source_id"][c["i"]] != target)
        c["xe"], c["ye"] = c["xg"], c["yg"]
    for _ in range(2):
        psf = build_epsf(img, err, dq, rows, "e")
        for c in rows:
            fe = fit_epsf(img, err, dq, c, "e", psf)
            if fe is not None:
                c["xe"], c["ye"], c["chi2r_e"] = fe
    idx = np.array([c["i"] for c in rows])
    out = {"file": os.path.basename(path), "detector": m["instrument"]["detector"], "filter": m["instrument"]["optical_element"],
           "mid_time_utc": t_mid.utc.isot, "epoch_tcb_jyear": 2017.5 + dt, "dt_from_2017p5_yr": dt,
           "observer_bary_au": obs.tolist(), "n_gaia_on_chip": int(len(xp)), "n_measured": len(rows)}
    sid = g["source_id"][idx]
    # isolation: no other Gaia star (at epoch) within 1.5 arcsec
    cosd = math.cos(math.radians(dec0))
    X, Y = (ra_e - ra0) * cosd * 3600, (dec_e - dec0) * 3600
    iso = np.array([np.sum(np.hypot(X - X[i], Y - Y[i]) < 1.5) == 1 for i in idx])
    G = g["phot_g_mean_mag"][idx]
    prop = np.hypot(g["pmra_error"][idx], g["pmdec_error"][idx]) * abs(dt)  # Gaia propagation error, mas
    results = {}
    for meth in ("g", "w", "e"):
        xm = np.array([c["x" + meth] for c in rows]); ym = np.array([c["y" + meth] for c in rows])
        ra_m, dec_m = w(xm, ym)
        dra = (ra_e[idx] - ra_m) * np.cos(np.radians(dec_e[idx])) * MAS  # Gaia minus Roman, mas
        ddec = (dec_e[idx] - dec_m) * MAS
        chi2r = np.array([c["chi2r"] for c in rows]); sxy = np.array([max(c["sx"], c["sy"]) for c in rows])
        ok = iso & (sid != target) & (g["ruwe"][idx] < 1.4) & (G > 16.5) & (G < 20.8) & (prop < 6) & \
             np.isfinite(dra) & np.isfinite(ddec) & (np.hypot(np.nan_to_num(dra), np.nan_to_num(ddec)) < 400) & (sxy < 1.6 * np.median(sxy))
        dra, ddec = np.nan_to_num(dra), np.nan_to_num(ddec)
        A = cubic(xm, ym)
        use = ok.copy()
        for _ in range(4):  # clip 4-sigma outliers from the fit
            rr, rd = loo_residuals(A, dra, use), loo_residuals(A, ddec, use)
            s = 1.4826 * np.median(np.abs(np.r_[rr[use], rd[use]]))
            use = ok & (np.hypot(rr, rd) < 4 * s * math.sqrt(2))
        # sign: Roman minus Gaia prediction
        off_ra, off_dec = -rr, -rd
        # local linear fit to the 30 nearest comparison stars
        loc_ra, loc_dec = np.full(len(rows), np.nan), np.full(len(rows), np.nan)
        for k in range(len(rows)):
            cand = np.where(use & (np.arange(len(rows)) != k))[0]
            if len(cand) < 30:
                continue
            nn = cand[np.argsort(np.hypot(xm[cand] - xm[k], ym[cand] - ym[k]))[:30]]
            B = np.column_stack([np.ones(30), xm[nn] - xm[k], ym[nn] - ym[k]])
            loc_ra[k] = -(dra[k] - np.linalg.lstsq(B, dra[nn], rcond=None)[0][0])
            loc_dec[k] = -(ddec[k] - np.linalg.lstsq(B, ddec[nn], rcond=None)[0][0])
        results[meth] = {"off_ra": off_ra, "off_dec": off_dec, "loc_ra": loc_ra, "loc_dec": loc_dec, "use": use,
                         "fit_rms_1d": float(np.sqrt(np.mean(np.r_[rr[use], rd[use]] ** 2))), "n_fit": int(use.sum())}
    table = []
    for k, c in enumerate(rows):
        i = c["i"]
        row = {"source_id": int(sid[k]), "G": float(G[k]), "bp_rp": float(g["bp_rp"][i]), "pmra": float(g["pmra"][i]), "pmdec": float(g["pmdec"][i]),
               "parallax": float(np.nan_to_num(g["parallax"][i])), "ruwe": float(g["ruwe"][i]), "prop_err_mas": float(prop[k]),
               "isolated": bool(iso[k]), "pf_ra": float(pfa[i]), "pf_dec": float(pfd[i])}
        row.update({kk: (round(float(vv), 4) if isinstance(vv, float) else vv) for kk, vv in c.items() if kk != "i"})
        for meth in ("g", "w", "e"):
            R = results[meth]
            row.update({f"off_ra_{meth}": round(float(R["off_ra"][k]), 3), f"off_dec_{meth}": round(float(R["off_dec"][k]), 3),
                        f"loc_ra_{meth}": round(float(R["loc_ra"][k]), 3), f"loc_dec_{meth}": round(float(R["loc_dec"][k]), 3),
                        f"in_fit_{meth}": bool(R["use"][k])})
        table.append(row)
    out["fit"] = {meth: {"fit_rms_1d_mas": results[meth]["fit_rms_1d"], "n_fit": results[meth]["n_fit"]} for meth in ("g", "w", "e")}
    out["best_method"] = min(out["fit"], key=lambda k: out["fit"][k]["fit_rms_1d_mas"])
    out["n_epsf_stars"] = int(sum(c["epsf_star"] for c in rows))
    out["stars"] = table
    out["target"] = next((r_ for r_ in table if r_["source_id"] == target), None)
    # the target's predicted pixel and the 9x9 pixels around it, with their data-quality flags
    k = int(np.where(g["source_id"] == target)[0][0])
    out["target_predicted_pixel"] = [float(xp[k]), float(yp[k])]
    if np.isfinite(xp[k]):
        ix, iy = int(round(xp[k])), int(round(yp[k]))
        if 4 <= ix < img.shape[1] - 4 and 4 <= iy < img.shape[0] - 4:
            out["target_stamp_origin_xy"] = [ix - 4, iy - 4]
            out["target_stamp"] = np.round(img[iy - 4:iy + 5, ix - 4:ix + 5].astype(float), 2).tolist()
            out["target_stamp_dq"] = dq[iy - 4:iy + 5, ix - 4:ix + 5].astype(int).tolist()
    return out


def main():
    gdir, outp, target = sys.argv[1], sys.argv[2], int(sys.argv[3])
    res = [process(p, gdir, target) for p in sys.argv[4:]]
    json.dump(res, open(outp, "w"))
    for r in res:
        t = r["target"]
        print(r["file"], r["detector"], "measured", r["n_measured"], "fit", r["fit"])
        print("  best method:", r["best_method"], "epsf stars:", r["n_epsf_stars"], "predicted pixel:", r["target_predicted_pixel"])
        print("  target:", None if t is None else {k: t[k] for k in ("xg", "yg", "off_ra_g", "off_dec_g", "off_ra_w", "off_dec_w",
              "off_ra_e", "off_dec_e", "loc_ra_e", "loc_dec_e", "sx", "sy", "chi2r", "chi2r_e", "ell", "peak", "noise", "flux")})


if __name__ == "__main__":
    main()
