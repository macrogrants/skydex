#!/usr/bin/env python3
"""Image-differencing search for moving sources in unWISE W2 full-depth coadds (Galactic plane search).

Three time slices are built from the cumulative unWISE coadds (all in A. Meisner's processing):
  E = neo1                      (2010-2011 + first NEOWISE-R year, 2014)
  M = neo7 - neo1               (2015-2020), M = (N7*I7 - N1*I1)/(N7-N1)
  L = neo11 - neo7              (2021-2024)
A source that moves leaves a negative/positive dipole in L-E.  Stationary stars cancel, which is what makes
this usable in crowded fields where catalogues blend.
Raw FITS are held in memory only; nothing is written to disk except the result rows.
"""
import io, gzip, time, warnings, numpy as np, requests
from scipy import ndimage as ndi
from scipy.optimize import least_squares
from astropy.io import fits
from astropy.wcs import WCS
warnings.filterwarnings("ignore")
PIX = 2.75                      # arcsec per pixel
SIG = 6.5 / 2.355 / PIX         # W2 PSF sigma in pixels (Gaussian core)
BASE = "https://unwise.me/data/{v}/unwise-coadds/fulldepth/{t3}/{t}/unwise-{t}-{b}-{k}"
S = requests.Session()

def _get(url, n=6):
    err = None
    for i in range(n):
        try:
            r = S.get(url, timeout=120)
            if r.status_code == 200 and len(r.content) > 2880:
                return r.content
            err = f"http {r.status_code}"
            if r.status_code == 404: break
        except Exception as e:
            err = repr(e)[:120]
        time.sleep(4 * (i + 1))
    raise RuntimeError(f"{url}: {err}")

def getfits(v, t, b, k):
    raw = _get(BASE.format(v=v, t3=t[:3], t=t, b=b, k=k))
    if k.endswith(".gz"): raw = gzip.decompress(raw)
    h = fits.open(io.BytesIO(raw))
    return h

def epochs(t, b="w2"):
    """mean decimal year of the E, M, L slices from the neo11 frame list"""
    f = getfits("neo11", t, b, "frames.fits")[1].data
    use = f["included"] > 0 if "included" in f.names else np.ones(len(f), bool)
    mjd = f["mjd"][use]; yr = 2000 + (mjd - 51544.5) / 365.25
    e = yr < 2014.95; m = (yr >= 2014.95) & (yr < 2020.96); l = yr >= 2020.96
    return [float(yr[s].mean()) if s.sum() else np.nan for s in (e, m, l)], [int(s.sum()) for s in (e, m, l)]

def slices(t, b="w2", early="neo1"):
    """returns E, M, L images (nan where no coverage), weight maps, WCS, deep image.
    The coadds are inverse-variance weighted means, so the slices are separated with the invvar maps (not frame counts)."""
    im = {}; v = {}
    for ver in (early, "neo7", "neo11"):
        h = getfits(ver, t, b, "img-m.fits"); im[ver] = h[0].data.astype(np.float64); hdr = h[0].header
        v[ver] = getfits(ver, t, b, "invvar-m.fits.gz")[0].data.astype(np.float64)
    vE = v[early]; vM = v["neo7"] - vE; vL = v["neo11"] - v["neo7"]
    E = np.where(vE > 0.2 * np.nanmedian(vE), im[early], np.nan)
    M = np.where(vM > 0.2 * np.nanmedian(vM), (v["neo7"] * im["neo7"] - vE * im[early]) / np.where(vM > 0, vM, 1), np.nan)
    L = np.where(vL > 0.2 * np.nanmedian(vL), (v["neo11"] * im["neo11"] - v["neo7"] * im["neo7"]) / np.where(vL > 0, vL, 1), np.nan)
    return E, M, L, (vE, vM, vL), WCS(hdr), im["neo11"]

def robust_sigma(a, box=64):
    """local robust sigma map (1.4826*MAD in boxes, smoothed)"""
    ny, nx = a.shape; by, bx = ny // box, nx // box
    c = a[:by * box, :bx * box].reshape(by, box, bx, box).transpose(0, 2, 1, 3).reshape(by, bx, -1)
    med = np.nanmedian(c, axis=2); mad = 1.4826 * np.nanmedian(abs(c - med[:, :, None]), axis=2)
    mad = np.where(np.isfinite(mad) & (mad > 0), mad, np.nanmedian(mad))
    med = np.where(np.isfinite(med), med, 0)
    z = ndi.zoom(ndi.median_filter(mad, 3), box, order=1); z0 = ndi.zoom(med, box, order=1)
    out = np.full(a.shape, np.nanmedian(mad)); out[:z.shape[0], :z.shape[1]] = z
    o0 = np.zeros(a.shape); o0[:z0.shape[0], :z0.shape[1]] = z0
    return out, o0

