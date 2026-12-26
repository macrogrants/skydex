"""Hydrogen lines and red light of stars 2 and 5 in their public SDSS-V spectra (Data Release 20).  python3 sdss_lines.py
Reads sdss_spectra.csv: the co-added spectra mwmStar-0.8.1-92333548.fits (star 2) and mwmStar-0.8.1-93489918.fits (star 5) of
https://data.sdss.org/sas/dr20/spectro/astra/0.8.1/spectra/star/ . The SDSS pipeline shifted the single exposures by velocities
that it could not measure for a white dwarf, so the positions of the lines mean nothing here. Needs numpy and scipy."""
import csv, os
import numpy as np
from scipy.optimize import curve_fit


def dip(x, a, b, depth, half, x0, c):
    """A broad absorption line on a sloping background."""
    return (a + b * (x - c) / 100) * (1 - depth / (1 + ((x - x0) / half) ** 2))


def hot(x, a, T):
    """Light of a black body of temperature T, a at 5000 A."""
    return a * (x / 5000) ** -5 * np.expm1(1.4388e8 / (5000 * T)) / np.expm1(1.4388e8 / (x * T))


def measure(w, f, iv):
    """Lines H beta, gamma, delta: (depth, error, full width at half depth, error); H alpha emission: (height, error, chi-square
    without, chi-square with, points); red light: (times the hot star alone at 8800 to 9200 A, black-body temperature)."""
    out = {}
    for name, c, reach in (("H beta", 4862.7, 170), ("H gamma", 4341.7, 110), ("H delta", 4102.9, 75)):
        m = abs(w - c) < reach
        q, cov = curve_fit(lambda x, a, b, d, h, x0: dip(x, a, b, d, h, x0, c), w[m], f[m], p0=[np.median(f[m]), 0, .4, 25, c], sigma=iv[m] ** -.5, absolute_sigma=True, maxfev=20000)
        e = np.sqrt(np.diag(cov)); out[name] = q[2], e[2], 2 * abs(q[3]), 2 * e[3]
    c = 6564.6; m = abs(w - c) < 200; s = iv[m] ** -.5; best = None
    q, _ = curve_fit(lambda x, a, b, d, h, x0: dip(x, a, b, d, h, x0, c), w[m], f[m], p0=[np.median(f[m]), 0, .25, 30, c], sigma=s, maxfev=20000)
    plain = (((f[m] - dip(w[m], *q, c)) / s) ** 2).sum()
    q[2], q[3], q[4] = np.clip([q[2], abs(q[3]), q[4]], [.01, 8.5, c - 25], [.89, 119, c + 25])

    def both(x, a, b, d, h, x0, k, g, x1):
        return dip(x, a, b, d, h, x0, c) + (a + b * (x - c) / 100) * k * np.exp(-.5 * ((x - x1) / g) ** 2)
    for x1 in np.arange(q[4] - 14, q[4] + 14.1, 2):
        try:
            u, cov = curve_fit(both, w[m], f[m], p0=[*q, .15, 3, x1], sigma=s, absolute_sigma=True, maxfev=20000, bounds=([0, -50, 0, 8, c - 40, -1, 1.2, c - 40], [999, 50, .9, 120, c + 40, 3, 12, c + 40]))
        except (RuntimeError, ValueError):
            continue
        chi = (((f[m] - both(w[m], *u)) / s) ** 2).sum()
        if best is None or chi < best[2]:
            best = u[5], np.sqrt(cov[5, 5]), chi
    out["H alpha"] = best[0], best[1], plain, best[2], int(m.sum())
    m = (w > 4480) & (w < 4700) | (w > 5050) & (w < 5600); q, _ = curve_fit(hot, w[m], f[m], p0=[np.median(f[m]), 12000], sigma=iv[m] ** -.5)
    r = (w > 8800) & (w < 9200); out["red"] = (iv[r] * f[r]).sum() / iv[r].sum() / hot(9000., *q), q[1]
    return out


if __name__ == "__main__":
    rows = [[float(x) for x in r] for r in list(csv.reader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sdss_spectra.csv"))))[1:]]
    for star in (2, 5):
        o = measure(*np.array([r[1:] for r in rows if r[0] == star]).T); print("Star", star)
        for k in ("H beta", "H gamma", "H delta"):
            print(f"  {k}: depth {o[k][0]:.2f} +- {o[k][1]:.2f}, full width at half depth {o[k][2]:.0f} +- {o[k][3]:.0f} A")
        a = o["H alpha"]; print(f"  H alpha: narrow emission inside the broad line, height {a[0]:.2f} +- {a[1]:.2f} of the light beside it (chi-square {a[2]:.0f} without it, {a[3]:.0f} with it, {a[4]} points)")
        print(f"  Light at 8800 to 9200 A: {o['red'][0]:.2f} times that of the hot star alone (black body of {o['red'][1]:.0f} K fitted to 4480 to 5600 A)")
