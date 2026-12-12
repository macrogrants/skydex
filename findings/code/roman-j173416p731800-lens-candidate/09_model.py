"""Simple lens model for a candidate: singular isothermal sphere / ellipsoid with the centre fixed on the galaxy, fitted to
image (segment centroid) positions.
usage: 09_model.py "<x1,y1;x2,y2;...>" [q_light pa_light_deg] [zl]
Positions in arcsec relative to the galaxy centre (+x, +y in the cutout frame). Prints Einstein radius, source position,
image-plane rms residual, and the implied SIS velocity dispersion for zl (if given) and zs = 1.5, 2, 3."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
import numpy as np
from scipy.optimize import minimize, least_squares
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lenslib import sie_alpha


def beta_of(x, y, thE, q, pa):
    c, s = np.cos(pa), np.sin(pa)
    xl, yl = x * c + y * s, -x * s + y * c
    ax, ay = sie_alpha(xl, yl, thE, q)
    bx, by = xl - ax, yl - ay
    return bx * c - by * s, bx * s + by * c


def solve_images(bx, by, thE, q, pa, starts):
    out = []
    for x0, y0 in starts:
        f = lambda p: np.array(beta_of(p[0], p[1], thE, q, pa)) - np.array([bx, by])
        r = least_squares(f, [x0, y0], xtol=1e-10, ftol=1e-10)
        out.append((r.x[0], r.x[1], np.hypot(*r.fun)))
    return out


def fit(pos, q=None, pa=None):
    """pos: array [n,2]. If q, pa given they are fixed (SIE aligned with the light); q=1 gives the SIS."""
    pos = np.asarray(pos, float); n = len(pos)
    free_shape = q is None

    def unpack(p):
        if free_shape:
            return p[0], np.clip(p[1], 0.3, 1.0), p[2]
        return p[0], q, pa

    def src_cost(p):
        thE, qq, pp = unpack(p)
        b = np.array([beta_of(x, y, thE, qq, pp) for x, y in pos])
        return ((b - b.mean(axis=0)) ** 2).sum() / max(thE, 1e-3) ** 2 * 1e2 + (0 if thE > 0.05 else 1e6)

    r0 = np.hypot(pos[:, 0], pos[:, 1]).mean()
    best = None
    grid = [(r0 * f,) for f in (0.7, 0.85, 1.0, 1.15)]
    for g in grid:
        starts = [[g[0], 0.8, a] for a in np.radians([0, 45, 90, 135])] if free_shape else [[g[0]]]
        for st in starts:
            r = minimize(src_cost, st, method="Nelder-Mead", options=dict(xatol=1e-5, fatol=1e-9, maxiter=4000))
            if best is None or r.fun < best.fun:
                best = r
    thE, qq, pp = unpack(best.x)
    b = np.array([beta_of(x, y, thE, qq, pp) for x, y in pos]).mean(axis=0)

    # image-plane refinement: source position and thE (and shape) to minimise image residuals
    def img_res(p):
        if free_shape:
            t, q_, p_, sx, sy = p[0], np.clip(p[1], 0.3, 1.0), p[2], p[3], p[4]
        else:
            t, q_, p_, sx, sy = p[0], q, pa, p[1], p[2]
        im = solve_images(sx, sy, t, q_, p_, pos)
        res = []
        for (xi, yi, miss), (xo, yo) in zip(im, pos):
            res += [xi - xo, yi - yo, 10 * miss]
        return np.array(res)

    p0 = [thE, qq, pp, b[0], b[1]] if free_shape else [thE, b[0], b[1]]
    try:
        r2 = least_squares(img_res, p0, xtol=1e-9, ftol=1e-9)
        res = r2.fun.reshape(-1, 3)
        rms = np.sqrt((res[:, 0] ** 2 + res[:, 1] ** 2).mean())
        p = r2.x
        if free_shape:
            out = dict(thE=p[0], q=float(np.clip(p[1], 0.3, 1.0)), pa_deg=np.degrees(p[2]) % 180, bx=p[3], by=p[4])
        else:
            out = dict(thE=p[0], q=q, pa_deg=np.degrees(pa) % 180, bx=p[1], by=p[2])
        out.update(rms=rms, nimg=n, npar=len(p), ok=bool(np.all(np.abs(res[:, 2]) < 0.05)))
    except Exception as e:
        out = dict(thE=thE, q=qq, pa_deg=np.degrees(pp) % 180, bx=b[0], by=b[1], rms=np.nan, nimg=n, npar=0, ok=False)
    return out


def sigma_sis(thE_arcsec, zl, zs):
    from astropy.cosmology import Planck18 as cosmo
    import astropy.units as u
    Ds = cosmo.angular_diameter_distance(zs); Dls = cosmo.angular_diameter_distance_z1z2(zl, zs)
    if Dls.value <= 0:
        return np.nan
    th = thE_arcsec / 206265.0
    return float(299792.458 * np.sqrt(th / (4 * np.pi) * (Ds / Dls).value))


if __name__ == "__main__":
    pos = np.array([[float(v) for v in p.split(",")] for p in sys.argv[1].split(";")])
    ql = float(sys.argv[2]) if len(sys.argv) > 3 else None
    pal = np.radians(float(sys.argv[3])) if len(sys.argv) > 3 else None
    zl = float(sys.argv[4]) if len(sys.argv) > 4 else None
    fits = {"SIS": fit(pos, 1.0, 0.0)}
    if ql is not None:
        fits["SIE(light q,PA)"] = fit(pos, max(ql, 0.3), pal)
    if len(pos) >= 3:
        fits["SIE(free)"] = fit(pos)
    for k, v in fits.items():
        print(k, {a: (round(b, 3) if isinstance(b, float) else b) for a, b in v.items()})
    if zl:
        t = fits["SIS"]["thE"]
        print("sigma_SIS km/s for zl=%.2f:" % zl, {zs: round(sigma_sis(t, zl, zs)) for zs in (1.5, 2.0, 3.0) if zs > zl})