MAXPAIRS = 600
FSYS = 0.03   # stationary stars leave residuals of ~4.5% (median) of their smoothed flux; this floor keeps them below threshold
def zmap(D, I11):
    bad = ~np.isfinite(D); d = np.where(bad, 0, D)
    sg, md = robust_sigma(np.where(bad, np.nan, D)); d = np.where(bad, 0, d - md)
    sm = ndi.gaussian_filter(d, SIG); ssm, _ = robust_sigma(np.where(bad, np.nan, sm))
    _, bg = robust_sigma(I11, box=32); src = I11 - bg; Is = np.clip(ndi.gaussian_filter(src, SIG), 0, None)
    z = sm / np.sqrt(ssm ** 2 + (FSYS * Is) ** 2)
    z[ndi.binary_dilation(bad, iterations=3)] = 0
    z[ndi.maximum_filter(Is, 21) > 5000 * np.nanmedian(ssm)] = 0          # cores and inner halos of very bright stars
    return z, np.sqrt(sg ** 2 + (FSYS * np.clip(src, 0, None)) ** 2)

def peaks(z, thr):
    mx = (z == ndi.maximum_filter(z, 5)) & (z > thr)
    y, x = np.nonzero(mx); return x, y, z[y, x]

def pairs(z, thr=5.0, rmax=9.0, ratio=2.5):
    """positive peak (late position) + negative peak (early position) pairs"""
    px, py, pz = peaks(z, thr); nx_, ny_, nz = peaks(-z, thr); out = []
    if len(px) == 0 or len(nx_) == 0: return out, len(px), len(nx_)
    from scipy.spatial import cKDTree
    tr = cKDTree(np.c_[nx_, ny_])
    for i, (x, y, a) in enumerate(zip(px, py, pz)):
        for j in tr.query_ball_point([x, y], rmax):
            if 1 / ratio < a / nz[j] < ratio and np.hypot(x - nx_[j], y - ny_[j]) >= 1.5:
                out.append((x, y, a, nx_[j], ny_[j], nz[j]))
    return out, len(px), len(nx_)

PSFP = {"w2": (1.003, 0.058, 2.29), "w1": (0.963, 0.0194, 2.95)}     # core sigma (pix), wing/core peak ratio, wing sigma (pix)
def psf(X, Y, x, y, b="w2"):
    s1, q, s2 = PSFP[b]; r2 = (X - x) ** 2 + (Y - y) ** 2
    return (np.exp(-r2 / (2 * s1 ** 2)) + q * np.exp(-r2 / (2 * s2 ** 2))) / (1 + q)
def pnorm(b="w2"):
    """total flux of a unit-peak PSF"""
    s1, q, s2 = PSFP[b]; return 2 * np.pi * (s1 ** 2 + q * s2 ** 2) / (1 + q)

