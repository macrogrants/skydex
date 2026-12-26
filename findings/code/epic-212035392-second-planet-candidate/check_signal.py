"""Recover both transit signals of EPIC 212035392 (Gaia DR3 664658700297861248) from public K2 pixel files.

The star was never a K2 target. It lies on the pixel files of EPIC 212035441, 13.9 arcsec away, in Campaigns 5, 16 and 18.
Steps: aperture photometry of the star; pixel-level decorrelation with a 1-day spline, fitted in 25-day pieces; removal of
the 2.7145-day transits; Box Least Squares search of all three campaigns together.
Needs numpy, scipy, astropy. Downloads about 30 MB from MAST into the folder given as argument (default: k2_pixels).
"""
import os
import sys
import urllib.request

import numpy as np
from astropy.io import fits
from astropy.timeseries import BoxLeastSquares
from astropy.wcs import WCS
from scipy.interpolate import BSpline

RA, DEC = 128.139050, 20.843908
URL = "https://archive.stsci.edu/missions/k2/target_pixel_files/c{0}/212000000/35000/ktwo212035441-c{0:02d}_lpd-targ.fits.gz"
KNOWN = (2.714545, 2308.5735, 3.4 / 24)      # period, mid-transit (BJD_TDB - 2454833), length removed
BAD = sum(1 << b for b in (0, 1, 2, 3, 4, 5, 6, 8, 11, 12, 13, 15, 16, 20))
FOLDER = sys.argv[1] if len(sys.argv) > 1 else "k2_pixels"


def phase(t, p, t0):
    return (t - t0 + p / 2) % p - p / 2


def mad(x):
    return 1.4826 * np.median(np.abs(x - np.median(x)))


def running_median(y, half):
    return np.array([np.median(y[max(0, i - half):i + half + 1]) for i in range(len(y))])


def light_curve(camp):
    path = os.path.join(FOLDER, f"c{camp:02d}.fits.gz")
    if not os.path.exists(path):
        os.makedirs(FOLDER, exist_ok=True)
        urllib.request.urlretrieve(URL.format(camp), path)
    with fits.open(path) as h:
        d, mask, w = h[1].data, h[2].data > 0, WCS(h[2].header)
        t, cube, q = np.array(d["TIME"], float), np.array(d["FLUX"], float), np.array(d["QUALITY"])
        pos = np.c_[d["POS_CORR1"], d["POS_CORR2"]].astype(float)
        head = h[0].header
        x, y = w.all_world2pix([[RA, DEC]], 0)[0]
        tx, ty = w.all_world2pix([[head["RA_OBJ"], head["DEC_OBJ"]]], 0)[0]
    ok = np.isfinite(t) & (t > 0) & ((q & BAD) == 0) & np.isfinite(cube[:, mask]).all(1) & np.isfinite(pos).all(1)
    t, cube, pos = t[ok], np.nan_to_num(cube[ok]), pos[ok] - np.median(pos[ok], 0)
    r = np.hypot(*pos.T)
    ok = r < 6 * np.median(r) + 0.3
    t, cube = t[ok], cube[ok]
    yy, xx = np.mgrid[:mask.shape[0], :mask.shape[1]]
    image, shift = np.median(cube, 0), np.zeros(2)                # small pointing offset, from the K2 target itself
    for _ in range(3):
        g = np.clip(image, 0, None) * (np.hypot(xx - tx - shift[0], yy - ty - shift[1]) < 1.8)
        shift = np.clip([(g * xx).sum() / g.sum() - tx, (g * yy).sum() / g.sum() - ty], -1.2, 1.2)
    ap = mask & (np.hypot(xx - x - shift[0], yy - y - shift[1]) < 2.2)
    f = cube[:, ap].sum(1)
    level = np.array([np.quantile(f[np.abs(t - v) < 1.5], 0.7) for v in t])
    ok = np.abs(f / level - 0.95) < 0.12                          # drop moments when the star slips off the edge of the stamp
    t, cube, f = t[ok], cube[ok], f[ok]
    share = cube[:, ap] / f[:, None]
    u, s, _ = np.linalg.svd(share - share.mean(0), full_matrices=False)
    n = min(8, ap.sum() - 1)
    u = u[:, :n] / u[:, :n].std(0)
    pixels = np.c_[u, np.array([u[:, i] * u[:, j] for i in range(5) for j in range(i, 5)]).T]
    out = np.full(len(t), np.nan)
    edges = np.linspace(t[0], t[-1] + 1e-6, max(1, round(np.ptp(t) / 25)) + 1)
    for a, b in zip(edges[:-1], edges[1:]):
        g = (t >= a) & (t < b)
        knots = np.r_[[t[g][0] - 1e-6] * 3, np.linspace(t[g][0] - 1e-6, t[g][-1] + 1e-6, round(b - a) + 1), [t[g][-1] + 1e-6] * 3]
        A = np.c_[BSpline.design_matrix(t[g], knots, 3).toarray(), pixels[g] - pixels[g].mean(0)]
        z, use = f[g] / np.median(f[g]) - 1, np.ones(g.sum(), bool)
        ridge = np.r_[np.full(len(knots) - 4, 1e-7), np.full(pixels.shape[1], 1e-3)]
        for _ in range(4):
            c = np.linalg.solve(A[use].T @ A[use] + np.diag(ridge * use.sum()), A[use].T @ z[use])
            res = z - A @ c
            use = np.abs(res) < 4 * mad(res[use])
        out[g] = (1 + z) / (1 + A @ c)
    y = out / running_median(out, 14) - 1
    s = mad(y)
    single = (np.abs(y) > 5 * s) & (np.abs(np.r_[0, y[:-1]]) < 2.5 * s) & (np.abs(np.r_[y[1:], 0]) < 2.5 * s)
    ok = (np.abs(y) < 7 * s) & (y < 5 * s) & ~single
    t, out = t[ok], out[ok]
    return t, out, int(ap.sum())


