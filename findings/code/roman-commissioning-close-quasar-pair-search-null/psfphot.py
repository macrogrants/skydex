"""PSF model (CRDS ePSF library, 4x oversampled, 9 positions per detector) and the companion search on one cutout.

Conventions: cutout arrays are indexed [y, x]; positions are in cutout pixels (0-indexed, pixel centres at integers).
The ePSF is an effective (pixel-integrated) PSF: the value of pixel (i, j) for a star of unit flux at (xc, yc) is
P(4 (j - xc) + c, 4 (i - yc) + c), c = centre index of the oversampled array.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np
from scipy import ndimage, optimize

OS = 4


class PSF:
    def __init__(self, grid, px, py, xdet, ydet):
        """grid: (9, n, n) oversampled ePSFs at detector positions (px, py); interpolated bilinearly to (xdet, ydet)."""
        ux = np.unique(px); uy = np.unique(py)
        wx = np.interp(xdet, ux, np.arange(len(ux))); wy = np.interp(ydet, uy, np.arange(len(uy)))
        ix = int(min(np.floor(wx), len(ux) - 2)); iy = int(min(np.floor(wy), len(uy) - 2))
        fx, fy = wx - ix, wy - iy
        P = 0
        for (jy, jx, w) in ((iy, ix, (1 - fx) * (1 - fy)), (iy, ix + 1, fx * (1 - fy)), (iy + 1, ix, (1 - fx) * fy), (iy + 1, ix + 1, fx * fy)):
            k = np.where((px == ux[jx]) & (py == uy[jy]))[0][0]
            P = P + w * grid[k]
        P = np.asarray(P, float)
        self.c = P.shape[0] // 2
        norm = P.sum() / OS ** 2
        self.P = P / norm
        self.coef = ndimage.spline_filter(self.P, order=3)
        self.rmax = self.c / OS - 1.0

    def __call__(self, xc, yc, shape=None, yy=None, xx=None):
        """Unit-flux model image of a star at (xc, yc), on the pixel grid of `shape` or at coordinates (yy, xx)."""
        if yy is None:
            yy, xx = np.indices(shape, dtype=float)
        cy = OS * (yy - yc) + self.c; cx = OS * (xx - xc) + self.c
        return ndimage.map_coordinates(self.coef, [cy, cx], order=3, prefilter=False, mode="constant", cval=0.0)


def _lin(models, d, w):
    """Weighted linear least squares d ~ sum a_k models_k; returns a, chi2."""
    A = np.stack([m * w for m in models], 1)
    y = d * w
    try:
        a = np.linalg.solve(A.T @ A, A.T @ y)          # normal equations (2-3 well-conditioned columns)
    except np.linalg.LinAlgError:
        a = np.linalg.lstsq(A, y, rcond=None)[0]
    r = y - A @ a
    return a, float(r @ r)


def fit1(psf, d, s, m, x0, y0, half=4, fitpos=True):
    """Single-PSF + constant fit in a (2 half+1)^2 box centred on round(x0), round(y0).
    d, s, m: data, sigma, good-pixel mask (full cutout). Returns dict(x, y, f, b, chi2, n, box)."""
    ny, nx = d.shape
    cx, cy = int(round(x0)), int(round(y0))
    ya, yb, xa, xb = max(0, cy - half), min(ny, cy + half + 1), max(0, cx - half), min(nx, cx + half + 1)
    yy, xx = np.mgrid[ya:yb, xa:xb].astype(float)
    g = m[ya:yb, xa:xb].ravel()
    dd = d[ya:yb, xa:xb].ravel()[g]; ww = 1.0 / s[ya:yb, xa:xb].ravel()[g]
    yg, xg = yy.ravel()[g], xx.ravel()[g]
    one = np.ones(dd.size)
    if dd.size < 12:
        return None

    def res(p):
        mod = psf(p[0], p[1], yy=yg, xx=xg)
        a, c2 = _lin([mod, one], dd, ww)
        return (dd - a[0] * mod - a[1]) * ww

    p = np.array([x0, y0], float)
    if fitpos:
        try:
            o = optimize.least_squares(res, p, method="lm", x_scale=0.3, max_nfev=60, xtol=1e-4, ftol=1e-6, gtol=1e-6)
            p = o.x
        except Exception:
            pass
    mod = psf(p[0], p[1], yy=yg, xx=xg)
    a, c2 = _lin([mod, one], dd, ww)
    return dict(x=float(p[0]), y=float(p[1]), f=float(a[0]), b=float(a[1]), chi2=c2, n=int(dd.size), box=(ya, yb, xa, xb))


def fit2(psf, d, s, m, x0, y0, half=6, starts=None, x2=None, y2=None, fixed1=False):
    """Two-PSF + constant fit in a box centred on the primary. Multi-start in the secondary's offset unless (x2, y2) given.
    Returns dict(x1,y1,f1,x2,y2,f2,b,chi2,n)."""
    ny, nx = d.shape
    cx, cy = int(round(x0)), int(round(y0))
    ya, yb, xa, xb = max(0, cy - half), min(ny, cy + half + 1), max(0, cx - half), min(nx, cx + half + 1)
    yy, xx = np.mgrid[ya:yb, xa:xb].astype(float)
    g = m[ya:yb, xa:xb].ravel()
    dd = d[ya:yb, xa:xb].ravel()[g]; ww = 1.0 / s[ya:yb, xa:xb].ravel()[g]
    yg, xg = yy.ravel()[g], xx.ravel()[g]
    one = np.ones(dd.size)
    if dd.size < 20:
        return None
    m1 = psf(x0, y0, yy=yg, xx=xg)
    if x2 is None:
        if starts is None:
            starts = [(r * np.cos(t), r * np.sin(t)) for r in (0.8, 1.5, 2.5, 3.8) for t in np.arange(0, 2 * np.pi, np.pi / 4) + (0.39 if r in (1.5, 3.8) else 0)]
        trial = []
        for dx, dy in starts:
            m2 = psf(x0 + dx, y0 + dy, yy=yg, xx=xg)
            a, c2 = _lin([m1, m2, one], dd, ww)
            if a[0] > 0 and a[1] > 0:
                trial.append((c2, dx, dy))
        trial.sort()
        trial = trial[:2]
        if not trial:
            return None
        inits = [np.array([x0, y0, x0 + dx, y0 + dy]) for c2, dx, dy in trial]
    else:
        inits = [np.array([x0, y0, x2, y2])]
    best = None

    def res(p):
        ma = psf(p[0], p[1], yy=yg, xx=xg); mb = psf(p[2], p[3], yy=yg, xx=xg)
        a, c2 = _lin([ma, mb, one], dd, ww)
        return (dd - a[0] * ma - a[1] * mb - a[2]) * ww

    for p0 in inits:
        try:
            o = optimize.least_squares(res, p0, method="lm", x_scale=0.3, max_nfev=100, xtol=1e-4, ftol=1e-6, gtol=1e-6)
            p = o.x
        except Exception:
            continue
        ma = psf(p[0], p[1], yy=yg, xx=xg); mb = psf(p[2], p[3], yy=yg, xx=xg)
        a, c2 = _lin([ma, mb, one], dd, ww)
        if best is None or c2 < best["chi2"]:
            best = dict(x1=float(p[0]), y1=float(p[1]), f1=float(a[0]), x2=float(p[2]), y2=float(p[3]), f2=float(a[1]), b=float(a[2]), chi2=c2, n=int(dd.size))
    if best is None:
        return None
    if best["f2"] > best["f1"]:      # keep component 1 the brighter one
        best.update(x1=best["x2"], y1=best["y2"], f1=best["f2"], x2=best["x1"], y2=best["y1"], f2=best["f1"])
    return best


_KS = 5          # kernel supersampling


def _gkernel(sa, sb, th, hw):
    """Pixel-integrated elliptical Gaussian kernel (2 hw + 1)^2, unit sum; sa, sb in px along / across position angle th (rad from +x)."""
    n = (2 * hw + 1) * _KS
    u = (np.arange(n) + 0.5) / _KS - (hw + 0.5)
    X, Y = np.meshgrid(u, u)
    a = X * np.cos(th) + Y * np.sin(th); b = -X * np.sin(th) + Y * np.cos(th)
    g = np.exp(-0.5 * ((a / sa) ** 2 + (b / sb) ** 2))
    k = g.reshape(2 * hw + 1, _KS, 2 * hw + 1, _KS).sum((1, 3))
    return k / k.sum()


def fitext(psf, d, s, m, x0, y0, half=6, th0=0.0, sep0=1.5):
    """One resolved source: PSF convolved with an elliptical Gaussian (sigma_a, sigma_b, angle), free position, + constant,
    in the same box and with the same weights as the two-PSF fit (7 free parameters, as the two-PSF model).
    Returns dict(x, y, sa, sb, th, f, b, chi2, n) or None."""
    ny, nx = d.shape
    cx, cy = int(round(x0)), int(round(y0))
    ya, yb, xa, xb = max(0, cy - half), min(ny, cy + half + 1), max(0, cx - half), min(nx, cx + half + 1)
    g = m[ya:yb, xa:xb]
    dd = d[ya:yb, xa:xb][g]; ww = 1.0 / s[ya:yb, xa:xb][g]
    if dd.size < 20:
        return None
    hw = 5
    YY, XX = np.mgrid[ya - hw:yb + hw, xa - hw:xb + hw].astype(float)
    one = np.ones(dd.size)

    def model(p):
        sa = float(np.clip(np.exp(p[2]), 0.05, 3.0)); sb = float(np.clip(np.exp(p[3]), 0.05, 3.0))
        big = psf(p[0], p[1], yy=YY, xx=XX)
        return ndimage.correlate(big, _gkernel(sa, sb, p[4], hw), mode="constant")[hw:-hw, hw:-hw][g]

    def res(p):
        mod = model(p)
        a, c2 = _lin([mod, one], dd, ww)
        return (dd - a[0] * mod - a[1]) * ww

    best = None
    for p0 in ([x0, y0, np.log(max(0.3, 0.5 * sep0)), np.log(0.3), th0], [x0, y0, np.log(0.7), np.log(0.7), th0]):
        try:
            o = optimize.least_squares(res, np.array(p0, float), method="lm", x_scale=[0.3, 0.3, 0.3, 0.3, 0.3], max_nfev=80, xtol=1e-4, ftol=1e-6, gtol=1e-6)
        except Exception:
            continue
        mod = model(o.x); a, c2 = _lin([mod, one], dd, ww)
        if best is None or c2 < best["chi2"]:
            best = dict(x=float(o.x[0]), y=float(o.x[1]), sa=float(np.clip(np.exp(o.x[2]), 0.05, 3.0)), sb=float(np.clip(np.exp(o.x[3]), 0.05, 3.0)), th=float(o.x[4]),
                        f=float(a[0]), b=float(a[1]), chi2=c2, n=int(dd.size))
    return best


def matched(psf, r, s, m, sub=(0.0, 0.0), half=3):
    """Matched-filter flux and S/N maps for a point source centred near each pixel (kernel at sub-pixel phase `sub`)."""
    k = psf(half + sub[0], half + sub[1], shape=(2 * half + 1, 2 * half + 1))
    iv = np.where(m, 1.0 / s ** 2, 0.0)
    rr = np.where(m, r, 0.0)
    num = ndimage.correlate(rr * iv, k, mode="constant")
    den = ndimage.correlate(iv, k ** 2, mode="constant")
    with np.errstate(divide="ignore", invalid="ignore"):
        f = num / den; sn = num / np.sqrt(den)
    return f, sn


def analyse(psf, d, e, bad, xp, yp, rid=4.5, sys=0.04, wide_sn=5.0, rmax=45.5, do_close=True, do_ext=True, do_wide=True):
    """Companion search on one cutout.
    d, e: data and 1-sigma error (same units); bad: boolean mask of unusable pixels; (xp, yp): predicted position.
    rid: radius (px) within which the primary is identified (brightest matched-filter peak).
    Returns dict with the primary fit, the best two-PSF close solution and a list of wide detections in the residual."""
    out = dict(ok=False)
    m = (~bad) & np.isfinite(d) & np.isfinite(e) & (e > 0)
    if m.sum() < 0.5 * m.size:
        out["why"] = "masked"; return out
    ny, nx = d.shape
    yy, xx = np.indices(d.shape)
    rr = np.hypot(xx - xp, yy - yp)
    ann = m & (rr > 25) & (rr < 46)
    if ann.sum() < 200:
        out["why"] = "noann"; return out
    v = d[ann]; med = np.median(v)
    for _ in range(3):
        sd = 1.4826 * np.median(np.abs(v - med)); v = v[np.abs(v - med) < 3 * sd]; med = np.median(v)
    bkg = float(med); sky_sd = float(sd)
    dd = np.where(m, d - bkg, 0.0)
    ee = np.where(m, e, 1e30)
    # the pipeline error can be slightly off in empty sky: rescale so that the annulus has unit scatter (never below 1)
    escale = max(1.0, sky_sd / float(np.median(e[ann])))
    ee = ee * escale
    # identify the primary
    f0, sn0 = matched(psf, dd, ee, m)
    sel = (rr <= rid) & m
    if not sel.any():
        out["why"] = "noid"; return out
    j = np.argmax(np.where(sel, f0, -np.inf)); y0, x0 = np.unravel_index(j, d.shape)
    if not (sn0[y0, x0] > 5):
        out.update(why="faint", sn_peak=float(sn0[y0, x0])); return out
    # centroid start
    ya, yb, xa, xb = max(0, y0 - 2), min(ny, y0 + 3), max(0, x0 - 2), min(nx, x0 + 3)
    sub = np.clip(dd[ya:yb, xa:xb], 0, None)
    if sub.sum() > 0:
        xs = float((sub * xx[ya:yb, xa:xb]).sum() / sub.sum()); ys = float((sub * yy[ya:yb, xa:xb]).sum() / sub.sum())
    else:
        xs, ys = float(x0), float(y0)
    p1 = fit1(psf, dd, ee, m, xs, ys, half=4)
    if p1 is None or not (p1["f"] > 0):
        out["why"] = "fit1"; return out
    # second pass with the PSF-model systematic term
    mod1 = p1["f"] * psf(p1["x"], p1["y"], shape=d.shape)
    s2 = np.sqrt(ee ** 2 + (sys * mod1) ** 2)
    p1 = fit1(psf, dd, s2, m, p1["x"], p1["y"], half=4)
    if p1 is None or not (p1["f"] > 0):
        out["why"] = "fit1b"; return out
    mod1 = p1["f"] * psf(p1["x"], p1["y"], shape=d.shape)
    s2 = np.sqrt(ee ** 2 + (sys * mod1) ** 2)
    core = (np.hypot(xx - p1["x"], yy - p1["y"]) <= 1.6)
    out.update(ok=True, bkg=bkg, sky_sd=sky_sd, escale=escale, x=p1["x"], y=p1["y"], f=p1["f"], b1=p1["b"],
               sn=float(p1["f"] / np.sqrt(1.0 / np.sum((psf(p1["x"], p1["y"], shape=d.shape)[m] / ee[m]) ** 2))),
               nbad_core=int((core & ~m).sum()), peakpix=float(d[int(round(p1["y"])), int(round(p1["x"]))]))
    # one-PSF chi2 in the close box (half=6) with the same weights, for comparison with the two-PSF fit
    q1 = fit1(psf, dd, s2, m, p1["x"], p1["y"], half=6)
    if q1 is not None:
        out.update(chi2_1=q1["chi2"], n_1=q1["n"], f_1=q1["f"], x_1=q1["x"], y_1=q1["y"])
    # concentration: flux within r<=1.6 px of data vs PSF-fit flux in the same pixels
    res1 = dd - mod1 - p1["b"]
    out["resfrac"] = float(np.abs(res1[(np.hypot(xx - p1["x"], yy - p1["y"]) <= 3.5) & m]).sum() / max(p1["f"], 1e-9))
    if do_close and q1 is not None:
        p2 = fit2(psf, dd, s2, m, q1["x"], q1["y"], half=6)
        if p2 is not None:
            # refit with the systematic term built from the two-component model
            mod2 = p2["f1"] * psf(p2["x1"], p2["y1"], shape=d.shape) + p2["f2"] * psf(p2["x2"], p2["y2"], shape=d.shape)
            s3 = np.sqrt(ee ** 2 + (sys * mod2) ** 2)
            p2b = fit2(psf, dd, s3, m, p2["x1"], p2["y1"], half=6, x2=p2["x2"], y2=p2["y2"])
            q1b = fit1(psf, dd, s3, m, q1["x"], q1["y"], half=6)
            if p2b is not None and q1b is not None:
                out.update(c_x1=p2b["x1"], c_y1=p2b["y1"], c_f1=p2b["f1"], c_x2=p2b["x2"], c_y2=p2b["y2"], c_f2=p2b["f2"],
                           c_chi2=p2b["chi2"], c_n=p2b["n"], c_chi2_1=q1b["chi2"],
                           c_sep=float(np.hypot(p2b["x2"] - p2b["x1"], p2b["y2"] - p2b["y1"])))
                # amendment A7: where a close pair is a possibility (same pre-conditions as the detection rule, dchi2 floor 30),
                # fit one resolved source (PSF x elliptical Gaussian) with the same box, weights and number of parameters
                if do_ext and 0.6 <= out["c_sep"] <= 4.5 and p2b["f2"] >= 0.10 * p2b["f1"] and q1b["chi2"] - p2b["chi2"] > 30:
                    pe = fitext(psf, dd, s3, m, q1b["x"], q1b["y"], half=6, th0=float(np.arctan2(p2b["y2"] - p2b["y1"], p2b["x2"] - p2b["x1"])), sep0=out["c_sep"])
                    if pe is not None:
                        out.update(c_chi2_ext=pe["chi2"], c_ext_sa=pe["sa"], c_ext_sb=pe["sb"])
    if not do_wide:
        out["wide"] = []; return out
    # wide search in the residual of the one-PSF model
    r = np.where(m, dd - mod1, 0.0)
    fm, sn = matched(psf, r, s2, m)
    rr1 = np.hypot(xx - p1["x"], yy - p1["y"])
    mx = ndimage.maximum_filter(sn, size=5)
    edge = (xx < 4) | (yy < 4) | (xx >= nx - 4) | (yy >= ny - 4)
    pk = (sn == mx) & (sn >= wide_sn) & (rr1 >= 2.5) & (rr1 <= rmax) & m & ~edge
    ys_, xs_ = np.nonzero(pk)
    order = np.argsort(-fm[ys_, xs_])[:6]
    wide = []
    for k in order:
        yk, xk = int(ys_[k]), int(xs_[k])
        w = fit1(psf, r, s2, m, xk, yk, half=2)
        if w is None or not (w["f"] > 0) or np.hypot(w["x"] - xk, w["y"] - yk) > 1.5:
            continue
        # point-likeness: chi2 of the PSF fit against a fit with the PSF broadened by a 0.7 px Gaussian (5x5 box)
        ya, yb, xa, xb = w["box"]
        g = m[ya:yb, xa:xb]
        modw = psf(w["x"], w["y"], shape=d.shape)[ya:yb, xa:xb]
        big = psf(w["x"], w["y"], shape=d.shape)
        bro = ndimage.gaussian_filter(big, 0.9)[ya:yb, xa:xb]
        dw = r[ya:yb, xa:xb][g]; ww = 1.0 / s2[ya:yb, xa:xb][g]
        a_b, c2b = _lin([bro[g], np.ones(g.sum())], dw, ww)
        # flux-error from the matched filter at the fitted position
        ferr = float(1.0 / np.sqrt(np.sum((big[m] / s2[m]) ** 2)))
        wide.append(dict(x=w["x"], y=w["y"], f=w["f"], sn=float(w["f"] / ferr), chi2=w["chi2"], n=w["n"], chi2_broad=c2b,
                         sep=float(np.hypot(w["x"] - p1["x"], w["y"] - p1["y"])), nbad=int((~g).sum())))
    out["wide"] = wide
    return out