def fit_pair(E, M, L, sg, I11, p, T, H=7, W1=None):
    """joint fit of a linear mover to the difference stamps M-E and L-E; also a 'variable, not moving' alternative.
    T = (tE, tM, tL) decimal years. Positions in pixels, motion in pix/yr internally."""
    xp, yp, zp, xn, yn, zn = p; xc = int(round((xp + xn) / 2)); yc = int(round((yp + yn) / 2))
    ny, nx = E.shape
    if not (H <= xc < nx - H and H <= yc < ny - H): return None
    sl = (slice(yc - H, yc + H + 1), slice(xc - H, xc + H + 1))
    e, m, l, s = E[sl], M[sl], L[sl], sg[sl]
    Y, X = np.mgrid[-H:H + 1, -H:H + 1].astype(float)
    d1 = m - e; d2 = l - e; ok1 = np.isfinite(d1); ok2 = np.isfinite(d2)
    if ok2.mean() < 0.9: return None
    hasM = ok1.mean() > 0.9
    s1 = s * 1.0; s2 = s * 1.0
    tE, tM, tL = T; t0 = (tE + tL) / 2
    # direct peak brightness: in the deep coadd near the midpoint, and in E / L near the two lobes (whichever is larger),
    # above the local median.  This pins the flux, which the dipole alone cannot separate from the shift when the shift is small.
    def pk(im, x, y, h=2):
        i, j = int(round(y - yc)) + H, int(round(x - xc)) + H; c = im[max(i - h, 0):i + h + 1, max(j - h, 0):j + h + 1]
        return (np.nanmax(c) - np.nanmedian(im)) if np.isfinite(c).any() else 0.0
    Fd = max(pk(I11[sl], (xp + xn) / 2, (yp + yn) / 2), 0.5 * (pk(e, xn, yn) + pk(l, xp, yp)), 3 * np.nanmedian(s))
    v0x = (xp - xn) / (tL - tE); v0y = (yp - yn) / (tL - tE); x00 = (xp + xn) / 2 - xc; y00 = (yp + yn) / 2 - yc
    def res_m(q):
        F, x0, y0, vx, vy, c1, c2 = q
        pe = psf(X, Y, x0 + vx * (tE - t0), y0 + vy * (tE - t0)); pl = psf(X, Y, x0 + vx * (tL - t0), y0 + vy * (tL - t0))
        r = ((F * (pl - pe) + c2 - d2) / s2)[ok2]
        if hasM:
            pm_ = psf(X, Y, x0 + vx * (tM - t0), y0 + vy * (tM - t0)); r = np.r_[r, ((F * (pm_ - pe) + c1 - d1) / s1)[ok1]]
        return r
    def res_v(q):
        a1, a2, x0, y0, c1, c2 = q; P = psf(X, Y, x0, y0)
        r = ((a2 * P + c2 - d2) / s2)[ok2]
        if hasM: r = np.r_[r, ((a1 * P + c1 - d1) / s1)[ok1]]
        return r
    Fmax = 1.4 * Fd; Fmin = 0.6 * Fd; sbar = float(np.nanmedian(s))
    try:
        rm = least_squares(res_m, [Fd, x00, y00, v0x, v0y, 0, 0],
                           bounds=([Fmin, x00 - 4, y00 - 4, v0x - 1.0, v0y - 1.0, -np.inf, -np.inf], [Fmax, x00 + 4, y00 + 4, v0x + 1.0, v0y + 1.0, np.inf, np.inf]),
                           x_scale=[Fd, 1, 1, 0.1, 0.1, 3 * sbar, 3 * sbar], ftol=1e-5, xtol=1e-5, gtol=1e-8, max_nfev=60)
        big = xp if abs(zp) > abs(zn) else xn; bigy = yp if abs(zp) > abs(zn) else yn
        rv = least_squares(res_v, [0, 0, big - xc, bigy - yc, 0, 0],
                           bounds=([-np.inf, -np.inf, big - xc - 3, bigy - yc - 3, -np.inf, -np.inf], [np.inf, np.inf, big - xc + 3, bigy - yc + 3, np.inf, np.inf]),
                           x_scale=[Fd, Fd, 1, 1, 3 * sbar, 3 * sbar], ftol=1e-5, xtol=1e-5, gtol=1e-8, max_nfev=60)
    except Exception:
        return None
    null = np.r_[((d2 - np.nanmedian(d2)) / s2)[ok2], ((d1 - np.nanmedian(d1)) / s1)[ok1] if hasM else []]
    c0 = float(null @ null); cm = float(rm.fun @ rm.fun); cv = float(rv.fun @ rv.fun); nd = len(rm.fun)
    F, x0, y0, vx, vy = rm.x[:5]
    try:
        C = np.linalg.pinv(rm.jac.T @ rm.jac) * max(1.0, cm / max(nd - 7, 1)); ev = np.sqrt(np.diag(C))
    except Exception:
        ev = np.full(7, np.nan)
    F1 = eF1 = np.nan
    if W1 is not None:
        E1, M1, L1, sg1 = W1; e1, m1, l1, s_1 = E1[sl], M1[sl], L1[sl], sg1[sl]
        pe = psf(X, Y, x0 + vx * (tE - t0), y0 + vy * (tE - t0), "w1"); pl = psf(X, Y, x0 + vx * (tL - t0), y0 + vy * (tL - t0), "w1"); pm_ = psf(X, Y, x0 + vx * (tM - t0), y0 + vy * (tM - t0), "w1")
        num = den = 0.0
        for tmpl, dd in ((pl - pe, l1 - e1), (pm_ - pe, m1 - e1)):
            g = np.isfinite(dd)
            if g.mean() < 0.9: continue
            dd = dd - np.nanmedian(dd); tm = tmpl - tmpl[g].mean(); num += np.sum((tm * dd / s_1 ** 2)[g]); den += np.sum((tm ** 2 / s_1 ** 2)[g])
        if den > 0: F1 = num / den; eF1 = den ** -0.5
    return dict(x=xc + x0, y=yc + y0, t0=t0, F=F, eF=ev[0], Fd=Fd, vx=vx, vy=vy, evx=ev[3], evy=ev[4],
                F1=F1, eF1=eF1, chi0=c0, chim=cm, chiv=cv, ndat=nd, hasM=bool(hasM), zp=zp, zn=zn,
                sep=float(np.hypot(xp - xn, yp - yn)))

