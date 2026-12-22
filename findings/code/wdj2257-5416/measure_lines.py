"""WDJ2257+5416: emission lines in the two public SDSS-V spectra. Usage: python measure_lines.py FOLDER

Flux in 1e-17 erg/s/cm2/A, vacuum wavelengths, straight from spec-100602-60236-63050394943610255.fits and
spec-100602-60647-63050394943610255.fits (SDSS DR20). The second error of each width is the spread between
three choices of line and continuum window.
"""
import sys
import numpy as np
import pandas as pd
from scipy.optimize import curve_fit

C = 299792.458
LINES = {"H-alpha": 6564.61, "H-beta": 4862.68, "H-gamma": 4341.68, "He I 5877": 5877.25, "He II 4687": 4687.02}
WINDOWS = [(2000, 2500, 7000), (2500, 3500, 9000), (2500, 2500, 5000)]  # line half-width, continuum from, to (km/s)


def two_peaks(v, a, b, s, v0, sep, k, k1):
    return a * np.exp(-0.5 * ((v - v0 + sep / 2) / s) ** 2) + b * np.exp(-0.5 * ((v - v0 - sep / 2) / s) ** 2) + k + k1 * v / 1000


for mjd in (60236, 60647):
    d = pd.read_csv(f"{sys.argv[1]}/spectrum_{mjd}.csv")
    w, f, e = d.to_numpy().T
    dw = np.gradient(w)
    print("MJD", mjd)
    for name, c in LINES.items():
        v = (w / c - 1) * C
        ew, noise, flux = [], [], []
        for lw, a, b in WINDOWS:
            k = (np.abs(v) > a) & (np.abs(v) < b)
            for other in LINES.values():
                if other != c:
                    k &= np.abs(w / other - 1) * C > 2000
            for _ in range(3):
                p = np.polyfit(w[k] - c, f[k], 1)
                r = f - np.polyval(p, w - c)
                k &= np.abs(r) < 3.5 * 1.48 * np.median(np.abs(r[k]))
            cont, m = np.polyval(p, w - c), np.abs(v) < lw
            ew.append(((f / cont - 1) * dw)[m].sum())
            flux.append(((f - cont) * dw)[m].sum())
            noise.append(np.sqrt(((e / cont * dw)[m] ** 2).sum()))
        print(f"  {name:10s} width {np.mean(ew):4.0f} +- {np.mean(noise):.0f} (noise) +- {np.ptp(ew) / 2:.0f} (continuum) A, "
              f"line flux {np.mean(flux):.0f}e-17 erg/s/cm2")
    for name in ("H-alpha", "H-beta"):
        v = (w / LINES[name] - 1) * C
        m = np.abs(v) < 3000
        p, cov = curve_fit(two_peaks, v[m], f[m], [f[m].max(), f[m].max(), 350, 0, 950, 5, 0], sigma=e[m])
        q = ((f[m] - two_peaks(v[m], *p)) ** 2 / e[m] ** 2).sum() / (m.sum() - 7)
        print(f"  {name} peaks {p[4]:.0f} +- {np.sqrt(cov[4, 4] * max(1, q)):.0f} km/s apart, middle at {p[3]:+.0f} km/s")