def flatten(t, f, p, t0, length):
    """Divide by a 1.5-day running median that ignores the transits."""
    oot = np.abs(phase(t, p, t0)) > length / 2
    m = np.array([np.median(f[(np.abs(t - x) < 0.75) & oot]) for x in t])
    y = f / m - 1
    return y - np.median(y[oot]), mad(y)


def main():
    curves = {c: light_curve(c) for c in (5, 16, 18)}
    for name, cut, lo, hi, guess in (("01", None, 2.5, 3.0, KNOWN[:2]), ("02", KNOWN, 3.0, 20.0, (6.9136, 2311.0786))):
        T, Y, S, C = [], [], [], []
        for c, (t, f, npix) in curves.items():
            g = np.ones(len(t), bool) if cut is None else np.abs(phase(t, *cut[:2])) > cut[2] / 2
            y, s = flatten(t[g], f[g], guess[0], guess[1], 3.4 / 24)
            T.append(t[g]); Y.append(y); S.append(np.full(g.sum(), s)); C.append(np.full(g.sum(), c))
        T, Y, S, C = map(np.concatenate, (T, Y, S, C))
        bls = BoxLeastSquares(T, Y, S)
        step = 0.4 * (1.8 / 24) / np.ptp(T)
        best = (0,)
        for part in np.array_split(np.arange(1 / hi, 1 / lo, step), 40):
            r = bls.power(1 / part[::-1], 1.8 / 24, objective="snr", oversample=4)
            i = int(np.argmax(r.power))
            if r.power[i] > best[0]:
                best = (r.power[i], r.period[i], r.transit_time[i])
        r = bls.power(best[1] * np.linspace(1 - 1e-4, 1 + 1e-4, 201), np.array([1.5, 1.8, 2.1]) / 24, objective="snr", oversample=10)
        i = int(np.argmax(r.power))
        P, T0, D = r.period[i], r.transit_time[i], r.duration[i]
        print(f"Signal {name}: strongest period between {lo:g} and {hi:g} d is {P:.5f} d, mid-transit BJD_TDB {2454833 + T0:.4f}, "
              f"depth {1e6 * r.depth[i]:.0f} ppm, {r.power[i]:.1f} sigma")
        for c in curves:
            u, o = (C == c) & (np.abs(phase(T, P, T0)) < D / 2), (C == c) & (np.abs(phase(T, P, T0)) > 0.75 * D)
            print(f"   Campaign {c}: {1e6 * (Y[o].mean() - Y[u].mean()):.0f} +- {1e6 * S[u][0] / np.sqrt(u.sum()):.0f} ppm, "
                  f"{len(np.unique(np.round((T[u] - T0) / P)))} transits, {curves[c][2]} pixels")


if __name__ == "__main__":
    main()