def inject(E, M, L, T, n, rng, mag=(13.0, 16.5), pm=(0.08, 1.5), W1=None, I=None):
    """add n fake movers (Gaussian PSF) to copies of the slices (and of the W1 slices and deep images, if given).
    Returns copies and truth table x, y (pix at mid-epoch), W2 mag, pm (arcsec/yr), vx, vy (pix/yr), W1-W2."""
    E, M, L = E.copy(), M.copy(), L.copy(); ny, nx = E.shape; tE, tM, tL = T; t0 = (tE + tL) / 2; tr = []
    if W1 is not None: W1 = [a.copy() for a in W1]
    if I is not None: I = [a.copy() for a in I]
    def add(im, xx, yy, A, b="w2"):
        x1, y1 = int(xx), int(yy); Y, X = np.mgrid[y1 - 12:y1 + 13, x1 - 12:x1 + 13]
        im[y1 - 12:y1 + 13, x1 - 12:x1 + 13] += A * psf(X, Y, xx, yy, b)
    for _ in range(n):
        x, y = rng.uniform(45, nx - 45), rng.uniform(45, ny - 45); m = rng.uniform(*mag); F = 10 ** ((22.5 - m) / 2.5); col = rng.uniform(0.0, 3.5)
        mu = 10 ** rng.uniform(np.log10(pm[0]), np.log10(pm[1])); th = rng.uniform(0, 2 * np.pi); vx, vy = mu * np.cos(th) / PIX, mu * np.sin(th) / PIX
        A = F / pnorm("w2"); A1 = F * 10 ** (-0.4 * col) / pnorm("w1")
        for k, (im, t) in enumerate(((E, tE), (M, tM), (L, tL))):
            add(im, x + vx * (t - t0), y + vy * (t - t0), A)
            if W1 is not None: add(W1[k], x + vx * (t - t0), y + vy * (t - t0), A1, "w1")
        if I is not None:
            add(I[0], x, y, A)
            if len(I) > 1: add(I[1], x, y, A1, "w1")
        tr.append((x, y, m, mu, vx, vy, col))
    return E, M, L, np.array(tr), W1, I

def detect(E, M, L, I11, T, thr=4.0, W1=None):
    """W1 = (E1, M1, L1, I11_w1) or None"""
    D = L - E; z, sg = zmap(D, I11); pr, npos, nneg = pairs(z, thr); rows = []
    if len(pr) > MAXPAIRS:      # extremely crowded tile: keep the strongest pairs only (recorded through npos/nneg in the summary)
        pr = sorted(pr, key=lambda p: -min(p[2], p[5]))[:MAXPAIRS]
    if W1 is not None:
        E1, M1, L1, I1 = W1; _, sg1 = zmap(L1 - E1, I1); W1 = (E1, M1, L1, sg1)
    for p in pr:
        r = fit_pair(E, M, L, sg, I11, p, T, W1=W1)
        if r: rows.append(r)
    return rows, npos, nneg

def to_sky(rows, w, T):
    """add RA/Dec at t0, proper motion in arcsec/yr (east, north), W2 mag"""
    out = []
    for r in rows:
        ra, dec = w.all_pix2world(r["x"], r["y"], 0)
        # pixel axes: +x = west (RA decreases), +y = north for unWISE tiles (CD1_1<0)
        cd = w.pixel_scale_matrix * 3600.0
        mra = cd[0, 0] * r["vx"] + cd[0, 1] * r["vy"]; mde = cd[1, 0] * r["vx"] + cd[1, 1] * r["vy"]
        era = np.hypot(cd[0, 0] * r["evx"], cd[0, 1] * r["evy"]); ede = np.hypot(cd[1, 0] * r["evx"], cd[1, 1] * r["evy"])
        A = r["F"] * pnorm("w2"); A1 = r["F1"] * pnorm("w1")      # fitted F is the peak value
        q = dict(r); q.update(ra=float(ra), dec=float(dec), pmra=mra, pmdec=mde, epmra=era, epmdec=ede, pm=float(np.hypot(mra, mde)),
                              w2=22.5 - 2.5 * np.log10(max(A, 1e-3)),
                              col=-2.5 * np.log10(max(A1, 1e-9) / A) if np.isfinite(r["F1"]) else np.nan,
                              col_lim=-2.5 * np.log10(max(A1 + 2 * r["eF1"] * pnorm("w1"), 1e-9) / A) if np.isfinite(r["F1"]) else np.nan); out.append(q)
    return out
